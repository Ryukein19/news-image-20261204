#!/usr/bin/env python3
"""Entry point for the news-image Dec 4 v9 submission.

The page is rendered offline by render.py (PIL) and committed as entry.png.
This program only copies that file to the output path the kit asks for,
using the standard library and nothing else.
"""
import shutil
import sys
from pathlib import Path

def main(argv):
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    dst = Path(argv[1]) if len(argv) > 1 else Path("output.png")
    shutil.copyfile(src, dst)
    print(f"copied {src} -> {dst}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
