#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise.

Copies the bundled scene.png (1024x1024) to /output/entry.png.
Pure standard library; the image asset is already gate-sized.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # gate: at most 1 MiB
EXPECTED_SIZE = (1024, 1024)  # gate: 1024 by 1024 pixels


def validate_png(path: str) -> int:
    """Check the PNG signature, IHDR dimensions, and file size.

    Returns the file size in bytes; raises ValueError with a clear
    message if the bundled image would fail the gate.
    """
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"scene.png is {size} bytes, over the 1 MiB gate")
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("scene.png does not start with a PNG signature")
    if header[12:16] != b"IHDR":
        raise ValueError("scene.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            f"scene.png is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return size


def copy_chunked(source: str, destination: str) -> None:
    """Copy in chunks so a partial write is easy to spot by size."""
    with open(source, "rb") as src, open(destination, "wb") as dst:
        while True:
            chunk = src.read(64 * 1024)
            if not chunk:
                break
            dst.write(chunk)


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "scene.png")
    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    destination = os.path.join(output_dir, "entry.png")

    if not os.path.isfile(source):
        print(f"error: scene.png not found next to main.py: {source}", file=sys.stderr)
        return 1

    try:
        expected_bytes = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    os.makedirs(output_dir, exist_ok=True)
    copy_chunked(source, destination)

    written = os.path.getsize(destination)
    if written != expected_bytes:
        print(
            f"error: wrote {written} bytes, expected {expected_bytes}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {destination} ({written} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
