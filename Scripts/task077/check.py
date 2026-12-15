"""Task 077: self-check of the two-ply yarn (yarn.py). numpy and scipy.

    python3 Scripts/task077/check.py          # exit status 0 when every check passes (~3 min)

Every solve here is made afresh (not read from .build/task077/cache).

  1. The end nodes are where they were put, for every solve below: at x = -L/2 P's and
     Q's round ends side by side (Task 075's packing, the circles touching on the x axis),
     at x = +L/2 the same turned by 2 pi T about the x axis.
  2. No two capsules of different filaments overlap by more than the target (1e-3 d_f).
     For N = 10, T = 1 this is also counted over every pair, without the KD tree.
  3. T = 0: both bundles straight, every section the same as the end, and the nodes are
     those of two of Task 075's round threads side by side.
  4. N = 10, T = 1 and T = 0.5: Q is P turned half way round the x axis (y -> -y,
     z -> -z), within 1e-5 d_f.
  5. N = 1, T = 1: the centre lines are a double helix of radius d_f/2, give or take the
     corners of a chain of capsules (it falls as the capsules get shorter): over the middle
     half, the distance from the x axis is within 2 % of d_f/2 and varies by less than 1 %.
  6. Nothing passed through anything while it was solved: every pair of filaments turns
     about each other exactly T times end to end (yarn.pair_windings), and P's centroid
     turns T times about the x axis; T > 0 winds a right-handed helix (Z).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yarn as y  # noqa: E402

cr = y.cr
b = y.b
failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)
    print("  失敗: " + msg, flush=True)


def say(msg: str) -> None:
    print(msg, flush=True)


def check_ends(yarn: y.Yarn, label: str) -> None:
    s = yarn.setup
    d = s.gauge.diameter
    left_p, left_q = y.left_ends(s.gauge.filaments)
    twist = 2.0 * math.pi * s.turns
    for bd, left in zip(yarn.bundles, (left_p, left_q)):
        nodes = bd.nodes() / d
        for col, x, want in ((0, -s.length / 2, left), (-1, s.length / 2, y.turn(left, twist))):
            moved = max(float(np.abs(nodes[:, col, 1:] - want).max()),
                        float(np.abs(nodes[:, col, 0] - x / d).max()))
            if moved > 1e-12 * max(1.0, s.length / d):
                fail(f"{label} {bd.name}: an end node is {moved:.2e} d_f from where it was put")


def check_overlap(yarn: y.Yarn, label: str) -> None:
    d = yarn.setup.gauge.diameter
    pen = yarn.report.max_penetration / d
    if pen > y.PENETRATION_TARGET:
        fail(f"{label}: largest overlap {pen:.2e} d_f > {y.PENETRATION_TARGET:g}")


def check_windings(yarn: y.Yarn, label: str) -> float:
    s = yarn.setup
    off = float(np.abs(y.pair_windings(yarn) - s.turns).max())
    m = y.measure(yarn)
    if off > 1e-6:
        fail(f"{label}: a pair of filaments turns {off:.3f} turns away from T")
    if abs(m.turns_wound - s.turns) > 1e-6:
        fail(f"{label}: P's centroid turns {m.turns_wound:.4f}, not T")
    if s.turns > 0 and m.hand != "Z":
        fail(f"{label}: T > 0 wound {m.hand}, not Z")
    return off


def brute_closest(yarn: y.Yarn) -> float:
    """Least distance between capsule axes of different filaments, over every pair (in d_f)."""
    d = yarn.setup.gauge.diameter
    nodes = np.concatenate([bd.nodes() for bd in yarn.bundles]) / d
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


def check_symmetry(yarn: y.Yarn, label: str, tol: float) -> float:
    d = yarn.setup.gauge.diameter
    p, q = yarn.p.nodes(), yarn.q.nodes()
    dev = float(np.abs(p * np.array([1.0, -1.0, -1.0]) - q).max()) / d
    if dev > tol:
        fail(f"{label}: Q is not P turned half way round the x axis (off by {dev:.2e} d_f > {tol:g})")
    return dev


def common(yarn: y.Yarn, label: str) -> None:
    check_ends(yarn, label)
    check_overlap(yarn, label)
    check_windings(yarn, label)


def main() -> int:
    fresh = dict(cache=None)

    # 3. T = 0
    yarn = y.load_or_solve(y.make_setup(10, 0.0), **fresh)
    s = yarn.setup
    d = s.gauge.diameter
    label = "N=10 T=0"
    common(yarn, label)
    ref = b.build_thread(s.gauge, spacing=s.spacing, length=s.length)
    sec = b.cross_section(s.gauge.filaments, None, d)
    shift = -np.array(sec.enclosing_centre) + np.array([-s.round_diameter / 2.0, 0.0])
    ref_p = np.stack([ch.nodes for ch in ref.filaments]) + np.concatenate([[0.0], shift])
    ref_q = ref_p * np.array([1.0, -1.0, -1.0])
    off = max(float(np.abs(yarn.p.nodes() - ref_p).max()), float(np.abs(yarn.q.nodes() - ref_q).max())) / d
    sec_off = 0.0
    for bd in yarn.bundles:
        for x in np.linspace(-s.length / 2, s.length / 2, 41):
            sec_off = max(sec_off, float(np.abs(y.plane_cut(bd, x) - bd.left).max()) / d)
    if off > 1e-12 or sec_off > 1e-12 or yarn.report.rounds != 0:
        fail(f"{label}: not straight (nodes off Task 075's by {off:.1e} d_f, sections off the end "
             f"by {sec_off:.1e} d_f, {yarn.report.rounds} rounds)")
    say(f"[3] {label}: まっすぐ。075 の丸の糸2本との節点の差 {off:.1e} d_f、41 か所の断面と端の差 {sec_off:.1e} d_f、"
        f"最大めり込み {yarn.report.max_penetration / d:.1e} d_f（解いていない）")

    # 5. N = 1
    rows = []
    for per in (24, 48, 96):
        yarn = y.load_or_solve(y.make_setup(1, 1.0, per_turn=per), **fresh)
        s = yarn.setup
        d = s.gauge.diameter
        label = f"N=1 T=1 K={s.capsules}"
        common(yarn, label)
        dev = check_symmetry(yarn, label, 1e-9)
        x, c = y.centroid_path(yarn.p)
        mid = np.abs(x) <= y.MIDDLE * s.length / 2 + 1e-9
        rho = np.linalg.norm(c[mid], axis=1) / d
        rows.append((s.capsules, float(rho.mean()), float(np.ptp(rho)), dev, yarn))
    k, mean, spread, dev, yarn = rows[0]
    if abs(mean / 0.5 - 1.0) > 0.02 or spread / 0.5 > 0.01:
        fail(f"N=1 T=1: centre lines {mean:.5f} d_f from the axis (spread {spread:.5f}), not d_f/2")
    if not all(rows[i + 1][1] < rows[i][1] for i in range(len(rows) - 1)):
        fail(f"N=1 T=1: the distance does not fall toward d_f/2 as the capsules shorten: "
             f"{[round(r[1], 6) for r in rows]}")
    m = y.measure(yarn)
    say("[5] N=1 T=1: 中央の 1/2 での軸からの距離 "
        + "・".join(f"{r[1]:.5f}（+{(r[1] / 0.5 - 1) * 100:.2f}%、ばらつき {r[2]:.1e}）" for r in rows)
        + f" d_f（1 本あたりのカプセル K = {'・'.join(str(r[0]) for r in rows)}）。"
        f"対称のずれ {dev:.1e} d_f。K = {k} でピッチ {m.pitch / yarn.setup.round_diameter:.3f} D、"
        f"α {m.alpha:.2f}°（らせん半径 d_f/2・ピッチ L の値 {math.degrees(math.atan(math.pi * 0.5 * 2 / 8)):.2f}°）")

    # 4, 1, 2, 6. N = 10
    base = None
    for turns in (1.0, 0.5):
        yarn = y.load_or_solve(y.make_setup(10, turns), **fresh)
        d = yarn.setup.gauge.diameter
        label = f"N=10 T={turns:g}"
        common(yarn, label)
        dev = check_symmetry(yarn, label, 1e-5)
        r = yarn.report
        say(f"[4] {label}: 対称のずれ {dev:.1e} d_f、最大めり込み {r.max_penetration / d:.1e} d_f、"
            f"{r.rounds} 回・L-BFGS-B {r.iterations} 反復・{r.seconds:.1f} 秒")
        if turns == 1.0:
            base = yarn
    d = base.setup.gauge.diameter
    brute = brute_closest(base)
    if abs(brute - base.report.closest / d) > 1e-12:
        fail(f"N=10 T=1: KD tree's closest {base.report.closest / d:.9f} vs every pair {brute:.9f}")
    say(f"[2] N=10 T=1: すべての組で数え直した最短距離 {brute:.9f} d_f（KD 木と一致）。"
        f"どの解も最大めり込みは {y.PENETRATION_TARGET:g} d_f 以下")
    say("[6] どの解も、絹糸のどの2本も端から端までちょうど T 回互いに巻き（ずれ 1e-6 以下）、P の重心も T 回まわる。T > 0 は Z"
        if not any("turns" in f or "wound" in f for f in failures) else "[6] 巻いた回数が T でない解がある")
    say("[1] どの解でも端の節点は置いた所（左端は最密円充填2つ、右端はそれを 2πT 回したもの）のまま"
        if not any("end node" in f for f in failures) else "[1] 端の節点が動いた")
    if failures:
        print(f"失敗 {len(failures)} 件:")
        for f in failures:
            print("  " + f)
        return 1
    print("すべて通った")
    return 0


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.exit(main())
