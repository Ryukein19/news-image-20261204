#!/usr/bin/env python3
"""Copy entry.png from this repository to /output/entry.png.

Pure standard library. The entry image is rendered by render.py;
this program only copies the finished file to the output directory.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied %s -> %s" % (src, dst))


if __name__ == "__main__":
    main()
