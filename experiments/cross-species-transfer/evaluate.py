#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""evaluate.py — 分层对照评估：家族级切分 + 分支级外部留出，输出机读 JSON。

产出（results/latest.json）带 `fixture_only: true` 戳，
任何引用必须连同该戳一起引用（论文内部版 §3.6 纪律的机器化）。
"""
from __future__ import annotations

import json
import os

from baselines import run_all
from fixtures import SEED, build
from splits import branch_external_split, group_split

HERE = os.path.dirname(os.path.abspath(__file__))
BRANCHES = ["Primate", "Murinae", "Danioninae"]


def main():
    rows = build()
    result = {
        "fixture_only": True,
        "seed": SEED,
        "n_records": len(rows),
        "n_families": len({r["family_id"] for r in rows}),
        "note": "合成 fixture，非真实生物学数据；数字不得脱离本戳引用",
        "family_grouped": {},
        "branch_external": {},
    }
    tr, te, info = group_split(rows)
    result["family_grouped"] = {"split": info, "layers": run_all(tr, te)}
    for br in BRANCHES:
        tr2, te2, info2 = branch_external_split(rows, br)
        result["branch_external"][br] = {"split": info2, "layers": run_all(tr2, te2)}

    # 论文核心命题的骨架（不在 fixture 上下结论，只记录差值结构）
    fg = result["family_grouped"]["layers"]
    by = {x["layer"]: x["accuracy"] for x in fg}
    result["delta_full_minus_sequence"] = round(by["L3_full_context"] - by["L1_sequence"], 4)
    result["delta_full_minus_homology"] = round(by["L3_full_context"] - by["L2_homology"], 4)

    out = os.path.join(HERE, "results", "latest.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("   写出", out)
    print("   家族级：", {x["layer"]: x["accuracy"] for x in fg})
    print("   Δ(L3−L1) = %s   Δ(L3−L2) = %s" % (result["delta_full_minus_sequence"],
                                                 result["delta_full_minus_homology"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
