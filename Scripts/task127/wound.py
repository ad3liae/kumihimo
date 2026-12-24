"""Task 127: which braid a solve is (Task 125's `wound.py`: the word of crossings, Burau's matrices, the characteristic polynomial), for the twelve threads of 十二平唐組.

    .build/task075/venv/bin/python Scripts/task127/wound.py             # the hands' first shapes against each other: the textbook's order, figure 4 before 3, over read as outside, mirrors
    .build/task075/venv/bin/python Scripts/task127/wound.py NAME ...    # solves, tubes or silks (one silk of every bundle at a time); HIRAKARA_ORDER=swap: the other order's

Of the 66 pairs of threads 60 never go round each other whichever way the carried ones are laid: the windings by themselves say little here either.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base

one, fr, hd = base.one, base.fr, base.hd
w126 = base.by_path("wound126", "task126", "wound.py")                  # reads this folder's `base`


def of_hands(order: str = "book", reading: str = "inside", flip: tuple = (1.0, 1.0), crossed: str = "book") -> tuple:
    """`crossed`: "other": in figures 1 and 2 the other hand's thread on top."""
    if crossed == "other":
        hd.ORDERS["_other"] = tuple((n, steps[::-1]) for n, steps in hd.ORDERS[order])         # only the two crossings have two steps
        order = "_other"
    sh = hd.first_shape(2.0, reading=reading, order=order)
    return w126.of_lines([sh.followed(y, 2) * np.array([1.0, *flip]) for y in range(sh.silks)], sh.L)


def kinds() -> dict[str, tuple]:
    return {"教科書の順（上は内側）": of_hands(), "【4】を【3】より先に": of_hands("swap"), "【1】【2】の交差の上下を逆に": of_hands(crossed="other"), "上を外側に通した読み": of_hands(reading="outside"),
            "教科書の順を鏡に映したもの": of_hands(flip=(-1.0, 1.0)), "【4】を先に、を鏡に映したもの": of_hands("swap", flip=(-1.0, 1.0))}


def untwisted(sh: fr.Shape) -> fr.Shape:
    """The same braid with its turn taken out along the way: read as it is, a section whose end stands a few degrees round from its beginning gives a word whose two ends do not meet."""
    a = -sh.psi * sh.p[:, 0] / sh.L
    y, z = sh.p[:, 1], sh.p[:, 2]
    return fr.Shape(np.stack([sh.p[:, 0], np.cos(a) * y - np.sin(a) * z, np.sin(a) * y + np.cos(a) * z], axis=1), sh.off, sh.src, 0.0, sh.L)


def said(sh: fr.Shape, yarn_of: np.ndarray) -> str:
    sh = untwisted(sh)
    got, bad = w126.of_solve(sh, yarn_of)
    return f"読めた {len(got)} / {len(got) + bad} 組、" + "、".join(f"{t} と同じ {n}" for t, n in ((t, sum(v[0] == s[0] for v in got)) for t, s in kinds().items()) if n)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds()
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    for name in sys.argv[1:]:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        print(f"{name}: {said(sh, np.asarray(g['yarn_of']) if 'yarn_of' in g and float(g['unit']) != 1.0 else np.arange(sh.silks) % hd.YARNS)}", flush=True)
