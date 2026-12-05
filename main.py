#!/usr/bin/env python3
"""Entrypoint (kit-starter pattern): copy entry.png to the output directory.

Runs in a fresh container with a read-only repo and a writable output dir.
The output dir comes from MAKEFUN_OUTPUT_DIR (default /output).
Standard library only.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied %s -> %s (%d bytes)" % (src, dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
