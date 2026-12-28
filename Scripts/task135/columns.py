"""Task 135: is the 丸唐組 cord of the recipe book's p.21 round? Where the borders between its columns lie across the width, read on 19 a, whose columns keep their colours (yellow, green, by turns).

    TASK135=maru .build/task075/venv/bin/python Scripts/task135/columns.py [NAME ...]       # the photo, and these solves (a path without .npz for the other start's) drawn in the same colouring from every side

Eight columns run down the cord. On a round one with eight alike the borders are 45 deg apart: seen from anywhere, three in a row lie at sin(t - 45), sin t, sin(t + 45) of the half width. The best t and
what is left over is said for the photo, and beside it the solve's own borders, from the side whose are nearest the photo's.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base
import peek as pk
import read_photos as pc

one, fr = base.one, base.fr


def borders(rgb: np.ndarray) -> list[float]:
    """Where, over the width from -1 to 1, the colour of a lengthwise line goes from yellow to green or back: the mean green less red of the line, against the middle of its two levels."""
    v = np.asarray(rgb, float)
    v = v / max(v.max(), 1.0)
    tone = np.median((v[..., 1] - v[..., 0]) / np.maximum(v.max(axis=-1), 0.05), axis=1)
    tone = np.convolve(np.pad(tone, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    n = len(tone)
    lo, hi = np.quantile(tone[n // 10:-n // 10], (0.1, 0.9))
    s = tone - 0.5 * (lo + hi)
    k = np.flatnonzero((s[:-1] < 0) != (s[1:] < 0))
    return [float((i + s[i] / (s[i] - s[i + 1]) + 0.5) / n * 2.0 - 1.0) for i in k]


def round_fit(at: list[float]) -> tuple[float, float]:
    """(t, deg, of the circle's border nearest the middle; the rms left over, of the half width) for the borders `at`."""
    best = (0.0, 9.0)
    for t in np.arange(-22.5, 22.5, 0.25):
        want = np.sin(np.radians([a for a in t + 45.0 * np.arange(-2, 3) if abs(a) < 80.0]))
        off = float(np.sqrt(np.mean([np.min(np.abs(want - x)) ** 2 for x in at])))
        if off < best[1]:
            best = (float(t), off)
    return best


def _of(job: tuple[str, float]) -> tuple[float, list[float]]:
    np.seterr(all="ignore")
    nm, deg = job
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    return deg, borders(pc.picture(sh, g, "a", deg, 24.0).rgb)


if __name__ == "__main__":
    if base.ORDER != "maru":
        raise SystemExit("TASK135=maru")
    st = pc.photo("a")
    seen = borders(st.rgb)
    n = st.rgb.shape[1]
    halves = [borders(st.rgb[:, a:b]) for a, b in ((0, n // 2), (n // 2, n))]
    t, off = round_fit(seen)
    said = lambda v: "・".join(f"{x:+.2f}" for x in v)  # noqa: E731
    print(f"写真 19 a: 境目 {said(seen)}（前半 {said(halves[0])}、後半 {said(halves[1])}）。同じ8列の丸い紐なら {t:+.1f}° で、残り {off:.3f}")
    with ProcessPoolExecutor(4) as pool:
        for nm in sys.argv[1:]:
            sh, _ = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            b = pk.broad(sh)
            got = list(pool.map(_of, [(nm, b + d) for d in range(0, 360, 30)]))
            print(f"\n{os.path.basename(nm)}（広い面が {b:.0f}°）")
            for deg, at in got:
                miss = float(np.sqrt(np.mean([min((abs(x - y) for y in at), default=2.0) ** 2 for x in seen])))
                print(f"  広い面から {deg - b:4.0f}°: {said(at)}　写真との差 {miss:.3f}")
