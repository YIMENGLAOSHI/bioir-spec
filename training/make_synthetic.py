#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_synthetic.py — 生成**明确标注为合成**的基因记录，用于语法/训练试点。

不是真实基因数据，不声称任何生物学事实；只用于验证「记录 → 语用话语 → 模型」这条管线。
"""
from __future__ import annotations

import json
import os
import random

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "data", "synthetic_genes.jsonl")

TAXA = [
    ("Arabidopsis thaliana", "NCBITaxon:3702"),
    ("Oryza sativa", "NCBITaxon:4530"),
    ("Homo sapiens", "NCBITaxon:9606"),
    ("Sus scrofa", "NCBITaxon:9823"),
]
FAMILIES = ["F-box", "MYB", "kinase", "transporter", "receptor"]
FUNCTIONS = [
    "ubiquitin ligase substrate recognition",
    "stress-responsive transcription",
    "phosphate transport",
    "immune receptor signaling",
    "secondary metabolite biosynthesis",
]
ASSAYS = ["RT-qPCR", "Western blot", "reporter assay"]
PURPOSES = ["notebook", "claim", "exchange", "review", "model_card"]


def main():
    rng = random.Random(20261224)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = []
    for i in range(1, 241):
        taxon, tid = TAXA[i % len(TAXA)]
        purpose = PURPOSES[i % len(PURPOSES)]
        rows.append({
            "gene_id": "SYN:GENE%04d" % i,
            "symbol": "SYN%04d" % i,
            "taxon": taxon,
            "taxon_id": tid,
            "family": FAMILIES[i % len(FAMILIES)],
            "length_bp": rng.randrange(300, 3000),
            "gc_pct": round(rng.uniform(30, 60), 1),
            "function": FUNCTIONS[i % len(FUNCTIONS)],
            "assay": ASSAYS[i % len(ASSAYS)],
            "lot": "LOT-2026-12-%03d" % (i % 40 + 1),
            "purpose": purpose,
            "source": "synthetic",
            "license": "CC0",
            "is_synthetic": True,
        })
    with open(OUT, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print("wrote", len(rows), "synthetic records ->", OUT)
    print("purpose:", dict(Counter(r["purpose"] for r in rows)))
    print("taxon:", dict(Counter(r["taxon"] for r in rows)))


if __name__ == "__main__":
    main()
