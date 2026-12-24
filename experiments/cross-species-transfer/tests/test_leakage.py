#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tests/test_leakage.py — 泄漏守卫的正负双向测试（含故意泄漏的负向对照）。

只用标准库 unittest（零依赖纪律：CI 不装 pytest，测试不得 import 第三方包）。
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fixtures import build                                       # noqa: E402
from splits import (LeakageError, branch_external_split,         # noqa: E402
                    check_leakage, group_split)


class TestLeakage(unittest.TestCase):

    def test_clean_split_no_leakage(self):
        rows = build()
        tr, te, info = group_split(rows)
        self.assertEqual(info["train_groups"] + info["test_groups"],
                         len({r["family_id"] for r in rows}))
        self.assertFalse({r["family_id"] for r in tr} & {r["family_id"] for r in te})

    def test_leaky_split_is_caught(self):
        """负向对照：故意让 FAM000 同时进训练与测试，守卫必须抛错。"""
        rows = build()
        fam_rows = [r for r in rows if r["family_id"] == "FAM000"]
        train = rows[:50] + fam_rows[:1]          # 故意注入泄漏
        test = fam_rows[1:]
        with self.assertRaises(LeakageError):
            check_leakage(train, test)

    def test_branch_external_split_holds(self):
        rows = build()
        tr, te, info = branch_external_split(rows, "Murinae")
        self.assertEqual(info["held_branch"], "Murinae")
        self.assertGreater(info["test_size"], 0)
        self.assertTrue(all(r["branch"] != "Murinae" for r in tr))

    def test_split_is_deterministic(self):
        rows = build()
        a = group_split(rows)
        b = group_split(rows)
        self.assertEqual(a[2], b[2])
        self.assertEqual(len(a[0]), len(b[0]))


if __name__ == "__main__":
    unittest.main()
