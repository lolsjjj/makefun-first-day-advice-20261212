#!/usr/bin/env python3
"""Deliver the first-day advice line to the make.fun grader.

The advice itself lives in ``entry.txt`` beside this script.  Grading
happens in a bare python:3.13 container where the repository is mounted
read-only and the only writable location is the output directory named
by ``MAKEFUN_OUTPUT_DIR`` (``/output`` when the variable is unset).
So this program does exactly one job, with the standard library only:

1. copy ``entry.txt`` into the output directory,
2. make the copy world-readable (mode 0644),
3. read both files back and demand byte-for-byte equality, and
4. re-check the contest gate locally: valid UTF-8, 1-140 characters,
   and not blank.

If any check fails the program exits non-zero rather than handing the
grader a file that would be rejected anyway.
"""

import os
import shutil

ENTRY_NAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140
OUTPUT_MODE = 0o644


def source_path():
    """Absolute path of the bundled entry, wherever the CWD happens to be."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), ENTRY_NAME)


def output_path():
    """Destination inside $MAKEFUN_OUTPUT_DIR, defaulting to /output."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(directory, ENTRY_NAME)


def check_gate(raw):
    """Return the decoded entry, or abort if it breaks the 1-140 gate."""
    text = raw.decode("utf-8")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise SystemExit(
            "entry is %d characters; the gate allows %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if not text.strip():
        raise SystemExit("entry is blank")
    return text


def deliver():
    src = source_path()
    dst = output_path()

    # Validate before copying: an entry that breaks the gate should
    # never reach the output directory, even briefly.
    with open(src, "rb") as handle:
        expected = handle.read()
    text = check_gate(expected)

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    os.chmod(dst, OUTPUT_MODE)

    with open(dst, "rb") as handle:
        delivered = handle.read()
    if delivered != expected:
        # Do not leave a corrupt artifact behind for the grader.
        os.remove(dst)
        raise SystemExit("delivered entry.txt differs from the bundled entry")

    print("delivered %d characters to %s" % (len(text), dst))


if __name__ == "__main__":
    deliver()
