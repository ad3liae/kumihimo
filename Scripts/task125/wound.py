"""Task 125: which braid a solve is, by more than how often two threads go round each other.

    .build/task075/venv/bin/python Scripts/task125/wound.py             # the hands' first shapes against each other: the textbook's order, figure 4 before 3, over read as outside, mirrors
    .build/task075/venv/bin/python Scripts/task125/wound.py NAME ...    # solves: each silk of a bundle with its like in the other seven

**Why.** Of the 28 pairs of 唐八つ組 24 never go round each other whichever way the carried threads are laid (over read as outside differs in 4 pairs alone), so Task 123's check of the
windings says little here. **The braid itself**: the eight lines over a dan are read as a word of crossings (seen from one side: which two neighbours change places, which of them is
nearer), the word as a product of Burau's matrices, and of that the characteristic polynomial, modulo a prime at a `t` drawn by lot (three of them): the same for one closed braid seen
from anywhere, begun anywhere. Two that differ are two braids; two that agree are one as far as this tells.

A line must run forward along the axis all the way (x increasing). Silks of the shorter solves run back here and there: those are drawn straight along x first (`forward`), and read only
where on the way there none of the eight comes near another, which would be another braid; those that cannot are counted.
"""
from __future__ import annotations

import os
import random
import sys

import numpy as np
from scipy.spatial import cKDTree

import base

one, fr, hd = base.one, base.fr, base.hd
P = (1 << 61) - 1
_rng = random.Random(125)
TS = tuple(_rng.randrange(2, P - 1) for _ in range(3))


def word(lines: list[np.ndarray], length: float, deg: float = 13.0) -> list[tuple[int, int]]:
    """The crossings over [x0, x0 + length] of lines (n, 3) with x increasing, seen from the side `deg`: (the lower of the two ranks that change, +1 or -1)."""
    a = np.radians(deg)
    x0 = max(l[0, 0] for l in lines)
    xs = np.unique(np.concatenate([l[(l[:, 0] > x0) & (l[:, 0] < x0 + length), 0] for l in lines] + [np.array([x0, x0 + length])]))
    u = np.array([np.interp(xs, l[:, 0], l[:, 1] * np.cos(a) + l[:, 2] * np.sin(a)) for l in lines])
    v = np.array([np.interp(xs, l[:, 0], -l[:, 1] * np.sin(a) + l[:, 2] * np.cos(a)) for l in lines])
    got = []
    n = len(lines)
    for i in range(n):
        for j in range(i + 1, n):
            d = u[i] - u[j]
            for k in np.nonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0)[0]:
                s = d[k] / (d[k] - d[k + 1])
                got.append((float(xs[k] + s * (xs[k + 1] - xs[k])), i, j, float(d[k]), float((v[i] - v[j])[k] * (1 - s) + (v[i] - v[j])[k + 1] * s)))
    order = list(np.argsort(u[:, 0]))
    out = []
    for _, i, j, before, near in sorted(got):
        a_, b_ = order.index(i), order.index(j)
        if abs(a_ - b_) != 1:
            raise ValueError("two crossings at one place: look from another side")
        low = min(a_, b_)
        # the one that comes from below in rank passes nearer (+) or farther (-)
        up = i if before < 0 else j
        nearer = near if up == i else -near
        out.append((low, 1 if nearer > 0 else -1))
        order[a_], order[b_] = order[b_], order[a_]
    return out


def signature(w: list[tuple[int, int]], n: int = 8) -> tuple:
    """The characteristic polynomials of the word's Burau matrices at `TS`, modulo P, and the sum of the signs."""
    out = []
    for t in TS:
        ti = pow(t, -1, P)
        m = [[int(i == j) for j in range(n)] for i in range(n)]
        for k, s in w:
            for r in m:                                                 # m <- m b, b = [[1 - t, t], [1, 0]] at k, or its inverse [[0, 1], [1/t, 1 - 1/t]]
                p, q = r[k], r[k + 1]
                r[k], r[k + 1] = ((p * (1 - t) + q) % P, p * t % P) if s > 0 else (q * ti % P, (p + q * (1 - ti)) % P)
        c, mk = [1], [r[:] for r in m]                                  # Faddeev-LeVerrier
        for k in range(1, n + 1):
            ck = -sum(mk[i][i] for i in range(n)) * pow(k, -1, P) % P
            c.append(ck)
            for i in range(n):
                mk[i][i] = (mk[i][i] + ck) % P
            mk = [[sum(m[i][l] * mk[l][j] for l in range(n)) % P for j in range(n)] for i in range(n)]
        out.append(tuple(c))
    return tuple(out), sum(s for _, s in w)


def of_lines(lines: list[np.ndarray], length: float) -> tuple:
    for deg in (13.0, 41.0, 77.0, 109.0, 151.0):
        try:
            return signature(word(lines, length, deg))
        except ValueError:
            continue
    raise ValueError("no side to look from")


def of_hands(order: str = hd.ORDER, reading: str = "inside", dans: int = 1, mirrored: bool = False) -> tuple:
    sh = hd.first_shape(2.0, dans, order, reading=reading)
    lines = [sh.followed(y, 2) * np.array([1.0, -1.0 if mirrored else 1.0, 1.0]) for y in range(sh.silks)]
    return of_lines(lines, sh.L)


def forward(lines: list[np.ndarray], steps: int = 20) -> list[np.ndarray] | None:
    """The lines with x made to increase, y and z as they are; None if two of them come closer on the way than they move in a step (so that one could have gone through the other)."""
    after = []
    for l in lines:
        x = 0.5 * (np.maximum.accumulate(l[:, 0]) + np.minimum.accumulate(l[::-1, 0])[::-1])
        after.append(np.column_stack([x + 1e-7 * np.arange(len(x)), l[:, 1:]]))
    move = 2.0 * max(np.abs(a[:, 0] - l[:, 0]).max() for a, l in zip(after, lines)) / steps

    def fine(l: np.ndarray) -> np.ndarray:                              # points at most `gap` apart along the line
        n = np.maximum(np.ceil(np.linalg.norm(np.diff(l, axis=0), axis=1) / gap).astype(int), 1)
        return np.concatenate([a + (b - a) * (np.arange(k) / k)[:, None] for a, b, k in zip(l[:-1], l[1:], n)])

    gap = 0.04
    for t in np.linspace(0.0, 1.0, steps + 1):
        trees = [cKDTree(fine((1 - t) * l + t * a)) for l, a in zip(lines, after)]
        near = min(trees[i].query(trees[j].data)[0].min() for i in range(len(lines)) for j in range(i))
        if near < move + gap:
            return None
    return after


def of_solve(sh: fr.Shape, n: int) -> tuple[list[tuple], int]:
    """(the signatures of the braids made of silk k of every bundle, how many of the n could not be read)."""
    def still(l: np.ndarray) -> np.ndarray:                             # the section's turn taken off, so that the eight end where they began, seen from one side
        a = -sh.psi * l[:, 0] / sh.L
        return np.column_stack([l[:, 0], l[:, 1] * np.cos(a) - l[:, 2] * np.sin(a), l[:, 1] * np.sin(a) + l[:, 2] * np.cos(a)])

    got, not_read = [], 0
    for k in range(n):
        lines = [still(sh.followed(y * n + k, 3)) for y in range(8)]
        if any((np.diff(l[:, 0]) <= 0.0).any() for l in lines):
            lines = forward(lines)
            if lines is None:
                not_read += 1
                continue
        got.append(of_lines(lines, sh.L))
    return got, not_read


def main(names: list[str]) -> None:
    kinds = {"教科書の順（上は内側）": of_hands("book"), "【4】を【3】より先に": of_hands("swap"), "上を外側に通した読み": of_hands("book", "outside"),
             "教科書の順を鏡に映したもの": of_hands("book", mirrored=True), "【4】を【3】より先に、を鏡に映したもの": of_hands("swap", mirrored=True)}
    if not names:
        titles = list(kinds)
        print("| | " + " | ".join(str(k + 1) for k in range(len(titles))) + " | 交わりの符号の和 |\n|" + "---|" * (len(titles) + 2))
        for i, t in enumerate(titles):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if kinds[t][0] == kinds[q][0] else "違う" for q in titles) + f" | {kinds[t][1]:+d} |")
        first = hd.first_shape(2.0, order="book")
        lines = [first.followed(y, 2) for y in range(8)]
        print(f"見る向きを変えても同じか: {all(signature(word(lines, 2.0, d))[0] == kinds['教科書の順（上は内側）'][0] for d in (13.0, 60.0, 100.0, 170.0))}")
        return
    for name in names:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        n = sh.silks // 8
        got, bad = of_solve(sh, n)
        said = {t: sum(v[0] == s[0] for v in got) for t, s in kinds.items()}
        print(f"{name}: 読めた {len(got)} / {n} 組（残り {bad} は、後戻りする絹糸を真っすぐにできない）、" + "、".join(f"{t} と同じ {v}" for t, v in said.items() if v))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
