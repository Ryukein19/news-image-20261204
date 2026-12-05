#!/usr/bin/env python3
"""Copy entry.png to the output directory (kit-starter pattern).

Pure stdlib: reads entry.png next to this file and writes it to
/output/entry.png, creating /output when it does not exist yet.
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
    print("wrote %s" % dst)


if __name__ == "__main__":
    main()
