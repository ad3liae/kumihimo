"""Task 096's checks that do not need a person to look.

    .build/task075/venv/bin/python Scripts/task096/check.py kernel     # the C kernel against Task 095's numpy, Task 093's relief, the gradient
    .build/task075/venv/bin/python Scripts/task096/check.py shapes     # `eyes.narrowing` on regions whose answer is known
    .build/task075/venv/bin/python Scripts/task096/check.py solves     # every solve: the overlap found another way (Task 095's brute.py), the
                                                                       # windings against the laid shape
"""
from __future__ import annotations

import glob
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eyes as ey  # noqa: E402

bu, fa, fr = ey.bu, ey.fa, ey.fr
import brute  # noqa: E402


def kernel() -> None:
    rng = np.random.default_rng(0)
    for name in ("maru2.4", "yatsu2.75", "hira2.5"):
        sh, _ = fr.load(os.path.join(bu.RUNS095, f"{name}.npz"))
        a, b = fa.Free095(sh, threads=4), fa.Fast(sh, threads=4)
        for p in (a, b):
            p.mu = 2560.0
        v = a.start() + rng.normal(0.0, 0.02, len(a.start()))
        for turn in range(2):
            (x, gx), (y, gy) = a.fun(v), b.fun(v)
            print(f"{name} {'after an update' if turn else 'fresh'}: value apart {abs(x - y):.1e} of {x:.1f}, gradient {np.abs(gx - gy).max() / np.abs(gx).max():.1e}, "
                  f"nearest {abs(a.near - b.near):.1e}, overlap {abs(a.overlap(v) - b.overlap(v)):.1e}", end="")
            a.update(v)
            b.update(v)
            print(f", multipliers {np.abs(a.pair_lam - b.pair_lam).max():.1e}" if len(a.pair_i) == len(b.pair_i) else ", THE PAIRS KEPT DIFFER")
        # the gradient against differences of the value
        d = rng.normal(size=len(v))
        d /= np.linalg.norm(d)
        h = 1e-5
        print(f"  gradient along a random line {b.fun(v)[1] @ d:.8f}, by differences {(b.fun(v + h * d)[0] - b.fun(v - h * d)[0]) / (2 * h):.8f}")
        t = time.perf_counter()
        wa = fa._windings095(sh, 0.3 * sh.L)
        t1 = time.perf_counter()
        wb = fa.windings(sh, 0.3 * sh.L)
        print(f"  windings apart {max(float(np.abs(p - q).max()) for p, q in zip(wa, wb)):.1e} ({t1 - t:.1f} s, {time.perf_counter() - t1:.2f} s)", flush=True)
    sys.path.insert(5, os.path.join(fa._SCRIPTS, "task093"))
    import report_stiff as rs
    rs.CELL = 0.1
    sh, _ = fr.load(os.path.join(bu.RUNS095, "yatsu2.75.npz"))
    q = ey.seen(ey.sp.lines(sh, 3, 0.2), 30.0)
    a, b = rs.relief(q, 1, sh.L, 2 * sh.L), fa.relief(q, 1, sh.L, 2 * sh.L, 0.1)
    in_both = np.isfinite(a[2]) & np.isfinite(b[2])
    print(f"relief: heights apart {np.abs(a[2] - b[2])[in_both].max():.1e}, another silk in front on {(a[3] != b[3]).mean():.1%}")


def shapes() -> None:
    """Regions 0.9 x 0.3 of the braid's width, upright and leaning 30 deg, through `narrowing` with its opening."""
    c = ey.CELL
    g = np.arange(-0.8, 0.8, c)
    x, y = np.meshgrid(g, g, indexing="ij")
    print("| 形 | 端 ÷ 真ん中（答え） | 測った値 0° / 30° | 一番広い所 | 長さ / 幅（答え 0.9 / 0.3） |\n|---|---|---|---|---|")
    for name, want, f in (("長方形", 1.0, lambda u, v: (np.abs(u) < 0.45) & (np.abs(v) < 0.15)),
                          ("楕円", math.sqrt(1 - 0.8 ** 2), lambda u, v: (u / 0.45) ** 2 + (v / 0.15) ** 2 < 1),
                          ("ひし形", 0.2, lambda u, v: np.abs(u) / 0.45 + np.abs(v) / 0.15 < 1),
                          ("両端が半分の台形 2 つ", 0.6, lambda u, v: (np.abs(u) < 0.45) & (np.abs(v) < 0.15 * (1 - 0.5 * np.abs(u) / 0.45)))):
        got = []
        for deg in (0.0, 30.0):
            a = math.radians(deg)
            got.append(ey.narrowing(f(math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y), c))
        print(f"| {name} | {want:.2f} | " + " / ".join(f"{n.ends:.2f}" for n in got) + " | " + " / ".join(f"{n.widest:.2f}" for n in got)
              + " | " + "、".join(f"{n.length:.2f} / {n.width:.2f}" for n in got) + " |")


def solves() -> None:
    print("| 解き | 一番近い絹糸どうし（d_f、別の作り） | 1.002 より近い点の組 | 束の中・外とも、敷いた形と巻き方の違う絹糸の組 |\n|---|---|---|---|")
    for path in sorted(glob.glob(os.path.join(fa.BUILD, "runs", "*.npz"))):
        sh, g = fr.load(path)
        near, many = brute.least(sh)
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        t = fr.twist(sh, first)
        print(f"| {os.path.basename(path)[:-4]}（{g['done']}） | {near:.4f} | {many} | {t[1]}（{t[0]:.2f}） |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    dict(kernel=kernel, shapes=shapes, solves=solves)[sys.argv[1] if len(sys.argv) > 1 else "shapes"]()
