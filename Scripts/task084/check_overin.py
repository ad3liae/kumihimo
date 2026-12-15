"""Task 084: checks of the two readings' first shapes (no solving; seconds).

    .build/task075/venv/bin/python Scripts/task084/check_overin.py

- "outside" built by this task's code equals Task 083's first shape bit for bit (kongo, every psi; maru-yotsu).
- "inside" keeps the angles and the procedure's crossings; only the distances from the axis change.
- In both, no two yarns' centres in a plane are nearer than D (the ends' ring is D apart: touching).
- Both crossing readers (Task 082's pair by pair, kongo only; Task 078's crossing by crossing) agree with each
  first shape read its own way and with none read the other way: they tell the two readings apart.
- The pairwise windings differ between the readings (they are different braids, not one drawn two ways).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overin as oi  # noqa: E402

ft, kg, br = oi.ft, oi.kg, oi.br


def nearest_pair(c: np.ndarray) -> float:
    """The least distance between two yarns' centres in one plane, over all planes. c: (k, planes, 2)."""
    d = np.linalg.norm(c[:, None, :, :] - c[None, :, :, :], axis=-1)
    k = len(c)
    d[np.arange(k), np.arange(k)] = np.inf
    return float(d.min())


def braids():
    for p in oi.PSIS_DEG:
        yield f"8S ψ = {p:g}°", oi.make("8S", 16.0), math.radians(p), oi.ft.sv2.START_MARGIN
    yield "丸四つ", oi.make("maru", oi.MARU_LAM), 0.0, None


def main() -> None:
    np.seterr(all="ignore")
    bad = 0

    def report(ok: bool, what: str, said: str) -> None:
        nonlocal bad
        bad += not ok
        print(f"{'OK ' if ok else 'NG '} {what}: {said}")

    for name, b, psi, margin in braids():
        t = ft.yarn_stations(b) if ft.is_kongo(b) else None
        old = oi._PLAN_OF_083(b, psi, t, margin)
        out = oi.plan_for("outside")(b, psi, t, margin)
        ins = oi.plan_for("inside")(b, psi, t, margin)
        same = (np.array_equal(old.rho, out.rho) and np.array_equal(old.psi, out.psi)
                and old.crossings == out.crossings and old.r_in == out.r_in and old.r_out == out.r_out)
        report(same, f"{name}: outside は 083 の初めの形とビットまで同じ",
               f"距離の差 最大 {np.abs(old.rho - out.rho).max():.1e} d_f")
        keep = np.array_equal(ins.psi, old.psi) and ins.crossings == old.crossings
        report(keep, f"{name}: inside は角と交差を変えない", f"交差 {len(ins.crossings)}")
        unit = b.unit
        for label, pl in (("outside", out), ("inside", ins)):
            c = br.plan_centres(pl)
            near = nearest_pair(c) / unit
            report(near >= 1.0 - 1e-9, f"{name}: {label} の初めの形で、糸の中心どうしが D 以上離れている",
                   f"最も近い {near:.3f} D、R0 {pl.r0 / unit:.3f} D、R_in {pl.r_in / unit:.3f} D、R_out {pl.r_out / unit:.3f} D")
        tt = out.stations
        for how, read in (("組ごとの順（082）", oi.crossing_orders), ("交差ごと（078）", oi.crossing_checks)):
            if read is oi.crossing_orders and not ft.is_kongo(b):
                continue            # Task 078's methods cross a pair at different levels: read crossing by crossing
            own = [read(tt, pl.psi, pl.rho, pl, r) for pl, r in ((out, "outside"), (ins, "inside"))]
            other = [read(tt, pl.psi, pl.rho, pl, r) for pl, r in ((out, "inside"), (ins, "outside"))]
            report(all(a == n for a, n in own) and all(a == 0 for a, _ in other),
                   f"{name}: 交差の読み{how}が、その読みの初めの形とだけ合う",
                   f"自分の読み {own[0][0]} / {own[0][1]}・{own[1][0]} / {own[1][1]}、逆の読み {other[0][0]}・{other[1][0]}")
        w = br.windings(br.plan_centres(ins)) - br.windings(br.plan_centres(out))
        off = ~np.eye(len(w), dtype=bool)
        report(np.abs(w[off]).max() > 0.5, f"{name}: 二つの読みは別の組み（組ごとの絡みが違う）",
               f"絡みの差 {np.count_nonzero(np.abs(w[off]) > 0.5) // 2} 組、最大 {np.abs(w[off]).max():.2f} 回")
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    main()
