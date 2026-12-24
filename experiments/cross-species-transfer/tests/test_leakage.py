#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/test_leakage.py — 泄漏守卫的正负双向测试（含故意泄漏的负向对照）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

from fixtures import build  # noqa: E402
from splits import LeakageError, branch_external_split, check_leakage, group_split  # noqa: E402


def test_clean_split_no_leakage():
    rows = build()
    tr, te, info = group_split(rows)
    assert info["train_groups"] + info["test_groups"] == len({r["family_id"] for r in rows})
    assert not ({r["family_id"] for r in tr} & {r["family_id"] for r in te})


def test_leaky_split_is_caught():
    """负向对照：故意让 FAM000 同时进训练与测试，守卫必须抛错。"""
    rows = build()
    fam_rows = [r for r in rows if r["family_id"] == "FAM000"]
    train = rows[:50] + fam_rows[:1]          # 故意注入泄漏
    test = fam_rows[1:]
    with pytest.raises(LeakageError):
        check_leakage(train, test)


def test_branch_external_split_holds():
    rows = build()
    tr, te, info = branch_external_split(rows, "Murinae")
    assert info["held_branch"] == "Murinae" and info["test_size"] > 0
    assert all(r["branch"] != "Murinae" for r in tr)


def test_split_is_deterministic():
    rows = build()
    a = group_split(rows)
    b = group_split(rows)
    assert a[2] == b[2]
    assert len(a[0]) == len(b[0])
