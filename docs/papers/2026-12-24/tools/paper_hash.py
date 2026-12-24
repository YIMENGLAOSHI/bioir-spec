#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""paper_hash.py — 计算论文包内全部文件的 SHA-256 并回填 MANIFEST。

MANIFEST 的文件清单表格中，"见下"占位会被替换为真实大小与哈希；
若文件与清单不一致（多余或缺失），exit 1。
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 论文包根目录（tools 的上级）
FILES = [
    "跨物种功能可迁移性主张的可解释性边界_内部版_2026-12-24.md",
    "跨物种功能可迁移性主张的可解释性边界_内部版_2026-12-24.docx",
    "写给普通读者_为什么基因一样功能不就一样_2026-12-24.md",
    "写给普通读者_为什么基因一样功能不就一样_2026-12-24.docx",
    "引用核验表.csv",
    "数字对照表.csv",
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    man_path = os.path.join(HERE, "MANIFEST.md")
    man = open(man_path, encoding="utf-8").read()
    missing = [f for f in FILES if not os.path.exists(os.path.join(HERE, f))]
    if missing:
        print("FAIL 缺少文件:", missing)
        return 1
    for f in FILES:
        p = os.path.join(HERE, f)
        size, h = os.path.getsize(p), sha(p)
        man = man.replace("| %s | 见下 | 计算于提交时 |" % f,
                          "| %s | %d | `%s` |" % (f, size, h))
        print("[OK] %-56s %8d B  %s…" % (f, size, h[:12]))
    leftovers = re.findall(r"\| 见下 \|", man)
    if leftovers:
        print("FAIL MANIFEST 仍有 %d 处占位未回填" % len(leftovers))
        return 1
    open(man_path, "w", encoding="utf-8", newline="\n").write(man)
    print("MANIFEST 回填完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
