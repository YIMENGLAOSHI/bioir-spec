#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""train_pilot.py — 小规模 CPU 试点：从语用话语预测 register。

模型是朴素贝叶斯，不是生物学模型；它只验证「话语 → 体裁」这条语法映射可学习。
没有 GPU、没有真实数据，因此不声称任何生物学结论。
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
TRAIN = os.path.join(ROOT, "data", "utterances.train.jsonl")
VAL = os.path.join(ROOT, "data", "utterances.val.jsonl")
MODEL = os.path.join(ROOT, "model.json")
METRICS = os.path.join(ROOT, "results", "metrics.json")


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def features(utt):
    """只用话语内容，不使用 register 本身（防标签泄漏）。"""
    toks = re.findall(r"[a-z0-9]+", utt["predicate"]["text"].lower())
    cats = [
        "sym=" + utt["subject"]["symbol"].lower(),
        "fam=" + utt["subject"]["family"].lower(),
        "lvl=" + utt["evidential"]["level"],
        "src=" + utt["evidential"]["source"],
        "aud=" + "|".join(sorted(utt["audience"])),
    ]
    return toks + cats


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def train(rows):
    classes = sorted({r["register"] for r in rows})
    doc_count = Counter()
    word_counts = {c: Counter() for c in classes}
    total_words = Counter()
    vocab = set()
    for r in rows:
        c = r["register"]
        doc_count[c] += 1
        for w in features(r):
            word_counts[c][w] += 1
            total_words[c] += 1
            vocab.add(w)
    vocab = sorted(vocab)
    V = len(vocab)
    priors = {c: math.log(doc_count[c] / len(rows)) for c in classes}
    likelihood = {}
    for c in classes:
        denom = total_words[c] + V + 1
        likelihood[c] = {w: math.log((word_counts[c][w] + 1) / denom) for w in vocab}
        likelihood[c]["__UNK__"] = math.log(1.0 / denom)
    return {"classes": classes, "vocab": vocab, "priors": priors, "likelihood": likelihood,
            "doc_count": doc_count, "total_words": total_words}


def predict(model, utt):
    scores = {}
    for c in model["classes"]:
        s = model["priors"][c]
        for w in features(utt):
            s += model["likelihood"][c].get(w, model["likelihood"][c]["__UNK__"])
        scores[c] = s
    return max(scores, key=scores.get)


def evaluate(model, rows):
    y_true = [r["register"] for r in rows]
    y_pred = [predict(model, r) for r in rows]
    classes = model["classes"]
    cm = {t: {p: 0 for p in classes} for t in classes}
    for t, p in zip(y_true, y_pred):
        cm[t][p] += 1
    per = {}
    for c in classes:
        tp = cm[c][c]
        fp = sum(cm[t][c] for t in classes) - tp
        fn = sum(cm[c][p] for p in classes) - tp
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        per[c] = {"precision": round(prec, 4), "recall": round(rec, 4),
                  "f1": round(f1, 4), "support": sum(cm[c].values())}
    acc = sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true)
    return {"accuracy": round(acc, 4), "per_class": per,
            "confusion_matrix": cm, "n": len(rows)}


def main():
    train_rows, val_rows = load(TRAIN), load(VAL)
    model = train(train_rows)
    metrics = evaluate(model, val_rows)
    os.makedirs(os.path.dirname(METRICS), exist_ok=True)
    with open(MODEL, "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, indent=2)
    metrics.update({
        "model": "multinomial Naive Bayes (pure Python, Laplace smoothing)",
        "task": "predict register from utterance content",
        "train_rows": len(train_rows), "val_rows": len(val_rows),
        "train_sha256": _sha_file(TRAIN), "val_sha256": _sha_file(VAL),
        "model_sha256": _sha_file(MODEL),
        "note": "合成数据试点；不代表真实生物学，也不构成大规模训练。",
    })
    with open(METRICS, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print("train %d, val %d, accuracy %.4f" % (len(train_rows), len(val_rows), metrics["accuracy"]))
    for c, m in metrics["per_class"].items():
        print("  %-12s P=%.3f R=%.3f F1=%.3f n=%d" % (c, m["precision"], m["recall"], m["f1"], m["support"]))
    print("model -> %s" % MODEL)
    print("metrics -> %s" % METRICS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
