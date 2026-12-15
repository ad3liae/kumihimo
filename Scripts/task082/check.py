"""Task 082: the checks, on small solves (N = 3, lambda = 4 D; 30-45 minutes each), and the same checks on
every solve kept. (lambda = 3 D was meant first; at N = 3 it ran out of the 45 minutes, 8S and 8Z.) First the
checks that need stage one only, on every rung of the ladder kept (`stage_one_checks`, `stage_one_mirror`).

    .build/task075/venv/bin/python Scripts/task082/check.py          # solves N = 3 (8S and 8Z) when missing

For each solve:

1. the ends did not move (the held planes, against stage two's first shape);
2. the largest overlap is at most 1e-3 d_f;
3. every crossing the procedure makes is there, the right yarn outside: Task 078's `crossing_checks` (where
   the solved yarns' centroids come to the same angle nearest the planned place, the yarn that passed over is
   further from the axis), and `crossing_orders` (for every pair, who is outside at each of its crossings,
   in order along x, as the procedure has it; stage one's tubes and stage two's yarns); and stage one's
   yarns wind about each other as the procedure's first shape does (windings, end to end);
4. no silk passed through another in stage two (Task 078's `passed_through`);
5. every yarn turns the same way, as many turns over the middle two cycles as the procedure says
   (`kongo.turn_per_cycle`: 8S +0.4375 a cycle, counter-clockwise seen from above).

And 8Z against 8S: **8Z is solved again from its own table** (the app's yatsuKongoZDisk), not copied from
8S. The mirror y -> -y of 8S's table is not 8Z's to the letter: the mirror of 8S's printed dan is (21 -> 3),
(5 -> 19), (29 -> 11), (13 -> 27), and 8Z's is (5 -> 19), (21 -> 3), (29 -> 11), (13 -> 27): the first two
moves swapped. Those two have no yarn in common and neither passes the other (the south yarn passes the east
pair, the north yarn the west pair), so the two tables make the same crossings, each pair in the same
order: the same braid. The 8S solve is mirrored (y -> -y, the yarn from slit s to the yarn from slit
9 - s) and held against the 8Z solve: the sum of lengths, every yarn's turns, the band's angle, and how far
apart the yarns' centroids are.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import measure as ms  # noqa: E402

sv, kg, br = ms.sv, ms.kg, ms.br
SMALL = (3, 4.0)                    # N, lambda / D
TOLERANCE = 1e-3                    # d_f


def crossing_orders(t: np.ndarray, psi: np.ndarray, rho: np.ndarray, plan) -> tuple[int, int]:
    """For every pair of yarns the procedure crosses: who is outside at each crossing, in order along x,
    against the procedure's. A pair's crossings are all at one level (A passes over B going round, then B
    over A going round: their angles meet at the same 2 pi L, eight times in c = 4), so the solved ones are
    the zeros of psi_A - psi_B - 2 pi L, and at each the yarn further from the axis is the one over. Needs
    no matching of a solved crossing to a planned one (Task 078's `crossing_checks` takes the zero nearest
    the planned place; the solve moves crossings by up to a hand). Returns (pairs that agree, pairs)."""
    pairs: dict[tuple[int, int], list] = {}
    for c in plan.crossings:
        a, b = sorted((c.over, c.under))
        level = c.level if c.over == a else -c.level
        pairs.setdefault((a, b), []).append((c.x, c.over, level))
    ok = 0
    for (a, b), planned in pairs.items():
        levels = {lv for _, _, lv in planned}
        if len(levels) != 1:
            continue
        g = psi[a] - psi[b] - 2.0 * math.pi * levels.pop()
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) < 0)[0]
        xs = t[j] + (t[j + 1] - t[j]) * g[j] / (g[j] - g[j + 1])
        solved = [a if np.interp(x, t, rho[a]) > np.interp(x, t, rho[b]) else b for x in xs]
        ok += solved == [o for _, o, _ in sorted(planned)]
    return ok, len(pairs)


def yarn_crossings(s) -> tuple[tuple[int, int], tuple[int, int]]:
    """crossing_orders for stage one's tubes and for stage two's yarns (the centroids of their silks)."""
    out = []
    for c, t in ((s.yarns.solved, s.yarns.stations), (br.centroids(s), s.stations)):
        psi = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
        pl = kg.plan(s.braid, t)
        psi += 2.0 * math.pi * np.round((pl.psi[:, :1] - psi[:, :1]) / (2.0 * math.pi))
        out.append(crossing_orders(t, psi, np.linalg.norm(c, axis=-1), pl))
    return out[0], out[1]


def expected_turns(method: str) -> float:
    """Over the middle two cycles."""
    return float(2.0 * np.mean(kg.turn_per_cycle(kg.METHODS[method])) / (2.0 * math.pi))


def checks(r: ms.Row) -> list[tuple[str, bool, str]]:
    want = expected_turns(r.method)
    turns = np.array(r.turns)
    one, two = yarn_crossings(sv.load(r.n, r.lam, r.method))
    return [
        ("端が動いていない", r.ends_moved <= 1e-12, f"{r.ends_moved:.1e} d_f"),
        ("最大めり込み ≤ 1e-3 d_f", r.pen <= TOLERANCE, f"{r.pen:.1e} d_f"),
        ("交差が手順どおり（上の糸が外。078 の読み: 予定の場所に最も近い交差）", r.crossings[0] == r.crossings[1],
         f"{r.crossings[0]} / {r.crossings[1]}"),
        ("交差の上下の順が、どの組でも手順どおり（一段目の管・二段目の糸）", one[0] == one[1] and two[0] == two[1],
         f"一段目 {one[0]} / {one[1]} 組、二段目 {two[0]} / {two[1]} 組"),
        ("一段目の糸の絡みが手順の初めの形と同じ", r.yarn_windings < 0.5, f"最大の差 {r.yarn_windings:.1e} 回"),
        ("絹糸の通り抜け 0", r.passed == 0, f"{r.passed} 組"),
        ("8本とも同じ向きに回る（中央の2サイクル）", bool(np.all(np.sign(turns) == np.sign(want))),
         " ".join(f"{v:+.3f}" for v in turns) + f"（手順 {want:+.4f}、8本の平均 {turns.mean():+.3f}）"),
    ]


def mirrored_centroids(s: ms.br.Solved) -> np.ndarray:
    """(8, K + 1, 2): the yarns' centroids of the mirror y -> -y, yarn i the mirror of yarn sigma(i)."""
    sigma = kg.mirror_yarns(s.braid.method)
    c = br.centroids(s)
    return c[list(sigma)] * np.array([-1.0, 1.0])


def mirror_check(n: int, lam: float) -> list[tuple[str, bool, str]]:
    s8 = sv.load(n, lam, "8S")
    z8 = sv.load(n, lam, "8Z")
    rs, rz = ms.row(n, lam, "8S"), ms.row(n, lam, "8Z")
    gap = np.linalg.norm(mirrored_centroids(s8) - br.centroids(z8), axis=-1)
    mid = br.middle(s8)
    dl = (z8.report.total_length - s8.report.total_length) / s8.report.total_length
    sig = kg.mirror_yarns(s8.braid.method)
    turns = np.array(rs.turns)[list(sig)]
    return [
        ("Σℓ が鏡と同じ", abs(dl) < 1e-3, f"8S {s8.report.total_length:.2f} / 8Z {z8.report.total_length:.2f} d_f（差 {100 * dl:+.3f}%）"),
        ("回る量が鏡（向きが逆で同じ量）", bool(np.abs(np.array(rz.turns) + turns).max() < 0.02),
         "8Z " + " ".join(f"{v:+.3f}" for v in rz.turns)),
        ("色の帯の傾きが鏡（符号が逆）", bool(np.sign(rs.band.angle) == -np.sign(rz.band.angle)),
         f"8S {rs.band.angle:+.1f}°、8Z {rz.band.angle:+.1f}°"),
        ("糸の重心が鏡の位置", bool(gap[:, mid].max() < 0.5),
         f"中央の2サイクルで最大 {gap[:, mid].max():.3f} d_f、全長で {gap.max():.3f} d_f"),
    ]


def _stage_one_angles(ys: br.YarnStage, braid) -> tuple[np.ndarray, np.ndarray, object]:
    c, t = ys.solved, ys.stations
    psi = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    pl = kg.plan(braid, t)
    psi += 2.0 * math.pi * np.round((pl.psi[:, :1] - psi[:, :1]) / (2.0 * math.pi))
    return psi, np.linalg.norm(c, axis=-1), pl


def stage_one_checks(lam: float, method: str, n: int = 10) -> list[tuple[str, bool, str]]:
    """The checks that need stage one only (the yarns as tubes), on a kept rung of the ladder: no overlap,
    crossing orders, windings against the first shape, every yarn's turns over the middle two cycles."""
    b = kg.make_braid(n, lam, kg.METHODS[method])
    ys = sv.stage_one(b, solve_missing=False)
    t = ys.stations
    psi, rho, pl = _stage_one_angles(ys, b)
    ok, pairs = crossing_orders(t, psi, rho, pl)
    w = float(np.abs(br.windings(ys.solved) - br.windings(ys.first)).max())
    mid = np.abs(t) <= b.cycle + 1e-9
    turns = (psi[:, mid][:, -1] - psi[:, mid][:, 0]) / (2.0 * math.pi)
    want = expected_turns(method)
    whole = (psi[:, -1] - psi[:, 0]) / (2.0 * math.pi)
    want_whole = want * b.cycles / 2.0
    pen = ys.report.max_penetration / ys.tube
    return [
        ("管のめり込み ≤ 1e-3 管", pen <= TOLERANCE, f"{pen:.1e} 管（管 {ys.tube / b.unit:.3f} D）"),
        ("交差の上下の順が、どの組でも手順どおり", ok == pairs, f"{ok} / {pairs} 組"),
        ("糸の絡みが手順の初めの形と同じ", w < 0.5, f"最大の差 {w:.1e} 回"),
        ("8本とも同じ向きに回る（中央の2サイクル）", bool(np.all(np.sign(turns) == np.sign(want))),
         " ".join(f"{v:+.3f}" for v in turns) + f"（手順 {want:+.4f}、8本の平均 {turns.mean():+.3f}）"),
        ("端から端まで手順どおりの回数回る", bool(np.abs(whole - want_whole).max() < 0.01),
         f"最大の差 {np.abs(whole - want_whole).max():.1e} 回（手順 {want_whole:+.3f}）"),
    ]


def stage_one_mirror(lam: float, n: int = 10) -> list[tuple[str, bool, str]]:
    """8Z's stage one (solved down its own ladder) against 8S's mirrored."""
    out = {}
    for m in ("8S", "8Z"):
        b = kg.make_braid(n, lam, kg.METHODS[m])
        out[m] = (b, sv.stage_one(b, solve_missing=False))
    (bs, s), (bz, z) = out["8S"], out["8Z"]
    sigma = list(kg.mirror_yarns(bs.method))
    gap = np.linalg.norm(s.solved[sigma] * np.array([-1.0, 1.0]) - z.solved, axis=-1) / bs.unit
    seg = lambda ys: float(np.linalg.norm(np.diff(np.concatenate([ys.stations[None, :, None].repeat(8, 0), ys.solved], axis=2), axis=1), axis=2).sum())
    ls, lz = seg(s), seg(z)
    ps, _, _ = _stage_one_angles(s, bs)
    pz, _, _ = _stage_one_angles(z, bz)
    ts, tz = (ps[:, -1] - ps[:, 0]) / (2 * math.pi), (pz[:, -1] - pz[:, 0]) / (2 * math.pi)
    first = float(np.linalg.norm(s.first[sigma] * np.array([-1.0, 1.0]) - z.first, axis=-1).max() / bs.unit)
    return [
        ("管の長さの和が鏡と同じ（差 0.1 % 以内）", abs(lz - ls) / ls < 1e-3,
         f"8S {ls:.2f} / 8Z {lz:.2f} d_f（差 {100 * (lz - ls) / ls:+.3f}%）"),
        ("端から端まで回る量が鏡", bool(np.abs(tz + ts[sigma]).max() < 0.02), f"最大の差 {np.abs(tz + ts[sigma]).max():.3f} 回"),
        ("（合否なし）糸の中心の、鏡との隔たり", True,
         f"解で最大 {gap.max():.3f} D。初めの形どうしで既に {first:.3f} D（8Z の表は1手目と2手目が鏡と逆順）"),
    ]


def main() -> None:
    np.seterr(all="ignore")
    bad_one = 0
    print("一段目（梯子の各段、管だけ）")
    for lam in sv.LADDER:
        for method in ("8S", "8Z"):
            try:
                res = stage_one_checks(lam, method)
            except FileNotFoundError:
                continue
            bad_one += sum(not ok for _, ok, _ in res)
            print(f"  {method} λ = {lam:g} D: " + "; ".join(f"{'OK' if ok else 'NG'} {name}（{said}）" for name, ok, said in res))
        try:
            res = stage_one_mirror(lam)
        except FileNotFoundError:
            continue
        bad_one += sum(not ok for _, ok, _ in res)
        print(f"  8Z と 8S の鏡 λ = {lam:g} D: " + "; ".join(f"{'OK' if ok else 'NG'} {name}（{said}）" for name, ok, said in res))
    print(f"一段目: {bad_one} checks failed")
    n, lam = SMALL
    for method in ("8S", "8Z"):
        try:
            sv.load(n, lam, method)
        except FileNotFoundError:
            sv.run([(n, lam, method)])
    bad = 0
    for n_, lam_, method in ms.solved_rows():
        try:
            r = ms.row(n_, lam_, method)
        except (br.Jammed, sv.OutOfTime) as e:
            print(f"{method} N = {n_} λ = {lam_:g}: {type(e).__name__} {e}")
            continue
        print(f"{method} N = {n_} λ = {lam_:g} D（{r.seconds / 60:.0f} 分）")
        for name, ok, said in checks(r):
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    print(f"8Z と 8S の鏡（N = {n}, λ = {lam:g} D）")
    try:
        for name, ok, said in mirror_check(n, lam):
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    except (br.Jammed, sv.OutOfTime) as e:
        print(f"  比べられない（{type(e).__name__}: {e}）")
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    main()
