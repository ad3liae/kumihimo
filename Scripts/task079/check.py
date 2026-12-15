"""Task 079: self-check of the photo's way (handedness.py), against Task 078's solves.

    .build/task075/venv/bin/python Scripts/task079/check.py      # exit status 0 when every check passes

Reads Task 078's solves of its table (N = 10: untwisted lambda = 1.5, 2, 3, 4 D and two-ply
lambda = 2 D) from .build/task078/cache, read only (one that is missing is solved and kept in
.build/task079/cache, which takes 10-15 minutes a row), and mirrors them.

  0. The photo's procedure (the text's in a mirror): one cycle moves every yarn two slots on,
     two cycles bring it home; the vertical pair turns counter-clockwise seen from above, the
     horizontal pair clockwise; the crossings are the mirror images of the text's; and the
     first shape made from the photo's procedure is the text's first shape mirrored.
  1. Every row, mirrored: the end nodes are the ends of the photo's way (each yarn's circle
     in its slot, its section mirrored inside: still a closest packing); every silk's length,
     the sum of lengths and the closest pair of silks are the text's to the last bit (the
     closest pair counted over every pair); turns over the middle two cycles: vertical +,
     horizontal -, about 1 each; at every crossing the yarn that passed over is outside;
     nothing passed through (silk windings against the first shape, the yarns' windings
     against the photo's procedure).
  2. Seen from the side with 地 (the old end) on the left and 天 (the braiding point) on the
     right, the horizontal pair's silks (palette b's 藤) run up to the right (/) in the
     photo's way and down (\\) in the text's, seen from every side.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import handedness as hd  # noqa: E402

br, st = hd.br, hd.st
TURNS_TOLERANCE = 0.25          # Task 078's: a yarn's turns over the middle two cycles, 1 +- this
failures: list[str] = []


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


c078 = _load(os.path.join(_HERE, "..", "task078", "check.py"), "task078_check")   # brute_closest


def fail(msg: str) -> None:
    failures.append(msg)
    print("  失敗: " + msg, flush=True)


def say(msg: str) -> None:
    print(msg, flush=True)


def check_procedure() -> None:
    m, t = hd.MARU_YOTSU_PHOTO, st.MARU_YOTSU
    names = m.slot_names
    slot = list(range(m.yarns))
    for cycle in range(2):
        before = slot[:]
        for hand in m.hands:
            moves = {mv.start: mv for mv in hand}
            slot = [moves[s].end if s in moves else s for s in slot]
        if [(slot[i] - before[i]) % m.yarns for i in range(m.yarns)] != [2] * m.yarns:
            fail(f"photo: cycle {cycle + 1} does not move every yarn two slots")
    if slot != list(range(m.yarns)):
        fail(f"photo: two cycles leave the yarns in slots {slot}")
    turns = {mv.start: m.sweep(mv) for hand in m.hands for mv in hand}
    if not (turns[st.NORTH] > 0 and turns[st.SOUTH] > 0 and turns[st.EAST] < 0 and turns[st.WEST] < 0):
        fail(f"photo: sweeps {turns}")
    braid_t = st.make_braid(3)
    braid_p = dataclasses.replace(braid_t, method=m)
    stations = br.stations_of(braid_t, br.PER_HAND_YARNS)
    pt, pp = br.plan(braid_t, stations), br.plan(braid_p, stations)
    over_t = sorted({(c.over, c.under) for c in pt.crossings})
    over_p = sorted({(c.over, c.under) for c in pp.crossings})
    sigma = hd.SIGMA
    if over_p != sorted((sigma[a], sigma[b]) for a, b in over_t) or len(pp.crossings) != len(pt.crossings):
        fail(f"photo: crossings {over_p}, the text's mirrored {sorted((sigma[a], sigma[b]) for a, b in over_t)}")
    mirrored = br.plan_centres(pt)[list(sigma)] * hd.FLIP_YZ
    diff = float(np.abs(br.plan_centres(pp) - mirrored).max())
    if diff > 1e-9:
        fail(f"photo: the photo's first shape is {diff:.2e} d_f from the text's mirrored")
    word = {+1: "反時計回り", -1: "時計回り"}
    say("[0] 写真の向きの手順: 1サイクルで全糸が2場所進み、2サイクルで元の場所へ。"
        f"縦の対は{word[int(np.sign(turns[st.NORTH]))]}、横の対は{word[int(np.sign(turns[st.EAST]))]}"
        f"（本文は縦が{word[int(np.sign(t.sweep(t.hands[0][0])))]}、横が{word[int(np.sign(t.sweep(t.hands[1][0])))]}）。"
        f"交差は {len(pp.crossings)} 個 / {braid_t.cycles} サイクル、上を通るのは "
        + "・".join(f"{names[a]}の糸が{names[b]}の糸の上" for a, b in over_p)
        + f"（本文の {len(over_t)} 組を東西を入れ替えて読んだものと同じ）。"
        f"写真の手順から作った初めの形と、本文の初めの形を写したものの差 {diff:.1e} d_f")


def ends_expected(s: br.Solved) -> tuple[np.ndarray, np.ndarray]:
    """(F, 2) at x = -L/2 and +L/2 in the photo's way: each yarn's circle at R0 in its slot,
    its section mirrored (e_t -> -e_t) inside, turned with the slot's angle."""
    b = s.braid
    r0 = br.ring_radius(max(y.diameter for y in b.yarns), b.method.slots)
    out = []
    for along in (0.0, b.length):
        rows = []
        for i, yarn in enumerate(b.yarns):
            a = b.method.slots[i]
            rows.append(r0 * np.array([math.cos(a), math.sin(a)])
                        + st.rotate(yarn.section(along) * np.array([1.0, -1.0]), a))
        out.append(np.concatenate(rows))
    return out[0], out[1]


def lengths(nodes: np.ndarray) -> np.ndarray:
    return np.linalg.norm(np.diff(nodes, axis=1), axis=2).sum(axis=1)


def check_row(t: br.Solved) -> tuple[str, br.Solved]:
    b = t.braid
    label = f"{st.KIND_NAMES[b.yarn_kind]} λ={b.cycle / b.unit:g}D"
    p = hd.mirror(t)
    # 1a. the ends
    left, right = ends_expected(p)
    moved = max(float(np.abs(p.nodes[:, 0, 1:] - left).max()), float(np.abs(p.nodes[:, -1, 1:] - right).max()))
    if moved > 1e-9:
        fail(f"{label}: an end node is {moved:.2e} d_f from the photo's end")
    # 1b. lengths and the closest pair: the text's to the last bit
    order = np.concatenate([np.nonzero(t.yarn_of == hd.SIGMA[i])[0] for i in range(b.method.yarns)])
    per_silk = float(np.abs(lengths(p.nodes) - lengths(t.nodes)[order]).max())
    sum_t, sum_p = float(lengths(t.nodes).sum()), float(lengths(p.nodes).sum())
    close_t, close_p = c078.brute_closest(t), c078.brute_closest(p)
    if per_silk != 0.0 or abs(sum_p - sum_t) > 1e-9 * sum_t or close_p != close_t:
        fail(f"{label}: lengths or the closest pair differ: per silk {per_silk:.1e}, "
             f"sum {sum_p - sum_t:+.1e}, closest {close_p:.12f} / {close_t:.12f}")
    if 1.0 - close_p > br.PENETRATION_TARGET:
        fail(f"{label}: largest overlap {1.0 - close_p:.2e} d_f")
    # 1c. turns
    m_p, m_t = br.measure(p), br.measure(t)
    for i in range(b.method.yarns):
        want = next(mv.turn for hand in p.braid.method.hands for mv in hand if mv.start == i)
        if np.sign(m_p.turns[i]) != want or abs(abs(m_p.turns[i]) - 1.0) > TURNS_TOLERANCE:
            fail(f"{label}: yarn {i} turns {m_p.turns[i]:+.3f}, want {want:+d} x about 1")
    mirrored_turns = float(np.abs(m_p.turns + m_t.turns[list(hd.SIGMA)]).max())
    # 1d. over and under, nothing through
    checks = br.crossing_checks(p)
    bad = [c for c in checks if not c.ok]
    if bad:
        fail(f"{label}: {len(bad)} crossings with the wrong yarn outside")
    silk = float(np.abs(br.windings(p.nodes[:, :, 1:]) - br.windings(p.first[:, :, 1:])).max())
    chain = float(np.abs(br.windings(br.centroids(p)) - br.windings(br.plan_centres(p.plan))).max())
    through = br.passed_through(p)
    if max(silk, chain) > 1e-6 or through:
        fail(f"{label}: something passed through: silks {silk:.1e}, yarns against the photo's procedure {chain:.1e}")
    half = (br.half_turn_deviation(p), br.half_turn_deviation(t))
    names = p.braid.method.slot_names
    row = (f"| {label} | " + " | ".join(f"{v:+.3f}" for v in m_p.turns)
           + f" | {sum(c.ok for c in checks)} / {len(checks)} | {through} "
           f"| {sum_t:.6f} | {sum_p:.6f} | {per_silk:.0e} | {1.0 - close_t:.2e} | {1.0 - close_p:.2e} "
           f"| {half[1]:.3f} / {half[0]:.3f} | {moved:.0e} |")
    say(f"[1] {label}: 端の節点は写真の向きの端から {moved:.1e} d_f。回った回数 "
        + "・".join(f"{n} {v:+.3f}" for n, v in zip(names, m_p.turns))
        + f"（正は上から見て反時計回り。本文の回数の符号を変えて東西を入れ替えたものとの差 {mirrored_turns:.0e}）。"
        f"交差 {sum(c.ok for c in checks)} / {len(checks)} で上の糸が外側。通り抜け: 絹糸の組 {through}、"
        f"巻き数の変化 {silk:.1e}、糸の重心と写真の手順の初めの形の差 {chain:.1e} 回。"
        f"Σℓ 本文 {sum_t:.9f}・写真 {sum_p:.9f} d_f（絹糸ごとの長さの差の最大 {per_silk:.0e}）。"
        f"すべての組で数えた最短距離 本文 {close_t:.12f}・写真 {close_p:.12f} d_f")
    return row, p


def check_slope(t: br.Solved, p: br.Solved) -> None:
    fuji = hd.horizontal_pair()
    white = hd.vertical_pair()
    say(f"[2] 撚り無し λ={t.braid.cycle / t.braid.unit:g}D を横から（平行投影、x 右＝天、左＝地）。"
        "中央の2サイクルの、見えている絹糸の線分が x 軸となす角（右上がりが正、見えている長さで重みづけ）:")
    for side in hd.SIDES:
        sp, stt = hd.slope(p, fuji, side), hd.slope(t, fuji, side)
        wp = hd.slope(p, white, side)
        if not (sp.mean > 0 and stt.mean < 0 and sp.up > 0.5 and stt.up < 0.5):
            fail(f"slope from {side}: photo {sp.mean:+.1f} ({sp.up:.2f}), text {stt.mean:+.1f} ({stt.up:.2f})")
        say(f"    横の対（藤）、写真の向き、{hd.slope_line(sp)}")
        say(f"    横の対（藤）、本文の向き、{hd.slope_line(stt)}")
        say(f"    縦の対（白）、写真の向き、{hd.slope_line(wp)}")


def main() -> int:
    check_procedure()
    rows, two = [], None
    for n, kind, lam in br.TABLE:
        braid = st.make_braid(n, kind, lam)
        start = time.perf_counter()
        try:
            t = br.load_or_solve(braid, cache=hd.text_cache_of(braid) or hd.CACHE)
        except br.Jammed as e:
            say(f"--- {st.KIND_NAMES[kind]} λ={lam:g}D: Task 078 で解けなかった行（写す解が無い）: {e}")
            continue
        say(f"--- {st.KIND_NAMES[kind]} λ={lam:g}D: 読むのに {time.perf_counter() - start:.1f} 秒")
        row, p = check_row(t)
        rows.append(row)
        if kind == st.UNTWISTED and abs(lam - 2.0) < 1e-9:
            two = (t, p)
    say("\n| 行 | 北 | 東 | 南 | 西 | 交差で上の糸が外側 | 通り抜けた絹糸の組 | Σℓ 本文 / d_f | Σℓ 写真 / d_f "
        "| 絹糸ごとの長さの差 | 最大めり込み 本文 | 最大めり込み 写真 | 半周回しのずれ 本文 / 写真 | 端のずれ |")
    say("| --- " * 14 + "|")
    for row in rows:
        say(row)
    say("")
    if two is not None:
        check_slope(*two)
    else:
        fail("no untwisted lambda = 2 D solve to look at from the side")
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
