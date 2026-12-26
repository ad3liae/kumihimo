"""Task 131: which braid a solve is (Task 129's `wound.py`: the word of crossings, Burau's matrices, the characteristic polynomial), for the sixteen threads of 内記組.

    .build/task075/venv/bin/python Scripts/task131/wound.py                  # the hands' first shapes against each other: the two books', the pressed ring, over read as outside, the mirror
    .build/task075/venv/bin/python Scripts/task131/wound.py SHAPE/NAME ...   # solves, tubes or silks (one silk of every bundle at a time), and how each thread goes over and under (`over_under`)
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.spatial import ConvexHull

import base

one, fr, hd = base.one, base.fr, base.hd
w129 = base.by_path("wound129", "task129", "wound.py")                  # reads this folder's `base`
w126 = w129.w126
MIRROR = w129.MIRROR


def of_hands(order: str, reading: str = "inside", flip: tuple = (1.0, 1.0), dans: int = 1, shape: str = "round") -> tuple:
    sh = hd.first_shape(2.0, dans, reading=reading, order=order, shape=shape)
    return w126.of_lines([sh.followed(y, 2) * np.array([1.0, *flip]) for y in range(sh.silks)], sh.L)


def kinds(dans: int = 1) -> dict[str, tuple]:
    return {"レシピ本の手（上は内側）": of_hands("recipe", dans=dans), "教科書の手（上は内側）": of_hands("book", dans=dans), "レシピ本の手、平たい輪に置いたもの": of_hands("recipe", dans=dans, shape="flat"),
            "レシピ本の手、上を外側に通した読み": of_hands("recipe", "outside", dans=dans), "レシピ本の手を鏡に映したもの": of_hands("recipe", flip=MIRROR, dans=dans)}


def loose() -> tuple:
    """To be told apart: the same moves, but the clockwise threads always inside the others, two spirals not laced together."""
    sh = hd.first_shape(2.0, reading="apart")
    return w126.of_lines([sh.followed(y, 2) for y in range(sh.silks)], sh.L)


w129.kinds = kinds
said = w129.said


def middles(sh: fr.Shape, yarn_of: np.ndarray, sections: int = 9) -> list[np.ndarray]:
    """Every thread's middle over so many sections, even steps along itself (the mean of its silks'), d_f."""
    out = []
    for y in range(hd.YARNS):
        lines = []
        for f in np.flatnonzero(yarn_of == y):
            q = np.asarray(sh.followed(int(f), sections))
            s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            lines.append(np.stack([np.interp(np.linspace(0.0, s[-1], 120 * sections + 1), s, q[:, k]) for k in range(3)], axis=1))
        out.append(np.mean(lines, axis=0))
    return out


def over_under(sh: fr.Shape, yarn_of: np.ndarray, unit: float) -> tuple[bool, dict[str, int], float]:
    """**一目飛び, counted on the solve.** Where a clockwise and an anticlockwise thread cross, which lies outside: seen from outside, both going up, the clockwise one goes to the left and the
    other to the right, so the way out is anticlockwise x clockwise, whichever way that bit of the wall faces. Walls that touch each other across a sunken ring are no crossings: the hands
    say which threads are at one place when (`at`), and only near that are two threads said to cross. (Every thread outside and inside by turns, one thread at a time; the counts; the least
    depth between two crossing threads' middles, D)."""
    ms = middles(sh, yarn_of)
    events: dict[int, list[tuple[float, int]]] = {y: [] for y in range(hd.YARNS)}
    least = np.inf
    lo, hi = 2.5 * sh.L, 6.5 * sh.L
    at = lambda a, b, x: (a // 2 - b // 2 + 2.0 * x / sh.L - 0.5 + 4.0) % 8.0 - 4.0  # noqa: E731      # cells between them round the ring, clockwise +
    for a in range(0, hd.YARNS, 2):                                     # clockwise threads: odd places
        for b in range(1, hd.YARNS, 2):
            d2 = ((ms[a][:, None] - ms[b][None]) ** 2).sum(axis=-1)
            w = at(a, b, ms[a][:, 0])
            meet = np.round((2.0 * ms[a][:, 0] / sh.L + a // 2 - b // 2 - 0.5) / 8.0).astype(int)         # which of their meetings: once in four dans
            for m in np.unique(meet):                                   # one crossing a meeting, where the two are nearest: they may stay close for a while
                here = np.flatnonzero((meet == m) & (np.abs(w) <= 1.5))
                if len(here) < 3:
                    continue
                k, j = np.unravel_index(np.argmin(d2[here]), (len(here), d2.shape[1]))
                i = int(here[k])
                x = 0.5 * (ms[a][i, 0] + ms[b][j, 0])
                if not lo <= x < hi or i in (0, len(ms[a]) - 1) or j in (0, len(ms[b]) - 1):
                    continue
                ta, tb = ms[a][i + 1] - ms[a][i - 1], ms[b][j + 1] - ms[b][j - 1]
                n = np.cross(ta, tb)
                n /= np.linalg.norm(n)
                # +n is outward when clockwise x anticlockwise tangents, both going up, are in this order seen from outside: a goes to the left, b to the right, so b x a faces the eye
                gap = float((ms[a][i] - ms[b][j]) @ -n)
                if ta[0] < 0 or tb[0] < 0:
                    continue
                least = min(least, abs(gap) / unit)
                out = 1 if gap > 0 else -1
                events[a].append((float(ms[a][i, 0]), out))
                events[b].append((float(ms[b][j, 0]), -out))
    good, counts = True, {"外": 0, "内": 0, "続けて同じ側": 0}
    for y, ev in events.items():
        side = [s for _, s in sorted(ev)]
        counts["外"] += side.count(1)
        counts["内"] += side.count(-1)
        same = sum(p == q for p, q in zip(side[:-1], side[1:]))
        counts["続けて同じ側"] += same
        good &= same == 0 and len(side) >= 6
    return good, counts, float(least)


def sunk(sh: fr.Shape, yarn_of: np.ndarray, unit: float) -> np.ndarray:
    """**The stitches one can see**: a dan has sixteen crossings, and at each the outer thread is a stitch of the surface. How deep each lies under the string pulled round the cut there, D (the
    nearest of its silks; 0 on the string). A stitch that went down into a fold of a sunken tube is on the surface of the braid, but not of the cord."""
    ms = middles(sh, yarn_of, 9)
    lines = [np.asarray(sh.followed(int(f), 9)) for f in range(sh.silks)]
    out = []
    for a, b in ((a, b) for a in range(0, hd.YARNS, 2) for b in range(1, hd.YARNS, 2)):
        away = (a // 2 - b // 2 - 0.5) / 2.0                            # they meet, by the hands, at 4 m - away dans
        x0 = (4.0 * math.ceil((4.0 + away) / 4.0) - away) * sh.L
        if not 4.0 * sh.L <= x0 < 5.0 * sh.L:
            continue
        here = np.flatnonzero(np.abs(ms[a][:, 0] - x0) <= 0.75 * sh.L)
        d2 = ((ms[a][here][:, None] - ms[b][None]) ** 2).sum(axis=-1)
        k, j = np.unravel_index(np.argmin(d2), d2.shape)
        i = int(here[k])
        ta, tb = ms[a][i + 1] - ms[a][i - 1], ms[b][j + 1] - ms[b][j - 1]
        n = np.cross(tb, ta)
        top = a if float((ms[a][i] - ms[b][j]) @ n) > 0 else b
        x = 0.5 * (ms[a][i, 0] + ms[b][j, 0])
        at, who = [], []
        for f, p in enumerate(lines):
            for k in np.flatnonzero((p[:-1, 0] < x) != (p[1:, 0] < x)):
                s = (x - p[k, 0]) / (p[k + 1, 0] - p[k, 0])
                at.append(p[k, 1:] + s * (p[k + 1, 1:] - p[k, 1:]))
                who.append(int(yarn_of[f]))
        q, who = np.array(at), np.array(who)
        eq = ConvexHull(q).equations                                    # (outward normal, offset), one an edge
        out.append(float((-(q[who == top] @ eq[:, :2].T + eq[:, 2])).min()) / unit)
    return np.sort(np.array(out))


def of_run(name: str) -> str:
    sh, g = fr.load(os.path.join(base.ALL_RUNS, name + ".npz"))
    unit = float(g["unit"])
    yn = np.asarray(g["yarn_of"]) if unit != 1.0 else np.arange(sh.silks) % hd.YARNS
    dans = max(1, round(sh.L / unit / float(g["lam"])))
    out = f"{name}: {said(sh, yn, dans)}"
    if dans == 1:
        ok, c, least = over_under(sh, yn, unit)
        out += f"\n  一目飛び: {'どの糸も外・内を1本ずつ交互' if ok else 'そろっていない'}（4 段ぶん、外 {c['外']}・内 {c['内']}・続けて同じ側 {c['続けて同じ側']}、交わる2本の芯の深さの差は最小 {least:.2f} D）"
        d = sunk(sh, yn, unit)
        out += f"\n  外の目 {len(d)} 個のうち、外周に引いた糸から 0.25 D より深く沈んだもの {int((d > 0.25).sum())} 個（深さ " + "・".join(f"{v:.2f}" for v in d[d > 0.25]) + " D）"
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds() | {"見分けの確かめ: 右回りの糸をいつも内側に通したもの（組まれない）": loose()}
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    elif len(sys.argv) == 2:
        print(of_run(sys.argv[1]))
    else:                                                               # each a program of its own, three at a time
        with ThreadPoolExecutor(3) as pool:
            for out in pool.map(lambda n: subprocess.run([sys.executable, os.path.abspath(__file__), n], stdout=subprocess.PIPE, text=True, check=True).stdout, sys.argv[1:]):
                print(out, end="", flush=True)
