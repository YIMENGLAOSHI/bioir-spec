#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""license_gate.py — 训练数据的许可门禁（default deny）。

真实数据逐源登记；未登记、拒绝、或 redistribute=false 的源一律不得进入训练集。
这不是法律意见，只是工程上的保守边界。
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCES_PATH = os.path.join(ROOT, "sources.json")


def load_sources(path=None):
    with open(path or SOURCES_PATH, encoding="utf-8") as f:
        return json.load(f)["sources"]


def check(source_id, sources=None):
    """返回 (allowed, reason)。未登记即拒绝。"""
    sources = sources if sources is not None else load_sources()
    for s in sources:
        if s["id"] == source_id:
            if not s.get("allowed", False):
                return False, s.get("reason") or "source marked not allowed"
            if not s.get("redistribute", False):
                return False, "license forbids redistribution"
            return True, "license ok: %s" % s.get("license")
    return False, "unregistered source: %r" % source_id


def main():
    import argparse
    ap = argparse.ArgumentParser(description="bioir training license gate")
    ap.add_argument("source", nargs="+")
    a = ap.parse_args()
    bad = 0
    for s in a.source:
        ok, why = check(s)
        print("%-24s %s %s" % (s, "ALLOW" if ok else "DENY ", why))
        bad += 0 if ok else 1
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
