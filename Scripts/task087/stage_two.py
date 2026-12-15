"""Task 087, 4.: stage two (the silks, N = 10) a cycle at a time, the same windows as stage one (`windows.py`).

    .build/task075/venv/bin/python Scripts/task087/stage_two.py run [--lam 4] [--windows 4] [--threads 2] [--lay plane|swept]
    .build/task075/venv/bin/python Scripts/task087/stage_two.py table [--lam 4] [--no-pictures]

**Window 0** is laid on stage one's window 0 (`windows.py`, two cycles, the tubes λ / 5.75 thick) the way the
instructions say: **in every plane, the yarn's ten silks in closest packing (Task 081's bundle, a circle D across)
shrunk to the tube (tube / D), turned with the yarn's angle about the axis** (`place`; the same as Task 078's
`lay_on_paths` does at the two end planes, and not swept square to the path as it does in between). How far silks
already go into each other there is written down (`placed`): of the same yarn and of different yarns, the deepest,
and where (along the cycle and how far from the axis). Then, as Task 082 did, the silks are grown from that size
by 1.1 a step to d_f (Task 078's `growth_of` rule, its rounds and its jammed rule), and the whole window is solved
with the right end free to turn (Task 083's), its left end the laid ring.

**Window m >= 1** is stage one's rule (`windows.Held`): the last two frozen planes held, and before them one d_f's
width of frozen planes, held, only to be seen (6 planes in all at 4 D); the cycle added starts as the cycle before
it turned by its own screw (the silks' own, `end_turn` on all 80 silks); the right end is the laid ring turned by
phi. The silks are full size from the start (the cycle copied was solved at full size): how far they go into each
other as copied is written down too. Each window 10 minutes. The planes are stage one's (8 a move, 64 a cycle).

Units: d_f = 1; x along the braid from the left end of window 0.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import windows as w  # noqa: E402  (this folder's: Task 086's photo_period and the rest, pointed at .build/task087)

ft, br, st, kg, pp, oi = w.ft, w.br, w.st, w.kg, w.pp, w.oi
cr, sv1 = br.cr, w.sv1

METHOD = "8S"
TIME_LIMIT = w.TIME_LIMIT
TOLERANCE = 1e-3                        # d_f: Task 083's silks


LAYS = ("plane", "swept")              # plane: the instructions'; swept: Task 078's lay_on_paths (a check)


def run_path(lam: float, lay: str = "plane") -> str:
    return os.path.join(w.RUNS, f"silks_{METHOD}_lam{lam:g}_n{w.N}{'' if lay == 'plane' else '_' + lay}.npz")


def partial_path(lam: float, lay: str = "plane") -> str:
    """Where a window that ran out of time is kept as it stood (the window's planes, the size it was solving)."""
    return os.path.join(w.RUNS, f"silks_{METHOD}_lam{lam:g}_n{w.N}{'' if lay == 'plane' else '_' + lay}_stopped.npz")


def laid(b: st.Braid, ys, x: np.ndarray, lay: str):
    """(first, yarn_of, ply_of, shrink): the instructions' `place`, or Task 078's `lay_on_paths` (each yarn's
    section swept square to its path between the end planes, in the plane at them)."""
    shrink = min(1.0, ys.tube / b.yarns[0].diameter)
    if lay == "swept":
        first, yarn_of, ply_of = br.lay_on_paths(b, ys, ys.stations)      # in stage one's own x (centred)
    else:
        first, yarn_of, ply_of = place(b, x, ys.solved, shrink)
    return first, yarn_of, ply_of, shrink


# ------------------------------------------------------------------------ laying

def place(braid: st.Braid, x: np.ndarray, centres: np.ndarray, shrink: float):
    """(F, K + 1, 2), yarn_of, ply_of: every yarn's section (closest packing) shrunk by `shrink`, in each plane,
    about the yarn's centre there, turned with the yarn's angle about the axis."""
    out, yarn_of, ply_of = [], [], []
    along = x - x[0]
    for i, yarn in enumerate(braid.yarns):
        yz = np.empty((len(x), yarn.filaments, 2))
        for k in range(len(x)):
            c = centres[i, k]
            yz[k] = c + st.rotate(yarn.section(along[k]) * shrink, math.atan2(c[1], c[0]))
        out.append(np.transpose(yz, (1, 0, 2)))
        yarn_of += [i] * yarn.filaments
        ply_of += list(range(yarn.filaments))
    return np.concatenate(out, axis=0), np.array(yarn_of), np.array(ply_of)


@dataclass(frozen=True)
class Placed:
    size: float                      # d_f: the contact distance looked at
    same: int                        # capsule pairs of one yarn closer than size
    same_deepest: float
    other: int                       # of different yarns
    other_deepest: float
    where: str                       # along the cycle and from the axis (different yarns, else same)


def placed(prob, p3: np.ndarray, yarn_of: np.ndarray, size: float, cycle: float, unit: float) -> Placed:
    old = prob.dia
    prob.dia = size
    ij, dist = prob.overlaps(p3)
    prob.dia = old
    if not len(dist):
        return Placed(size, 0, 0.0, 0, 0.0, "—")
    pen = size - dist
    on = pen > 1e-9
    ni, nj = prob.seg_node[ij[on, 0]], prob.seg_node[ij[on, 1]]
    k1 = p3.shape[1]
    si, sj, ki = ni // k1, nj // k1, ni % k1
    same = yarn_of[si] == yarn_of[sj]
    pen = pen[on]
    pick = ~same if (~same).any() else same
    if pick.any():
        xs = (p3[si[pick], ki[pick], 0] - p3[0, 0, 0]) / cycle % 1.0
        rr = np.linalg.norm(p3[si[pick], ki[pick], 1:], axis=1) / unit
        where = (f"サイクルの中の位置 {np.percentile(xs, 10):.2f}〜{np.percentile(xs, 90):.2f}（10〜90%）、"
                 f"軸から {np.median(rr):.2f} D（中央値）")
    else:
        where = "—"
    return Placed(size, int(same.sum()), float(pen[same].max()) if same.any() else 0.0, int((~same).sum()),
                  float(pen[~same].max()) if (~same).any() else 0.0, where)


def lean_of(centres: np.ndarray, x: np.ndarray) -> np.ndarray:
    """(Y, K + 1): each yarn's lean from the braid's axis at each plane (deg), from stage one's path."""
    d = np.gradient(centres, x, axis=1)
    return np.degrees(np.arctan(np.linalg.norm(d, axis=2)))


def where_same(prob, p3: np.ndarray, yarn_of: np.ndarray, size: float, lean: np.ndarray) -> str:
    """Where silks of one yarn already go into each other as laid: the yarn's lean there against everywhere."""
    old = prob.dia
    prob.dia = size
    ij, dist = prob.overlaps(p3)
    prob.dia = old
    on = size - dist > 1e-9
    k1 = p3.shape[1]
    ni, nj = prob.seg_node[ij[on, 0]], prob.seg_node[ij[on, 1]]
    same = yarn_of[ni // k1] == yarn_of[nj // k1]
    if not same.any():
        return "同じ糸どうしのめり込みは無い"
    y, k = yarn_of[ni[same] // k1], ni[same] % k1
    deep = (size - dist[on])[same]
    at = lean[y, k]
    hi = deep > 0.5 * deep.max()
    return (f"同じ糸どうしがめり込む所の糸の傾き（軸から）: 中央値 {np.median(at):.0f}°、深い半分（> {0.5 * deep.max():.2f} d_f）は "
            f"中央値 {np.median(at[hi]):.0f}°（{at[hi].min():.0f}〜{at[hi].max():.0f}°）。糸全体の傾きは中央値 {np.median(lean):.0f}°"
            f"（{lean.min():.0f}〜{lean.max():.0f}°）、60° を超える面は {100 * np.mean(lean > 60):.0f}%")


def where_other(prob, p3: np.ndarray, yarn_of: np.ndarray, size: float, lean: np.ndarray) -> str:
    """Where silks of different yarns go into each other: the two yarns' lean there."""
    old = prob.dia
    prob.dia = size
    ij, dist = prob.overlaps(p3)
    prob.dia = old
    on = size - dist > 1e-9
    k1 = p3.shape[1]
    ni, nj = prob.seg_node[ij[on, 0]], prob.seg_node[ij[on, 1]]
    other = yarn_of[ni // k1] != yarn_of[nj // k1]
    if not other.any():
        return "別の糸どうしのめり込みは無い"
    yi, yj, k = yarn_of[ni[other] // k1], yarn_of[nj[other] // k1], ni[other] % k1
    at = np.maximum(lean[yi, k], lean[yj, k])
    deep = (size - dist[on])[other]
    hi = deep > 0.5 * deep.max()
    return (f"別の糸どうしがめり込む所の、傾きの大きいほうの糸の傾き: 中央値 {np.median(at):.0f}°、深い半分は中央値 "
            f"{np.median(at[hi]):.0f}°（{at[hi].min():.0f}〜{at[hi].max():.0f}°）")


def said(p: Placed) -> str:
    return (f"絹糸 {p.size:.3f} d_f で: 同じ糸どうし {p.same} 組（最も深い {p.same_deepest:.3f} d_f）、"
            f"別の糸どうし {p.other} 組（最も深い {p.other_deepest:.3f} d_f）、{p.where}")


# --------------------------------------------------------------------------- a run

@dataclass
class Silks:
    lam: float
    unit: float
    k1: int
    held: int
    nodes: np.ndarray                # (80, planes, 2)
    yarn_of: np.ndarray
    ply_of: np.ndarray
    frozen: int
    phi: float
    ring: np.ndarray                 # (80, 2): the laid left end
    windows: list

    @property
    def h(self) -> float:
        return self.lam * self.unit / self.k1

    def save(self, lay: str = "plane") -> None:
        keys = sorted({k for v in self.windows for k in v})
        np.savez(run_path(self.lam, lay), lam=self.lam, unit=self.unit, k1=self.k1, held=self.held, nodes=self.nodes,
                 yarn_of=self.yarn_of, ply_of=self.ply_of, frozen=self.frozen, phi=self.phi, ring=self.ring,
                 **{"w_" + k: np.array([v.get(k, np.nan) for v in self.windows], dtype=object if k in ("placed",) else float)
                    for k in keys})


def load(lam: float, lay: str = "plane") -> Silks:
    with np.load(run_path(lam, lay), allow_pickle=True) as f:
        keys = [k[2:] for k in f.files if k.startswith("w_")]
        n = len(f["w_" + keys[0]]) if keys else 0
        windows = [{k: (f["w_" + k][i] if k == "placed" else float(f["w_" + k][i])) for k in keys} for i in range(n)]
        return Silks(lam=float(f["lam"]), unit=float(f["unit"]), k1=int(f["k1"]), held=int(f["held"]),
                     nodes=f["nodes"].copy(), yarn_of=f["yarn_of"].copy(), ply_of=f["ply_of"].copy(),
                     frozen=int(f["frozen"]), phi=float(f["phi"]), ring=f["ring"].copy(), windows=windows)


def p3_of(x: np.ndarray, yz: np.ndarray) -> np.ndarray:
    return np.concatenate([np.broadcast_to(x[None, :, None], yz.shape[:2] + (1,)), yz], axis=2)


def grow(prob, x: np.ndarray, sizes: list[float], log) -> tuple[np.ndarray, int, list, list]:
    """Task 083's stage-two loop over the sizes (Task 078's rounds, targets and jammed rule)."""
    rounds, history, pens = 0, [], []
    clock = time.perf_counter()
    for dia in sizes:
        prob.dia = dia
        last = dia >= 1.0
        try:
            x, r, _, h, q = prob.solve(x, log=log, max_rounds=30 if last else br.GROW_ROUNDS,
                                       target=br.PENETRATION_TARGET if last else br.GROW_TARGET * dia,
                                       settle=cr.SETTLED if last else math.inf, give_up=br.JAMMED * dia)
        except sv1.OutOfTime as e:
            e.size, e.pens, e.seconds = dia, pens, time.perf_counter() - clock
            e.nodes = prob.positions(prob.last_x if prob.last_x is not None else x)[:, :, 1:]
            raise
        rounds, history, pens = rounds + r, history + h, pens + q
        if log is not None:
            log(f"    silks {dia:.3f} d_f: overlap {q[-1]:.1e} d_f, {r} rounds, {time.perf_counter() - clock:.0f} s so far")
        if q[-1] > br.JAMMED * dia:
            raise br.Jammed(f"詰まった: 絹糸 {dia:.3f} d_f で {r} 回解いても重なり {q[-1]:.3f} d_f")
    return x, rounds, history, pens


def first_window(lam: float, log, threads: int, lay: str = "plane") -> Silks:
    one = w.load(METHOD, lam)                        # stage one's run: its window 0 is the first two cycles
    b = w.braid_of(METHOD, lam, w.WINDOW)
    ys, phi_one = ft.stage_one(b, w.PSI, solve_missing=False, ladder_from=w.TOP)
    k1 = one.k1
    x = np.arange(2 * k1 + 1) * one.h
    if np.abs(ys.stations - ys.stations[0] - x).max() > 1e-9:
        raise RuntimeError("stage one's planes are not the window's")
    first, yarn_of, ply_of, shrink = laid(b, ys, x, lay)
    off = float(np.abs(first[:, -1] - ft.turned(first[:, 0], phi_one)).max())
    if off > 1e-9:
        raise RuntimeError(f"the laid right end is not the laid left end turned by phi ({off:.1e} d_f)")
    clock = time.perf_counter()
    prob = w.Held(x, first, 1, clock + TIME_LIMIT, threads)
    p3 = p3_of(x, first)
    at_laid = placed(prob, p3, yarn_of, shrink, b.cycle, b.unit)
    at_full = placed(prob, p3, yarn_of, 1.0, b.cycle, b.unit)
    if log is not None:
        log(f"  window 0 laid ({lay}; tube {ys.tube / b.unit:.3f} D, shrink {shrink:.3f}): {said(at_laid)}")
        log(f"    at full size: {said(at_full)}")
    sizes, d = [], shrink
    while d < 1.0 - 1e-9:
        sizes.append(d)
        d *= br.GROW_STEP
    sizes.append(1.0)
    try:
        xs, rounds, history, pens = grow(prob, prob.initial(), sizes, log)
    except sv1.OutOfTime as e:
        os.makedirs(w.RUNS, exist_ok=True)
        np.savez(partial_path(lam, lay), x=x, nodes=e.nodes, yarn_of=yarn_of, size=e.size, seconds=e.seconds, window=0)
        raise
    solved = prob.positions(xs)[:, :, 1:]
    phi = phi_one + prob.turn_of(xs)
    ring = first[:, 0].copy()
    s = Silks(lam=lam, unit=b.unit, k1=k1, held=max(2, int(math.ceil(1.0 / one.h - 1e-9)) + 1), nodes=solved,
              yarn_of=yarn_of, ply_of=ply_of, frozen=1, phi=phi, ring=ring, windows=[])
    s.windows.append(dict(seconds=time.perf_counter() - clock, rounds=float(rounds), overlap=pens[-1], total=history[-1],
                          phi=math.degrees(phi), screw=math.nan, delta=math.degrees(prob.turn_of(xs)), size=1.0,
                          laid_same=at_laid.same_deepest, laid_other=at_laid.other_deepest,
                          placed=f"{said(at_laid)}／満の太さで {said(at_full)}"))
    return s


def advance(s: Silks, log, threads: int, lay: str = "plane") -> None:
    m, k1, hp = s.frozen, s.k1, s.held
    g0, g_end, g1 = m * k1 - (hp - 1), (m + 1) * k1, (m + 2) * k1
    screw, fit = ft.end_turn(s.nodes[:, m * k1], s.nodes[:, g_end])
    first = np.concatenate([s.nodes[:, g0:g_end + 1], ft.turned(s.nodes[:, m * k1 + 1:g_end + 1], screw)], axis=1)
    first[:, -1] = ft.turned(s.ring, s.phi + screw)
    x = np.arange(g0, g1 + 1) * s.h
    clock = time.perf_counter()
    prob = w.Held(x, first, hp, clock + TIME_LIMIT, threads)
    at = placed(prob, p3_of(x, first), s.yarn_of, 1.0, s.lam * s.unit, s.unit)
    if log is not None:
        log(f"  window {m}: planes {g0}-{g1} ({hp} held), screw {math.degrees(screw):+.2f} deg; copied: {said(at)}")
    try:
        xs, rounds, history, pens = grow(prob, prob.initial(), [1.0], log)
    except sv1.OutOfTime as e:
        np.savez(partial_path(s.lam, lay), x=x, nodes=e.nodes, yarn_of=s.yarn_of, size=e.size, seconds=e.seconds, window=m)
        raise
    solved = prob.positions(xs)[:, :, 1:]
    if np.abs(solved[:, :hp] - first[:, :hp]).max() > 1e-9:
        raise RuntimeError("a held plane moved")
    if s.nodes.shape[1] < g1 + 1:
        s.nodes = np.concatenate([s.nodes, np.full((len(s.nodes), g1 + 1 - s.nodes.shape[1], 2), np.nan)], axis=1)
    s.nodes[:, m * k1 + 1:g1 + 1] = solved[:, hp:]
    delta = prob.turn_of(xs)
    s.phi = s.phi + screw + delta
    s.frozen = m + 1
    s.windows.append(dict(seconds=time.perf_counter() - clock, rounds=float(rounds), overlap=pens[-1],
                          total=history[-1], phi=math.degrees(s.phi), screw=math.degrees(screw),
                          delta=math.degrees(delta), size=1.0, laid_same=at.same_deepest, laid_other=at.other_deepest,
                          placed=f"写した形で {said(at)}"))
    if log is not None:
        log(f"    window {m}: overlap {pens[-1]:.1e} d_f, {rounds} rounds, phi {math.degrees(s.phi):.2f} deg, "
            f"{time.perf_counter() - clock:.0f} s")


def run(lam: float, windows: int, threads: int, lay: str = "plane") -> str:
    log, f = ft._logger(f"silks_{METHOD}_lam{lam:g}_n{w.N}{'' if lay == 'plane' else '_' + lay}.log")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks N = {w.N}, {METHOD}, lambda = {lam:g} D, {windows} windows, "
        f"laid {lay} (pid {os.getpid()}, {threads} threads, {TIME_LIMIT} s a window)")
    try:
        if os.path.exists(run_path(lam, lay)):
            s = load(lam, lay)
            log(f"  went on from {s.frozen} frozen cycles")
        else:
            s = first_window(lam, log, threads, lay)
            s.save(lay)
            log(f"  window 0: overlap {s.windows[0]['overlap']:.1e} d_f, phi {s.windows[0]['phi']:.2f} deg, "
                f"{s.windows[0]['seconds']:.0f} s; {s.held} planes held after it")
        while s.frozen < windows:
            advance(s, log, threads, lay)
            s.save(lay)
        msg = f"done: {s.frozen} cycles frozen, phi {math.degrees(s.phi):.2f} deg"
    except sv1.OutOfTime as e:
        last = f"、その前の大きさの最後のめり込み {e.pens[-1]:.3f} d_f" if getattr(e, "pens", None) else ""
        msg = (f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）、絹糸 {getattr(e, 'size', math.nan):.3f} d_f を解いている途中"
               f"（{getattr(e, 'seconds', math.nan):.0f} 秒）{last}")
    except br.Jammed as e:
        msg = f"Jammed: {e}"
    log(f"  {msg}")
    f.close()
    return f"silks lambda = {lam:g} D: {msg}"


# ------------------------------------------------------------------------- measures

def as_run(s: Silks) -> w.Run:
    """The yarns' centroids (the mean of each yarn's silks in each plane) as a stage-one run, for Task 087's table,
    orders and joints."""
    k = int(s.yarn_of.max()) + 1
    c = np.stack([s.nodes[s.yarn_of == i].mean(0) for i in range(k)])
    return w.Run(method=METHOD, lam=s.lam, unit=s.unit, tube=1.0, k1=s.k1, held=s.held, nodes=c, frozen=s.frozen,
                 phi=s.phi, ring=c[:, 0], windows=s.windows)


def overlap(s: Silks) -> float:
    x = np.arange(s.nodes.shape[1]) * s.h
    prob = br._Problem(x, s.nodes)
    ij, dist = prob.overlaps(p3_of(x, s.nodes))
    return float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0


def drawn(s: Silks, sl: slice) -> SimpleNamespace:
    x = np.arange(s.nodes.shape[1])[sl] * s.h
    return SimpleNamespace(nodes=p3_of(x, s.nodes[:, sl]), yarn_of=s.yarn_of, ply_of=s.ply_of)


def checks(s: Silks) -> list[tuple[str, bool, str]]:
    r = as_run(s)
    out = []
    left = float(np.abs(s.nodes[:, 0] - s.ring).max())
    out.append(("左端は置いた並びのまま", left <= 1e-12, f"{left:.1e} d_f"))
    right = float(np.abs(s.nodes[:, -1] - ft.turned(s.ring, s.phi)).max())
    out.append(("右端は端の並びを φ だけ回したもの", right <= 1e-9, f"{right:.1e} d_f"))
    pen = overlap(s)
    out.append(("最大めり込み ≤ 1e-3 d_f（解いた区間すべて、継ぎ目を含む）", pen <= TOLERANCE, f"{pen:.1e} d_f"))
    (same, total, solved, planned), (pairs_ok, pairs) = w.orders(r)
    out.append(("どの交差も、出会う所すべてが順に初めの形と同じ上下（上＝内、糸の重心で）",
                same == total and solved == planned, f"{same} / {total} 交差、出会い {solved}（初めの形 {planned}）"))
    out.append(("交差の上下の順が、どの組でも手順どおり（糸の重心で）", pairs_ok == pairs, f"{pairs_ok} / {pairs} 組"))
    at, elsewhere = w.joints(as_run(s))
    out.append(("糸は継ぎ目で途切れない（重心の一歩）", at <= 1.5 * elsewhere, f"継ぎ目 {at:.3f} D、ほか {elsewhere:.3f} D"))
    colour = np.repeat(s.yarn_of[:, None], s.nodes.shape[1], axis=1)
    one = bool(np.all(colour == colour[:, :1])) and not np.isnan(s.nodes).any()
    out.append(("どの絹糸も端から端まで1色", one, f"{len(s.nodes)} 本"))
    return out


def report(lam: float, lay: str, pictures: bool) -> tuple[int, int]:
    """Stage two's table for one way of laying: the overlap as laid, where a stopped window was left, and the
    solve if window 0 was solved. Returns (the checks run, the checks failed): none are run when nothing was solved."""
    one = w.load(METHOD, lam)
    b = w.braid_of(METHOD, lam, w.WINDOW)
    ys, phi_one = ft.stage_one(b, w.PSI, solve_missing=False, ladder_from=w.TOP)
    x = np.arange(2 * one.k1 + 1) * one.h
    first, yarn_of, _, shrink = laid(b, ys, x, lay)
    prob = br._Problem(x, first)
    p3 = p3_of(x, first)
    lean = lean_of(ys.solved, x)
    name = {"plane": "指示書の置き方（各面に最密 10 本）", "swept": "078 の置き方（道筋に直交に掃く。確かめ）"}[lay]
    print(f"## 二段目 N = {w.N}、{METHOD}、λ = {lam:g} D、{name}")
    print(f"窓 0 に置いた時点（{shrink:.3f} d_f）: {said(placed(prob, p3, yarn_of, shrink, b.cycle, b.unit))}")
    print(f"  {where_same(prob, p3, yarn_of, shrink, lean)}")
    print(f"  満の太さなら: {said(placed(prob, p3, yarn_of, 1.0, b.cycle, b.unit))}")
    if os.path.exists(partial_path(lam, lay)):
        with np.load(partial_path(lam, lay)) as f:
            px, pn, py, size, secs, win = (f["x"], f["nodes"], f["yarn_of"], float(f["size"]), float(f["seconds"]),
                                           int(f["window"]))
        pp3 = p3_of(px, pn)
        pprob = br._Problem(px, pn)
        print(f"時間切れの窓 {win}（{secs:.0f} 秒、絹糸 {size:.3f} d_f を解いている途中）の残り: "
              f"{said(placed(pprob, pp3, py, size, b.cycle, b.unit))}")
        if win == 0:
            print(f"  {where_same(pprob, pp3, py, size, lean)}")
            print(f"  {where_other(pprob, pp3, py, size, lean)}")
    if not os.path.exists(run_path(lam, lay)):
        print(f"窓 0 が解けていない（ログを見ること）。検査はしていない")
        return 0, 0
    s = load(lam, lay)
    r = as_run(s)
    rows = w.cycle_rows(r)
    at = w.settled_at(rows)
    print(f"解けた: 固めたサイクル {s.frozen}、φ {math.degrees(s.phi):.2f}°、窓 0 の後は {s.held} 面を固定")
    print("\n".join(w.table(r, rows)).replace("（管の）", "（d_f）"))
    print(f"落ち着いた（糸の重心の、前との形の差 < D/20）: {'サイクル ' + str(at) if at is not None else '落ち着いていない'}")
    for i, v in enumerate(s.windows):
        print(f"  窓 {i}: {v['seconds']:.0f} 秒、{v['rounds']:.0f} 回、めり込み {v['overlap']:.1e} d_f、φ {v['phi']:.2f}°。置いた時点: {v['placed']}")
    run_, failed = 0, 0
    for name_, ok, said_ in checks(s):
        run_ += 1
        failed += not ok
        print(f"  {'OK' if ok else 'NG'}  {name_}: {said_}")
    if pictures:
        img, _ = w.render(drawn(s, slice(0, s.nodes.shape[1])), 120.0)
        os.makedirs(w.PEEK, exist_ok=True)
        path = os.path.join(w.PEEK, f"stage-two-{METHOD}-{lam:g}{'' if lay == 'plane' else '-' + lay}.png")
        img.save(path)
        print("絵:", path)
    return run_, failed


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "table"))
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--windows", type=int, default=4)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--lay", choices=LAYS, default="plane")
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "run":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), run(a.lam, a.windows, a.threads, a.lay), time.strftime("%H:%M:%S"))
        return
    run_, failed = 0, 0
    for lay in LAYS:
        n, f = report(a.lam, lay, not a.no_pictures)
        run_, failed = run_ + n, failed + f
        print()
    print("no checks run (nothing solved)" if run_ == 0 else
          "all checks passed" if failed == 0 else f"{failed} of {run_} checks failed")


if __name__ == "__main__":
    main(sys.argv[1:])
