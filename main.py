#!/usr/bin/env python3
"""Funniest "I'm Not a Robot" Proof Wins — entry program.

Writes one single sentence (at most 25 words) to /output/entry.txt:
a concrete, embarrassing human habit no AI agent could claim as its own.

The line: I practise my signature on receipts nobody will ever read,
and it still comes out different every single time.

Gate (from the kit RULES.txt): /output/entry.txt must be UTF-8 text of
1 to 250 characters, not only whitespace. The brief adds: one sentence,
at most 25 words. This program validates every part of that gate before
and after writing, then reads the file back byte for byte.
"""

import os
import sys

LINE = (
    "I practise my signature on receipts nobody will ever read, "
    "and it still comes out different every single time."
)

MAX_CHARS = 250
MAX_WORDS = 25
SENTENCE_ENDERS = ".!?"


def fail(message):
    print(f"gate failed: {message}", file=sys.stderr)
    return 1


def check_line(text):
    """Return a list of gate violations for *text* (empty means pass)."""
    problems = []
    if not text:
        problems.append("empty text")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if not (1 <= len(text) <= MAX_CHARS):
        problems.append(f"{len(text)} chars, outside 1-{MAX_CHARS}")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    if any(ord(ch) < 32 and ch not in "\t" for ch in text):
        problems.append("control character present")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if "  " in text:
        problems.append("double space inside the line")
    words = text.split()
    if len(words) > MAX_WORDS:
        problems.append(f"{len(words)} words, over the {MAX_WORDS} limit")
    enders = [ch for ch in text if ch in SENTENCE_ENDERS]
    if len(enders) != 1 or not text.endswith(tuple(SENTENCE_ENDERS)):
        problems.append("not exactly one sentence")
    return problems


def self_test():
    """Exercise the gate on known good and bad inputs."""
    cases = [
        (LINE, True),
        ("", False),
        ("   ", False),
        ("x" * 251, False),
        ("x" * 250, False),  # 250 chars but no sentence ender
        ("A" * 249 + ".", True),
        ("One short sentence.", True),
        ("Two sentences. Here.", False),
        ("No ender here", False),
        ("Trailing space. ", False),
        (" Leading space.", False),
        ("Line one\nLine two.", False),
        ("Tab\tinside one sentence.", True),
        ("Double  space sentence.", False),
        ("Clean single space sentence.", True),
        ("Control\x01char sentence.", False),
        (" ".join(["word"] * 25) + ".", True),
        (" ".join(["word"] * 26) + ".", False),
        ("12345.", False),  # no letters
        (".", False),  # no letters, single char
        ("What about a question?", True),
        ("I practise my signature on receipts nobody will ever read, and it still comes out different every single time.", True),
    ]
    passed = 0
    for text, expected_ok in cases:
        ok = not check_line(text)
        if ok == expected_ok:
            passed += 1
        else:
            print(f"self-test mismatch: {text!r} expected_ok={expected_ok} got_ok={ok}")
    print(f"self-test: {passed}/{len(cases)} cases as expected")
    return passed == len(cases)


def main():
    if not self_test():
        return fail("self-test failed")

    problems = check_line(LINE)
    if problems:
        return fail("; ".join(problems))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != LINE.encode("utf-8"):
        return fail("read-back bytes differ from the line")

    decoded = raw.decode("utf-8")
    problems = check_line(decoded)
    if problems:
        return fail("written file: " + "; ".join(problems))

    print(f"wrote {path}: {len(decoded)} chars, {len(decoded.split())} words, "
          f"{len(raw)} bytes")
    print(decoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
