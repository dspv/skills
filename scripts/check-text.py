#!/usr/bin/env python3
"""
check-text.py: fail on text the repository does not allow, in every tracked file.

- Cyrillic: the repository is English only (docs/maintainers.md rule 1).
- The em-dash (U+2014): not used in anything a reader sees (docs/maintainers.md rule 2).
  Use a colon, a comma, parentheses or a new sentence.
- CRLF line ends: files are stored with LF, so a skill installs the same
  bytes on every OS.

Binary files (a NUL byte, or not valid UTF-8) are skipped.

Usage:
  python3 scripts/check-text.py   # exit 1 and list file:line on any hit

`make check` runs this, and so does CI.
"""

import re
import subprocess
import sys

CYRILLIC = re.compile("[\u0400-\u04ff\u0500-\u052f\u1c80-\u1c8f\u2de0-\u2dff\ua640-\ua69f]")
EM_DASH = "\u2014"


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], check=True, capture_output=True).stdout
    return [p for p in out.decode().split("\0") if p]


def read_bytes(path: str) -> bytes | None:
    try:
        data = open(path, "rb").read()
    except OSError:
        return None  # deleted in the working tree
    if b"\0" in data:
        return None
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return data


def main() -> int:
    hits = []
    for path in tracked_files():
        data = read_bytes(path)
        if data is None:
            continue
        if b"\r\n" in data:
            hits.append(f"{path}: CRLF line ends (store the file with LF)")
        for n, line in enumerate(data.decode("utf-8").splitlines(), 1):
            if CYRILLIC.search(line):
                hits.append(f"{path}:{n}: Cyrillic (English only): {line.strip()[:100]}")
            if EM_DASH in line:
                hits.append(f"{path}:{n}: em-dash (use a colon or comma): {line.strip()[:100]}")
    if hits:
        print("\n".join(hits))
        return 1
    print("text ok: English, no em-dash, LF")
    return 0


if __name__ == "__main__":
    sys.exit(main())
