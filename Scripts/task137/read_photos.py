"""Task 137: the recipe book's photo of 十六金剛返し組 (p.20, 17) read: where it turns, and a round / the width.

    .build/task075/venv/bin/python Scripts/task137/read_photos.py photo          # the turns, half a round / the width; the photos laid straight for `peek.py`, .build/task137/peek/

The photo and its straightening are Task 129's (`Scripts/task129/read_photos.py`; its 15, the same threads braided S alone, is on the same page). **Along the cord** (`flow`): the colours lie in
bands across the view; a small step along the cord moves them up or down. For every place the shift across the cord that lays the strip there best on the strip a little farther on is found:
its sign is the bands' lean, and the turns are where the sign changes. (Its size is too small, by a third on 15 whose period is known: only the sign is used.)
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

import base

r129 = None


def reader():
    """Task 129's reader needs Task 129's modules under their own names: read in a process of its own."""
    sys.path.insert(0, os.path.join(base.fa._SCRIPTS, "task129"))
    for k in ("base", "hands", "one", "two", "peek", "glide"):
        sys.modules.pop(k, None)
    import read_photos as r
    return r


def tint(rgb: np.ndarray, blur: float) -> np.ndarray:
    q = gaussian_filter(rgb, (blur, blur, 0.0))
    return q / np.maximum(q.sum(axis=-1, keepdims=True), 1.0) - 1.0 / 3.0


def flow(rgb: np.ndarray, step: float = 0.10, window: float = 0.22, blur: float = 0.05) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """rgb (rows over the width, along, 3) -> (x in widths, the shift across per width along, how much better than no shift): over the middle 0.7 of the width, unrolled to the angle."""
    R = rgb.shape[0]
    a = np.linspace(-0.8, 0.8, 161)                                     # rad / (pi / 2) .. the angle from the middle of the view
    rows = (np.sin(a) * 0.5 + 0.5) * R - 0.5
    q = tint(rgb, blur * R)
    k0 = np.clip(rows.astype(int), 0, R - 2)
    f = (rows - k0)[:, None, None]
    u = q[k0] * (1 - f) + q[k0 + 1] * f                                 # (angles, along, 3)
    d = max(1, int(round(step * R)))
    xs = np.arange(0, u.shape[1] - d)
    most = 60                                                           # hundredths of a rad
    cost = np.full((2 * most + 1, len(xs)), np.nan)
    for s in range(-most, most + 1):
        lo, hi = max(0, -s), min(len(a), len(a) - s)
        diff = u[lo + s:hi + s, d:] - u[lo:hi, :-d]
        cost[s + most] = gaussian_filter1d((diff ** 2).sum(axis=-1).mean(axis=0), window * R)
    return (xs + 0.5 * d) / R, cost, np.arange(-most, most + 1) * 0.01 / (d / R)


def path(cost: np.ndarray, stiff: float = 0.02) -> np.ndarray:
    """The shift at every place: the least sum of the cost, the shift changing little from place to place."""
    c = cost[:, ::8] / np.median(cost)
    n = c.shape[0]
    w = stiff * np.abs(np.arange(n)[:, None] - np.arange(n)[None])
    best, back = c[:, 0].copy(), []
    for k in range(1, c.shape[1]):
        t = best[None] + w
        j = t.argmin(axis=1)
        back.append(j)
        best = t[np.arange(n), j] + c[:, k]
    at = [int(best.argmin())]
    for j in reversed(back):
        at.append(int(j[at[-1]]))
    return np.repeat(np.array(at[::-1]), 8)[:cost.shape[1]]


def read(rgb: np.ndarray) -> dict:
    x, cost, rate = flow(rgb)
    s = rate[path(cost)]                                                # rad of way round per width of cord
    way = np.concatenate([[0.0], np.cumsum(0.5 * (s[1:] + s[:-1]) * np.diff(x))])
    m = gaussian_filter1d(s, 0.15 / (x[1] - x[0]))
    z = np.nonzero(np.sign(m[:-1]) * np.sign(m[1:]) < 0)[0]
    return dict(x=x, rate=s, way=way, turns=x[z], at=way[z])


def photo() -> None:
    r = reader()
    r.SHOTS["r17"] = r.Shot("レシピ本 p.20 の 17（返し）", "r22-000.jpg", (985, 60, 1130, 1010), True, "recipe", "S", "recipe")
    r.SHOTS["t46"] = r.Shot("教科書 p.46 の頭（返し）", os.path.join(base.HOME, "photo", "t-046.jpg"), (1000, 735, 2790, 945), False, "textbook", "S", "figure")
    os.makedirs(os.path.join(base.HOME, "peek"), exist_ok=True)
    for w in ("rS", "r17", "t46"):
        st = r.photo(w)
        n = st.rgb.shape[1]
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).resize((int(n * 1.2), int(1.2 * st.rgb.shape[0])), 3).save(os.path.join(base.HOME, "peek", f"straight-{w}.png"))
        if w == "r17":                                                  # 天 to the right, for `peek.py`
            Image.fromarray(np.clip(st.rgb[::-1, ::-1], 0, 255).astype(np.uint8)).save(os.path.join(base.HOME, "peek", "_photo17.png"))
        if w == "t46":                                                  # its tassel, 天, is to the right on the page
            Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(base.HOME, "peek", "_photo46.png"))
        print(f"{r.SHOTS[w].title}: 幅 {st.width:.1f} px、長さは幅の {n / r.ROWS:.2f} 倍")
        got = read(st.rgb)
        if w == "rS":
            print(f"  色の周期 ÷ 幅 {r.period(st):.2f}（129 の読み方）")
        else:
            t = got["turns"]
            print("  返し目（幅の何倍の所か）: " + "、".join(f"{v:.2f}" for v in t) + "。間 ÷ 幅: " + "、".join(f"{v:.2f}" for v in np.diff(t)) + f"（1 工程 ÷ 幅 {2 * np.diff(t).mean():.2f}）")

if __name__ == "__main__":
    np.seterr(all="ignore")
    photo()
