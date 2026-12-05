"""Entrypoint for the news-image entry.

The grader runs `python3 -P -s /bot/main.py` with no arguments, from a
read-only working directory, with MAKEFUN_OUTPUT_DIR set to the directory
where the finished image must land. This script therefore never reads argv
and never writes to the current working directory: it copies the pre-rendered
entry.png that sits next to this file into MAKEFUN_OUTPUT_DIR/entry.png.
"""

import os
import shutil
import sys


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied {} bytes to {}".format(os.path.getsize(dst), dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
