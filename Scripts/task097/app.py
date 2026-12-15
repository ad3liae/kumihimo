"""Task 097: the app's own tables, read off its Swift files as they stand, and worked. The app is only read.

    .build/task075/venv/bin/python Scripts/task097/app.py             # each braid's dan worked from the app's table: who goes where

`Kumihimo/Domain/BraidMethodCatalog.swift` is the one place a braid's moves and its threads' numbers are written (**a thread's number is the stand place it
begins at**, and a recipe's colours go by it). From it, for each of the five braids:

- which number every thread takes after one exported section (`Worked.next`): the header's table is checked against it;
- how the threads go round each other in the cord (`Worked.paths`): a carried thread goes the short way, over those it passes. The exported silks are checked
  against that (`check.py numbers`), so the numbers are held by the app's table and not only by this repository's notes on them.

**Over on the disk is inside in the cord** (`inside`, Task 084: the reading that the photographs and the textbook's 特徴 bore out for 八つ金剛, 平源氏 and 丸源氏;
丸四つ組 too since 2026-12-16, the author's decision) **or outside** (Tasks 078-081). The two are different braids; `READING` says which each exported solve has.
"""
from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass

import numpy as np

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Kumihimo", "Domain", "BraidMethodCatalog.swift")
NOTCHES = 32                            # numbered clockwise seen from above
CARRY = {"inside": 0.4, "outside": 1.6}  # the radius a carried thread goes at; resting ones 1
READING = {"maru-yotsu-4": "inside", "yatsu-kongo-s-8": "inside", "yatsu-kongo-z-8": "inside", "hira-genji-16": "inside", "maru-genji-16": "inside"}


def _text() -> str:
    with open(CATALOG, encoding="utf-8") as f:
        return re.sub(r"//[^\n]*", "", f.read())


def _after(text: str, start: str, end: str) -> str:
    i = text.index(start)
    return text[i:text.index(end, i)]


def _pairs(text: str) -> list[tuple[int, int]]:
    return [(int(a), int(b)) for a, b in re.findall(r"\((\d+),\s*(\d+)\)", text)]


def _dictionary(text: str, name: str) -> dict[int, int]:
    return {int(a): int(b) for a, b in re.findall(r"(\d+):\s*(\d+)", _after(text, f"static let {name}:", "\n    ]"))}


def _ints(text: str) -> list[int]:
    return [int(v) for v in re.findall(r"\d+", text)]


@dataclass(frozen=True)
class Table:
    resting: dict[int, int]             # notch -> the place (number) a thread rests at there when the braid begins
    moves: list[tuple[int, int]]        # one cycle
    drift: int = 0                      # notches the resting places have moved on, clockwise, after a cycle
    cycles: int = 1                     # in an exported section
    north: float = 1.0                  # the notch at the north: the middle of the north group, the disk book's top (`BookDiskKongo.slitAtTheTop`)


def table(name: str) -> Table:
    t = _text()
    if name in ("maru-genji-16", "hira-genji-16"):
        var = {"maru-genji-16": "maruGenjiDisk", "hira-genji-16": "hiraGenjiDisk"}[name]
        return Table(_dictionary(t, "diskRestingNotches"), _pairs(_after(t, f"static let {var} = disk(", "\n    ])")), north=3.5)
    if name == "maru-yotsu-4":
        return Table(_dictionary(t, "diskRestingNotchesForFour"), _pairs(_after(t, "static let maruYotsuDisk", ".map(")))
    if name in ("yatsu-kongo-s-8", "yatsu-kongo-z-8"):
        body = _after(t, f"static let yatsuKongo{'S' if '-s-' in name else 'Z'}Disk", "preconditionFailure")
        dan = _pairs(body[body.index("printedDan"):])
        drift = int(re.search(r"driftPerDan:\s*(-?\d+)", body).group(1))
        slits = _ints(_after(t, "static let yatsuKongoStartingSlits", ")").split("[")[1])
        on = lambda n, d: (n + d - 1) % NOTCHES + 1  # noqa: E731
        return Table({s: i + 1 for i, s in enumerate(slits)}, dan + [(on(a, drift), on(b, drift)) for a, b in dan], 2 * drift, 2, 4.5)
    raise KeyError(name)


def angle(notch: float, north: float) -> float:
    """rad, counter-clockwise seen from above from the east; the notches run clockwise."""
    return math.pi / 2.0 - 2.0 * math.pi * (notch - north) / NOTCHES


@dataclass(frozen=True)
class Worked:
    next: dict[int, int]                # thread (the number it begins a section with) -> its number when the next begins
    carried: list[int]                  # the threads carried across, in order
    paths: dict[int, np.ndarray]        # thread -> (steps, 2) where it is seen from above (y east, z north) through one section, every move a step apart
    turned: float                       # rad: what the resting places have turned by at the section's end


def work(name: str, reading: str | None = None, fine: int = 24) -> Worked:
    tb, carry = table(name), CARRY[reading or READING[name]]
    on = dict(tb.resting)
    at = {y: float(n) for n, y in on.items()}            # unwound notch of every thread
    track = {y: [(v, 1.0)] for y, v in at.items()}
    carried = []
    for c in range(tb.cycles):
        for a, b in tb.moves:
            a, b = ((v + c * tb.drift - 1) % NOTCHES + 1 for v in (a, b))
            if a not in on or b in on:
                raise ValueError(f"{name}: {a} -> {b} is no move of the disk as it stands")
            y = on.pop(a)
            on[b] = y
            step = (b - a + NOTCHES // 2) % NOTCHES - NOTCHES // 2
            if abs(step) == NOTCHES // 2:
                raise ValueError("no short way")
            if abs(step) > 1:
                carried.append(y)
            for k in range(1, fine + 1):
                w = k / fine
                r = 1.0 + (carry - 1.0) * math.sin(math.pi * w) if abs(step) > 1 else 1.0
                for q in track:
                    track[q].append((at[y] + w * step, r) if q == y else track[q][-1])
            at[y] += step
    shift = tb.cycles * tb.drift
    rest = {(n + shift - 1) % NOTCHES + 1: p for n, p in tb.resting.items()}
    if set(on) != set(rest):
        raise ValueError(f"{name}: the threads do not end on the resting places")
    paths = {}
    for y, v in track.items():
        v = np.array(v)
        a = np.array([angle(n, tb.north) for n in v[:, 0]])
        paths[y] = v[:, 1:] * np.column_stack([np.cos(a), np.sin(a)])
    return Worked({y: rest[n] for n, y in on.items()}, carried, paths, -2.0 * math.pi * shift / NOTCHES)


NAMES = tuple(READING)


if __name__ == "__main__":
    for nm in NAMES:
        w = work(nm)
        print(f"{nm}: " + " ".join(f"{a}→{b}" for a, b in sorted(w.next.items())) + f"; carried {w.carried}; the places turned {math.degrees(w.turned):+.1f}°")
