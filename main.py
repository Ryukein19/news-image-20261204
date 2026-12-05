#!/usr/bin/env python3
"""News-image 20261204 v1: Friday 4 December 2026, the world in one image.

The page itself is pre-rendered by render.py (PIL + real OFL fonts: Playfair
Display for the masthead and headlines, Inter for numbers, labels and decks)
and stored as entry.png in this repository. This program is the kit-starter
copier pattern: it copies that image to the output directory, using only the
standard library, so it runs in the stdlib-only harness with no network.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
