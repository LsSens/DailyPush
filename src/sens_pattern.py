#!/usr/bin/env python3
"""Commit targets that spell SENS on the GitHub contribution graph.

The graph is 7 rows (Sunday at the top, the GitHub default) by 53 week
columns. Dark squares are the letters. Every other day in the window stays
at a single commit so it renders as the lightest green.

The drawing is anchored on Sunday 6 Dec 2026 and is fully inside the
12-month window ending 9 Dec 2027.
"""

from datetime import date, timedelta

WINDOW_START = date(2026, 12, 6)
WEEKS = 53
WINDOW_END = WINDOW_START + timedelta(days=WEEKS * 7 - 1)

BACKGROUND_COMMITS = 1
LETTER_COMMITS = 50
MAX_COMMITS_PER_RUN = 120

_S = (
    "#####",
    "#....",
    "#....",
    "#####",
    "....#",
    "....#",
    "#####",
)
_E = (
    "#####",
    "#....",
    "#....",
    "#####",
    "#....",
    "#....",
    "#####",
)
_N = (
    "#...#",
    "##..#",
    "#.#.#",
    "#..##",
    "#...#",
    "#...#",
    "#...#",
)
_GAP = 5
_LETTERS = (_S, _E, _N, _S)


def _word_rows():
    rows = []
    for line in range(7):
        parts = []
        for index, glyph in enumerate(_LETTERS):
            if index:
                parts.append("." * _GAP)
            parts.append(glyph[line])
        rows.append("".join(parts))
    return tuple(rows)


WORD_ROWS = _word_rows()
WORD_WIDTH = len(WORD_ROWS[0])
LEFT_MARGIN = (WEEKS - WORD_WIDTH) // 2


def target_for(day):
    """Commits required on this UTC day, or None before the drawing starts."""
    if day < WINDOW_START:
        return None
    if day > WINDOW_END:
        return BACKGROUND_COMMITS

    offset = (day - WINDOW_START).days
    week, row = divmod(offset, 7)
    column = week - LEFT_MARGIN
    if 0 <= column < WORD_WIDTH and WORD_ROWS[row][column] == "#":
        return LETTER_COMMITS
    return BACKGROUND_COMMITS


def commits_needed(counts, today):
    """Oldest-first list of (day, commits to add), capped per run."""
    plan = []
    budget = MAX_COMMITS_PER_RUN
    day = WINDOW_START
    while day <= today and budget > 0:
        target = target_for(day)
        if target is not None:
            missing = target - counts.get(day, 0)
            if missing > 0:
                take = min(missing, budget)
                plan.append((day, take))
                budget -= take
        day += timedelta(days=1)
    return plan


def render():
    """Return the 7x53 pattern, Sunday first, '#' = letter."""
    lines = []
    for row in range(7):
        cells = []
        for week in range(WEEKS):
            day = WINDOW_START + timedelta(days=week * 7 + row)
            cells.append("#" if target_for(day) == LETTER_COMMITS else ".")
        lines.append("".join(cells))
    return "\n".join(lines)
