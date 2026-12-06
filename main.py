#!/usr/bin/env python3
"""news-image-20261206: write the 6 December 2026 front page to /output/entry.png.

The picture is baked into the repository as entry.png. It was drawn by
build_image.py from the day's researched news: 33 stories (3 leads,
15 picture cards, 15 briefs), a UTC timeline with real publication times,
a numbers strip, a dotted world map and a transparent date check.

This program only copies those exact bytes after a full chunk-by-chunk
validation of the PNG (signature, IHDR dimensions, a CRC check on every
chunk including each IDAT chunk, a terminating IEND chunk and no trailing
bytes), so repeated runs always produce identical output.
"""
import os
import struct
import sys
import zlib

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
TARGET = "/output/entry.png"
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_png(data):
    """Walk every PNG chunk, checking structure and CRCs. Returns (width, height)."""
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png is not a PNG file")
    offset = 8
    first = True
    idat_count = 0
    while True:
        if offset + 8 > len(data):
            raise ValueError("entry.png ends before the IEND chunk")
        length, chunk_type = struct.unpack(">I4s", data[offset:offset + 8])
        if offset + 12 + length > len(data):
            raise ValueError(f"entry.png chunk {chunk_type.decode('latin1')} is truncated")
        chunk_data = data[offset + 8:offset + 8 + length]
        stored_crc, = struct.unpack(">I", data[offset + 8 + length:offset + 12 + length])
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError(
                f"entry.png chunk {chunk_type.decode('latin1')} has a bad CRC "
                f"(stored {stored_crc:#010x}, computed {actual_crc:#010x})"
            )
        if first:
            if chunk_type != b"IHDR":
                raise ValueError("entry.png first chunk is not IHDR")
            if length != 13:
                raise ValueError(f"entry.png IHDR chunk is {length} bytes, expected 13")
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk_data[:10])
            if bit_depth != 8 or color_type not in (2, 6):
                raise ValueError(
                    f"entry.png is {bit_depth}-bit color type {color_type}, expected 8-bit RGB/RGBA"
                )
            first = False
        if chunk_type == b"IDAT":
            idat_count += 1
        if chunk_type == b"IEND":
            if length != 0:
                raise ValueError(f"entry.png IEND chunk is {length} bytes, expected 0")
            if offset + 12 + length != len(data):
                raise ValueError("entry.png has trailing bytes after the IEND chunk")
            break
        offset += 12 + length
    if idat_count == 0:
        raise ValueError("entry.png has no IDAT chunk (no image data)")
    return width, height


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    width, height = validate_png(data)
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
