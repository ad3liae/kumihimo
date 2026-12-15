"""Task 076: self-check of the crossing (crossing.py). numpy and scipy.

    python3 Scripts/task076/check.py          # exit status 0 when every check passes (~1 min)

  1. The end nodes are Task 075's round end (A) and its half-turned image (B), where they
     were put, for every solve below.
  2. No two capsules of different filaments overlap by more than the target (1e-3 d_f).
     For N = 10, theta = 90, h = 0 this is also counted over every pair, without the KD tree.
  3. h >= D (they do not touch): both threads straight, every section the same as the end,
     and A's nodes are Task 075's round thread's nodes (moved down by h/2); B's are their
     half-turned image.
  4. N = 1, theta = 90, h = 0: B is A turned half way round the bisector (x <-> y, z -> -z);
     the centre lines at the crossing are d_f apart, give or take the corner of a chain of
     capsules (it falls as the node spacing s falls); the sum of lengths is a little longer
     than the bent line 2 * 2 * sqrt((L/2)^2 + (d_f/2)^2), never shorter.
  5. N = 10, theta = 90 (and 60), h = 0: B is A turned half way round, within 1e-5 d_f.
  6. Tightening the overlap to 1e-5 d_f moves W/T at the crossing by less than 0.005 and
     the sum of lengths by less than 1e-4 of itself (the solve has settled in the shape).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crossing as cr  # noqa: E402
b = cr.b

failures: list[str] = []
lines: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def say(msg: str) -> None:
    lines.append(msg)
    print(msg, flush=True)


def check_ends(c: cr.Crossing, label: str) -> None:
    s = c.setup
    d = s.gauge.diameter
    a_end = b.cross_section(s.gauge.filaments, None, d).centres
    expected = {"A": a_end, "B": a_end * np.array([1.0, -1.0])}
    for th in c.threads:
        if np.abs(th.end_centres - expected[th.name]).max() > 1e-12:
            fail(f"{label} {th.name}: end section is not the round end")
        nodes = th.nodes()
        for col, t in ((0, th.stations[0]), (-1, th.stations[-1])):
            want = (t * th.axis[None, :] + th.end_centres[:, :1] * th.across[None, :]
                    + (th.end_height + th.end_centres[:, 1:]) * cr.ZUP[None, :])
            moved = float(np.abs(nodes[:, col] - want).max())
            if moved > 1e-12 * max(1.0, s.length):
                fail(f"{label} {th.name}: an end node moved by {moved / d:.2e} d_f")


def check_overlap(c: cr.Crossing, label: str) -> None:
    d = c.setup.gauge.diameter
    pen = c.report.max_penetration / d
    if pen > cr.PENETRATION_TARGET:
        fail(f"{label}: largest overlap {pen:.2e} d_f > {cr.PENETRATION_TARGET:g}")


def brute_closest(c: cr.Crossing) -> float:
    """Least distance between capsule axes of different filaments, over every pair (in d_f)."""
    d = c.setup.gauge.diameter
    nodes = np.concatenate([th.nodes() for th in c.threads]) / d
    f, k1, _ = nodes.shape
    p0 = nodes[:, :-1].reshape(-1, 3)
    p1 = nodes[:, 1:].reshape(-1, 3)
    fil = np.repeat(np.arange(f), k1 - 1)
    best = math.inf
    for i in range(len(p0)):
        j = np.nonzero(fil > fil[i])[0]
        if not len(j):
            continue
        dist = cr.segment_distances(np.repeat(p0[i:i + 1], len(j), 0), np.repeat(p1[i:i + 1], len(j), 0),
                                    p0[j], p1[j])[0]
        best = min(best, float(dist.min()))
    return best


def check_symmetry(c: cr.Crossing, label: str, tol: float) -> float:
    d = c.setup.gauge.diameter
    dev = float(np.abs(cr.half_turn(c.a.nodes(), c.setup.angle) - c.b.nodes()).max()) / d
    if dev > tol:
        fail(f"{label}: B is not A turned half way round (off by {dev:.2e} d_f > {tol:g})")
    return dev


def main() -> int:
    target = cr.PENETRATION_TARGET

    # 3. not touching: straight, every section the end's, nodes of Task 075's round thread
    for h in (1.0, 1.5):
        c = cr.solve(cr.make_setup(10, 90.0, h))
        s = c.setup
        d = s.gauge.diameter
        label = f"N=10 θ=90 h={h}D"
        check_ends(c, label)
        check_overlap(c, label)
        ref = b.build_thread(s.gauge, spacing=s.spacing, length=s.length)
        ref_nodes = np.stack([ch.nodes for ch in ref.filaments]) - np.array([0.0, 0.0, s.push / 2.0])
        off_a = float(np.abs(c.a.nodes() - ref_nodes).max()) / d
        off_b = float(np.abs(c.b.nodes() - cr.half_turn(ref_nodes, s.angle)).max()) / d
        sec_off = 0.0
        for th in c.threads:
            for t in np.linspace(th.stations[0], th.stations[-1], 41):
                sec = cr.section_at(th, t)
                sec_off = max(sec_off, float(np.abs(sec.centres[:, 0] - th.end_centres[:, 0]).max()),
                              float(np.abs(sec.centres[:, 1] - th.end_height - th.end_centres[:, 1]).max()))
        if max(off_a, off_b) > 1e-12 or sec_off > 1e-12:
            fail(f"{label}: not straight (nodes off Task 075's by {max(off_a, off_b):.1e} d_f, "
                 f"sections off the end by {sec_off / d:.1e} d_f)")
        say(f"[3] {label}: まっすぐ。075 の丸の糸との節点の差 A {off_a:.1e}・B {off_b:.1e} d_f、"
            f"断面と端の差 {sec_off / d:.1e} d_f、解いた回数 {c.report.rounds}")

    # 4. N = 1
    c1 = cr.solve(cr.make_setup(1, 90.0, 0.0))
    s = c1.setup
    d = s.gauge.diameter
    label = "N=1 θ=90 h=0"
    check_ends(c1, label)
    check_overlap(c1, label)
    dev = check_symmetry(c1, label, 1e-9)
    gaps = []
    for sp in (1.0, 0.5, 0.25):
        cs = c1 if sp == 1.0 else cr.solve(cr.make_setup(1, 90.0, 0.0, spacing_in_df=sp))
        check_overlap(cs, f"{label} s={sp}")
        gaps.append((cr.section_at(cs.b, 0.0).centre[1] - cr.section_at(cs.a, 0.0).centre[1]) / d)
    bent = 2 * 2 * math.sqrt((s.length / 2) ** 2 + (d / 2) ** 2) / d
    total = c1.report.total_length / d
    if not (1.0 - target <= gaps[0] <= 1.02):
        fail(f"{label}: centre lines {gaps[0]:.5f} d_f apart at the crossing")
    if not all(gaps[i + 1] < gaps[i] for i in range(len(gaps) - 1)):
        fail(f"{label}: the gap does not fall toward d_f as s falls: {gaps}")
    if not (bent <= total <= bent * (1 + 1e-3)):
        fail(f"{label}: sum of lengths {total:.6f} vs the bent line {bent:.6f} d_f")
    say(f"[4] {label}: 対称のずれ {dev:.1e} d_f、交差の中心の中心線の高さの差 "
        + "・".join(f"{g:.4f}" for g in gaps) + " d_f（s = 1・0.5・0.25 d_f）、"
        f"Σℓ {total:.5f} d_f、折れ線 {bent:.5f} d_f（+{(total / bent - 1):.1e}）、"
        f"めり込み {c1.report.max_penetration / d:.1e} d_f")

    # 1, 2, 5. N = 10, h = 0
    base = None
    for angle in (90.0, 60.0):
        c = cr.solve(cr.make_setup(10, angle, 0.0))
        d = c.setup.gauge.diameter
        label = f"N=10 θ={angle:g} h=0"
        check_ends(c, label)
        check_overlap(c, label)
        dev = check_symmetry(c, label, 1e-5)
        say(f"[5] {label}: 対称のずれ {dev:.1e} d_f、最大めり込み {c.report.max_penetration / d:.1e} d_f、"
            f"{c.report.rounds} 回・{c.report.seconds:.1f} 秒")
        if angle == 90.0:
            base = c
    d = base.setup.gauge.diameter
    brute = brute_closest(base)
    if abs(brute - base.report.closest / d) > 1e-12:
        fail(f"N=10 θ=90 h=0: KD tree's closest {base.report.closest / d:.9f} vs every pair {brute:.9f}")
    say(f"[2] N=10 θ=90 h=0: すべての組で数え直した最短距離 {brute:.9f} d_f（KD 木と一致）")

    # 6. tightening does not move the shape
    tight = cr.solve(base.setup, options=dict(target=1e-5, max_rounds=40))
    d = base.setup.gauge.diameter
    r0, r1 = cr.section_at(base.a, 0.0).ratio, cr.section_at(tight.a, 0.0).ratio
    l0, l1 = base.report.total_length, tight.report.total_length
    check_overlap(tight, "tight")
    if abs(r1 - r0) > 0.005 or abs(l1 - l0) > 1e-4 * l0:
        fail(f"tightening moved the shape: W/T {r0:.4f} -> {r1:.4f}, Σℓ {l0 / d:.4f} -> {l1 / d:.4f} d_f")
    say(f"[6] めり込みを {base.report.max_penetration / d:.1e} → {tight.report.max_penetration / d:.1e} d_f "
        f"に締めると: W/T {r0:.4f} → {r1:.4f}、Σℓ {l0 / d:.4f} → {l1 / d:.4f} d_f"
        f"（{(l1 - l0) / l0:+.1e}）、{tight.report.rounds} 回・{tight.report.seconds:.1f} 秒")

    say("[1] どの解でも端の節点は最密円充填（A）とその半回転（B）のまま動いていない" if not any(
        "end" in f for f in failures) else "[1] 端の節点が動いた")
    if failures:
        print(f"失敗 {len(failures)} 件:")
        for f in failures:
            print("  " + f)
        return 1
    print("すべて通った")
    return 0


if __name__ == "__main__":
    sys.exit(main())
