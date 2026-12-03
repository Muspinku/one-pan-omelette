#!/usr/bin/env python3
"""one-pan-omelette - make.fun entry for
u-rainaaprilia-one-pan-one-perfect-omelette-dcc35a93.

Python 3.13, standard library only. Writes one complete omelette recipe
to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt when set).

The entry is a fixed string: the program is deterministic and writes
exactly this text, no trailing newline, so the gate sees 1-1000
characters of UTF-8 and nothing else.
"""

import hashlib
import os
import sys

# The entry (revision 3). It must be ONE complete recipe: exact amounts
# for the eggs, the fillings and the extras, step by step cooking with
# times and heat, two variations and three tips, inside 1000 characters.
# v1 (1051 chars) - complete and correct, but 51 characters OVER the
# gate: an invalid entry is never judged, so length was the first bug.
# v2 (1003 chars) - trimmed the tips and the plating line, still 3
# characters over: trimming by feel is not trimming, count every cut.
# v3 (final, 992 chars) - cut "a few" before "streaks" and "warm"
# before "plate": 8 characters of margin, every required part kept.
# The recipe itself: cold water (not milk) for steam lift, medium-low
# heat, stir 30 seconds then stop, fold at a glistening top - the
# technique is what keeps it fluffy and golden, never rubbery.
ENTRY = """THE ONE-PAN OMELETTE (serves 1)
3 large eggs, 1 tbsp cold water, 1/4 tsp salt, pinch black pepper, 1 tbsp butter, 2 tbsp grated cheddar, 1 tbsp chopped chives.
1. Whisk eggs, water, salt and pepper for 20 seconds until just combined; streaks are fine.
2. Melt butter in a 20 cm nonstick pan over medium-low heat for 1 minute, until foaming, never brown.
3. Pour in the eggs. Stir slowly with a spatula for 30 seconds, then stop; let the base set 45 seconds.
4. Scatter cheddar and chives over one half, fold, slide onto a plate. Rest 30 seconds.
Variations: Mushroom & Swiss - saute 3 sliced mushrooms in the butter for 2 minutes before the eggs go in. Smoky Spanish - stir 2 tbsp diced chorizo and a pinch of smoked paprika into the eggs.
Tips: 1) Cold water, not milk - steam puffs the eggs without weighing them down. 2) Pull the pan off the heat while the top still glistens; leftover heat finishes the job. 3) Brown butter means the pan is too hot and the eggs turn rubbery - start over."""

MAX_CHARS = 1000


def fail(message):
    """Abort with a clear error: a bad entry must never be written."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_entry(text):
    """Guard the gate and the brief: inside the cap, complete, clean."""
    if len(text) < 1 or len(text) > MAX_CHARS:
        fail(f"entry is {len(text)} characters, cap is {MAX_CHARS}")
    if not text.strip():
        fail("entry is only whitespace")
    if text != text.strip():
        fail("entry has leading or trailing whitespace")
    if "\n\n" in text:
        fail("entry contains a blank line")
    for line in text.split("\n"):
        if line != line.rstrip():
            fail("entry contains a line with trailing whitespace")
    for char in text:
        code = ord(char)
        if code < 0x20 and char not in "\n":
            fail("entry contains a control character")
        if code > 0x7E:
            fail("entry contains a non-printable-ASCII character")
    if len(text.encode("utf-8")) > MAX_CHARS:
        fail("entry is over the cap in bytes")
    # The brief demands every part: amounts, timed steps, two
    # variations and three tips. A missing part loses to any complete
    # recipe, so refuse to ship an incomplete one.
    for required in ("3 large eggs", "Variations:", "Tips:",
                     "Mushroom & Swiss", "Smoky Spanish",
                     "1)", "2)", "3)"):
        if required not in text:
            fail(f"entry is missing required part: {required}")


def main():
    check_entry(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY)
    # Verify the write round-trips byte for byte: what the grader reads
    # must be exactly the entry above, with nothing appended or lost.
    with open(target, "rb") as handle:
        written = handle.read()
    if written != ENTRY.encode("utf-8"):
        fail("entry.txt does not match ENTRY after writing")
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote entry.txt: {len(ENTRY)} chars, "
          f"{len(written)} bytes, sha256 {digest}")


if __name__ == "__main__":
    main()
