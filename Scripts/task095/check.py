"""Task 095: the checks of `free.py` that need no solve.

    .build/task075/venv/bin/python Scripts/task095/check.py

1. The gradient against central differences, on each plane solve's shape with new nodes and a little noise.
2. The first shape (new nodes at equal distances): sum of lengths, overlap, windings against the plane solve's.
3. The windings find a silk taken through another, and do not mind a silk that turns back.
4. Putting the nodes back at equal distances a second time changes nothing.
"""
from __future__ import annotations

import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free as fr  # noqa: E402
import sources as so  # noqa: E402


def gradient(name: str, s_max: float = 0.5) -> None:
    pl = so.load(name)
    sh = fr.from_planes(pl.t, pl.yz, pl.psi, pl.src, s_max)
    rng = np.random.default_rng(0)
    prob = fr.Free(sh, s_max, threads=4)
    v = prob.start()
    noise = rng.normal(size=v.shape) * 0.01
    v = v + noise
    prob.update(v)                                   # multipliers too
    val, g = prob.fun(v)
    dirs = {}
    e = np.zeros_like(v)
    e[-1] = 1.0
    dirs["psi"] = e
    e = np.zeros_like(v)
    e[:-1].reshape(-1, 3)[prob.first] = rng.normal(size=(prob.f, 3))
    dirs["切り口の点"] = e
    e = np.zeros_like(v)
    e[:-1].reshape(-1, 3)[:, 0] = rng.normal(size=prob.n)
    dirs["x だけ"] = e
    for k in range(3):
        dirs[f"全体の乱数 {k + 1}"] = rng.normal(size=v.shape)
    out = []
    for nm, d in dirs.items():
        d = d / np.linalg.norm(d)
        best = math.inf
        for h in (1e-4, 3e-5, 1e-5, 3e-6, 1e-6):
            num = (prob.fun(v + h * d)[0] - prob.fun(v - h * d)[0]) / (2 * h)
            best = min(best, abs(num - float(g @ d)) / max(1.0, abs(num)))
        out.append(f"{nm} {best:.1e}")
    print(f"{name}: 勾配と中心差分の相対差: " + "、".join(out))


def first_shape(name: str) -> None:
    pl = so.load(name)
    poly = fr.from_chains([np.column_stack([pl.t, q]) for q in pl.yz], pl.src, pl.psi, float(pl.t[-1]))
    total = float(poly.lengths().sum())
    for s_max in (0.5, 0.35):
        sh = fr.from_planes(pl.t, pl.yz, pl.psi, pl.src, s_max)
        prob = fr.Free(sh, s_max, threads=4)
        v = prob.start()
        pen = prob.overlap(v)
        t0 = time.perf_counter()
        for _ in range(20):
            prob.fun(v)
        ms = (time.perf_counter() - t0) / 20 * 1e3
        tw = fr.twist(sh, poly)
        r = fr.resampled(sh, s_max)
        print(f"{name} s_max {s_max}: nodes {len(poly.p)} -> {len(sh.p)} ({sh.count.min()}-{sh.count.max()} a silk), sum {total:.3f} -> "
              f"{sh.lengths().sum():.3f}, overlap {pen:.3f}, wound otherwise {tw[1]} ({tw[0]:.1e}, {tw[2]}), pairs listed {len(prob.near_list['i'])}, "
              f"{ms:.1f} ms a call; respaced again: sum {r.shape.lengths().sum() - sh.lengths().sum():+.3f}, moved {r.moved:.3f}, slid {r.slid:.3f}")


def passing() -> None:
    """A straight silk a, and one beside it: left alone (0 turns), taken round a once (it has to go through a to get there:
    1), turning back along the axis without going round (0), and turning back with a inside its S (1)."""
    n, L = 60, 10.0
    x = np.linspace(0.0, L, n + 1)
    a = np.column_stack([x, np.zeros(n + 1), np.zeros(n + 1)])
    b = np.column_stack([x, np.ones(n + 1), np.zeros(n + 1)])
    turn = 2 * math.pi * np.clip((x - 2.0) / 6.0, 0.0, 1.0)
    bump = np.exp(-((x - 5.0) / 1.2) ** 2)
    back = np.where(True, x - 4.0 * np.sin(2 * math.pi * x / L) * -bump, x)
    once = np.column_stack([x, np.cos(turn), np.sin(turn)])
    plain = np.column_stack([back, np.ones(n + 1), np.zeros(n + 1)])
    hooked = np.column_stack([back, np.cos(turn), np.sin(turn)])
    src = np.arange(2)
    sh = lambda q: fr.from_chains([a, q], src, 0.0, L)                                          # noqa: E731
    for nm, q, want in (("そのまま", b, 0), ("1 回まわした形", once, 1), ("軸を逆に戻るだけの形", plain, 0),
                        ("逆に戻りながら 1 回まわした形", hooked, 1)):
        big, pairs, at = fr.twist(sh(q), sh(b))
        ok = pairs == want and abs(big - want) < 1e-9
        print(f"通り抜けの検査 {'OK' if ok else 'NG'}: {nm}（逆に戻る線分 {int((np.diff(q[:, 0]) < 0).sum())}）: {big:.6f} 回（正しい値 {want}）")
        assert ok


if __name__ == "__main__":
    np.seterr(all="ignore")
    passing()
    for nm in sys.argv[1:] or ("yatsu4", "yatsu3", "yatsu2.75", "maru2.4", "hira2.5"):
        gradient(nm)
        first_shape(nm)
