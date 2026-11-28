#!/usr/bin/env python3
"""Melody in Frame entrypoint (stdlib only).

Reads entry.png shipped next to this file, validates it against the
bounty gate (whole PNG, at most 1 MiB, at most 1024x1024 px), copies it
to $MAKEFUN_OUTPUT_DIR/entry.png (fallback /output/entry.png) and
verifies the copy byte-for-byte.

Run:  python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(data):
    """Return (width, height) from a PNG's IHDR chunk."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    if data[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR)")
    if b"IEND" not in data[-12:]:
        raise ValueError("truncated PNG file (missing IEND)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"error: {src} not found", file=sys.stderr)
        return 1

    with open(src, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over 1 MiB",
              file=sys.stderr)
        return 1

    try:
        width, height = read_png_size(data)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if width > MAX_DIM or height > MAX_DIM:
        print(f"error: entry.png is {width}x{height}, over 1024x1024",
              file=sys.stderr)
        return 1

    print(f"entry.png OK: whole PNG {width}x{height}, {len(data)} bytes "
          f"(gate: <=1 MiB, <=1024x1024)")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dest)

    with open(dest, "rb") as f:
        copied = f.read()
    if copied != data:
        print("error: copied file differs from entry.png", file=sys.stderr)
        return 1

    print(f"wrote {dest} ({len(copied)} bytes, verified byte-for-byte)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
