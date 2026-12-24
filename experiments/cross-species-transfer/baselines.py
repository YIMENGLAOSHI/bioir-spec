#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""baselines.py — 论文 1 的分层基线（全部零依赖：纯 Python 逻辑回归）。

三个层次，对应路线图 §10.3 的逐层对照设计：

  L1 sequence-only    特征 = seq_sim              （相似度就够吗？）
  L2 homology-only    特征 = homolog              （同源关系就够吗？）
  L3 full-context     特征 = seq_sim+homolog+expr_cons+regw_cons
                                                  （加入上下文后是否显著改善？）

实现刻意简单（单变量→四变量逻辑回归，全批梯度下降，固定迭代）。
目的不是刷分，而是让"逐层对照"的骨架可运行、可审计、可复现。
真实数据接入后替换的是特征构造层，不是本文件的训练逻辑。

诚实边界：在合成 fixture 上，L3 在"上下文主导"家族上的优势是**构造出来的**
（fixtures.py 故意让 seq_sim 在那些家族上无信息量）。真实数据上是否复现，
正是论文 1 要回答的问题——本骨架只提供提问的机器，不预支答案。
"""
from __future__ import annotations

FEATURE_SETS = {
    "L1_sequence": ["seq_sim"],
    "L2_homology": ["homolog"],
    "L3_full_context": ["seq_sim", "homolog", "expr_cons", "regw_cons"],
}


def _dot(w, x):
    return sum(wi * xi for wi, xi in zip(w, x))


def _sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + pow(2.718281828459045, -z))
    e = pow(2.718281828459045, z)
    return e / (1.0 + e)


def fit_logistic(rows, features, epochs=600, lr=0.5):
    """全批梯度下降逻辑回归（纯 Python，无第三方依赖）。返回 (权重, 偏置)。"""
    w = [0.0] * len(features)
    b = 0.0
    n = len(rows)
    if n == 0:
        return w, b
    for _ in range(epochs):
        gw = [0.0] * len(features)
        gb = 0.0
        for r in rows:
            x = [float(r[f]) for f in features]
            p = _sigmoid(_dot(w, x) + b)
            d = p - r["label"]
            for i, xi in enumerate(x):
                gw[i] += d * xi
            gb += d
        w = [wi - lr * g / n for wi, g in zip(w, gw)]
        b -= lr * gb / n
    return w, b


def predict(rows, features, w, b, threshold=0.5):
    out = []
    for r in rows:
        x = [float(r[f]) for f in features]
        p = _sigmoid(_dot(w, x) + b)
        out.append(1 if p >= threshold else 0)
    return out


def run_layer(train, test, layer):
    feats = FEATURE_SETS[layer]
    w, b = fit_logistic(train, feats)
    pred = predict(test, feats, w, b)
    y = [r["label"] for r in test]
    correct = sum(1 for a, t in zip(pred, y) if a == t)
    n = len(test)
    # 错误迁移率：预测"可迁移"(1) 但真值 0 的比例（占全部预测为 1 者）
    pred_pos = [(a, t) for a, t in zip(pred, y) if a == 1]
    err_transfer = (sum(1 for a, t in pred_pos if t == 0) / len(pred_pos)) if pred_pos else 0.0
    return {"layer": layer, "features": feats, "n_test": n,
            "accuracy": round(correct / n, 4) if n else None,
            "error_transfer_rate": round(err_transfer, 4),
            "weights": [round(x, 4) for x in w], "bias": round(b, 4)}


def run_all(train, test):
    return [run_layer(train, test, L) for L in FEATURE_SETS]


if __name__ == "__main__":
    from fixtures import build
    from splits import group_split
    rows = build()
    tr, te, info = group_split(rows)
    for r in run_all(tr, te):
        print("   %-18s acc=%.4f  err_transfer=%.4f" % (r["layer"], r["accuracy"],
                                                        r["error_transfer_rate"]))
