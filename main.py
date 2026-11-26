#!/usr/bin/env python3
"""Entry point for the make.fun grader (standard library only).

Copies the pre-rendered entry.png (built by gen.py at build time) into
the grader's output directory. No third-party imports: os/shutil only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    if not os.path.isfile(SRC):
        raise SystemExit("entry.png missing next to main.py - run gen.py first")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    if os.path.getsize(dst) != os.path.getsize(SRC):
        raise SystemExit("copied entry.png size mismatch")
    return dst


if __name__ == "__main__":
    dst = main()
    print(dst, os.path.getsize(dst), "bytes")
