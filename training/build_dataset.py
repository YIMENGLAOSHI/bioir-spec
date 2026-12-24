#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_dataset.py — 许可门禁 → 合成语用话语 → 分组切分 → 运行清单。

严格按「记录 → 话语」的语法层投喂；不把原始字段直接塞进模型。
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import license_gate
import synthesize

RECORDS = os.path.join(ROOT, "data", "synthetic_genes.jsonl")
TRAIN = os.path.join(ROOT, "data", "utterances.train.jsonl")
VAL = os.path.join(ROOT, "data", "utterances.val.jsonl")
MANIFEST = os.path.join(ROOT, "run_manifest.json")
SEED = 20261224


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build(records, sources=None, seed=SEED, checker=None, schema=None):
    """返回 (train, val, denied, invalid)。可独立于文件系统做单元测试。"""
    sources = sources if sources is not None else license_gate.load_sources()
    checker = checker or synthesize._load_checker()
    if schema is None:
        with open(synthesize.SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)

    kept, denied, invalid = [], [], []
    for i, rec in enumerate(records, 1):
        ok, why = license_gate.check(rec["source"], sources)
        if not ok:
            denied.append((rec["gene_id"], rec["source"], why))
            continue
        utt, reg = synthesize.make_utterance(rec, i)
        errs = synthesize.validate(utt, checker, schema)
        if errs:
            invalid.append((rec["gene_id"], reg, errs[0][2]))
            continue
        kept.append((utt, rec["purpose"], rec["gene_id"]))

    rng = random.Random(seed)
    by_purpose = {}
    for utt, purpose, gid in kept:
        by_purpose.setdefault(purpose, []).append((utt, gid))
    train, val = [], []
    for purpose, items in sorted(by_purpose.items()):
        rng.shuffle(items)
        cut = max(1, int(round(len(items) * 0.8)))
        train.extend(x[0] for x in items[:cut])
        val.extend(x[0] for x in items[cut:])
    rng.shuffle(train)
    rng.shuffle(val)
    return train, val, denied, invalid


def main():
    with open(RECORDS, encoding="utf-8") as f:
        records = [json.loads(x) for x in f]
    train, val, denied, invalid = build(records)
    if invalid:
        print("invalid utterances: %d — refuse to build dataset" % len(invalid))
        for gid, reg, why in invalid[:5]:
            print("  %s %s: %s" % (gid, reg, why))
        return 1

    for path, rows in ((TRAIN, train), (VAL, val)):
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    manifest = {
        "pipeline": "bioir-training/0.1",
        "as_of": synthesize.AS_OF,
        "seed": SEED,
        "python": platform.python_version(),
        "records_total": len(records),
        "records_kept": len(train) + len(val),
        "records_denied": len(denied),
        "denied": [{"gene_id": g, "source": s, "reason": r} for g, s, r in denied],
        "train": {"path": "data/utterances.train.jsonl", "rows": len(train),
                  "sha256": _sha_file(TRAIN)},
        "val": {"path": "data/utterances.val.jsonl", "rows": len(val),
                "sha256": _sha_file(VAL)},
        "license_gate": "default-deny",
        "grammar": "bioir-utterance v0.3",
        "note": "合成数据试点；不代表真实生物学，也不构成大规模训练。",
    }
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print("kept %d / denied %d / invalid %d" % (len(train) + len(val), len(denied), len(invalid)))
    print("train %d, val %d" % (len(train), len(val)))
    print("manifest -> %s" % MANIFEST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
