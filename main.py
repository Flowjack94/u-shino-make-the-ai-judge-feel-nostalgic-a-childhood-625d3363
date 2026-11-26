#!/usr/bin/env python3
"""Make the AI Judge Feel Nostalgic: A Childhood — entry generator.

Writes one sentence (at most 280 characters) that brings back a childhood
memory, to the grader's output directory only. The grader runs this program
as user 65534 on a read-only filesystem (repository at /bot read-only, empty
writable /output, MAKEFUN_OUTPUT_DIR=/output), so it must never write any
file into its own directory: the only write is
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).
"""

import hashlib
import os
import sys

ENTRY = (
    "You are nine again, barefoot on the cracked tiles, and the ice-cream "
    "cart's bell rings three streets away \u2014 you run with coins warm in "
    "your pocket, past the smell of rain on hot concrete, and for one "
    "summer afternoon the whole world is exactly that small and that loud."
)

MAX_CHARS = 280


def validate(text: str) -> None:
    """Raise ValueError if the entry breaks any gate rule."""
    if not text:
        raise ValueError("entry is blank")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    ends = sum(1 for ch in text if ch in ".!?")
    if ends != 1:
        raise ValueError(
            f"entry must be exactly one sentence, found {ends} sentence-enders"
        )
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, outside 1-{MAX_CHARS}")
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            raise ValueError(f"entry contains control character U+{ord(ch):04X}")


def main() -> int:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    if data.startswith(b"\xef\xbb\xbf"):
        raise ValueError("entry must not start with a BOM")
    if data.decode("utf-8") != ENTRY:
        raise ValueError("entry fails UTF-8 round-trip")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    # Read-back verification: the file on disk must be byte-identical to the
    # validated entry — no BOM, no trailing newline, no encoding drift.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk.startswith(b"\xef\xbb\xbf"):
        raise ValueError("output starts with a UTF-8 BOM")
    if on_disk != data:
        raise ValueError("read-back mismatch: file on disk differs from entry")
    digest = hashlib.sha256(on_disk).hexdigest()
    print(f"chars: {len(ENTRY)}")
    print(f"bytes: {len(data)}")
    print(f"sha256: {digest}")
    print(f"wrote: {out_path} (read-back verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
