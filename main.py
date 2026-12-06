#!/usr/bin/env python3
"""Entry program for News Image 5 Dec 2026 (v7).

Validates the bundled entry.png against the competition gate limits
(PNG or JPEG, at most 1 MiB, at most 1024x1024) and copies it byte for
byte to $MAKEFUN_OUTPUT_DIR/entry.png (default /output). Standard
library only; deterministic across runs.
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def png_dimensions(data):
    """Width/height from a PNG IHDR chunk, or None if not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data):
    """Width/height from the first JPEG SOF segment, or None."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
           0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    i = 2
    while i + 3 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in sof:
            if i + 8 >= len(data):
                return None
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if seg_len < 2:
            return None
        i += 2 + seg_len
    return None


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        fail(f"entry.png not found beside main.py ({src})")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    dims = png_dimensions(data)
    fmt = "PNG"
    if dims is None:
        dims = jpeg_dimensions(data)
        fmt = "JPEG"
    if dims is None:
        fail("entry.png is neither a valid PNG nor a valid JPEG")
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        fail(f"entry.png is {width}x{height}, over the 1024x1024 limit")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(data)
    with open(dst, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        fail("written entry.png does not match the source bytes")
    print(f"entry.png ok: {fmt} {width}x{height}, {len(data)} bytes -> {dst}")


if __name__ == "__main__":
    main()
