#!/usr/bin/env python3
"""One line from a dog with a grievance.

The program writes the dog's complaint to entry.txt and nothing else.
No network, no clock, no randomness: the same bytes on every run.
"""

import argparse
import hashlib
import os
import sys
from pathlib import Path

LINE = "You taught me 'speak', then punished me for using it at 3 a.m. — pick a lane, human."

MAX_CHARS = 140

# Characters that must never appear in the line: invisible formatting marks.
BAD_CODES = frozenset([0xFEFF, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E])


def check(line):
    """Refuse anything that is not one tight complaint line."""
    if type(line) is not str:
        raise ValueError("complaint must be text, not %s" % type(line).__name__)
    if not line.strip():
        raise ValueError("complaint must not be blank")
    if line != line.strip():
        raise ValueError("complaint has leading or trailing space")
    if len(line) > MAX_CHARS:
        raise ValueError("complaint is %d characters, over the 140 limit" % len(line))
    if "\n" in line or "\r" in line:
        raise ValueError("complaint must fit on one line")
    if "  " in line:
        raise ValueError("complaint has a double space")
    if not any(ch.isalpha() for ch in line):
        raise ValueError("complaint needs at least one letter")
    for ch in line:
        code = ord(ch)
        if code < 0x20 or code == 0x7F or 0x200B <= code <= 0x200F or code in BAD_CODES:
            raise ValueError("complaint has a hidden character U+%04X" % code)


def destination():
    """Where the line goes: $MAKEFUN_OUTPUT_DIR, else /output."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base) / "entry.txt"


def emit(path):
    """Write the line, then read it back and compare byte for byte."""
    check(LINE)
    data = LINE.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    back = path.read_bytes()
    if back != data:
        raise AssertionError("read-back differs: %d bytes written, %d read" % (len(data), len(back)))
    check(back.decode("utf-8"))
    return data


# (name, text, should_pass) cases for the self-test.
CASES = [
    ("the line", LINE, True),
    ("blank", "   ", False),
    ("padded", " Good dog. ", False),
    ("empty", "", False),
    ("too long", "x" * 141, False),
    ("two lines", "Good dog.\nBad dog.", False),
    ("double space", "Good  dog.", False),
    ("no letters", "12345 !!!", False),
    ("control char", "Good dog.\x01", False),
    ("carriage return", "Good dog.\rBad dog.", False),
]


def run_tests():
    """Run every CASES entry through check(); report failures."""
    bad = []
    for name, text, should_pass in CASES:
        try:
            check(text)
            passed = True
        except ValueError:
            passed = False
        if passed != should_pass:
            bad.append("%s: expected %s, got %s" % (name, "pass" if should_pass else "reject", "pass" if passed else "reject"))
    if bad:
        for item in bad:
            print("FAIL: " + item, file=sys.stderr)
        return 1
    print("self-test passed: %d cases (%d valid, %d rejected)" % (len(CASES), sum(1 for _, _, ok in CASES if ok), sum(1 for _, _, ok in CASES if not ok)))
    return 0


def main(argv=None):
    """Parse flags; write the line unless asked to self-test."""
    parser = argparse.ArgumentParser(description="Write the dog's one-line complaint.")
    parser.add_argument("--self-test", action="store_true", help="Check the line and the gate, then exit.")
    parser.add_argument("--verify-only", action="store_true", help="Write the line and print its sha256.")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_tests()
    path = destination()
    data = emit(path)
    if args.verify_only:
        print(hashlib.sha256(data).hexdigest())
    else:
        print("wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
