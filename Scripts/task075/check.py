"""Task 075: self-check of the shape module (bundle.py). numpy only.

    python3 Scripts/task075/check.py          # exit status 0 when every check passes

For every N in 1..30 and every row count m = 1..m_max (hexagonal rows, and at m_max also
the circle packing):
  - there are N filaments;
  - no two overlap (centre distance >= d_f);
  - each one touches another (centre distance <= d_f (1 + CONTACT_TOLERANCE)), and the
    contacts join all N into one bundle;
  - hexagonal rows: the counts add up to N, the middle row is the longest and they fall off
    toward the top and bottom, rows are sqrt(3)/2 d_f apart and shifted half a pitch;
    m = 1 is a ribbon (W = N d_f, T = d_f);
  - W/T moves toward 1 as m grows;
  - circle packing: the circles stay inside the container of Packomania's ratio.
For the threads built from the gauge table: N chains, every chain straight along x from
-L/2 to +L/2 with evenly spaced capsules, capsule radius d_f/2.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundle as b  # noqa: E402

failures: list[str] = []
counts = {"sections": 0, "threads": 0}


def fail(msg: str) -> None:
    failures.append(msg)


def connected(adj: np.ndarray) -> bool:
    n = len(adj)
    seen = {0}
    todo = [0]
    while todo:
        i = todo.pop()
        for j in np.nonzero(adj[i])[0]:
            if j not in seen:
                seen.add(int(j))
                todo.append(int(j))
    return len(seen) == n


def check_section(c: b.CrossSection, n: int, label: str) -> None:
    counts["sections"] += 1
    d = c.diameter
    p = c.centres
    if len(p) != n:
        fail(f"{label}: {len(p)} filaments, not {n}")
        return
    if n == 1:
        return
    dist = np.linalg.norm(p[:, None] - p[None], axis=-1)
    np.fill_diagonal(dist, np.inf)
    if dist.min() < d * (1 - 1e-9):
        fail(f"{label}: overlap, closest centres {dist.min() / d:.9f} d_f")
    touch = dist <= d * (1 + b.CONTACT_TOLERANCE)
    loose = np.nonzero(~touch.any(axis=1))[0]
    if len(loose):
        fail(f"{label}: filaments {loose.tolist()} touch nothing")
    elif not connected(touch):
        fail(f"{label}: contacts do not join all {n} filaments")


def check_hex(c: b.CrossSection, n: int, m: int, label: str) -> None:
    d = c.diameter
    rc = c.row_counts
    if sum(rc) != n or len(rc) != m:
        fail(f"{label}: row counts {rc}")
    top = max(rc)
    peak = [j for j, k in enumerate(rc) if k == top]
    middle = (m - 1) / 2
    if min(abs(j - middle) for j in peak) > 0.5 + 1e-9:
        fail(f"{label}: longest row is not in the middle {rc}")
    lo, hi = min(peak), max(peak)
    if any(rc[j] > rc[j + 1] for j in range(lo)) or any(rc[j] < rc[j + 1] for j in range(hi, m - 1)):
        fail(f"{label}: counts do not fall off from the middle {rc}")
    zs = np.unique(np.round(c.centres[:, 1] / d, 9))
    if len(zs) != m or (m > 1 and np.abs(np.diff(zs) - b.ROW_PITCH).max() > 1e-9):
        fail(f"{label}: rows not sqrt(3)/2 d_f apart")
    for j in range(m - 1):
        a = c.centres[np.isclose(c.centres[:, 1] / d, zs[j]), 0] / d
        bb = c.centres[np.isclose(c.centres[:, 1] / d, zs[j + 1]), 0] / d
        shift = (bb[0] - a[0]) % 1.0
        if abs(shift - 0.5) > 1e-9:
            fail(f"{label}: rows {j} and {j + 1} not shifted half a pitch ({shift:.6f})")
    if m == 1 and (abs(c.width - n * d) > 1e-9 or abs(c.thickness - d) > 1e-9):
        fail(f"{label}: ribbon is {c.width / d} x {c.thickness / d} d_f")


def check_packing(c: b.CrossSection, n: int, label: str) -> None:
    kp = b.known_packing(n)
    if kp is None:
        fail(f"{label}: no packing in the table")
        return
    if abs(kp.ratio - kp.known_ratio) > 1e-5 * kp.known_ratio:
        fail(f"{label}: ratio {kp.ratio} vs Packomania {kp.known_ratio}")
    d = c.diameter
    centre = np.array(c.enclosing_centre)
    reach = np.linalg.norm(c.centres - centre, axis=1).max() + d / 2
    if reach > c.enclosing_diameter / 2 * (1 + 1e-9):
        fail(f"{label}: a circle sticks out of the container ({reach / d:.6f} d_f)")


def check_sections(d: float) -> list[str]:
    rows_seen = []
    for n in range(b.FILAMENT_RANGE[0], b.FILAMENT_RANGE[1] + 1):
        top = b.max_rows(n)
        ratios = []
        for m in range(1, top + 1):
            label = f"N={n} m={m} d={d}"
            c = b.cross_section(n, m, d, round_at_max=False)
            check_section(c, n, label + " hex")
            check_hex(c, n, m, label + " hex")
            ratios.append(c.width / c.thickness)
            if m == top:
                cp = b.cross_section(n, m, d, round_at_max=True)
                if cp.layout != b.CIRCLE_PACKING:
                    fail(f"{label}: m_max did not switch to the circle packing")
                else:
                    check_section(cp, n, label + " packing")
                    check_packing(cp, n, label + " packing")
                    if "遊び" in cp.note:
                        rows_seen.append(f"N={n}: {cp.note.split('、')[-1]}")
        offs = [abs(math.log(r)) for r in ratios]
        # W/T must move toward 1 as m grows. At m_max the rows may overshoot to a little
        # taller than wide; m_max is where |log W/T| is least, so that is still closer.
        if any(offs[i + 1] > offs[i] + 1e-12 for i in range(len(offs) - 1)):
            fail(f"N={n}: W/T does not move toward 1 with m: {[round(r, 3) for r in ratios]}")
        if top < n and len(ratios) and ratios[-1] > 1:
            w, t = b._extent(b.hex_rows(n, top + 1), 1.0)
            if abs(math.log(w / t)) < offs[-1]:
                fail(f"N={n}: m_max + 1 would be rounder")
    return rows_seen


def check_threads() -> None:
    gauges = list(b.GAUGES) + [b.gauge_for(n) for n in (1, 2, 7, 13, 29)]
    for g in gauges:
        top = b.max_rows(g.filaments)
        for m in sorted({1, top}):
            for s in (None, 0.5 * g.diameter, 2.5 * g.diameter):
                t = b.build_thread(g, rows=m, spacing=s)
                counts["threads"] += 1
                label = f"{g.name} m={m} s={s}"
                if len(t.filaments) != g.filaments:
                    fail(f"{label}: {len(t.filaments)} chains")
                for (y, z), ch in zip(t.section.centres, t.filaments):
                    nd = ch.nodes
                    if abs(nd[0, 0] + t.length / 2) > 1e-9 or abs(nd[-1, 0] - t.length / 2) > 1e-9:
                        fail(f"{label}: chain ends not at +-L/2")
                    if np.abs(nd[:, 1] - y).max() > 1e-12 or np.abs(nd[:, 2] - z).max() > 1e-12:
                        fail(f"{label}: chain not straight along x")
                    gaps = np.diff(ch.centres[:, 0])
                    if np.abs(gaps - t.spacing).max() > 1e-9:
                        fail(f"{label}: capsule centres not evenly spaced")
                    if abs(ch.radius - g.diameter / 2) > 1e-12:
                        fail(f"{label}: capsule radius {ch.radius}")
                if abs(t.spacing - t.requested_spacing) > t.requested_spacing / 2:
                    fail(f"{label}: spacing {t.spacing} far from {t.requested_spacing}")
    if b.DEFAULT_GAUGE.filaments != 10:
        fail("default gauge is not N = 10")


def main() -> int:
    rattlers = []
    for d in (1.0, b.DEFAULT_GAUGE.diameter):
        rattlers = check_sections(d)
    check_threads()
    print(f"断面 {counts['sections']} 個（N=1〜30、段数ごと、d_f=1 と既定ゲージ）、"
          f"糸 {counts['threads']} 本（ゲージ表＋α、m=1 と m_max、s 3通り）を確かめた")
    print("遊びを隣へ寄せた最密円充填: " + ("、".join(rattlers) if rattlers else "無し"))
    if failures:
        print(f"失敗 {len(failures)} 件:")
        for f in failures[:40]:
            print("  " + f)
        return 1
    print("すべて通った")
    return 0


if __name__ == "__main__":
    sys.exit(main())
