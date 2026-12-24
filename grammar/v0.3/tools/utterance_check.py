#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""utterance_check.py — BioIR Gene Utterance v0.3 语用校验器（零第三方依赖）。

与 v0.2 的 bioir_check.py 相比，这一版刻意修掉了三个已实测的缺陷：
  1. pattern 用 fullmatch，不再让末尾换行溜过 `$`；
  2. 所有时间戳做日历校验（2026-13-45 不再通过）；
  3. 语义层对不可哈希/不可迭代输入不崩溃，统一报 BASE 错误。

用法::
    python tools/utterance_check.py selftest
    python tools/utterance_check.py check <utterance.json> [...]
    python tools/utterance_check.py translate <utterance.json> --to exchange
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(ROOT, "schemas", "bioir_utterance.v0.3.schema.json")
VECTORS_PATH = os.path.join(ROOT, "conformance", "vectors.json")

RULE_LABELS = {
    "B": "基础结构（type/required/enum/pattern/additionalProperties 等）",
    "R": "体裁义务：用途决定必填与禁用（register）",
    "T": "时态：时间坐标必须自洽（tense）",
    "E": "证据性：来源/等级/独立性必须匹配（evidential）",
    "C": "承诺：强度必须与认知状态匹配（commitment）",
    "P": "可修复性：撤销必须指向被替代的话语（repair）",
    "K": "词法：对象必须有稳定指称（subject）",
}

# ------------------------------------------------------------------ 子集校验器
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


def _label(path, hint):
    if hint:
        return hint
    p = path.lower()
    if "tense" in p:
        return "T"
    if "evidential" in p:
        return "E"
    if "commitment" in p:
        return "C"
    if "repair" in p:
        return "P"
    if "subject" in p:
        return "K"
    return "B"


class Validator:
    """实现 draft 2020-12 的够用子集：type/enum/const/required/properties/
    additionalProperties/patternProperties/items/minItems/maxItems/minLength/
    maxLength/minimum/maximum/pattern/contains/allOf/if-then-else。"""

    def validate(self, value, schema, path="$", hint=None):
        errs = []
        t = schema.get("type")
        if t is not None:
            types = t if isinstance(t, list) else [t]
            if not any(_type_ok(value, x) for x in types):
                errs.append((path, _label(path, hint),
                             "期望类型 %s，实际 %s" % (types, type(value).__name__)))
                return errs
        if "const" in schema and value != schema["const"]:
            errs.append((path, _label(path, hint), "必须等于 %r" % (schema["const"],)))
        if "enum" in schema and value not in schema["enum"]:
            errs.append((path, _label(path, hint), "必须是 %s 之一" % (schema["enum"],)))
        if isinstance(value, str):
            if "minLength" in schema and len(value) < schema["minLength"]:
                errs.append((path, _label(path, hint), "长度 < %d" % schema["minLength"]))
            if "maxLength" in schema and len(value) > schema["maxLength"]:
                errs.append((path, _label(path, hint), "长度 > %d" % schema["maxLength"]))
            if "pattern" in schema:
                # 关键修正：fullmatch，且不让末尾换行通过 $
                try:
                    if not re.fullmatch(schema["pattern"], value):
                        errs.append((path, _label(path, hint), "不匹配 %s" % schema["pattern"][:40]))
                except re.error:
                    errs.append((path, "B", "schema 正则非法"))
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                errs.append((path, _label(path, hint), "< 最小值 %s" % schema["minimum"]))
            if "maximum" in schema and value > schema["maximum"]:
                errs.append((path, _label(path, hint), "> 最大值 %s" % schema["maximum"]))
        if isinstance(value, list):
            if "minItems" in schema and len(value) < schema["minItems"]:
                errs.append((path, _label(path, hint), "元素数 < %d" % schema["minItems"]))
            if "maxItems" in schema and len(value) > schema["maxItems"]:
                errs.append((path, _label(path, hint), "元素数 > %d" % schema["maxItems"]))
            if "items" in schema:
                for i, it in enumerate(value):
                    errs.extend(self.validate(it, schema["items"], "%s[%d]" % (path, i), hint))
            if "contains" in schema:
                hits = sum(1 for it in value
                           if not self.validate(it, schema["contains"], path, hint))
                need = schema.get("minContains", 1)
                if hits < need:
                    errs.append((path, _label(path, hint),
                                 "至少 %d 个元素满足 contains 条件，实际 %d" % (need, hits)))
        if isinstance(value, dict):
            for k in schema.get("required", []):
                if k not in value:
                    errs.append((path, _label(path + "." + k, hint),
                                 "缺 required 键 %r" % k))
            props = schema.get("properties", {})
            pprops = schema.get("patternProperties", {})
            ap = schema.get("additionalProperties", True)
            for k, v in value.items():
                if k in props:
                    errs.extend(self.validate(v, props[k], "%s.%s" % (path, k), hint))
                    continue
                matched = False
                for pat, ps in pprops.items():
                    try:
                        # JSON Schema 的 patternProperties 是**搜索语义**（unanchored），
                        # 不是 fullmatch：`^x-` 应匹配任何 x- 前缀键。
                        # 此前用 fullmatch 导致 "^x-" 只匹配字面 "x-"，
                        # extensions 的所有扩展从未真正通过校验。
                        if re.search(pat, k):
                            matched = True
                            errs.extend(self.validate(v, ps, "%s.%s" % (path, k), hint))
                            break
                    except re.error:
                        pass
                if matched:
                    continue
                if ap is False:
                    errs.append(("%s.%s" % (path, k), _label(path + "." + k, hint),
                                 "未知字段被 additionalProperties:false 拒绝"))
                elif isinstance(ap, dict):
                    errs.extend(self.validate(v, ap, "%s.%s" % (path, k), hint))
            for sub in schema.get("allOf", []):
                errs.extend(self.validate(value, sub, path, hint))
            if "if" in schema:
                if not self.validate(value, schema["if"], path, None):
                    errs.extend(self.validate(value, schema.get("then", {}), path,
                                              hint or "R"))
                else:
                    errs.extend(self.validate(value, schema.get("else", {}), path, hint))
        return errs


# ------------------------------------------------------------------ 语义层
_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")


def _ts(value):
    if not isinstance(value, str) or not _TS.fullmatch(value):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def semantic(data):
    errs = []
    if not isinstance(data, dict):
        return errs

    # T：时间坐标必须存在且自洽
    tense = data.get("tense") if isinstance(data.get("tense"), dict) else {}
    stamps = {}
    for k in ("as_of", "observation_time", "event_time", "valid_from", "valid_to"):
        v = tense.get(k)
        if v is None:
            continue
        parsed = _ts(v)
        if parsed is None:
            errs.append(("$.tense.%s" % k, "T", "时间戳不是合法日历时间：%r" % (v,)))
        else:
            stamps[k] = parsed
    if "as_of" not in stamps and "as_of" not in tense:
        errs.append(("$.tense.as_of", "T", "缺少 as_of：话语必须交代说话的时刻"))
    if "valid_from" in stamps and "valid_to" in stamps:
        if stamps["valid_from"] > stamps["valid_to"]:
            errs.append(("$.tense", "T", "valid_from 晚于 valid_to"))
    if "observation_time" in stamps and "as_of" in stamps:
        if stamps["observation_time"] > stamps["as_of"]:
            errs.append(("$.tense", "T", "observation_time 晚于 as_of：不能先说话后观察"))
    if "event_time" in stamps and "observation_time" in stamps:
        if stamps["event_time"] > stamps["observation_time"]:
            errs.append(("$.tense", "T", "event_time 晚于 observation_time"))
    prov = data.get("provenance") if isinstance(data.get("provenance"), dict) else {}
    created = _ts(prov.get("created_at"))
    if created and "as_of" in stamps and created > stamps["as_of"]:
        errs.append(("$.provenance.created_at", "T", "created_at 晚于 as_of"))

    # E：证据只支持它能支持的
    ev = data.get("evidential") if isinstance(data.get("evidential"), dict) else {}
    if ev.get("level") != "generated" and not (ev.get("sources") or []):
        errs.append(("$.evidential.sources", "E",
                     "非 generated 级证据必须至少有一个来源"))
    if ev.get("synthetic") is True and ev.get("level") == "externally_validated":
        errs.append(("$.evidential.level", "E",
                     "合成/夹具证据不得声称 externally_validated"))

    # C：承诺不能超过认知状态
    com = data.get("commitment") if isinstance(data.get("commitment"), dict) else {}
    if data.get("epistemic_state") == "unknown" and com.get("strength", 0) > 0.2:
        errs.append(("$.commitment.strength", "C",
                     "epistemic_state=unknown 时承诺强度不得超过 0.2"))

    # P：撤销必须指向别人
    rep = data.get("repair") if isinstance(data.get("repair"), dict) else {}
    if data.get("illocution") == "retract":
        if not isinstance(rep.get("supersedes"), str):
            errs.append(("$.repair.supersedes", "P",
                         "retract 必须指向被替代的话语"))
        elif rep.get("supersedes") == data.get("utterance_id"):
            errs.append(("$.repair.supersedes", "P", "不能撤销自己"))
    if isinstance(rep.get("supersedes"), str) and rep.get("status") not in ("retracted", "superseded"):
        errs.append(("$.repair.status", "P",
                     "有 supersedes 时 status 必须是 retracted/superseded"))

    # K：词法层必须有稳定指称
    subj = data.get("subject") if isinstance(data.get("subject"), dict) else {}
    if not subj.get("namespace") or not subj.get("provider_id"):
        errs.append(("$.subject", "K", "对象缺少 namespace/provider_id"))

    # G：跨物种比较的三条纪律（路线图 §2.1 / §2.4 / §3.3，2026-12-24 增补）
    # G1 显式申报制：跨物种比较必须声明比较类型。注意这是申报制不是语义侦测——
    #    语言层无法证明某句话暗含跨物种比较，只能让"不申报"失去语法地位。
    ext = data.get("extensions") if isinstance(data.get("extensions"), dict) else {}
    xc = ext.get("x-comparison")
    if xc is not None:
        if not isinstance(xc, dict):
            errs.append(("$.x-comparison", "G1", "x-comparison 必须是对象"))
        else:
            ct = xc.get("comparison_type")
            if ct not in ("same_construct", "ortholog", "paralog", "allele", "ancestral"):
                errs.append(("$.x-comparison.comparison_type", "G1",
                             "比较类型必须是 same_construct/ortholog/paralog/allele/ancestral"
                             " 之一，实际 %r" % (ct,)))
            tt = xc.get("target_taxon_id")
            if not tt:
                errs.append(("$.x-comparison.target_taxon_id", "G1",
                             "跨物种比较必须声明目标物种"))
            elif subj.get("taxon_id") and tt == subj.get("taxon_id"):
                errs.append(("$.x-comparison.target_taxon_id", "G1",
                             "目标物种与 subject 相同：这不是跨物种比较，不应占用 x-comparison"))
            kinds = xc.get("evidence_kinds", [])
            if kinds is not None and not isinstance(kinds, list):
                errs.append(("$.x-comparison.evidence_kinds", "G1",
                             "evidence_kinds 必须是数组"))
                kinds = []
            if xc.get("equivalence_claimed") and not kinds:
                errs.append(("$.x-comparison.evidence_kinds", "G2",
                             "声称功能等价/可迁移必须列出证据类型"
                             "（§2.4：等价是需要检验的假设，不是自动赋值）"))
            # G2 同源 ≠ 功能等价：只有同源/序列相似性证据时，禁止判定等价
            if xc.get("equivalence_claimed") and ct in ("ortholog", "paralog") \
                    and kinds and set(kinds) <= {"sequence_similarity", "orthology"}:
                errs.append(("$.x-comparison.evidence_kinds", "G2",
                             "仅有同源/序列相似性证据不得判定功能等价（§2.4）——"
                             "需表达、调控网络、生化活性、表型或干预层面的独立证据"))

    # G3 对象认识状态：观测 / 推断 / 模拟必须三选一并自洽（§3.3、§14）
    xo = ext.get("x-object-status")
    if xo is not None:
        if not isinstance(xo, dict):
            errs.append(("$.x-object-status", "G3", "x-object-status 必须是对象"))
        else:
            st = xo.get("status")
            if st not in ("observed", "inferred", "simulated"):
                errs.append(("$.x-object-status.status", "G3",
                             "status 必须是 observed/inferred/simulated 之一，实际 %r" % (st,)))
            else:
                if st == "simulated":
                    if not xo.get("method") or not xo.get("code_version"):
                        errs.append(("$.x-object-status", "G3",
                                     "simulated 必须提供 method 与 code_version"
                                     "（§14：模拟对象不是历史事实，必须可复现）"))
                    if ev.get("level") == "externally_validated":
                        errs.append(("$.evidential.level", "G3",
                                     "模拟对象不得挂 externally_validated 证据（§8.4：模拟不能替代实验）"))
                    if data.get("illocution") == "commit":
                        errs.append(("$.illocution", "G3",
                                     "不得基于模拟对象做出承诺"))
                if st == "observed" and ev.get("access") not in ("observed", "measured"):
                    errs.append(("$.evidential.access", "G3",
                                 "对象标记为 observed，但取证方式 %r 不是直接/仪器观测"
                                 % (ev.get("access"),)))

    return errs


def check_one(data, schema):
    try:
        return Validator().validate(data, schema) + semantic(data)
    except Exception as e:                     # 不再让畸形输入炸掉整个进程
        return [("$", "B", "内部校验异常 %s: %s" % (type(e).__name__, e))]


# ------------------------------------------------------------------ 翻译损失
REGISTER_GRAMMAR = {
    "lab_notebook": {
        "obligatory": ["tense.observation_time", "evidential.source=direct|instrumental"],
        "not_licensed": ["predicate.verdict", "predicate.criteria", "commitment.basis=external"],
        "note": "实验记录只接受亲历/仪器证据，不做裁决",
    },
    "claim": {
        "obligatory": ["commitment", "tense.valid_from", "evidential.supports=claim"],
        "not_licensed": ["predicate.verdict", "predicate.training_scope"],
        "note": "声称必须带可追责承诺与有效期",
    },
    "review": {
        "obligatory": ["predicate.verdict", "predicate.criteria", "commitment"],
        "not_licensed": ["predicate.training_scope", "predicate.limitations"],
        "note": "评审必须给出裁决与判据",
    },
    "regulatory": {
        "obligatory": ["tense.valid_from", "evidential.level>=numerically_reproduced",
                       "audience contains human", "commitment.strength>=0.7"],
        "not_licensed": ["evidential.level=generated", "commitment.strength<0.7"],
        "note": "申报只接受强证据与强承诺",
    },
    "exchange": {
        "obligatory": ["audience contains machine", "subject.namespace in stable set",
                       "provenance.license in open set"],
        "not_licensed": ["commitment", "predicate.criteria", "predicate.limitations"],
        "note": "交换体是最小语法：稳定 ID + 哈希 + 许可，不承载语义",
    },
    "model_card": {
        "obligatory": ["predicate.training_scope", "predicate.limitations"],
        "not_licensed": ["predicate.verdict", "predicate.criteria"],
        "note": "模型卡必须交代训练范围与局限",
    },
    "correction": {
        "obligatory": ["illocution=retract", "repair.supersedes", "repair.reason"],
        "not_licensed": ["commitment.basis=external"],
        "note": "更正体只做撤销与替代",
    },
}


def translation_loss(data, target):
    prof = REGISTER_GRAMMAR.get(target)
    if not prof:
        return None
    reg = data.get("register")
    missing, dropped = [], []
    if target == "lab_notebook":
        if not (isinstance(data.get("tense"), dict) and data["tense"].get("observation_time")):
            missing.append("tense.observation_time")
        if (data.get("evidential") or {}).get("source") not in ("direct", "instrumental"):
            missing.append("evidential.source=direct|instrumental")
    if target == "claim":
        if "commitment" not in data:
            missing.append("commitment")
        if not (isinstance(data.get("tense"), dict) and data["tense"].get("valid_from")):
            missing.append("tense.valid_from")
        if (data.get("evidential") or {}).get("supports") != "claim":
            missing.append("evidential.supports=claim")
    if target == "regulatory":
        if not (data.get("evidential") or {}).get("level") in ("numerically_reproduced", "externally_validated"):
            missing.append("evidential.level>=numerically_reproduced")
        if "human" not in (data.get("audience") or []):
            missing.append("audience contains human")
        if (data.get("commitment") or {}).get("strength", 0) < 0.7:
            missing.append("commitment.strength>=0.7")
    if target == "exchange":
        if "machine" not in (data.get("audience") or []):
            missing.append("audience contains machine")
        if (data.get("subject") or {}).get("namespace") not in ("ncbi_gene", "uniprot", "ensembl", "doi", "purl"):
            missing.append("subject.namespace in stable set")
        if (data.get("provenance") or {}).get("license") not in ("CC0", "CC_BY", "MIT", "ODbL"):
            missing.append("provenance.license in open set")
    if target == "model_card":
        p = data.get("predicate") or {}
        if not p.get("training_scope"):
            missing.append("predicate.training_scope")
        if not p.get("limitations"):
            missing.append("predicate.limitations")
    if target == "correction":
        if data.get("illocution") != "retract":
            missing.append("illocution=retract")
        if not (data.get("repair") or {}).get("supersedes"):
            missing.append("repair.supersedes")
        if not (data.get("repair") or {}).get("reason"):
            missing.append("repair.reason")
    if target == "exchange" and "commitment" in data:
        dropped.append("commitment")
    if target in ("lab_notebook", "exchange") and (data.get("predicate") or {}).get("verdict"):
        dropped.append("predicate.verdict")
    if target == "exchange" and (data.get("predicate") or {}).get("criteria"):
        dropped.append("predicate.criteria")
    if target == "exchange" and (data.get("evidential") or {}).get("level"):
        dropped.append("evidential.level（交换体不承载证据等级）")
    if target == "lab_notebook" and (data.get("commitment") or {}).get("basis") == "external":
        dropped.append("commitment.basis=external")
    if target == "correction" and (data.get("commitment") or {}).get("basis") == "external":
        dropped.append("commitment.basis=external")
    if target == "model_card" and (data.get("predicate") or {}).get("verdict"):
        dropped.append("predicate.verdict")
    return {"from": reg, "to": target, "missing": missing, "dropped": dropped,
            "note": prof["note"]}


# ------------------------------------------------------------------ 命令
def load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def cmd_selftest(_args):
    schema = load_schema()
    with open(VECTORS_PATH, encoding="utf-8") as f:
        vectors = json.load(f)
    npass = nfail = 0
    for v in vectors:
        errs = check_one(v["instance"], schema)
        rules = {r for _, r, _ in errs}
        if v["expect"] == "valid":
            ok = not errs
            detail = "" if ok else "意外被拒: %s" % (errs[0][2][:70],)
        else:
            want = v["violates"]
            ok = bool(errs) and (want in rules)
            detail = "" if ok else ("未拦截" if not errs else
                                    "拦下了但原因是 %s，期望 %s" % (sorted(rules), want))
        if ok:
            npass += 1
            print("[PASS] %-36s (%s)" % (v["id"], v["expect"]))
        else:
            nfail += 1
            print("[FAIL] %-36s %s" % (v["id"], detail))
    print("SUMMARY %d/%d 语用向量通过（valid %d / invalid %d）"
          % (npass, npass + nfail,
             sum(1 for v in vectors if v["expect"] == "valid"),
             sum(1 for v in vectors if v["expect"] != "valid")))
    return 1 if nfail else 0


def cmd_check(args):
    schema = load_schema()
    bad = 0
    seen = {}
    for f in args.files:
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as e:
            bad += 1
            print("[FAIL] %s\n       读取/解析失败: %s" % (f, e))
            continue
        errs = check_one(data, schema)
        uid = data.get("utterance_id") if isinstance(data, dict) else None
        if isinstance(uid, str):
            if uid in seen:
                errs.append(("$.utterance_id", "B",
                             "跨文件重复：%s 已出现在 %s" % (uid, seen[uid])))
            else:
                seen[uid] = f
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


def cmd_translate(args):
    with open(args.file, encoding="utf-8") as fh:
        data = json.load(fh)
    rep = translation_loss(data, args.to)
    if rep is None:
        print("未知体裁：%s（可选：%s）" % (args.to, ", ".join(REGISTER_GRAMMAR)))
        return 2
    print("翻译损失报告：%s -> %s" % (rep["from"], rep["to"]))
    print("  目标体裁义务：%s" % rep["note"])
    print("  必须补齐：%s" % (rep["missing"] or "无"))
    print("  将被丢弃：%s" % (rep["dropped"] or "无"))
    print("  结论：翻译不是无损的；损失必须显式声明，而不是假装等价。")
    return 0


def main():
    ap = argparse.ArgumentParser(prog="utterance-check")
    ap.add_argument("--version", action="version", version="bioir-utterance 0.3.0")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest", help="跑语用黄金向量")
    c = sub.add_parser("check", help="校验话语实例")
    c.add_argument("files", nargs="+")
    t = sub.add_parser("translate", help="报告体裁间翻译损失")
    t.add_argument("file")
    t.add_argument("--to", required=True, choices=sorted(REGISTER_GRAMMAR))
    a = ap.parse_args()
    if a.cmd == "selftest":
        return cmd_selftest(a)
    if a.cmd == "translate":
        return cmd_translate(a)
    return cmd_check(a)


if __name__ == "__main__":
    sys.exit(main())
