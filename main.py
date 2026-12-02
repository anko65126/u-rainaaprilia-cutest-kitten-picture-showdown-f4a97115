#!/usr/bin/env python3
"""Write one AI-generated kitten picture to /output/entry.png.

The program copies the bundled kitten picture to /output/entry.png
and checks it against the gate published in the competition rules:
a whole PNG or JPEG, at most 1 MiB, 1024 by 1024 pixels. The copy is
byte for byte, so repeated runs agree exactly. The picture is a tiny
ginger kitten in a cardboard box with a red ribbon bow, big amber
eyes on the viewer, warm afternoon light, and a knitted blanket at
the edge of the frame.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "kitten.jpg")

# Image gate published in the competition rules.
MAX_BYTES = 1048576
WIDTH, HEIGHT = 1024, 1024


def main() -> None:
    from PIL import Image

    with Image.open(SOURCE) as picture:
        if picture.format not in ("PNG", "JPEG"):
            raise ValueError(f"picture is {picture.format}, not PNG or JPEG")
        if picture.size != (WIDTH, HEIGHT):
            raise ValueError(f"picture is {picture.size}, not 1024x1024")
    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        raise ValueError(f"picture is {size} bytes, over the 1 MiB gate")
    if size == 0:
        raise ValueError("picture is empty")
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SOURCE, "/output/entry.png")
    with open("/output/entry.png", "rb") as handle:
        written = handle.read()
    with open(SOURCE, "rb") as handle:
        if written != handle.read():
            raise ValueError("round-trip check failed for entry.png")


if __name__ == "__main__":
    main()
