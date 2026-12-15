#!/usr/bin/env python3
"""Write the one-line honest excuse to $MAKEFUN_OUTPUT_DIR/entry.txt.

Standard library only. Validates the bundled entry.txt (single
non-blank line, 1-280 characters, no links, no NUL or other control
characters besides tab) and copies its exact bytes to the output
directory, flushes them to disk, then verifies the copy matches.
Works with a read-only repo, from any working directory, under
`python3 -P -s`. Validation failures name the exact problem instead
of surfacing as a bare traceback.
"""

import os
import sys

MAX_CHARS = 280


def validate(line: str) -> None:
    """Raise ValueError with a precise message if line breaks a rule."""
    if not line:
        raise ValueError("entry.txt is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry.txt must be a single line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(line))
        )
    for ch in line:
        code = ord(ch)
        if (code < 0x20 and ch != "\t") or code == 0x7F:
            raise ValueError(
                "entry.txt contains a control character (U+%04X)" % code
            )
    lowered = line.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise ValueError("entry.txt must not contain links")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.txt")

    try:
        with open(src, "rb") as f:
            data = f.read()
    except OSError as exc:
        print("error: cannot read entry.txt: %s" % exc, file=sys.stderr)
        return 1
    if not data:
        print("error: entry.txt is empty", file=sys.stderr)
        return 1

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        print("error: entry.txt is not valid UTF-8 (%s)" % exc, file=sys.stderr)
        return 1

    line = text.strip()
    try:
        validate(line)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.txt")

    with open(dst, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

    with open(dst, "rb") as f:
        written = f.read()
    if written != data:
        print("error: output does not match entry.txt", file=sys.stderr)
        return 1

    print("wrote %s (%d characters)" % (dst, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
