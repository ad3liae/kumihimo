"""Task 129: which braid a solve is (Task 125's `wound.py`: the word of crossings, Burau's matrices, the characteristic polynomial), for the sixteen threads of 十六金剛組; S against Z.

    .build/task075/venv/bin/python Scripts/task129/wound.py             # the hands' first shapes against each other: S, over read as outside, Z, S and Z in the mirror
    .build/task075/venv/bin/python Scripts/task129/wound.py NAME ...    # solves, tubes or silks (one silk of every bundle at a time)

The slits stand on a place a dan, so a section has a turn (psi) by itself: every shape is read with its turn taken out along the way (Task 127), the hands' too. The twist of the cord as a
whole is thus left out of the word: it says who passes whom and on which side, a dan.
"""
from __future__ import annotations

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.spatial import cKDTree

import base

one, fr, hd = base.one, base.fr, base.hd
w126 = base.by_path("wound126", "task126", "wound.py")                  # reads this folder's `base`
w125 = w126.w125
MIRROR = (-1.0, 1.0)
GAP = 0.04                              # d_f


def forward(lines: list[np.ndarray], steps: tuple = (20, 80, 320)) -> list[np.ndarray] | None:
    """Task 125's `forward`, which straightens threads that run back along the axis without letting one through another, but asked of all the lines at once, and in smaller steps where
    twenty are too coarse (a tight cord's threads run back farther)."""
    after = []
    for l in lines:
        x = 0.5 * (np.maximum.accumulate(l[:, 0]) + np.minimum.accumulate(l[::-1, 0])[::-1])
        after.append(np.column_stack([x + 1e-7 * np.arange(len(x)), l[:, 1:]]))
    far = max(np.abs(a[:, 0] - l[:, 0]).max() for a, l in zip(after, lines))

    def meet(t: float, reach: float) -> bool:
        cut, of = [], []
        for n, (l, a) in enumerate(zip(lines, after)):
            p = (1 - t) * l + t * a
            k = np.maximum(np.ceil(np.linalg.norm(np.diff(p, axis=0), axis=1) / GAP).astype(int), 1)
            at = np.repeat(np.arange(len(k)), k)
            s = (np.arange(len(at)) - np.repeat(np.cumsum(k) - k, k)) / k[at]
            cut.append(p[at] + (p[at + 1] - p[at]) * s[:, None])
            of.append(np.full(len(at), n))
        of = np.concatenate(of)
        ij = cKDTree(np.concatenate(cut)).query_pairs(reach, output_type="ndarray")
        return bool((of[ij[:, 0]] != of[ij[:, 1]]).any())

    for n in steps:
        if not any(meet(t, 2.0 * far / n + GAP) for t in np.linspace(0.0, 1.0, n + 1)):
            return after
    return None


w125.forward = forward


def untwisted(sh: fr.Shape) -> fr.Shape:
    a = -sh.psi * sh.p[:, 0] / sh.L
    y, z = sh.p[:, 1], sh.p[:, 2]
    return fr.Shape(np.stack([sh.p[:, 0], np.cos(a) * y - np.sin(a) * z, np.sin(a) * y + np.cos(a) * z], axis=1), sh.off, sh.src, 0.0, sh.L)


def of_hands(order: str, reading: str = "inside", flip: tuple = (1.0, 1.0), dans: int = 1) -> tuple:
    sh = untwisted(hd.first_shape(2.0, dans, reading=reading, order=order))
    return w126.of_lines([sh.followed(y, 2) * np.array([1.0, *flip]) for y in range(sh.silks)], sh.L)


def kinds(dans: int = 1) -> dict[str, tuple]:
    return {"S の手（p.45、上は内側）": of_hands("S", dans=dans), "S の手、上を外側に通した読み": of_hands("S", "outside", dans=dans), "Z の手（p.44、上は内側）": of_hands("Z", dans=dans),
            "S を鏡に映したもの": of_hands("S", flip=MIRROR, dans=dans), "Z を鏡に映したもの": of_hands("Z", flip=MIRROR, dans=dans)}


def said(sh: fr.Shape, yarn_of: np.ndarray, dans: int = 1, mirrored: bool = False) -> str:
    sh = untwisted(sh)
    if mirrored:
        sh = fr.Shape(sh.p * np.array([1.0, *MIRROR]), sh.off, sh.src, 0.0, sh.L)
    got, bad = w126.of_solve(sh, yarn_of)
    return f"読めた {len(got)} / {len(got) + bad} 組、" + "、".join(f"{t} と同じ {n}" for t, n in ((t, sum(v[0] == s[0] for v in got)) for t, s in kinds(dans).items()) if n)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds()
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    def of_run(name: str) -> str:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        dans = max(1, round(sh.L / float(g["unit"]) / float(g["lam"])))
        return f"{name}: {said(sh, np.asarray(g['yarn_of']) if float(g['unit']) != 1.0 else np.arange(sh.silks) % hd.YARNS, dans)}"

    if len(sys.argv) == 2:
        print(of_run(sys.argv[1]))
    elif len(sys.argv) > 2:                                             # each a program of its own, three at a time
        with ThreadPoolExecutor(3) as pool:
            for out in pool.map(lambda n: subprocess.run([sys.executable, os.path.abspath(__file__), n], stdout=subprocess.PIPE, text=True, check=True).stdout, sys.argv[1:]):
                print(out, end="", flush=True)
