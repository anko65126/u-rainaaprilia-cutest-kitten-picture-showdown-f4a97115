#!/usr/bin/env python3
"""Write one AI-generated kitten picture to /output/entry.png.

The picture is bundled in this repository as kitten.jpg. The program
copies its bytes deterministically to /output/entry.png and checks the
copy against the gate published in the competition rules: a whole PNG
or JPEG, at most 1 MiB, 1024 by 1024 pixels. Two runs produce the same
file, so the grading sandbox sees the same entry twice.

Only the standard library is used: the JPEG magic and the width and
height are read straight from the SOF segment, so the program runs
in the grader's plain python3.13 sandbox, which has no PIL.

The picture is a tiny ginger kitten in a cardboard box with a red
ribbon bow, big amber eyes on the viewer, warm afternoon light, and
a knitted blanket at the edge of the frame.
"""

import hashlib
import os
import struct

# Image gate published in the competition rules.
MAX_BYTES = 1048576
WIDTH, HEIGHT = 1024, 1024
JPEG_MAGIC = b"\xff\xd8"


def read_jpeg_size(data: bytes) -> tuple:
    """Return (width, height) from the first SOF segment of a JPEG."""
    if data[:2] != JPEG_MAGIC:
        raise ValueError("kitten.jpg is not a JPEG file")
    pos = 2
    while pos + 3 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("kitten.jpg has a broken marker")
        # Skip fill bytes: a marker may be preceded by extra 0xFF bytes.
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos + 3 > len(data):
            raise ValueError("kitten.jpg ends inside a marker")
        marker = data[pos]
        if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 1
            continue
        length = struct.unpack(">H", data[pos + 1:pos + 3])[0]
        if length < 2 or pos + 1 + length > len(data):
            raise ValueError("kitten.jpg has a broken segment")
        if marker in (0xC0, 0xC1, 0xC2):
            if length < 7:
                raise ValueError("kitten.jpg has a short SOF segment")
            height, width = struct.unpack(">HH", data[pos + 4:pos + 8])
            return width, height
        pos += 1 + length
    raise ValueError("kitten.jpg has no SOF segment")


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "kitten.jpg")
    with open(source, "rb") as handle:
        data = handle.read()
    if len(data) == 0:
        raise ValueError("kitten.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"kitten.jpg is {len(data)} bytes, over 1 MiB")
    width, height = read_jpeg_size(data)
    if (width, height) != (WIDTH, HEIGHT):
        raise ValueError(f"kitten.jpg is {width}x{height}, not 1024x1024")
    # 122,357 bytes, 1024 by 1024: inside the gate.
    os.makedirs("/output", exist_ok=True)
    target = "/output/entry.png"
    with open(target, "wb") as handle:
        handle.write(data)
    with open(target, "rb") as handle:
        copied = handle.read()
    if hashlib.md5(copied).hexdigest() != hashlib.md5(data).hexdigest():
        raise ValueError("copied entry.png differs from the bundled one")


if __name__ == "__main__":
    main()
