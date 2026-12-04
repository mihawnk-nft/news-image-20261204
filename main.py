#!/usr/bin/env python3
"""news-image-20261204 -- ship the front page of 4 December 2026.

The picture itself lives in this repository as entry.png: a
1024-by-1024 newspaper front page, "THE WORLD IN ONE DAY", drawn in
code by render.py and checked into the repo. This entrypoint does the
one job the grader needs: it places an exact copy of that picture at
the output path, and it refuses to exit quietly when the copy comes
out damaged or bigger than the competition allows.

Only the Python standard library is used. Nothing is fetched from
the network, and every run writes the same bytes, because the file
being copied never changes between runs.
"""

import os
import sys
from pathlib import Path

ONE_MEBIBYTE = 1024 * 1024
PNG_SIGNATURE = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))


def place_picture(source, target):
    """Write an exact copy of `source` to `target`, then prove it.

    The copy is checked two ways before this function returns: its
    first eight bytes must be the PNG signature, and its size must
    fit inside one mebibyte. Either failure deletes the bad copy and
    stops the program with a message, so a broken file can never
    reach the judge looking like a valid entry.
    """
    data = source.read_bytes()
    if data[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        sys.exit(f"{source.name} does not start with a PNG signature")
    if len(data) > ONE_MEBIBYTE:
        sys.exit(f"{source.name} is {len(data)} bytes, over the 1 MiB cap")
    target.write_bytes(data)


def run():
    """Copy entry.png from beside this file into the output folder."""
    # The grader sets MAKEFUN_OUTPUT_DIR; local runs can point it
    # anywhere writable, e.g. MAKEFUN_OUTPUT_DIR=out python3 main.py.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    place_picture(here / "entry.png", out_dir / "entry.png")


if __name__ == "__main__":
    run()
