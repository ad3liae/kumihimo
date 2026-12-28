"""Task 134: how flat and how oblong the solves of 変わり唐八つ組 are beside 唐八つ組's (Task 125's `shapes.py`, the same measures), and how far two solves lie apart.

    .build/task075/venv/bin/python Scripts/task134/shapes.py                 # down the ladder, beside 唐八つ組 at the same lambda; the braids as exported (KARA_ORDER=swap: figure 4 before 3)
    .build/task075/venv/bin/python Scripts/task134/shapes.py of NAME ...     # these solves
    .build/task075/venv/bin/python Scripts/task134/shapes.py cuts LAM        # both cut square to the axis and drawn, .build/task134/peek/three-LAM.png
    .build/task075/venv/bin/python Scripts/task134/shapes.py apart NAME ...  # how far the bundles' middles are from the first one's, laid on it

`apart` is Task 133's, thread by thread: every bundle's middle over the four dans in which its thread comes home, the cord's own turn taken out, against the same helix of the other solve.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

import base
import peek as pk

one, fr, hd = base.one, base.fr, base.hd
s125 = base.by_path("shapes125", "task125", "shapes.py")                # reads this folder's `base`, `peek`, `read_photos`
s125.BRAIDS = (("変わり唐八つ", one.RUNS), ("唐八つ", base.KARA_RUNS))
s125.EXPORTS = {"唐八つ組（125）": ("kara-yatsu-8", "task125"), "八つ瀬組（124）": ("yatsuse-8", "task124"), "江戸八つ組（123）": ("edo-yatsu-8", "task123"), "角八つ組（101）": ("kaku-yatsu-8", "task101")}
across, corners, exported = s125.across, s125.corners, s125.exported


def middles(name: str, a: int = 60, dans: int = 4) -> tuple[np.ndarray, float, float]:
    """((8, n, 3): every bundle's middle over `dans` dans, D, the turn taken out, the cord's middle on the axis; lambda; the turn of a dan, deg)."""
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yarn, lam = float(g["unit"]), pk.yarns(sh, g), float(g["lam"])
    many = max(1, round(sh.L / unit / lam))
    if abs(sh.psi) < 1e-9:
        sh = fr.Shape(sh.p - sh.p.mean(axis=0) * np.array([0.0, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L)
    out = []
    for y in range(hd.YARNS):
        silks = []
        for f in np.flatnonzero(yarn == y):
            q = np.asarray(sh.followed(int(f), max(1, dans // many))) / unit
            t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            silks.append(np.stack([np.interp(np.linspace(0.0, t[-1], dans * a + 1), t, q[:, c]) for c in range(3)], axis=1))
        m = np.mean(silks, axis=0)
        turn = -sh.psi / (sh.L / unit) * m[:, 0]
        out.append(np.stack([m[:, 0], np.cos(turn) * m[:, 1] - np.sin(turn) * m[:, 2], np.sin(turn) * m[:, 1] + np.cos(turn) * m[:, 2]], axis=1))
    return np.array(out), lam, math.degrees(sh.psi) / many


def onto(ref: np.ndarray, it: np.ndarray, lam: float) -> tuple[np.ndarray, float, float]:
    """(how far every point of `it`'s middles is from the same thread's in `ref`, D; the turn, deg, and the slide, D, that lay them closest)."""
    trees = []
    for c in ref:
        q = np.stack([np.interp(np.linspace(0, len(c) - 1, 8 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1)
        trees.append(cKDTree(np.concatenate([q + [k * 4 * lam, 0, 0] for k in (-1, 0, 1)])))

    def off(v: np.ndarray) -> np.ndarray:
        c, s = np.cos(v[1]), np.sin(v[1])
        rot = np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]])
        return np.concatenate([t.query(m @ rot + [v[0], v[2], v[3]])[0] for t, m in zip(trees, it)])
    best = min((minimize(lambda v: float(np.mean(off(v) ** 2)), np.array([x, 0.0, 0.0, 0.0]), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-7, maxiter=400)) for x in (0.0, 0.2, -0.2)), key=lambda r: r.fun)
    return off(best.x), math.degrees(best.x[1]), float(best.x[0])


def apart(names: list[str]) -> None:
    ref, lam, _ = middles(names[0])
    print(f"{names[0]} に重ねた束の芯のずれ（D。紐のねじは戻してから）\n\n| 解 | 1段のねじ | 二乗平均 | 95% | 最大 | 重ねるのに回した角・ずらした長さ |\n|---|---|---|---|---|---|")
    for nm in names[1:]:
        it, l2, turned = middles(nm)
        d, turn, slide = onto(ref, it * [lam / l2, 1.0, 1.0], lam)
        print(f"| {nm} | {turned:+.2f}° | {math.sqrt(np.mean(d ** 2)):.3f} | {np.quantile(d, 0.95):.3f} | {d.max():.3f} | {turn:+.2f}°・{slide:+.3f} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if what == "of":
        s125.solved(rest)
    elif what == "cuts":
        print(s125.cuts(float(rest[0])))
    elif what == "apart":
        apart(rest)
    else:
        s125.table()
