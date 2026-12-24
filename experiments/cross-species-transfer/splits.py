#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""splits.py — 防泄漏分组切分（论文 §9 / 路线图 §9 的核心纪律）。

规则：按 `group_key`（基因家族，或更粗的系统发育分支）整组划分，
同一家族的任何记录不得同时出现在训练集与测试集——
否则"近似基因同时进入训练与测试"会让模型靠背家族而不是学规律。

本模块自带守卫：`check_leakage` 会在重叠不为零时抛错；
tests/test_leakage.py 里有一个**故意泄漏的切分**，必须被它抓住——
门禁活性由负向对照保证。
"""
from __future__ import annotations

import random


class LeakageError(Exception):
    """训练/测试分组重叠。"""


def check_leakage(train, test, key="family_id"):
    tg = {r[key] for r in train}
    sg = {r[key] for r in test}
    overlap = tg & sg
    if overlap:
        raise LeakageError("分组泄漏：%d 个 %s 同时出现在训练与测试（如 %s）"
                           % (len(overlap), key, sorted(overlap)[:3]))
    return {"train_groups": len(tg), "test_groups": len(sg)}


def group_split(rows, key="family_id", test_ratio=0.3, seed=20261224):
    """按组整块划分。返回 (train, test, info)。"""
    groups = sorted({r[key] for r in rows})
    rng = random.Random(seed)
    rng.shuffle(groups)
    n_test = max(1, int(round(len(groups) * test_ratio)))
    test_groups = set(groups[:n_test])
    train = [r for r in rows if r[key] not in test_groups]
    test = [r for r in rows if r[key] in test_groups]
    info = check_leakage(train, test, key)
    info["test_group_ids"] = sorted(test_groups)[:5]
    return train, test, info


def branch_external_split(rows, held_branch):
    """跨物种外部验证的粗粒度版：整个分支留出（路线图 §9『跨物种外部验证』）。"""
    train = [r for r in rows if r["branch"] != held_branch]
    test = [r for r in rows if r["branch"] == held_branch]
    if not test:
        raise ValueError("留出分支 %s 无样本" % held_branch)
    info = check_leakage(train, test, key="family_id")
    info["held_branch"] = held_branch
    info["test_size"] = len(test)
    return train, test, info


if __name__ == "__main__":
    from fixtures import build
    rows = build()
    tr, te, info = group_split(rows)
    print("   家族级切分:", info)
    tr2, te2, info2 = branch_external_split(rows, "Murinae")
    print("   分支级留出:", info2)
