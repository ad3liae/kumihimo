"""Task 128: which braid a solve is (Task 125's `wound.py`: the word of crossings, Burau's matrices, the characteristic polynomial), for the twelve threads of 綾杉組.

    .build/task075/venv/bin/python Scripts/task128/wound.py             # the hands' first shapes against each other: the textbook's, over read as outside, the shorter way round, mirrors
    .build/task075/venv/bin/python Scripts/task128/wound.py NAME ...    # solves, tubes or silks (one silk of every bundle at a time)

A solve of a dan (three repeats) is read over the three, against the hands' three.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base

one, fr, hd = base.one, base.fr, base.hd
w126 = base.by_path("wound126", "task126", "wound.py")                  # reads this folder's `base`


def of_hands(order: str = "book", reading: str = "inside", flip: tuple = (1.0, 1.0), dans: int = 1) -> tuple:
    sh = hd.first_shape(2.0, dans, reading=reading, order=order)
    return w126.of_lines([sh.followed(y, 2) * np.array([1.0, *flip]) for y in range(sh.silks)], sh.L)


def kinds(dans: int = 1) -> dict[str, tuple]:
    return {"教科書の手（上は内側）": of_hands(dans=dans), "上を外側に通した読み": of_hands(reading="outside", dans=dans), "どの糸も近いほうを回した手": of_hands("short", dans=dans),
            "教科書の手を鏡に映したもの": of_hands(flip=(-1.0, 1.0), dans=dans)}


def untwisted(sh: fr.Shape) -> fr.Shape:
    """The same braid with its turn taken out along the way (Task 127)."""
    a = -sh.psi * sh.p[:, 0] / sh.L
    y, z = sh.p[:, 1], sh.p[:, 2]
    return fr.Shape(np.stack([sh.p[:, 0], np.cos(a) * y - np.sin(a) * z, np.sin(a) * y + np.cos(a) * z], axis=1), sh.off, sh.src, 0.0, sh.L)


def said(sh: fr.Shape, yarn_of: np.ndarray, dans: int = 1) -> str:
    got, bad = w126.of_solve(untwisted(sh), yarn_of)
    return f"読めた {len(got)} / {len(got) + bad} 組、" + "、".join(f"{t} と同じ {n}" for t, n in ((t, sum(v[0] == s[0] for v in got)) for t, s in kinds(dans).items()) if n)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds()
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    for name in sys.argv[1:]:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        dans = max(1, round(sh.L / float(g["unit"]) / float(g["lam"])))
        print(f"{name}: {said(sh, np.asarray(g['yarn_of']) if float(g['unit']) != 1.0 else np.arange(sh.silks) % hd.YARNS, dans)}", flush=True)
