"""Task 126: who lies where in the cord: is it the thick threads that take the middle of the broad face, the thin ones its two edges (the textbook p.75: 「1・3面の糸がひもの内側に、2・4面の糸がひもの外側に」)?

    .build/task075/venv/bin/python Scripts/task126/where.py NAME ...    # tubes or silks, .build/task126/<numbers>-<pull>/runs/

Across the broad face from edge to edge (east-west), and through the cord (north-south), the silks' own thickness counted: the mean and the reach of each kind of thread by the length of its silks; and
what is seen: the share of each hundredth of the face's width that thick threads cover, looked at square on from both sides (`seen`).
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base

one, fr, hd = base.one, base.fr, base.hd


def points(sh: fr.Shape, step: float = 0.1) -> tuple[np.ndarray, np.ndarray]:
    """((n, 3), (n,) the silk): points `step` apart along every silk of one section, the cord's middle on the axis."""
    pts, who = [], []
    for f in range(sh.silks):
        c = sh.chain(f)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        at = np.arange(0.0, u[-1], step)
        pts.append(np.stack([np.interp(at, u, c[:, k]) for k in range(3)], axis=1))
        who.append(np.full(len(at), f))
    p = np.concatenate(pts)
    p[:, 1:] -= p[:, 1:].mean(axis=0)
    p[:, 0] %= sh.L
    return p, np.concatenate(who)


def main(names: list[str]) -> None:
    print("| 解 | 幅（東西、D） | 厚さ（南北、D） | 幅 ÷ 厚さ | 太い糸: 真ん中からの離れ 東西の平均・最大 | 細い糸: 同じ | 外の縁から 0.25 D までに居る長さのうち細い糸 | 広い面の真ん中 1 D を覆う太い糸（北・南） | 縁 0.25 D を覆う細い糸（北・南） |\n|" + "---|" * 9)
    for name in names:
        sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
        unit = float(g["unit"])
        tubes = unit == 1.0
        yarn = np.arange(12) if tubes else np.asarray(g["yarn_of"])
        rad = 0.5 * base.THICKNESS if tubes else np.full(sh.silks, 0.5 / unit)
        p, who = points(sh, 0.02 if tubes else 0.1)
        p = p / unit
        r = rad[who]
        thick = np.isin(yarn[who], hd.THICK)
        e, w, n, s = (p[:, 1] + r).max(), (p[:, 1] - r).min(), (p[:, 2] + r).max(), (p[:, 2] - r).min()
        mid = 0.5 * (e + w)
        off = np.abs(p[:, 1] - mid)
        rim = (p[:, 1] + r > e - 0.25) | (p[:, 1] - r < w + 0.25)
        cells = []
        nx, ny = 60, 100
        for side in (1.0, -1.0):
            high, top = np.full((nx, ny), -np.inf), np.zeros((nx, ny), dtype=bool)
            L = sh.L / unit
            for dx in range(-8, 9):
                ix = np.floor(p[:, 0] / L * nx).astype(int) + dx
                xc = (ix + 0.5) / nx * L - p[:, 0]
                for iy in range(ny):
                    yc = w + (iy + 0.5) / ny * (e - w) - p[:, 1]
                    h2 = r * r - xc * xc - yc * yc
                    on = h2 > 0
                    if not on.any():
                        continue
                    h, i = side * p[on, 2] + np.sqrt(h2[on]), ix[on] % nx
                    order = np.argsort(h)
                    i, h, t = i[order], h[order], thick[on][order]
                    better = h > high[i, iy]
                    last = np.zeros(nx, dtype=int) - 1
                    last[i[better]] = np.nonzero(better)[0]
                    k = np.nonzero(last >= 0)[0]
                    high[k, iy], top[k, iy] = h[last[k]], t[last[k]]
            yc = w + (np.arange(ny) + 0.5) / ny * (e - w)
            full = high > -np.inf
            middle, edge = np.abs(yc - mid) < 0.5, np.minimum(yc - w, e - yc) < 0.25
            cells.append((float(top[:, middle].sum() / full[:, middle].sum()), float((~top & full)[:, edge].sum() / full[:, edge].sum())))
        print(f"| {name} | {e - w:.2f} | {n - s:.2f} | {(e - w) / (n - s):.2f} | {off[thick].mean():.2f}・{off[thick].max():.2f} | {off[~thick].mean():.2f}・{off[~thick].max():.2f} | "
              f"{(~thick & rim).sum() / rim.sum():.2f} | {cells[0][0]:.2f}・{cells[1][0]:.2f} | {cells[0][1]:.2f}・{cells[1][1]:.2f} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
