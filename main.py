"""Publish the finished front page for the 4 December news-image entry.

The picture itself (entry.png, drawn in code by render.py) already sits
next to this file. This program only carries it to the grading output
directory, after checking it is really the PNG it claims to be and fits
the competition's 1 MiB cap. It reads nothing from the network, and it
writes the same bytes on every run, so the two grading runs agree.
"""

import hashlib
import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
PNG_MAGIC = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
MAX_BYTES = 1024 * 1024


def read_source() -> bytes:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(
            f"refusing {SOURCE_NAME}: {len(data)} bytes, over the 1 MiB cap"
        )
    if data[: len(PNG_MAGIC)] != PNG_MAGIC:
        raise SystemExit(f"refusing {SOURCE_NAME}: not a PNG file")
    return data


def publish(data: bytes) -> Path:
    # The grader sets MAKEFUN_OUTPUT_DIR; without it the contract in
    # RULES.txt is /output, so that is the fallback, not the cwd.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / OUTPUT_NAME
    target.write_bytes(data)
    return target


def main() -> int:
    data = read_source()
    target = publish(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {target} ({len(data)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
