#!/usr/bin/env python3
"""Pets Complain: One Line, One Laugh — make.fun entry.

Writes a single-line complaint, in a dog's voice, about its human,
to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt when set).
Standard library only; deterministic; no network, clock, or randomness.
"""

import argparse
import hashlib
import os
import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "You taught me 'speak', then punished me for using it at 3 a.m. "
    "\u2014 pick a lane, human."
)

MAX_CHARS = 140


def validate(text: str) -> None:
    """Gate: one line, 1-140 chars, non-blank, no control/format chars."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not text or not text.strip():
        raise ValueError("entry must not be blank")
    if len(text) < 1 or len(text) > MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if not any(ch.isalpha() for ch in text):
        raise ValueError("entry must contain at least one letter")
    for ch in text:
        category = unicodedata.category(ch)
        if category in ("Cc", "Cf", "Cs", "Zl", "Zp"):
            raise ValueError(
                f"entry contains a forbidden character U+{ord(ch):04X} "
                f"(category {category})"
            )


def output_path() -> Path:
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base) / "entry.txt"


def write_entry(path: Path) -> bytes:
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    # Read-back verification: the bytes on disk must match what was written.
    read_back = path.read_bytes()
    if read_back != data:
        raise AssertionError(
            f"read-back mismatch: wrote {len(data)} bytes, read {len(read_back)} bytes"
        )
    validate(read_back.decode("utf-8"))
    return data


def self_test() -> int:
    """Negative cases for the validate() gate, plus a positive check."""
    failures = []

    def expect_ok(name, text):
        try:
            validate(text)
        except ValueError as exc:
            failures.append(f"{name}: expected valid, got {exc}")

    def expect_bad(name, text):
        try:
            validate(text)
        except ValueError:
            return
        failures.append(f"{name}: expected rejection, passed validation")

    expect_ok("entry", ENTRY)
    expect_bad("blank", "   ")
    expect_bad("empty", "")
    expect_bad("too-long", "x" * 141)
    expect_bad("two-lines", "Good boy.\nSecond line.")
    expect_bad("control-char", "Good boy.\u0001")
    expect_bad("format-char", "Good boy.\u200b")
    expect_bad("double-space", "Good  boy.")
    expect_bad("no-letters", "12345 !!!")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        return 1
    print("self-test passed: 9 cases (1 valid, 8 rejected)")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Write the one-line pet complaint entry.")
    parser.add_argument("--self-test", action="store_true", help="Run validate() checks and exit.")
    parser.add_argument("--verify-only", action="store_true", help="Print sha256 of the written file and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    path = output_path()
    data = write_entry(path)

    if args.verify_only:
        print(hashlib.sha256(data).hexdigest())
    else:
        print(f"wrote {path} ({len(ENTRY)} chars, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
