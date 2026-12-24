#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bioir_check.py — BioIR Bundle 契约校验器（零第三方依赖）。

设计照搬本生态既有做法（score-universal-ir 的 IR-SCHEMA-CONFORMANCE、
evidence-schema 的 evidence_check.py）：

  * 自己实现 draft 2020-12 的一个**够用子集**，不 import jsonschema；
  * 黄金向量分 valid / invalid 两类，invalid 必须**同时**断言
    被拒 **且** 拒绝原因（rule 标签）命中期望 —— 否则就是假阳性门禁；
  * `--selftest` 若出现"该拦的没拦"直接 exit 1。

用法::
    python tools/bioir_check.py selftest
    python tools/bioir_check.py check <bundle.json>
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(ROOT, "schemas", "bioir_bundle.v0.2.schema.json")
VECTORS_PATH = os.path.join(ROOT, "conformance", "vectors.json")

RULE_LABELS = {
    "H1": "未知字段必须被拒（v0.1 additionalProperties:true 放过凭空字段）",
    "H2": "provenance.sha256 必须是 64 位十六进制且非全 0（v0.1 只有 minLength，'z'*64 被放过）",
    "H3": "provenance.createdAt 必须是 RFC3339（v0.1 无约束，'yesterday' 被放过）",
    "H4": "release_scope 越出 research_only 必须携带 evidence，且等级/置信度须匹配"
          "（v0.1 无耦合，approved_drug + confidence=0.05 被放过）",
    "H5": "whole_organ 必须至少 2 条风险与 2 条 KILL 判据，且不得声称 approved_drug"
          "（v0.1 允许 risks:[]，与文档 §3 硬边界自相矛盾）",
    "S1": "kill_criteria 的 id 必须唯一（结构层无法表达，语义层强制）",
    "S2": "condition 不得是占位文本",
    "BASE": "基础结构（type/required/enum/minItems 等）",
}


# ---------------------------------------------------------------- 子集校验器
def _type_ok(value, t):
    if t == "object":
        return isinstance(value, dict)
    if t == "array":
        return isinstance(value, list)
    if t == "string":
        return isinstance(value, str)
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "boolean":
        return isinstance(value, bool)
    if t == "null":
        return value is None
    return True


class Validator:
    """实现所用到的关键字：type/enum/const/required/properties/additionalProperties/
    items/minItems/minLength/maximum/minimum/pattern/allOf/if-then。"""

    def validate(self, value, schema, path="$"):
        errs = []
        t = schema.get("type")
        if t is not None:
            types = t if isinstance(t, list) else [t]
            if not any(_type_ok(value, x) for x in types):
                errs.append((path, "BASE", "期望类型 %s，实际 %s" % (types, type(value).__name__)))
                return errs
        if "const" in schema and value != schema["const"]:
            errs.append((path, "BASE", "必须等于 %r" % (schema["const"],)))
        if "enum" in schema and value not in schema["enum"]:
            errs.append((path, "BASE", "必须是 %s 之一" % (schema["enum"],)))
        if isinstance(value, str):
            if "minLength" in schema and len(value) < schema["minLength"]:
                errs.append((path, "BASE", "长度 < %d" % schema["minLength"]))
            if "pattern" in schema and not re.search(schema["pattern"], value):
                lbl = "H3" if "createdAt" in path else ("H2" if "sha256" in path else "BASE")
                errs.append((path, lbl, "不匹配 %s" % schema["pattern"][:40]))
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                lbl = "H4" if path.endswith("confidence") else "BASE"
                errs.append((path, lbl, "< 最小值 %s" % schema["minimum"]))
            if "maximum" in schema and value > schema["maximum"]:
                errs.append((path, "BASE", "> 最大值 %s" % schema["maximum"]))
        if isinstance(value, list):
            if "minItems" in schema and len(value) < schema["minItems"]:
                lbl = "H5" if "risks" in path else ("H4" if "evidence" in path else "BASE")
                errs.append((path, lbl, "元素数 < %d" % schema["minItems"]))
            if "items" in schema:
                for i, it in enumerate(value):
                    errs.extend(self.validate(it, schema["items"], "%s[%d]" % (path, i)))
        if isinstance(value, dict):
            for k in schema.get("required", []):
                if k not in value:
                    lbl = "H4" if k == "evidence" else "BASE"
                    errs.append((path, lbl, "缺 required 键 %r" % k))
            props = schema.get("properties", {})
            ap = schema.get("additionalProperties", True)
            for k, v in value.items():
                if k in props:
                    errs.extend(self.validate(v, props[k], "%s.%s" % (path, k)))
                elif ap is False:
                    errs.append(("%s.%s" % (path, k), "H1", "未知字段被 additionalProperties:false 拒绝"))
            for sub in schema.get("allOf", []):
                errs.extend(self.validate(value, sub, path))
            if "if" in schema:
                # if-schema 校验**无错误**才算命中（此前把条件写反，导致
                # 非 whole_organ 的实例被套上 whole_organ 的 then 约束）
                if not self.validate(value, schema["if"], path):
                    errs.extend(self.validate(value, schema.get("then", {}), path))
        return errs


# ---------------------------------------------------------------- 语义层
def semantic(data):
    errs = []
    if not isinstance(data, dict):
        return errs          # 结构层已报类型错，语义层不重复炸
    kc = data.get("kill_criteria")
    kc = kc if isinstance(kc, list) else []
    ids = [c.get("id") for c in kc if isinstance(c, dict)]
    if len(ids) != len(set(ids)):
        errs.append(("$.kill_criteria.id", "S1", "KILL 判据 id 重复：%s" % ids))
    for i, c in enumerate(kc):
        cond = str((c or {}).get("condition", "")) if isinstance(c, dict) else ""
        if re.fullmatch(r"(?i)\s*(todo|tbd|xxx|n/?a|placeholder|<.*>)\s*", cond or ""):
            errs.append(("$...kill_criteria[%d].condition" % i, "S2",
                         "condition 是占位文本 %r" % cond))
    ev = data.get("evidence")
    ev = ev if isinstance(ev, dict) else {}
    src = [str(x) for x in (ev.get("sources") or []) if isinstance(ev.get("sources"), list)]
    for i, s in enumerate(src):
        if re.fullmatch(r"(?i)\s*(todo|tbd|xxx|n/?a|placeholder)\s*", s):
            errs.append(("$.evidence.sources[%d]" % i, "S2", "证据来源是占位文本"))

    # H5：整器官是文档 §3 自述的硬边界，不允许薄证据形态存在
    tfd = data.get("target_function")
    tf = tfd.get("level") if isinstance(tfd, dict) else None
    if tf == "whole_organ":
        ca = data.get("chassis_adapter")
        ca = ca if isinstance(ca, dict) else {}
        risks = ca.get("risks") if isinstance(ca.get("risks"), list) else []
        if len(risks) < 2:
            errs.append(("$.chassis_adapter.risks", "H5",
                         "whole_organ 必须列 >=2 条风险（文档 §3 硬边界），实际 %d"
                         % len(risks)))
        kcn = kc if isinstance(kc, list) else []
        if len(kcn) < 2:
            errs.append(("$.kill_criteria", "H5",
                         "whole_organ 必须 >=2 条 KILL 判据，实际 %d" % len(kcn)))
        if data.get("release_scope") == "approved_drug":
            errs.append(("$.release_scope", "H5",
                         "whole_organ 不得声称 approved_drug：截至基线日无获批异种实体器官"))
    return errs


# ---------------------------------------------------------------- 命令
def load_schema():
    return json.load(open(SCHEMA_PATH, encoding="utf-8"))


def check_one(data, schema):
    errs = Validator().validate(data, schema)
    errs += semantic(data)
    return errs


def cmd_check(args):
    schema = load_schema()
    bad = 0
    for f in args.files:
        data = json.load(open(f, encoding="utf-8"))
        errs = check_one(data, schema)
        if errs:
            bad += 1
            print("[FAIL] %s" % f)
            for path, rule, msg in errs[:12]:
                print("       %s [%s] %s" % (path, rule, msg))
        else:
            print("[PASS] %s" % f)
    print("SUMMARY %d passed, %d failed, %d total"
          % (len(args.files) - bad, bad, len(args.files)))
    return 1 if bad else 0


def cmd_selftest(_args):
    schema = load_schema()
    vectors = json.load(open(VECTORS_PATH, encoding="utf-8"))
    npass = nfail = 0
    for v in vectors:
        errs = check_one(v["instance"], schema)
        rules = {r for _, r, _ in errs}
        if v["expect"] == "valid":
            ok = not errs
            detail = "" if ok else "意外被拒: %s" % (errs[0][2][:60],)
        else:
            want = v["violates"]
            ok = bool(errs) and (want in rules)
            detail = "" if ok else ("未拦截" if not errs else "拦下了但原因是 %s，期望 %s"
                                    % (sorted(rules), want))
        if ok:
            npass += 1
            print("[PASS] %-34s (%s)" % (v["id"], v["expect"]))
        else:
            nfail += 1
            print("[FAIL] %-34s %s" % (v["id"], detail))
    print("SUMMARY %d/%d 黄金向量通过（valid %d / invalid %d）"
          % (npass, npass + nfail,
             sum(1 for v in vectors if v["expect"] == "valid"),
             sum(1 for v in vectors if v["expect"] != "valid")))
    return 1 if nfail else 0


def main():
    ap = argparse.ArgumentParser(prog="bioir-check")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="校验 bundle 实例")
    c.add_argument("files", nargs="+")
    sub.add_parser("selftest", help="跑黄金向量（含必须被拦住的负例）")
    a = ap.parse_args()
    return cmd_selftest(a) if a.cmd == "selftest" else cmd_check(a)


if __name__ == "__main__":
    sys.exit(main())
