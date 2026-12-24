#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fixtures.py — 结构化合成数据（论文 1 分层基线骨架的运行介质）。

诚实边界（勿删）：本文件生成的是**确定性合成 fixture**，不是真实生物学数据。
它只用于让评估管线可运行、可测试、可变异验证。任何在本目录产出的
"准确率/迁移率"都不得作为生物学结论引用——见 docs/papers/2026-12-24 内部版 §3.6。

设计要点：结果标签由「上下文特征主导」的规则生成——
一部分基因家族的功能保留与否**只**取决于表达/调控背景（序列相似度被故意设为无效信号），
使得仅用序列/同源特征的基线在这些家族上**必然**失败。
这是为了让"分层基线是否被上下文信息击败"这一论文核心命题在管线层可检验。
"""
from __future__ import annotations

import random

SEED = 20261224
SPECIES = ["human", "mouse", "zebrafish"]
COMPARISON_TYPES = ["same_construct", "ortholog", "paralog", "allele", "ancestral"]


def build(n_families: int = 40, per_family: int = 6):
    """返回记录列表。每条 = 一次跨物种功能迁移判断的输入。

    字段：
      family_id   基因家族（泄漏切分的分组键）
      branch      系统发育分支（更粗的分组键，用于分支级外部验证）
      comparison  比较类型（路线图 §2.1 五类之一）
      seq_sim     序列相似度 [0,1]
      homolog     是否直系同源（0/1）
      expr_cons   表达背景一致性 [0,1]（物种相关）
      regw_cons   调控网络一致性 [0,1]（物种相关）
      label       真值：该功能在目标物种是否保留（1/0）
    """
    rng = random.Random(SEED)
    rows = []
    for f in range(n_families):
        fam = "FAM%03d" % f
        branch = ["Primate", "Murinae", "Danioninae"][f % 3]
        # 家族类型决定标签的生成机制：
        #   type A（约 1/3）：上下文主导 —— seq_sim 与标签完全无关
        #   type B（约 1/3）：序列主导 —— 上下文无效
        #   type C（其余）：混合
        fam_type = ("ctx",) if f % 3 == 0 else (("seq",) if f % 3 == 1 else ("mix",))
        for k in range(per_family):
            comp = COMPARISON_TYPES[k % len(COMPARISON_TYPES)]
            seq_sim = round(rng.random(), 3)
            homolog = 1 if comp == "ortholog" else 0
            expr = round(rng.random(), 3)
            regw = round(rng.random(), 3)
            if fam_type == ("ctx",):
                # 标签只看上下文：两者皆高才保留；seq_sim 是纯噪声
                label = 1 if (expr > 0.5 and regw > 0.5) else 0
            elif fam_type == ("seq",):
                label = 1 if seq_sim > 0.6 else 0
            else:
                label = 1 if (0.4 * seq_sim + 0.3 * expr + 0.3 * regw) > 0.5 else 0
            rows.append({"family_id": fam, "branch": branch, "comparison": comp,
                         "seq_sim": seq_sim, "homolog": homolog,
                         "expr_cons": expr, "regw_cons": regw, "label": label})
    return rows


if __name__ == "__main__":
    data = build()
    print("   记录数 =", len(data), " 家族数 =", len({r["family_id"] for r in data}))
    print("   标签分布 =", {v: sum(1 for r in data if r["label"] == v)
                           for v in (0, 1)})
