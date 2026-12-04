#!/usr/bin/env python3
"""News-image entry for 4 December 2026 (Python 3.13, stdlib only).

Copies the entry.png beside this file to /output/entry.png (or to
$MAKEFUN_OUTPUT_DIR/entry.png for local runs), then checks the copy is
byte-identical to the source and within the gate limits (at most 1 MiB,
exactly 1024x1024 pixels, verified from the PNG header). The image is
fixed data: two runs write the same bytes.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def png_size(path):
    """Width and height from a PNG's IHDR chunk, or None if not a PNG.

    Validates the 8-byte PNG magic, then reads the first chunk header and
    checks it is a 13-byte IHDR chunk before unpacking the dimensions.
    """
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    if struct.unpack(">I", head[8:12])[0] != 13:
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)

    src_hash = sha256(SRC)
    dst_hash = sha256(dst)
    if src_hash != dst_hash:
        print(f"main.py: copy mismatch: {SRC} {src_hash} != {dst} {dst_hash}",
              file=sys.stderr)
        return 1

    size = os.path.getsize(dst)
    dims = png_size(dst)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    if dims is None:
        problems.append("entry.png is not a PNG")
    elif dims != (MAX_WIDTH, MAX_HEIGHT):
        problems.append(
            f"entry.png is {dims[0]}x{dims[1]} pixels "
            f"(must be exactly {MAX_WIDTH}x{MAX_HEIGHT})")
    if problems:
        for line in problems:
            print(f"main.py: {line}", file=sys.stderr)
        return 1

    print(f"main.py: copied entry.png ({size} bytes, "
          f"{dims[0]}x{dims[1]}, sha256 {src_hash}) to {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
