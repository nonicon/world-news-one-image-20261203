#!/usr/bin/env python3
"""World News in One Image - 3 December 2026 (make.fun news-image-20261203).

Entry program (Python 3.13, standard library only). The image is drawn at
build time by draw.py (Pillow, local only) and shipped in this repository as
entry.png; this program simply copies it to the output directory, so both
grader runs write byte-identical files with no network access.

Usage outside the grader (MAKEFUN_OUTPUT_DIR stands in for /output):
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Gate limits the program checks itself before copying (the sealed gate also
checks the whole file): a whole PNG of at most 1 MiB and 1024 by 1024
pixels, every chunk carrying a valid CRC.
"""

import os
import shutil
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def picture_refusals(path):
    """Return a list of gate-limit violations for the PNG at path.

    Checks the file size, the PNG signature, the IHDR dimensions, and the
    CRC of every chunk up to IEND, so a truncated or corrupted image is
    reported locally instead of failing the sealed gate.
    """
    found = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        found.append(
            "picture cap: entry.png is {:,} bytes (max {:,} bytes)".format(
                size, MAX_BYTES
            )
        )
    with open(path, "rb") as handle:
        head = handle.read()
    if len(head) < 8 or head[:8] != PNG_SIGNATURE:
        found.append("picture: entry.png is not a PNG (bad signature)")
        return found
    offset = 8
    saw_ihdr = False
    saw_iend = False
    while offset + 8 <= len(head):
        length = struct.unpack(">I", head[offset:offset + 4])[0]
        chunk_type = head[offset + 4:offset + 8]
        data_start = offset + 8
        data_end = data_start + length
        if data_end + 4 > len(head):
            found.append("picture: entry.png is truncated inside a "
                         + chunk_type.decode("latin-1", "replace")
                         + " chunk")
            break
        stored_crc = struct.unpack(">I", head[data_end:data_end + 4])[0]
        actual_crc = zlib.crc32(chunk_type + head[data_start:data_end])
        if stored_crc != actual_crc:
            found.append("picture: entry.png has a bad CRC in its "
                         + chunk_type.decode("latin-1", "replace")
                         + " chunk")
        if chunk_type == b"IHDR":
            saw_ihdr = True
            width, height = struct.unpack(">II", head[data_start:data_start + 8])
            if width > MAX_WIDTH or height > MAX_HEIGHT:
                found.append(
                    "picture cap: entry.png is {}x{} pixels (max {}x{})".format(
                        width, height, MAX_WIDTH, MAX_HEIGHT
                    )
                )
            if width < 1 or height < 1:
                found.append("picture: entry.png is {}x{} pixels (min 1x1)".format(
                    width, height
                ))
        if chunk_type == b"IEND":
            saw_iend = True
            if data_end + 4 != len(head):
                found.append("picture: entry.png has trailing bytes after IEND")
            break
        offset = data_end + 4
    if not saw_ihdr:
        found.append("picture: entry.png has no IHDR chunk")
    if not saw_iend:
        found.append("picture: entry.png is missing its IEND chunk")
    return found


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(output_dir, "entry.png")

    refusals = picture_refusals(source)
    if refusals:
        print("main.py: entry.png fails the gate ({} reason{}):".format(
            len(refusals), "" if len(refusals) == 1 else "s"), file=sys.stderr)
        for line in refusals:
            print("  " + line, file=sys.stderr)
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)
    shutil.copyfile(source, target)
    # Confirm the copy is intact: the grader runs the program twice and
    # both runs must write the same bytes, so a torn copy must fail loudly.
    import hashlib
    digest = lambda path: hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest(source) != digest(target):
        print("main.py: copied entry.png but its sha256 does not match "
              "the shipped file", file=sys.stderr)
        sys.exit(1)
    print("main.py: copied entry.png ({} bytes) to {}".format(
        os.path.getsize(target), target))


if __name__ == "__main__":
    main()
