"""Task 095: how far apart two solved shapes are, silk by silk.

    .build/task075/venv/bin/python Scripts/task095/agree.py

Each point (every 0.1 d_f) of a silk of the one, in the middle of three sections, to the nearest point of the same silk of
the other, after the turn about the axis and the shift along it that bring them nearest (neither changes the braid).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free as fr  # noqa: E402
import shapes as sp  # noqa: E402

PAIRS = [("yatsu3", "yatsu3k64"), ("yatsu3", "yatsu3_s35"), ("面 yatsu3", "面 yatsu3k64"), ("面 yatsu3", "yatsu3"),
         ("yatsu2.75", "yatsu2.75k64"), ("yatsu2.75", "yatsu2.75_s35"), ("面 yatsu2.75", "面 yatsu2.75k64"), ("面 yatsu2.75", "yatsu2.75"),
         ("面 yatsu4", "yatsu4"), ("yatsu4", "yatsu4_s35"), ("面 maru2.4", "maru2.4"), ("maru2.4", "maru2.4_s35"),
         ("面 hira2.5", "hira2.5"), ("hira2.5", "hira2.5_s35")]


def shape(name: str) -> fr.Shape:
    return sp.plane_shape(name[2:])[0] if name.startswith("面 ") else fr.load(os.path.join(sp.RUNS, name + ".npz"))[0]


def apart(a: fr.Shape, b: fr.Shape) -> tuple[float, float, np.ndarray]:
    """(the turn, rad; the shift, d_f; every point's distance)"""
    mine = [p[(p[:, 0] > a.L) & (p[:, 0] < 2 * a.L)] for p in sp.lines(a, 3, 0.1)]
    trees = [cKDTree(p) for p in sp.lines(b, 3, 0.1)]

    def away(v: np.ndarray) -> np.ndarray:
        c, s = math.cos(v[0]), math.sin(v[0])
        return np.concatenate([t.query(np.stack([p[:, 0] + v[1], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]], axis=1))[0]
                               for p, t in zip(mine, trees)])

    best = min((minimize(lambda v: float((away(v) ** 2).mean()), [first, 0.0], method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-7))
                for first in (-0.1, 0.0, 0.1)), key=lambda r: r.fun)
    return float(best.x[0]), float(best.x[1]), away(best.x)


def main() -> None:
    print("| 形 | 比べる形 | 回した角 | ずらした量（d_f） | 同じ絹糸どうしの離れ 中央値 / 95% / 最大（d_f） |\n|---|---|---|---|---|")
    for one, two in PAIRS:
        if not all(n.startswith("面 ") or os.path.exists(os.path.join(sp.RUNS, n + ".npz")) for n in (one, two)):
            continue
        turn, shift, e = apart(shape(one), shape(two))
        print(f"| {one} | {two} | {math.degrees(turn):+.2f}° | {shift:+.3f} | {np.median(e):.3f} / {np.percentile(e, 95):.3f} / {e.max():.3f} |", flush=True)


if __name__ == "__main__":
    main()
