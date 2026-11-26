#!/usr/bin/env python3
"""Entry point for news-image-20261125 (b92, NUMBERS variant).

The front page is rendered at build time by gen.py (Pillow) and committed
to this repository as entry.png. The grader runs with the standard library
only, so this program must not import anything beyond the stdlib: it simply
copies the committed image into the output directory the grader provides.

Contract (from the bounty rules):
  * the output file is named entry.png and lives in MAKEFUN_OUTPUT_DIR
    (default "out" when the variable is not set);
  * the image is at most 1024x1024 pixels and at most 1 MiB;
  * both grader runs must write byte-identical files, which a plain copy
    guarantees;
  * the program runs with no network and a read-only repository, so it
    reads entry.png from the directory this file lives in.
"""

import hashlib
import os
import shutil
import sys

# The image is a PNG: its first eight bytes are the PNG signature. Checking
# them here catches a corrupt or accidentally replaced entry.png early, in
# both the local run and the grader's two runs, instead of shipping bad
# bytes to the judge.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Bounty caps from RULES.txt: at most 1024 by 1024 pixels, at most 1 MiB.
MAX_BYTES = 1048576
MAX_DIMENSION = 1024

# PNG header layout: bytes 16-19 are the width and bytes 20-23 the height,
# both big-endian unsigned 32-bit integers (IHDR chunk, fixed positions).
# Reading only the first 24 bytes keeps the check cheap and independent of
# the image's pixel data.
WIDTH_OFFSET = 16
HEIGHT_OFFSET = 20
HEADER_LENGTH = 24


def entry_path():
    """Absolute path of the entry.png committed next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_path():
    """Destination path: MAKEFUN_OUTPUT_DIR/entry.png, defaulting to out/."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def read_dimensions(path):
    """Return (width, height) read from the PNG IHDR chunk of path."""
    with open(path, "rb") as handle:
        header = handle.read(HEADER_LENGTH)
    if len(header) < HEADER_LENGTH or header[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png is not a PNG file (bad signature)")
    width = int.from_bytes(header[WIDTH_OFFSET:WIDTH_OFFSET + 4], "big")
    height = int.from_bytes(header[HEIGHT_OFFSET:HEIGHT_OFFSET + 4], "big")
    return width, height


def sha256_of(path):
    """Hex digest of a file, read in bounded chunks (no whole-file load)."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main():
    src = entry_path()
    dst = output_path()
    if not os.path.isfile(src):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB cap" % size,
              file=sys.stderr)
        return 1
    width, height = read_dimensions(src)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("error: entry.png is %dx%d, over the 1024x1024 cap"
              % (width, height), file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    # copyfile (not copy) on purpose: only the bytes matter, and a plain
    # byte copy is what makes the two grader runs identical.
    shutil.copyfile(src, dst)
    if sha256_of(src) != sha256_of(dst):
        print("error: copy mismatch, output differs from entry.png",
              file=sys.stderr)
        return 1
    print("wrote %s (%dx%d, %d bytes)" % (dst, width, height, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
