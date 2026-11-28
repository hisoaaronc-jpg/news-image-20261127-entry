#!/usr/bin/env python3
"""Entry program for make.fun's news-image-20261127 bounty.

The front page itself is drawn by make_frontpage.py (kept in this
repository) and committed as frontpage.png. This program's whole job is
to deliver those exact bytes to /output/entry.png, unchanged, so every
run produces the identical image. Standard library only; no network.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "frontpage.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")


def main():
    if not os.path.isfile(SOURCE):
        print("frontpage.png is missing beside main.py", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    with open(OUTPUT, "wb") as fh:
        fh.write(data)
    # The collector reads the output as a different user: keep it
    # readable by everyone.
    os.chmod(OUTPUT, 0o644)
    print("wrote", OUTPUT, len(data), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
