#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261205.

Copies the entry.png shipped beside this file to the output
directory ($MAKEFUN_OUTPUT_DIR, default /output), after checking it
against the gate's limits: PNG or JPEG by its first bytes, at most
1 MiB, at most 1024x1024 pixels. Standard library only. The copy is
a plain direct write, mode 0644, verified byte-identical.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_W = 1024
MAX_H = 1024


def png_size(data):
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def jpeg_size(data):
    if len(data) < 3 or data[0] != 0xFF or data[1] != 0xD8 or data[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def picture_size(data):
    return png_size(data) or jpeg_size(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    size = picture_size(data)
    if size is None:
        print("FAIL: entry.png is neither PNG nor JPEG", file=sys.stderr)
        return 1
    # whole-file sanity: a PNG ends with its IEND chunk, a JPEG with EOI
    if data[:8] == b"\x89PNG\r\n\x1a\n" and b"IEND" not in data[-16:]:
        print("FAIL: entry.png PNG has no IEND chunk", file=sys.stderr)
        return 1
    if data[:2] == b"\xff\xd8" and not data.endswith(b"\xff\xd9"):
        print("FAIL: entry.png JPEG has no end marker", file=sys.stderr)
        return 1
    width, height = size
    if len(data) > MAX_BYTES:
        print(f"FAIL: entry.png is {len(data)} bytes (max {MAX_BYTES})", file=sys.stderr)
        return 1
    if width > MAX_W or height > MAX_H or width < 1 or height < 1:
        print(f"FAIL: entry.png is {width}x{height} (max {MAX_W}x{MAX_H})", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as f:
        f.write(data)
    os.chmod(dst, 0o644)
    with open(dst, "rb") as f:
        written = f.read()
    if written != data:
        print("FAIL: output bytes differ from entry.png", file=sys.stderr)
        return 1
    print(f"PASS: wrote {dst} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
