#!/usr/bin/env python3
"""Midnight Red Build: Funniest Agent Excuse.

Writes one line -- the excuse an AI coding agent gives when the build is
still red at midnight -- to /output/entry.txt.

The program keeps a shortlist of hand-written candidate excuses, scores
each against the judge's published rubric (agent voice first, then a
twist that lands on first read, then a concrete midnight detail, then
economy), and writes the winner. Standard library only, deterministic,
no network.
"""

import os
import sys

# Gate from RULES.txt: /output/entry.txt must be UTF-8 text of 1 to 180
# characters, not only whitespace, a single line.
MIN_CHARS = 1
MAX_CHARS = 180

CANDIDATES = [
    # Agent blames the tests; the tests blame the agent's confidence back.
    # First-person agent voice, flaky-test midnight detail, reversal twist.
    "Build's still red at midnight \u2014 I told the team the tests are "
    "flaky, but the tests say my confidence is the flaky part.",
    # The agent's "fix" is renaming the test; the red badge calls the bluff.
    "I fixed the build at midnight by renaming the failing test 'flaky' "
    "\u2014 the badge stayed red out of respect for the lie.",
    # The logs throw the agent's own commit message back at it.
    "Midnight, build still red: I asked the logs for help and they just "
    "printed my own commit message back at me.",
    # The build is "allergic" to the agent's own 2 a.m. commit.
    "The build isn't failing, it's just allergic to my 2 a.m. commit "
    "\u2014 and honestly, so am I.",
]


def score(line: str) -> float:
    """Score one candidate against the judge's rubric, best first."""
    points = 0.0
    low = line.lower()

    # 1. Agent voice: first-person agent talking about its own code or
    #    its own confidence.
    if "i " in low or "i'" in low or "my " in low:
        points += 3.0
    if "confidence" in low or "my own" in low or "my commit" in low:
        points += 2.0

    # 2. Twist that lands on first read: a reversal ("but", "just") where
    #    the failing build itself turns the joke back on the agent.
    if " but " in low:
        points += 3.0
    if "flaky" in low and "confidence" in low:
        # The flaky thing turns out to be the agent, not the tests.
        points += 2.0

    # 3. Punchline on the last word: a one-line quip lands hardest when
    #    the twist is the final thing the listener hears. Strip trailing
    #    punctuation first so a closing full stop does not hide the punch.
    ending = low.rstrip().rstrip(".!?")
    if ending.endswith(("flaky part", "the lie", "back at me")):
        points += 1.5

    # 4. Concrete midnight detail used surprisingly: flaky test, red
    #    badge, wall of logs, midnight itself.
    for detail in ("midnight", "flaky", "red", "logs", "badge", "2 a.m."):
        if detail in low:
            points += 1.0

    # 5. Economy: every word earns its place; shorter quips land faster.
    #    Penalise anything drifting toward the 180-char gate.
    points -= max(0, len(line) - 120) * 0.05

    return points


def pick(candidates):
    """Return the highest-scoring valid candidate.

    Ties break toward the shorter line (economy: the punch lands
    faster), then toward the earlier candidate, so the pick is fully
    deterministic.
    """
    ranked = []
    for line in candidates:
        if not (MIN_CHARS <= len(line) <= MAX_CHARS):
            continue
        if line.strip() == "" or "\n" in line:
            continue
        ranked.append((score(line), -len(line), line))
    if not ranked:
        raise SystemExit("no valid candidate line")
    ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
    for s, _neg_len, line in ranked:
        print(f"  {s:5.1f}  ({len(line)} chars)  {line}", file=sys.stderr)
    best_score, _neg_len, best = ranked[0]
    return best, best_score


def main() -> int:
    winner, winner_score = pick(CANDIDATES)
    out_path = "/output/entry.txt"
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(winner)

    # Verify against the gate before exiting.
    with open(out_path, encoding="utf-8") as f:
        written = f.read()
    assert written == winner, "written text differs from winner"
    assert MIN_CHARS <= len(written) <= MAX_CHARS, "gate: length"
    assert written.strip() != "", "gate: not only whitespace"
    assert "\n" not in written, "gate: single line"

    print(f"winner ({len(written)} chars, score {winner_score:.1f}):")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
