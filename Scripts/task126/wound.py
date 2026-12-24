"""Task 126: which braid a solve is (Task 125's `wound.py`: the word of crossings, Burau's matrices, the characteristic polynomial), for twelve threads of two thicknesses.

    .build/task075/venv/bin/python Scripts/task126/wound.py             # the hands' first shape against over read as outside, and mirrors
    .build/task075/venv/bin/python Scripts/task126/wound.py NAME ...    # solves: one silk of every bundle at a time

Of the 66 pairs of threads 60 never go round each other, and over read as outside differs in 6 alone: as with 唐八つ組 the windings by themselves say little.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base

base.hd.ORDER = "book"                  # Task 125's module asks for it as it is read
w125 = base.by_path("wound125", "task125", "wound.py")
one, fr, hd = base.one, base.fr, base.hd


def of_lines(lines: list[np.ndarray], length: float) -> tuple:
    for deg in (13.0, 41.0, 77.0, 109.0, 151.0):
        try:
            return w125.signature(w125.word(lines, length, deg), len(lines))
        except ValueError:
            continue
    raise ValueError("no side to look from")


def of_hands(reading: str = "inside", flip: tuple = (1.0, 1.0)) -> tuple:
    sh = hd.first_shape(2.0, reading=reading)
    return of_lines([sh.followed(y, 2) * np.array([1.0, *flip]) for y in range(sh.silks)], sh.L)


def kinds() -> dict[str, tuple]:
    return {"本の手順（上は内側）": of_hands(), "上を外側に通した読み": of_hands("outside"), "本の手順を左右に映したもの": of_hands(flip=(-1.0, 1.0)), "本の手順を前後に映したもの": of_hands(flip=(1.0, -1.0))}


def of_solve(sh: fr.Shape, yarn_of: np.ndarray) -> tuple[list[tuple], int]:
    """(the braids made of one silk a bundle, the k-th of each (a thin bundle's again from its first), as many as a thick bundle has; how many could not be read)."""
    first = np.array([np.nonzero(yarn_of == y)[0] for y in range(hd.YARNS)], dtype=object)
    lines = [sh.followed(f, 3) for f in range(sh.silks)]
    got, bad = [], 0
    for k in range(max(len(v) for v in first)):
        twelve = [lines[int(v[k % len(v)])] for v in first]
        if any((np.diff(l[:, 0]) <= 0.0).any() for l in twelve):
            twelve = w125.forward(twelve)
            if twelve is None:
                bad += 1
                continue
        got.append(of_lines(twelve, sh.L))
    return got, bad


def said(sh: fr.Shape, yarn_of: np.ndarray) -> str:
    got, bad = of_solve(sh, yarn_of)
    return f"読めた {len(got)} / {len(got) + bad} 組、" + "、".join(f"{t} と同じ {sum(v[0] == s[0] for v in got)}" for t, s in kinds().items())


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds()
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    for name in sys.argv[1:]:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        print(f"{name}: {said(sh, np.asarray(g['yarn_of']))}", flush=True)
