#!/usr/bin/env python3
"""Write the one-line honest excuse to $MAKEFUN_OUTPUT_DIR/entry.txt.

Standard library only. Validates the bundled entry.txt (single non-blank
line, 1-280 characters, no links) and copies its exact bytes to the output
directory, then verifies the copy matches. Works with a read-only repo,
from any working directory, under `python3 -P -s`.
"""

import os
import sys

MAX_CHARS = 280


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.txt")

    with open(src, "rb") as f:
        data = f.read()

    text = data.decode("utf-8")
    line = text.strip()

    if not line:
        raise ValueError("entry.txt is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry.txt must be a single line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(line))
        )
    lowered = line.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise ValueError("entry.txt must not contain links")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.txt")

    with open(dst, "wb") as f:
        f.write(data)

    with open(dst, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError("output does not match entry.txt")

    print("wrote %s (%d characters)" % (dst, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
