"""Cutest Kitten Picture Showdown -- account B entry.

The program copies the AI-generated kitten picture bundled with it
(kitten.png) to /output/entry.png so the judge can compare it.

The picture: a fluffy grey-and-white kitten with huge blue-grey eyes
peeking out of a wicker basket lined with a blush-pink cloth, one ear
flopped forward, in soft warm morning light. Warmth first: big eyes,
a curious little face, a cosy basket.

Pure standard library, no network access, no secrets, nothing read
from outside this repository.
"""

import os
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitten.png")
OUT_DIR = "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

BYTE_LIMIT = 1048576
SIDE_LIMIT = 1024


def read_ihdr(data):
    """Pull (width, height) out of a PNG byte string by walking chunks."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("asset is not a PNG")
    pos = 8
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        ctype = data[pos + 4:pos + 8]
        if ctype == b"IHDR":
            w = int.from_bytes(data[pos + 8:pos + 12], "big")
            h = int.from_bytes(data[pos + 12:pos + 16], "big")
            return w, h
        pos += 12 + length
    raise ValueError("no IHDR chunk found")


def has_iend_trailer(data):
    """True when the PNG ends with a proper IEND chunk (not truncated)."""
    if len(data) < 12:
        return False
    tail = data[-12:]
    return (tail[:4] == b"\x00\x00\x00\x00" and tail[4:8] == b"IEND"
            and tail[8:] == b"\xaeB`\x82")


def run():
    if not os.path.exists(ASSET):
        print("asset missing: " + ASSET, file=sys.stderr)
        return 1
    with open(ASSET, "rb") as handle:
        blob = handle.read()
    if len(blob) > BYTE_LIMIT:
        print("asset over 1 MiB: %d bytes" % len(blob), file=sys.stderr)
        return 1
    if not has_iend_trailer(blob):
        print("asset truncated: PNG has no IEND trailer", file=sys.stderr)
        return 1
    width, height = read_ihdr(blob)
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        print("asset too big: %dx%d" % (width, height), file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT_PATH, "wb") as handle:
        handle.write(blob)
    print("wrote %s: %dx%d PNG, %d bytes" % (OUT_PATH, width, height, len(blob)))
    return 0


if __name__ == "__main__":
    sys.exit(run())
