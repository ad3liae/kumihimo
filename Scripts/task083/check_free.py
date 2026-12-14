"""Task 083: checks of what this task adds (a few seconds; nothing is solved).

    .build/task075/venv/bin/python Scripts/task083/check_free.py

1. `frame_plan` at psi = 157.5 deg is Task 082's `kongo.plan` to the bit, and in every frame the right end is the
   left end turned by c psi, with the same crossings (who passes over whom, where, at what level).
2. `FreeTurn`'s gradient against central differences: the turn delta, and the nodes next to the right end, with
   contact multipliers and the held ends' conditions on (lambda = 16 D, where the ends' tubes touch).
3. `FreeTurn` with delta = 0 is Task 081's problem: the same value and the same gradient in the nodes.

The checks of the solves themselves are in table_free.py.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import freeturn as ft  # noqa: E402

kg, br, sv1 = ft.kg, ft.br, ft.sv1


def plan_checks() -> list[tuple[str, bool, str]]:
    out = []
    b = kg.make_braid(3, 4.0, kg.YATSU_KONGO_S)
    t = kg.yarn_stations(b)
    base = kg.plan(b, t)
    same = ft.frame_plan(b, math.radians(157.5), t)
    out.append(("ψ = 157.5° の初めの形は 082 の kongo.plan と同じ", bool(np.array_equal(same.psi, base.psi)),
                f"角の差 最大 {np.abs(same.psi - base.psi).max():.1e} rad"))
    for p in ft.PSIS_DEG:
        pl = ft.frame_plan(b, math.radians(p), t)
        turn = pl.psi[:, -1] - pl.psi[:, 0]
        want = b.cycles * math.radians(p)
        rel = (pl.psi[:, None, :] - pl.psi[None, :, :]) - (base.psi[:, None, :] - base.psi[None, :, :])
        out.append((f"ψ = {p:g}°: 右端は左端を c ψ = {math.degrees(want):g}° 回したもの、糸どうしの角は 082 と同じ",
                    bool(np.abs(turn - want).max() < 1e-12 and np.abs(rel).max() < 1e-12
                         and pl.crossings == base.crossings),
                    f"端の差 {np.abs(turn - want).max():.1e} rad、糸どうしの角の差 {np.abs(rel).max():.1e} rad、"
                    f"交差 {len(pl.crossings)} が同じ"))
    return out


def _numeric(prob, x, i, h=1e-6) -> float:
    xp, xm = x.copy(), x.copy()
    xp[i] += h
    xm[i] -= h
    return (prob.fun(xp)[0] - prob.fun(xm)[0]) / (2.0 * h)


def gradient_checks() -> list[tuple[str, bool, str]]:
    rng = np.random.default_rng(1)
    b = kg.make_braid(3, 16.0, kg.YATSU_KONGO_S)
    t = kg.yarn_stations(b)
    tube = ft.tube_of(b)
    first = br.plan_centres(ft.frame_plan(b, math.radians(45.0), t, ft.START_MARGIN)) / tube
    prob = ft.FreeTurn(t / tube, first)
    x = prob.initial() + 0.02 * rng.standard_normal(len(prob.initial()))
    x[-1] = 0.2 * prob.scale
    prob.mu = 30.0
    prob.root_lam = np.abs(rng.standard_normal(len(prob.root_lam))) * 5.0
    ij, _ = prob.overlaps(prob.positions(x))
    key = prob.key(ij)
    order = np.argsort(key)
    prob.lam_keys, prob.lam_vals = key[order], np.abs(rng.standard_normal(len(ij)))[order]
    _, g = prob.fun(x)
    k = prob.k
    idx = [len(x) - 1] + [(f * (k - 1) + (k - 2)) * 2 + c for f in range(3) for c in (0, 1)] \
        + list(rng.choice(len(x) - 1, 6, replace=False))
    rel = []
    for i in idx:
        num = _numeric(prob, x, i)
        rel.append(abs(g[i] - num) / max(1e-6, abs(num)))
    out = [("FreeTurn の勾配が差分と合う（回り δ・右端の隣の節点・ほか）", max(rel) < 1e-4,
            f"相対誤差 最大 {max(rel):.1e}（{len(idx)} 個。端の条件 {len(prob.root_f)}、うち右端 {int(prob.right_root.sum())}、"
            f"接触の乗数 {len(ij)}）")]
    base = sv1.Problem(t / tube, first)
    for q in (prob, base):
        q.mu = 30.0
        q.root_lam = prob.root_lam.copy()
        q.lam_keys, q.lam_vals = prob.lam_keys.copy(), prob.lam_vals.copy()
    y = x.copy()
    y[-1] = 0.0
    v1, g1 = prob.fun(y)
    v0, g0 = base.fun(y[:-1])
    out.append(("δ = 0 では 081 の問題と同じ値・同じ勾配", abs(v1 - v0) <= 1e-9 * abs(v0) and
                np.abs(g1[:-1] - g0).max() <= 1e-9 * np.abs(g0).max(),
                f"値の差 {abs(v1 - v0):.1e}、勾配の差 {np.abs(g1[:-1] - g0).max():.1e}"))
    return out


def main() -> None:
    np.seterr(all="ignore")
    bad = 0
    for name, ok, said in plan_checks() + gradient_checks():
        bad += not ok
        print(f"{'OK ' if ok else 'NG '} {name}: {said}")
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    main()
