#!/usr/bin/env python3
"""news-image-20261206: write the 6 December 2026 front page to /output/entry.png.

The picture is baked into the repository as entry.png. It was drawn by
build_image.py from the day's researched news: 33 stories (3 leads,
15 picture cards, 15 briefs), a UTC timeline with real publication times,
a numbers strip, a dotted world map and a transparent date check.

This program only copies those exact bytes after checking the file is a
1024x1024 PNG under 1 MiB, so repeated runs always produce identical output.
"""
import os
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
TARGET = "/output/entry.png"
MAX_BYTES = 1024 * 1024


def read_png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 24:
        raise ValueError("entry.png is too short to hold an IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    width, height = read_png_size(data)
    if (width, height) != (1024, 1024):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "wb") as fh:
        fh.write(data)
    print(f"wrote {TARGET} ({len(data)} bytes, 1024x1024 PNG)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
