"""Task 139: the solves of 十六金剛返し組 against the lines of the instructions, by Task 137's `along.py` and `peek.py`, beside the new uniform cord (Task 138's B).

    .build/task075/venv/bin/python Scripts/task139/judge.py along NAME ...        # by dan from the hand-over: thickness, section, the turn, how far from the uniform cord
    .build/task075/venv/bin/python Scripts/task139/judge.py apart NAME ...        # how far the threads' middles are from the first one's
    .build/task075/venv/bin/python Scripts/task139/judge.py beside|close NAME ... # with the photo (the recipe book's 17): the whole cord; two turns enlarged. `was`: Task 137's solve
    .build/task075/venv/bin/python Scripts/task139/judge.py file                  # the turn of a dan read from the written file alone, S and Z

NAME: silks_step_lam2.13, ... in .build/task139/runs/
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base139 as b9  # noqa: E402
import turned as tn  # noqa: E402

b9.ours()                                                               # at the top: the workers of a pool read this file afresh
import along as al  # noqa: E402  (Task 137's)
import peek as pk  # noqa: E402

fr, one = b9.fr, b9.one
al.EVEN, al.LAM = b9.EVEN, b9.LAM
WAS = "silks_textbook6_tight_lam2.6"
_load = pk.load


def load(name: str):
    name = name.removeprefix("textbook:")                               # `close` tells the book by the name, in its workers too
    return fr.load(os.path.join(b9.THEIRS, WAS + ".npz")) if name == WAS else _load(name)


pk.load = load


def turns(names: list[str]) -> None:
    dans = b9.DANS
    print("\n**1 段の角**（その高さをまん中にした 1 段ぶん。S の始めの返し目から数えた段。かっこは、1 段離れた所どうしの 16 本の並びのずれ、D）\n\n| 解 | 中ほど 2 段 | "
          + " | ".join(f"{c:g}" for c in np.arange(0.5, dans, 0.5)) + " |\n|" + "---|" * (2 * dans + 1))
    for nm in names:
        sh, g = pk.load(nm)
        ys, unit = np.asarray(g["yarn_of"]).astype(int), float(g["unit"])
        print(f"| {nm} | **{math.degrees(tn.reading(sh, ys)):+.2f}°** | " + " | ".join(f"{v:+.1f}（{f / unit:.2f}）" for _, v, f in tn.along(sh, ys)) + " |")


def file() -> None:
    """S and Z from the export alone: the middles of its threads, a dan on."""
    sys.path.insert(0, os.path.join(b9.REPO, "Scripts", "task097"))
    import read as rd
    s = rd.load("juroku-kongo-gaeshi-16", os.path.join(os.path.dirname(os.path.abspath(__file__)), "export"))
    q = np.concatenate([np.asarray(p, float) + [k * s.length, 0, 0] for k in (-1, 0, 1) for p in s.lines])
    y = np.concatenate([np.full(len(p), int(n) - 1) for _ in range(3) for n, p in zip(s.yarn, s.lines)])
    dan = float(s.head["pitch"])
    for what, at, guess in (("S", 2.0, b9.TURN), ("Z", 8.0, -b9.TURN)):
        v = np.degrees(tn.turn_at(q, y, dan, dan * (at + (np.arange(12) + 0.5) / 12), math.radians(guess)))
        print(f"{what} の中ほど 2 段: 1 段 {v.mean():+.2f}°（高さごとに {v.min():+.2f}〜{v.max():+.2f}°）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, names = sys.argv[1], [WAS if a == "was" else a for a in sys.argv[2:]]
    if what == "file":
        file()
    elif what == "along":
        turns(names)
        al.main(names)
    elif what == "apart":
        al.apart(names)
    else:
        print(pk.close(["textbook:" + n for n in names]) if what == "close" else pk.beside(names))
