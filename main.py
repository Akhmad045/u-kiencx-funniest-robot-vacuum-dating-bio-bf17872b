#!/usr/bin/env python3
"""Funniest Robot Vacuum Dating Bio.

The dating-app bio a robot vacuum cleaner would write about itself: loyal,
low to the ground, always coming home to its dock — and it ate one sock and
would do it again. Running this program writes that single bio line to
/output/entry.txt.
"""
import argparse
import hashlib
import sys
import tempfile
from pathlib import Path

# The bio, exactly as submitted: one line, 130 characters.
BIO = "Low-maintenance, great at picking up after you, and I always return to my dock. Only flaw: I ate one sock and I would do it again."

# Where the graded entry goes, and the competition's character limit.
OUTPUT = Path("/output/entry.txt")
LIMIT = 160


def bio() -> str:
    """Return the bio line, exactly as it is written to the file."""
    return BIO


def problems(text: str) -> list:
    """List every way `text` breaks the entry rules; empty means valid."""
    found = []
    if not text.strip():
        found.append("entry is blank")
    if not 1 <= len(text) <= LIMIT:
        found.append("length %d outside 1..%d" % (len(text), LIMIT))
    if text != text.strip():
        found.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text or "\t" in text:
        found.append("must be a single line with no control characters")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        found.append("control characters are not allowed")
    if any(ord(ch) in (0x200B, 0x200C, 0x200D, 0xFEFF) for ch in text):
        found.append("invisible Unicode format characters are not allowed")
    return found


def write_entry(text: str, where: Path = OUTPUT) -> Path:
    """Write `text` to the entry file, making its folder when needed."""
    where.parent.mkdir(parents=True, exist_ok=True)
    where.write_text(text, encoding="utf-8")
    return where


def summary(text: str) -> str:
    """Describe the entry: its size, its sha256, and whether it passes."""
    raw = text.encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    bad = problems(text)
    verdict = "OK" if not bad else "FAIL: " + "; ".join(bad)
    return "chars=%d bytes=%d sha256=%s gate=%s" % (
        len(text), len(raw), digest, verdict)


def self_test() -> int:
    """Check the bio and the gate's edges; exit 0 only when all pass."""
    failures = []
    if problems(bio()):
        failures.append("bio fails its own gate: %s" % problems(bio()))
    # The file must read back byte for byte as the bio was written.
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "entry.txt"
        write_entry(bio(), probe)
        if probe.read_bytes() != bio().encode("utf-8"):
            failures.append("round-trip mismatch: written bytes differ")
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 161, False),
        ("two\nlines", False),
        (" padded ", False),
        ("tab\there", False),
        ("bell\x07", False),
        ("zero\u200bwidth", False),
        ("\uFEFFbom", False),
        ("x", True),
        ("y" * 160, True),
    ]
    for probe_text, should_pass in cases:
        passed = not problems(probe_text)
        if passed != should_pass:
            failures.append("probe %r: expected %s, got %s" % (
                probe_text[:20], "pass" if should_pass else "fail",
                "pass" if passed else "fail"))
    if failures:
        for failure in failures:
            print("FAIL:", failure, file=sys.stderr)
        return 1
    print("self-test OK:", summary(bio()))
    return 0


def main(argv=None) -> int:
    """Write the bio, or run --self-test / --info instead."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true",
                        help="gate checks + boundary probes + write round-trip")
    parser.add_argument("--info", action="store_true",
                        help="print chars, bytes, sha256 and gate verdict")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.info:
        print(summary(bio()))
        return 0
    bad = problems(bio())
    if bad:
        print("refusing to write invalid entry:", "; ".join(bad),
              file=sys.stderr)
        return 1
    write_entry(bio())
    print("wrote", OUTPUT, summary(bio()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
