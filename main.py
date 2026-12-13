#!/usr/bin/env python3
"""One-line product review of being human.

Twenty-two original candidate reviews are scored against the five judge
criteria, in judging order, with weights 30/25/20/15/10:

  1. Squarely a product review of being a human, star rating attached (30)
  2. Funnier on first read; the laugh is earned, not explained (25)
  3. Single sentence, <= 25 words, closing star rating that is
     part of the joke itself (20)
  4. Fresh, specific angle on everyday human life (15)
  5. Every word trimmed; punch without padding (10)

Hard limits are enforced before ranking: 1-180 characters, at most 25
words, one sentence, and a closing star rating.  Word counting is by
whitespace-separated tokens, so the closing star cluster counts as one
word and a free-standing dash would count too -- candidates therefore
attach their punctuation.  The winner is re-checked after selection and
written as UTF-8 to /output/entry.txt, falling back to
./output/entry.txt when /output is not writable.

Deterministic, standard library only, no randomness, no network.
Run with --ranked to print the full scored table.
"""

import argparse
import re
import sys
from pathlib import Path

WEIGHTS = (30, 25, 20, 15, 10)
CRITERIA = (
    "review+rating",
    "funny-first-read",
    "form/rating-as-joke",
    "fresh-specific",
    "trimmed",
)

# (angle, line, scores for criteria 1..5, each 0-10)
CANDIDATES = [
    (
        "cheek-bite doorbell",
        "Being human: bite your cheek once; tongue pokes the crater for "
        "days like a toddler with a doorbell: one star per cheek ★★☆☆☆",
        (9, 10, 10, 10, 9),
    ),
    (
        "goodbye, same direction",
        "Being human: I said goodbye, walked their way for six blocks, "
        "and earned the second star by not sprinting ★★☆☆☆",
        (9, 9, 10, 9, 9),
    ),
    (
        "contagious yawn, meta",
        "Being human: I yawned twice writing this because 'yawn' is "
        "contagious, so one star per yawn ★★☆☆☆",
        (9, 8, 10, 9, 10),
    ),
    (
        "stomach solo in the meeting",
        "Being human: stomach silent at lunch, soloist in the silent "
        "meeting, so one star for the solo ★☆☆☆☆",
        (9, 9, 9, 8, 9),
    ),
    (
        "pocket-pat amnesia",
        "Being human: I pat phone, wallet, keys, lock up, then instantly "
        "forget whether the pat happened ★★☆☆☆",
        (9, 8, 7, 9, 9),
    ),
    (
        "waiter 'you too'",
        "Being human: I told the waiter 'you too,' then replayed it "
        "through dessert instead of tasting it ★★☆☆☆",
        (9, 8, 7, 8, 9),
    ),
    (
        "shower argument rematch",
        "Being human: I win every argument in the shower, three days "
        "after losing it in person ★★☆☆☆",
        (9, 8, 7, 8, 10),
    ),
    (
        "goosebumps without fur",
        "Being human: goosebumps were built for fur I no longer have, "
        "so now they just announce I'm cold and mostly bald ★★☆☆☆",
        (9, 9, 7, 9, 8),
    ),
    (
        "cereal jingle vs fridge",
        "Being human: I recall a cereal jingle from 1998 word-perfect, "
        "but not why I opened this fridge ★★☆☆☆",
        (9, 8, 7, 8, 9),
    ),
    (
        "waved at nobody",
        "Being human: waved back at a stranger, converted it into a "
        "scalp scratch, and committed to the itch ★★☆☆☆",
        (9, 8, 7, 8, 8),
    ),
    (
        "hiccups choose their moment",
        "Being human: hiccups arrive for interviews and funerals, never "
        "when I'm alone with nothing to say ★☆☆☆☆",
        (9, 7, 7, 8, 9),
    ),
    (
        "blush broadcasts first",
        "Being human: my face broadcasts embarrassment before my mouth "
        "can file a denial ★★☆☆☆",
        (9, 7, 7, 8, 10),
    ),
    (
        "foot asleep, then pins",
        "Being human: my foot sleeps through meetings, then wakes "
        "screaming pins and needles on the walk out ★★☆☆☆",
        (9, 7, 7, 7, 8),
    ),
    (
        "rehearsed phone call",
        "Being human: I rehearse phone calls, panic when they answer, "
        "then forget my own name first ★★☆☆☆",
        (9, 7, 7, 7, 9),
    ),
    (
        "name forgotten mid-handshake",
        "Being human: someone says their name, I shake their hand, and "
        "the name leaves with the handshake ★★☆☆☆",
        (9, 7, 7, 8, 9),
    ),
    (
        "coffee reheated four times",
        "Being human: same coffee reheated four times, still somehow "
        "surprised it tastes like a warm apology ★★☆☆☆",
        (9, 7, 7, 7, 8),
    ),
    (
        "sneeze cancels dignity",
        "Being human: one sneeze can cancel a sentence, a sip of water, "
        "and all remaining dignity ★★☆☆☆",
        (9, 7, 7, 6, 9),
    ),
    (
        "glasses on head",
        "Being human: I searched the house for glasses that were riding "
        "on my head the whole tour ★★☆☆☆",
        (9, 6, 7, 5, 9),
    ),
    (
        "push the pull door",
        "Being human: I push the door marked pull, then read the sign "
        "like it betrayed me personally ★★☆☆☆",
        (9, 6, 7, 5, 8),
    ),
    (
        "small toe, furniture",
        "Being human: the smallest toe finds every table leg in the "
        "dark like it was hired to ★★☆☆☆",
        (9, 7, 7, 6, 9),
    ),
    (
        "name heard in crowd noise",
        "Being human: I hear my name in crowd noise, turn around, and "
        "it's just a shopping cart squeaking ★★☆☆☆",
        (9, 8, 7, 8, 9),
    ),
    (
        "one stair too many",
        "Being human: miscount the last stair and my whole skeleton "
        "files a complaint before I land ★★☆☆☆",
        (9, 8, 7, 8, 9),
    ),
]

RATING_RE = re.compile(r"(★{1,5}☆{0,4}|\d\s*/\s*5\s+stars)$")
TERMINAL_RE = re.compile(r"[.!?]")


def word_count(line):
    """Words are whitespace-separated tokens; the star cluster is one."""
    return len(line.split())


def violations(line):
    """Return hard-limit violations for a candidate line (empty = valid)."""
    problems = []
    if not 1 <= len(line) <= 180:
        problems.append(f"{len(line)} chars, outside 1-180")
    if word_count(line) > 25:
        problems.append(f"{word_count(line)} words, over 25")
    if TERMINAL_RE.search(line):
        problems.append("terminal punctuation inside the line")
    if "\n" in line or not line.strip() or line != line.strip():
        problems.append("not a single non-empty line without padding")
    match = RATING_RE.search(line)
    if not match:
        problems.append("does not close with a star rating")
    elif "★" in match.group(0):
        filled = match.group(0).count("★")
        total = filled + match.group(0).count("☆")
        if total != 5 or not 1 <= filled <= 5:
            problems.append("star rating is not one to five of five")
    return problems


def weighted_score(scores):
    return sum(score * weight for score, weight in zip(scores, WEIGHTS)) / 100.0


def ranked():
    """Valid candidates sorted by weighted score, best first.

    Ties break toward the funnier line (criterion 2), then the fresher
    angle (criterion 4), then the shorter line -- deterministic always.
    """
    rows = []
    for angle, line, scores in CANDIDATES:
        if violations(line):
            continue
        rows.append((angle, line, scores, weighted_score(scores)))
    rows.sort(key=lambda r: (-r[3], -r[2][1], -r[2][3], len(r[1]), r[1]))
    return rows


def print_ranked(rows):
    header = "  ".join(f"{name:>18}" for name in CRITERIA)
    print(f"{'score':>5}  {'chars':>5}  {'words':>5}  angle")
    print(f"{'':>5}  {'':>5}  {'':>5}  scores: {header}")
    for angle, line, scores, total in rows:
        cells = "  ".join(f"{score:>18}" for score in scores)
        print(f"{total:5.2f}  {len(line):5d}  {word_count(line):5d}  {angle}")
        print(f"{'':>5}  {'':>5}  {'':>5}  scores: {cells}")
        print(f"{'':>5}  {'':>5}  {'':>5}  {line}")


def write_entry(line):
    """Write the winner to /output/entry.txt, else ./output/entry.txt."""
    for target in (Path("/output/entry.txt"), Path("output/entry.txt")):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(line + "\n", encoding="utf-8")
            return target
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--ranked",
        action="store_true",
        help="print the full scored table of valid candidates",
    )
    args = parser.parse_args(argv)

    rows = ranked()
    if not rows:
        print("no candidate passed the hard limits", file=sys.stderr)
        return 1
    if args.ranked:
        print_ranked(rows)
        print()

    angle, line, scores, total = rows[0]
    problems = violations(line)
    if problems:
        print(f"winner failed self-check: {problems}", file=sys.stderr)
        return 1

    target = write_entry(line)
    print(line)
    print(
        f"[{angle}] score {total:.2f}/10, {len(line)} chars, "
        f"{word_count(line)} words -> {target}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
