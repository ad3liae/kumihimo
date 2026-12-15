"""Task 078: self-check of the maru-yotsu braid built from silks (strands.py, braid.py).

    .build/task075/venv/bin/python Scripts/task078/check.py      # exit status 0 when every check passes

Every solve here is made afresh (not read from .build/task078/cache), with small yarns:
untwisted N = 3 and two-ply N = 4 (2 + 2), lambda = 2 D, c = 4.

  0. The procedure (bookA p.56): one cycle moves every yarn two slots on, two cycles bring
     every yarn home (Task 054); the vertical pair turns clockwise seen from above, the
     horizontal pair counter-clockwise; every crossing passes the moving yarn over.
  1. The end nodes are where they were put and did not move: at x = -L/2 and +L/2 the four
     yarns' circles in the square packing, yarn i in slot i (c even), each yarn's section
     inside. No two capsules overlap by more than 1e-3 d_f (counted over every pair too).
  2. Wound as the procedure says: over the middle two cycles every yarn's centroid turns
     about the axis the way its pair should (vertical clockwise, horizontal
     counter-clockwise), by about one turn; and nothing passed through anything: the
     windings of every pair of centre lines are the same before and after each stage, and
     the yarns' windings in the silk solve are those of the procedure's first shape.
  3. Over and under: at every crossing the procedure makes in the middle two cycles, the
     yarn that passed over is further from the axis where the two are at the same angle.
  4. Stage three swapped, stage four the same: untwisted and two-ply yarns are solved by the
     same functions, and the source of those functions names no kind of yarn.
"""
from __future__ import annotations

import inspect
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import braid as br  # noqa: E402
import strands as st  # noqa: E402

cr = br.cr
failures: list[str] = []
TURNS_TOLERANCE = 0.25          # a yarn's turns over the middle two cycles: 1 +- this


def fail(msg: str) -> None:
    failures.append(msg)
    print("  失敗: " + msg, flush=True)


def say(msg: str) -> None:
    print(msg, flush=True)


def check_procedure() -> None:
    m = st.MARU_YOTSU
    slot = list(range(m.yarns))
    for cycle in range(2):
        before = slot[:]
        for hand in m.hands:
            moves = {mv.start: mv for mv in hand}
            slot = [moves[s].end if s in moves else s for s in slot]
        steps = [(slot[i] - before[i]) % m.yarns for i in range(m.yarns)]
        if steps != [2] * m.yarns:
            fail(f"procedure: cycle {cycle + 1} moved the yarns {steps} slots, not 2 each")
    if slot != list(range(m.yarns)):
        fail(f"procedure: two cycles leave the yarns in slots {slot}")
    turns = {mv.start: m.sweep(mv) for hand in m.hands for mv in hand}
    if not (turns[st.NORTH] < 0 and turns[st.SOUTH] < 0 and turns[st.EAST] > 0 and turns[st.WEST] > 0):
        fail(f"procedure: sweeps {turns}")
    braid = st.make_braid(3)
    pl = br.plan(braid, br.stations_of(braid, br.PER_HAND_YARNS))
    over = sorted({(c.over, c.under) for c in pl.crossings})
    if over != [(0, 1), (1, 2), (2, 3), (3, 0)] or len(pl.crossings) != 4 * braid.cycles:
        fail(f"procedure: crossings {over}, {len(pl.crossings)} of them")
    say("[0] 手順: 1サイクルで全糸が2場所進み、2サイクルで元の場所へ。縦の対は時計回り、横の対は反時計回り。"
        f"交差は1サイクルに4つ（{len(pl.crossings)} 個 / {braid.cycles} サイクル）、上を通るのは "
        + "・".join(f"{m.slot_names[a]}の糸が{m.slot_names[b]}の糸の上" for a, b in over))


def ends_expected(s: br.Solved) -> tuple[np.ndarray, np.ndarray]:
    """(F, 2) at x = -L/2 and +L/2: each yarn's circle at R0 in its slot (c even: the same
    slot at both ends), its section inside, turned with the slot's angle (and the twist)."""
    b = s.braid
    r0 = br.ring_radius(max(y.diameter for y in b.yarns), b.method.slots)
    out = []
    for x_along in (0.0, b.length):
        rows = []
        for i, yarn in enumerate(b.yarns):
            a = b.method.slots[i]
            rows.append(r0 * np.array([math.cos(a), math.sin(a)]) + st.rotate(yarn.section(x_along), a))
        out.append(np.concatenate(rows))
    return out[0], out[1]


def brute_closest(s: br.Solved) -> float:
    nodes = s.nodes
    f, k1, _ = nodes.shape
    p0 = nodes[:, :-1].reshape(-1, 3)
    p1 = nodes[:, 1:].reshape(-1, 3)
    fil = np.repeat(np.arange(f), k1 - 1)
    best = math.inf
    for i in range(len(p0)):
        j = np.nonzero(fil > fil[i])[0]
        if len(j):
            d = cr.segment_distances(np.repeat(p0[i:i + 1], len(j), 0), np.repeat(p1[i:i + 1], len(j), 0),
                                     p0[j], p1[j])[0]
            best = min(best, float(d.min()))
    return best


def check_solved(s: br.Solved, label: str) -> None:
    b = s.braid
    # 1. ends, overlap
    left, right = ends_expected(s)
    moved = max(float(np.abs(s.nodes[:, 0, 1:] - left).max()), float(np.abs(s.nodes[:, -1, 1:] - right).max()),
                float(np.abs(s.nodes[:, 0, 0] + b.length / 2).max()), float(np.abs(s.nodes[:, -1, 0] - b.length / 2).max()))
    if moved > 1e-9:
        fail(f"{label}: an end node is {moved:.2e} d_f from where it was put")
    pen = s.report.max_penetration
    brute = brute_closest(s)
    if pen > br.PENETRATION_TARGET or abs(brute - s.report.closest) > 1e-12:
        fail(f"{label}: largest overlap {pen:.2e} d_f (every pair: closest {brute:.9f}, KD tree {s.report.closest:.9f})")
    say(f"[1] {label}: 端の節点は置いた所から {moved:.1e} d_f。最大めり込み {pen:.1e} d_f"
        f"（すべての組で数え直した最短距離 {brute:.9f} d_f、KD 木と一致）")
    # 2. winding and no passing through
    m = br.measure(s)
    want = []
    for i in range(b.method.yarns):
        turn = next(mv.turn for hand in b.method.hands for mv in hand if mv.start == i)
        want.append(turn)
        if np.sign(m.turns[i]) != turn or abs(abs(m.turns[i]) - 1.0) > TURNS_TOLERANCE:
            fail(f"{label}: yarn {i} turns {m.turns[i]:+.3f} over the middle two cycles, want {turn:+d} x about 1")
    w_first = br.windings(s.first[:, :, 1:])
    w_solved = br.windings(s.nodes[:, :, 1:])
    silk = float(np.abs(w_solved - w_first).max())
    stage1 = float(np.abs(br.windings(s.yarns.solved) - br.windings(s.yarns.first)).max())
    yarn_now = br.windings(br.centroids(s))
    chain = float(np.abs(yarn_now - br.windings(s.yarns.first)).max())
    if max(silk, stage1, chain) > 1e-6:
        fail(f"{label}: something passed through: silk windings {silk:.2e}, stage one {stage1:.2e}, "
             f"yarns against the procedure {chain:.2e} turns")
    say(f"[2] {label}: 中央の2サイクルで糸の重心が軸のまわりを "
        + "・".join(f"{n} {v:+.3f} 回" for n, v in zip(b.method.slot_names, m.turns))
        + "（負は上から見て時計回り）。通り抜け: 絹糸どうしの巻き数の変化 "
        f"{silk:.1e}、一段目の糸どうし {stage1:.1e}、組み上がりの糸の重心どうしと手順の初めの形の差 {chain:.1e} 回")
    # 3. over and under
    checks = br.crossing_checks(s)
    mid = [c for c in checks if abs(c.planned.x) <= b.cycle + 1e-9]
    bad = [c for c in checks if not c.ok]
    if bad:
        fail(f"{label}: {len(bad)} crossings with the wrong yarn outside: "
             + ", ".join(f"{c.planned.over} over {c.planned.under} at {c.x:.2f}" for c in bad))
    gaps = [c.rho_over - c.rho_under for c in mid]
    say(f"[3] {label}: 中央の2サイクルの交差 {len(mid)} か所で、上を通るはずの糸が外側（重心の軸からの距離の差 "
        f"{min(gaps):.2f}〜{max(gaps):.2f} d_f）。全 {len(checks)} か所のうち外側でないもの {len(bad)}")


def check_general() -> None:
    names = ("Untwisted", "TwoPly", "UNTWISTED", "TWO_PLY", "untwisted", "two-ply", ".half", "twist")
    stage4 = (br.plan, br.plan_centres, br.tube_of, br.solve_yarns, br._swept_frame, br.lay_on_paths, br.growth_of, br.solve,
              br._Problem, br.load_or_solve, br.cache_name, br.measure, br.crossing_checks, br.yarn_section)
    hits = [(f.__name__, n) for f in stage4 for n in names if n in inspect.getsource(f)]
    if hits:
        fail(f"stage four names a kind of yarn: {hits}")
    say(f"[4] 段4 の関数 {len(stage4)} 個（初めの形・一段目・絹糸の並べ方・解き・測り）のソースに糸の種類の名前は無い。"
        "撚り無しと2本撚りは同じ br.solve で解いた（下の2つ）")


def main() -> int:
    check_procedure()
    check_general()
    for n, kind in ((3, st.UNTWISTED), (4, st.TWO_PLY)):
        braid = st.make_braid(n, kind, 2.0)
        start = time.perf_counter()
        s = br.load_or_solve(braid, cache=None)
        label = f"{st.KIND_NAMES[kind]} N={n} λ=2D"
        say(f"--- {label}: {braid.yarns[0].label}、解くのに {time.perf_counter() - start:.0f} 秒")
        check_solved(s, label)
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
