"""Task 091: 八つ金剛組's stage two (the silks, N = 10, d_f) as a repeat, solved again on finer planes.

    .build/task075/venv/bin/python Scripts/task091/finer.py first --lam 3
    .build/task075/venv/bin/python Scripts/task091/finer.py solve --lam 3 [--threads 4]
    .build/task075/venv/bin/python Scripts/task091/finer.py table [--no-pictures] [--no-wt]

**The first shape**: Task 090's solve at lambda (64 planes a cycle, two cycles a section) with FACTOR - 1 planes put
between each two of its planes, every silk by its own: y and z each interpolated in x through the silk's points, the
section's own and EXTEND planes of the sections before and after it (turned by -psi and psi), so that it goes on
smoothly across the seam. The interpolation is PCHIP (a cubic that keeps the shape of the points: it does not go
beyond them between two). 090's planes are kept where they are, and so is the seam: the new last plane is 090's last
plane, the first turned by psi. `first` makes it also with the cubic spline and Akima's and says the overlaps: the
cubic spline goes beyond the points beside the long steps (3 D: 0.59 d_f off 090's straight pieces, overlaps 0.38 d_f
deep, 1102 pairs deeper than 0.1; PCHIP: 0.38 d_f off, 0.12 deep, 7 pairs).

**Passing through**: between two of 090's planes the two silks of a pair are straight there, and the line between
them turns by the short angle between its two ends; on the new planes it turns by the sum of the short angles of the
pieces. Where the two differ by a whole turn, the interpolation took one silk through the other in that gap. There (and only
there) the new planes of both silks are put back on 090's straight pieces (`straightened`), and this is done again
until nothing passes. The pairs and gaps are kept and said.

**The solve**: Task 089's repeat (`Periodic`: the last plane the first turned by psi, psi free, the overlaps counted to
the next section beside it, Task 090's `copy_planes`), the silks d_f from the start (Task 088's `grow` with the one
size 1.0), Task 090's first stiffness (MU_RUNG). LIMIT a solve.

**Steps** (the instructions' 2.): how far a silk goes across the braid (in y and z, square to x) from a plane to the
next, on 64 and 128 planes. A step of d_f is a lean of 80 deg on 090's 3 D planes and 85 deg on the finer ones, so the
same counts are also given as **runs across**: the steps where the silk leans more than RUN_LEAN from the axis, taken
together where they follow each other, and how far across each run goes (it does not depend on the planes).

**Measures**: Task 090's `measure` (Task 089's per cycle, the band and colour period over width on the section copied
to about READ_LENGTH D), on both plane counts; the checks are Task 090's with the meetings read on the finer planes.

Units: d_f = 1; x along the section from its first plane.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import Akima1DInterpolator, CubicSpline, PchipInterpolator

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task090"))
import tighten as tg  # noqa: E402  (Task 090; through it Tasks 089, 088, 087)

pd = tg.pd
w, sw, two87, ft, br, pp, oi, sv1 = pd.w, pd.sw, pd.two87, pd.ft, pd.br, pd.pp, pd.oi, pd.sv1

METHOD = "8S"
YARNS = 8
LAMS = (3.0, 2.75)
COARSE = 64                             # planes a cycle in Task 090
FACTOR = 2                              # 128 planes a cycle
EXTEND = 6                              # planes of the sections before and after that the interpolation sees
INTERP = "pchip"                        # the interpolation the first shape is made with (see the module's doc)
INTERPOLATIONS = {"pchip": PchipInterpolator, "spline": CubicSpline, "akima": Akima1DInterpolator}
LIMIT = 60 * 60                         # s: a solve
TOLERANCE = 1e-3                        # d_f
RUN_LEAN = 80.0                         # deg: a step leaning more than this from the axis is part of a run across
ZOOM_PX = 18.0                          # px a d_f in the zoomed picture
BUILD = os.path.join(ft.REPO, ".build", "task091")
oi.BUILD = BUILD
oi.use(w.READING)                       # logs to .build/task091/logs/inside
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")
pd.PEEK = PEEK                          # Task 089's compare picture, drawn for this task
FONT = tg.FONT


# ----------------------------------------------------------------------------- the first shape

def extended(s: pd.Solved, extend: int = EXTEND) -> tuple[np.ndarray, np.ndarray]:
    """(x, yz (F, extend + n + 1 + extend, 2)): the section with `extend` planes of the section before (turned by
    -psi) and after (turned by psi) it."""
    n, L = s.n, float(s.t[-1])
    before = ft.turned(s.nodes[:, n - extend:n], -s.psi)
    after = ft.turned(s.nodes[:, 1:extend + 1], s.psi)
    x = np.concatenate([s.t[n - extend:n] - L, s.t, s.t[1:extend + 1] + L])
    return x, np.concatenate([before, s.nodes, after], axis=1)


def splined(s: pd.Solved, factor: int = FACTOR, kind: str = INTERP) -> tuple[np.ndarray, np.ndarray]:
    """(t, yz (F, factor n + 1, 2)): every silk's interpolation (y and z each, in x) at factor n + 1 planes over the
    section."""
    x, yz = extended(s)
    t = np.linspace(0.0, float(s.t[-1]), factor * s.n + 1)
    out = INTERPOLATIONS[kind](x, yz, axis=1)(t)
    out[:, ::factor] = s.nodes                  # the interpolation goes through them; kept exactly
    return t, out


def straight(s: pd.Solved, factor: int = FACTOR) -> np.ndarray:
    """(F, factor n + 1, 2): the new planes on 090's straight pieces."""
    a, b = s.nodes[:, :-1], s.nodes[:, 1:]
    f = (np.arange(factor) / factor)[None, None, :, None]
    out = (a[:, :, None] + f * (b - a)[:, :, None]).reshape(s.nodes.shape[0], -1, 2)
    return np.concatenate([out, s.nodes[:, -1:]], axis=1)


def turns(yz: np.ndarray) -> np.ndarray:
    """(F, F, P - 1): the short angle the line between each two silks turns by from a plane to the next (rad)."""
    rel = yz[None, :, :, :] - yz[:, None, :, :]
    a, c = rel[:, :, :-1], rel[:, :, 1:]
    return np.arctan2(a[..., 0] * c[..., 1] - a[..., 1] * c[..., 0], (a * c).sum(axis=-1))


def passings(fine: np.ndarray, coarse: np.ndarray, factor: int = FACTOR) -> np.ndarray:
    """(m, 3) [i, j, gap], i < j: the pairs and 090's gaps where the fine planes take one silk through the other."""
    tc = turns(coarse)
    tf = turns(fine)
    tf = tf.reshape(tf.shape[0], tf.shape[1], -1, factor).sum(axis=-1)
    off = np.rint((tf - tc) / (2.0 * math.pi)).astype(int)
    i, j, g = np.nonzero(off)
    keep = i < j
    return np.stack([i[keep], j[keep], g[keep]], axis=1)


def straightened(fine: np.ndarray, coarse_straight: np.ndarray, where: np.ndarray, factor: int = FACTOR) -> np.ndarray:
    out = fine.copy()
    for i, j, g in where:
        for f in (i, j):
            out[f, g * factor + 1:(g + 1) * factor] = coarse_straight[f, g * factor + 1:(g + 1) * factor]
    return out


def first_shape(s: pd.Solved, factor: int = FACTOR, kind: str = INTERP) -> tuple[np.ndarray, np.ndarray, dict]:
    """(t, yz, what was done): the interpolated section with the gaps where it passed put back on 090's straight
    pieces."""
    t, fine = splined(s, factor, kind)
    line = straight(s, factor)
    found = passings(fine, s.nodes, factor)
    done = []
    rounds = 0
    while True:
        where = passings(fine, s.nodes, factor)
        if not len(where):
            break
        rounds += 1
        if rounds > 20:
            raise pd.PassedThrough("寄せ直しても通り抜けが消えない")
        fine = straightened(fine, line, where, factor)
        done.append(where)
    put_back = np.concatenate(done) if done else np.zeros((0, 3), dtype=int)
    twist = pd.twist(fine, s.nodes)
    gaps = sorted({(int(i), int(g)) for i, j, g in put_back} | {(int(j), int(g)) for i, j, g in put_back})
    moved = float(np.linalg.norm(fine - line, axis=-1).max())
    info = dict(spline_passings=found, put_back=np.array(gaps, dtype=int).reshape(-1, 2), put_back_rounds=rounds,
                twist_first=twist[1], spline_off_line=moved)
    return t, fine, info


def describe_passings(found: np.ndarray, s: pd.Solved) -> str:
    if not len(found):
        return "無い"
    parts = []
    rad = np.linalg.norm(s.nodes, axis=-1) / s.unit
    step = np.linalg.norm(np.diff(s.nodes, axis=1), axis=2)
    for i, j, g in found:
        parts.append(f"絹糸 {i}（糸 {s.yarn_of[i]}）と {j}（糸 {s.yarn_of[j]}）、090 の面 {g}〜{g + 1}（軸から {rad[i, g]:.2f}・"
                     f"{rad[j, g]:.2f} D、その一歩 {step[i, g]:.2f}・{step[j, g]:.2f} d_f）")
    return f"{len(found)} 組: " + "; ".join(parts)


# ------------------------------------------------------------------------------------ solve

def run_path(lam: float, tag: str = "") -> str:
    return os.path.join(RUNS, f"finer_{METHOD}_lam{lam:g}_k{FACTOR * COARSE}{'_' + tag if tag else ''}.npz")


def overlap_counts(prob, p3: np.ndarray) -> str:
    ij, dist = prob.overlaps(p3)
    pen = prob.dia - dist
    return (f"最も深い {max(0.0, float(pen.max())) if len(pen) else 0.0:.3f} d_f、0.1 より深い組 {int((pen > 0.1).sum())}・"
            f"0.05 より {int((pen > 0.05).sum())}・0.01 より {int((pen > 0.01).sum())}")


def first_report(lam: float) -> list[str]:
    """The first shape made each way (the instructions' 1.: overlaps and passings where it is made)."""
    s = tg.load(lam)
    prob0, p30 = tg.problem_at(s.t, s.nodes, s.psi)
    at0 = two87.placed(prob0, p30, s.yarn_of, 1.0, lam * s.unit, s.unit)
    out = [f"{lam:g} D: 090 の解き（64 面）: {two87.said(at0)}"]
    for kind in INTERPOLATIONS:
        t, yz, info = first_shape(s, FACTOR, kind)
        prob = pd.Periodic(t, yz, s.psi, copy=tg.copy_planes(float(t[1] - t[0])))
        p3 = prob.positions(prob.initial())
        out.append(f"  {kind}{'（使うもの）' if kind == INTERP else ''}: 通り抜けを作った所 "
                   f"{describe_passings(info['spline_passings'], s)}。寄せ直した絹糸と隙間 {len(info['put_back'])}"
                   f"（{info['put_back_rounds']} 回）、寄せ直したあとの通り抜け {info['twist_first']} 組。090 の線分から離れた最大 "
                   f"{info['spline_off_line']:.3f} d_f。めり込み {overlap_counts(prob, p3)}")
    return out


def solve(lam: float, threads: int) -> str:
    log, f = ft._logger(f"finer_{METHOD}_lam{lam:g}.log")
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} finer {METHOD} lambda = {lam:g} D, {FACTOR * COARSE} planes a cycle "
        f"(pid {os.getpid()}, {threads} threads, {LIMIT} s)")
    s = tg.load(lam)
    t, first, info = first_shape(s)
    h = float(t[1] - t[0])
    log(f"  spline passings: {describe_passings(info['spline_passings'], s)}")
    log(f"  put back {len(info['put_back'])} silk-gaps in {info['put_back_rounds']} rounds; passings after "
        f"{info['twist_first']}; spline off 090's pieces {info['spline_off_line']:.3f} d_f at most")
    meta = dict(lam=lam, t=t, first=first, psi_start=s.psi, factor=FACTOR, **info)
    if info["twist_first"]:
        f.close()
        raise pd.PassedThrough(f"初めの形で絹糸が絹糸を通った（{info['twist_first']} 組）")
    prob = pd.Periodic(t, first, s.psi, deadline=clock + LIMIT, threads=threads, copy=tg.copy_planes(h))
    prob.mu = tg.MU_RUNG
    at = two87.placed(prob, prob.positions(prob.initial()), s.yarn_of, 1.0, lam * s.unit, s.unit)
    log(f"  h {h:.4f} d_f, {prob.copy} planes beside; first shape: {two87.said(at)}")
    meta.update(first_same=at.same_deepest, first_other=at.other_deepest, first_same_n=at.same,
                first_other_n=at.other, copy=prob.copy)
    os.makedirs(RUNS, exist_ok=True)
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), [1.0], log)
    except (sv1.OutOfTime, br.Jammed) as e:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        kind = "jammed" if isinstance(e, br.Jammed) else "time"
        np.savez(run_path(lam, "stopped"), nodes=prob.section(xl), psi=prob.psi_of(xl), kind=kind,
                 seconds=time.perf_counter() - clock, last_pen=e.pens[-1] if e.pens else math.nan,
                 pens=np.array(e.pens), **meta)
        msg = (f"{'詰まった' if kind == 'jammed' else '時間切れ'}（{time.perf_counter() - clock:.0f} 秒、"
               f"最後のめり込み {e.pens[-1] if e.pens else math.nan:.3f} d_f）")
        log(f"  {msg}")
        f.close()
        return f"finer {lam:g} D: {msg}"
    yz = prob.section(xs)
    passed = pd.twist(yz, first)
    secs = time.perf_counter() - clock
    np.savez(run_path(lam), nodes=yz, psi=prob.psi_of(xs), seconds=secs, rounds=rounds, history=np.array(history),
             pens=np.array(pens), overlap=pens[-1], passed=passed[1], **meta)
    msg = (f"solved: overlap {pens[-1]:.1e} d_f, psi {math.degrees(s.psi):+.3f} -> {math.degrees(prob.psi_of(xs)):+.3f} deg, "
           f"silks through silks {passed[1]} pairs, {rounds} rounds, {secs:.0f} s")
    log(f"  {msg}")
    f.close()
    return f"finer {lam:g} D: {msg}"


# ---------------------------------------------------------------------------- loading

def load(lam: float, tag: str = "") -> tuple[pd.Solved, dict]:
    """(the finer solve as Task 089's Solved, its file)."""
    with np.load(run_path(lam, tag)) as f:
        g = {k: f[k] for k in f.files}
    s = replace(tg.load(lam), t=g["t"], nodes=g["nodes"], psi=float(g["psi"]), first=g["first"],
                k1=FACTOR * COARSE, seconds=float(g["seconds"]), rounds=int(g.get("rounds", len(g["pens"]))),
                overlap=float(g.get("overlap", g["last_pen"] if "last_pen" in g else math.nan)),
                passed=int(g.get("passed", 0)), twist_first=int(g["twist_first"]), psi087=float(g["psi_start"]))
    return s, g


def as_first(s128: pd.Solved) -> pd.Solved:
    return replace(s128, nodes=s128.first)


# ------------------------------------------------------------------------------- steps

def steps(s: pd.Solved) -> np.ndarray:
    """(F, n): how far each silk goes square to x from a plane to the next (d_f)."""
    return np.linalg.norm(np.diff(s.nodes, axis=1), axis=2)


def runs_across(s: pd.Solved, lean: float = RUN_LEAN) -> list[tuple[int, int, int, float]]:
    """[(silk, first step, steps, how far across, d_f)]: the runs of steps leaning more than `lean` from the axis."""
    st = steps(s)
    steep = st > s.h * math.tan(math.radians(lean))
    out = []
    for i in range(st.shape[0]):
        k = 0
        while k < st.shape[1]:
            if steep[i, k]:
                a = k
                while k < st.shape[1] and steep[i, k]:
                    k += 1
                out.append((i, a, k - a, float(st[i, a:k].sum())))
            else:
                k += 1
    return out


def step_row(name: str, s: pd.Solved) -> str:
    st = steps(s)
    big = st > 1.0
    ra = runs_across(s)
    far = np.array([r[3] for r in ra]) if ra else np.zeros(1)
    lean = np.degrees(np.arctan(st.max() / s.h))
    return (f"| {name} | {s.k1} | {s.h:.4f} | {st.max():.2f} | {np.percentile(st, 99):.2f} | {int(big.sum())}（{int(big.any(axis=1).sum())} 本） | "
            f"{lean:.1f}° | {len(ra)} | {far.max():.2f} | {np.percentile(far, 99) if ra else 0.0:.2f} | {int((far > 1.0).sum())} |")


STEP_HEAD = ["| 形 | 1 サイクルの面 | 面の間隔 h（d_f） | 一歩の最大（d_f） | 上位 1%（99%） | 1 d_f を超える一歩（その絹糸の数） | "
             f"最大の一歩の傾き | {RUN_LEAN:.0f}° より寝た連なりの数 | 連なりが横へ行く最大（d_f） | 上位 1% | 1 d_f を超える連なり |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]


def largest_step(s: pd.Solved) -> tuple[int, int]:
    st = steps(s)
    i, k = np.unravel_index(np.argmax(st), st.shape)
    return int(i), int(k)


def same_place(s64: pd.Solved, s128: pd.Solved, i: int, k: int) -> str:
    """What the finer solve does where 090's largest step was: the steps of silk i over the same stretch of x."""
    st64 = steps(s64)[i, k]
    st = steps(s128)[i, FACTOR * k:FACTOR * (k + 1)]
    wide = steps(s128)[i, max(0, FACTOR * k - 4):FACTOR * (k + 1) + 4]
    rad64 = np.linalg.norm(s64.nodes[i, k:k + 2], axis=-1) / s64.unit
    return (f"絹糸 {i}（糸 {s64.yarn_of[i]}）、090 の面 {k}〜{k + 1}（軸から {rad64[0]:.2f} → {rad64[1]:.2f} D）: 64 面の一歩 {st64:.2f} d_f。"
            f"128 面の同じ x の 2 歩 {' + '.join(f'{v:.2f}' for v in st)} = {st.sum():.2f} d_f（前後 4 歩も入れると "
            f"{' '.join(f'{v:.2f}' for v in wide)}）")


# ------------------------------------------------------------------------------ checks

def meetings_fine(s: pd.Solved, r: w.Run) -> tuple[int, int, int, int]:
    """Task 090's meetings_cyclic, the silks read on their own (finer) planes: stage one's planes over the section
    stand at x = t, the section's FACTOR times as many between the same ends."""
    planes = r.nodes.shape[1]
    b = w.braid_of(METHOD, tg.START, (planes - 1) // r.k1)
    t = np.arange(planes) * r.h - b.length / 2.0
    pl = ft.plan_of(b, w.PSI, t)
    ang = w.angles(r)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    sl = slice(s.a * r.k1, (s.a + pd.CYCLES) * r.k1 + 1)
    one = oi.meetings(t[sl], ang[:, sl], np.linalg.norm(r.nodes[:, sl], axis=-1), pl)
    t2 = np.linspace(t[sl][0], t[sl][-1], s.n + 1)
    c = pd.centroids(s.nodes, s.yarn_of)
    a2 = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    a2 += 2.0 * math.pi * np.round((ang[:, sl][:, :1] - a2[:, :1]) / (2.0 * math.pi))
    two = oi.meetings(t2, a2, np.linalg.norm(c, axis=-1), pl)
    seen, pairs = set(), []
    for cr_, x, y in zip(pl.crossings, one, two):
        lo, hi = sorted((cr_.over, cr_.under))
        key = (lo, hi, cr_.level if cr_.over == lo else -cr_.level)
        if key in seen or not (len(x) or len(y)):
            continue
        seen.add(key)
        flip = 1 if cr_.over == lo else -1
        pairs.append((tuple(flip * v for v in x), tuple(flip * v for v in y)))

    def same(x: tuple, y: tuple) -> bool:
        return len(x) == len(y) and any(x[k:] + x[:k] == y for k in range(max(1, len(x))))
    return sum(same(x, y) for x, y in pairs), len(pairs), sum(len(y) for _, y in pairs), sum(len(x) for x, _ in pairs)


def checks(s: pd.Solved, s64: pd.Solved, r: w.Run) -> list[tuple[str, bool, str]]:
    out = []
    end, deepest, deep_seam, step_seam, step_else = pd.seam(s)
    out.append(("継ぎ目で絹糸が切れていない", end <= 1e-9,
                f"{end:.1e} d_f。継ぎ目をまたぐ一歩は最大 {step_seam:.3f} d_f（ほかは最大 {step_else:.3f}）"))
    out.append(("最大めり込み ≤ 1e-3 d_f（隣の区間とのあいだも。解いた形で測り直す）", deepest <= TOLERANCE,
                f"{deepest:.1e} d_f（継ぎ目をまたぐ組だけで {deep_seam:.1e}）"))
    out.append(("初めの形を作る段で絹糸が絹糸を通っていない（補間して寄せ直した形と 090 の解き）", s.twist_first == 0,
                f"{s.twist_first} 組"))
    out.append(("解きで絹糸が絹糸を通っていない（解いた形と初めの形。両端の回りも数える）", s.passed == 0, f"{s.passed} 組"))
    same, n, m2, m1 = meetings_fine(s, r)
    out.append(("交差で出会う所の順と上下が、一段目の同じ区間と同じ（区間の中の並びは継ぎ目をまたいで回してよい）",
                same == n and m2 == m1, f"{same} / {n}（2 本と段の組）、出会い {m2}（一段目 {m1}）"))
    cent = pd.centroids(s.nodes, s.yarn_of)
    ang = np.unwrap(np.arctan2(cent[..., 1], cent[..., 0]), axis=1)
    turn = np.degrees(ang[:, -1] - ang[:, 0])
    out.append(("8本とも同じ向きに回る（区間の端から端まで）", bool(np.all(turn > 0) or np.all(turn < 0)),
                " ".join(f"{v:+.1f}" for v in turn) + "°"))
    tw = pd.twist(cent, pd.centroids(s64.nodes, s64.yarn_of))
    out.append(("糸（重心）どうしの巻き合いが 64 面の解き（090）と同じ", tw[1] == 0, f"最大の差 {tw[0]:.2f} 回、{tw[1]} 組"))
    tws = pd.twist(s.nodes, s64.nodes)
    out.append(("（足した検査）絹糸どうしの巻き合いが 64 面の解き（090）と同じ", tws[1] == 0, f"最大の差 {tws[0]:.2f} 回、{tws[1]} 組"))
    return out


# ---------------------------------------------------------------------------- pictures

def bundle_step(s: pd.Solved) -> tuple[int, int, float]:
    """(yarn, gap, d_f): the yarn and the gap between two planes where the yarn's silks step farthest together (the sum
    of its silks' steps longer than d_f there). The horizontal cuts seen in Task 090's pictures are such places: a
    bundle's silks turning together, from one plane to the next, from the outside of the braid to the inside."""
    st = steps(s)
    long = np.where(st > 1.0, st, 0.0)
    per = np.stack([long[s.yarn_of == y].sum(axis=0) for y in range(YARNS)])
    y, g = np.unravel_index(np.argmax(per), per.shape)
    return int(y), int(g), float(per[y, g])


def facing(s: pd.Solved, y: int, g: int) -> float:
    """The turn about the axis that brings yarn y's centroid, half way across gap g, to face the viewer (at -y)."""
    c = pd.centroids(s.nodes, s.yarn_of)[y]
    at = 0.5 * (c[g] + c[g + 1])
    return math.pi - math.atan2(at[1], at[0])


def window(s: pd.Solved, xc: float, turn: float, cycles: float) -> SimpleNamespace:
    """The silks over `cycles` cycles of x centred on xc (the section copied three times, xc in the middle copy), all
    turned about the axis by `turn`."""
    x3, n3 = pd.copied(s, 3)
    half = cycles * s.lam * s.unit / 2.0
    pick = np.abs(x3 - xc) <= half + 1e-9
    return SimpleNamespace(nodes=sw.p3_of(x3[pick], ft.turned(n3[:, pick], turn)), yarn_of=s.yarn_of, ply_of=s.ply_of)


def zoom_image(ns: SimpleNamespace, px_per: float, mark_x: float) -> Image.Image:
    """Standing (x down), px_per px a d_f, a red mark on the left at mark_x."""
    w.check_colours(ns)
    img, px = w.render(ns, px_per * w.outline(ns.nodes), height_widths=1.4)
    draw = ImageDraw.Draw(img)
    xp = (mark_x - float(ns.nodes[..., 0].min())) * px
    draw.polygon([(xp - 8, img.height - 1), (xp + 8, img.height - 1), (xp, img.height - 16)], fill=(200, 30, 30))
    return img.transpose(Image.Transpose.ROTATE_270)


def zoom_picture(pairs: list[tuple[pd.Solved, pd.Solved]], cycles: float = 2.0) -> tuple[str, list[str]]:
    """For each lambda, where 090's bundle steps farthest (`bundle_step`): 64 and 128 planes side by side, the same
    stretch of x, the same scale, turned the same so that the yarn faces the viewer there; a red mark at the gap.
    (path, what each panel shows)."""
    font = ImageFont.truetype(FONT, 17) if os.path.exists(FONT) else ImageFont.load_default()
    panels, said = [], []
    for s64, s128 in pairs:
        y, g, far = bundle_step(s64)
        turn = facing(s64, y, g)
        L = float(s64.t[-1])
        xc = 0.5 * float(s64.t[g] + s64.t[g + 1]) + L
        for name, s in (("64 面（090）", s64), ("128 面（091）", s128)):
            panels.append((f"{s.lam:g} D・{name}", f"糸 {y}・090 の面 {g}〜{g + 1}", zoom_image(window(s, xc, turn, cycles), ZOOM_PX, xc)))
        st64 = steps(s64)[s64.yarn_of == y, g]
        st128 = steps(s128)[s128.yarn_of == y, FACTOR * g:FACTOR * (g + 1)]
        said.append(f"{s64.lam:g} D: 糸 {y} の、090 の面 {g}〜{g + 1}（1 d_f を超える一歩の和 {far:.1f} d_f）。その糸の 10 本の一歩 64 面 "
                    + " ".join(f"{v:.2f}" for v in np.sort(st64)[::-1]) + " d_f。128 面の同じ x の 2 歩の和 "
                    + " ".join(f"{v:.2f}" for v in np.sort(st128.sum(axis=1))[::-1]) + f" d_f（2 歩のうち長い方 最大 {st128.max():.2f}）")
    gap, head = 20, 50
    width = sum(p[2].width for p in panels) + gap * (len(panels) - 1)
    height = max(p[2].height for p in panels) + head
    out = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(out)
    x = 0
    for top, sub, im in panels:
        draw.text((x + 4, 2), top, fill="black", font=font)
        draw.text((x + 4, 24), sub, fill=(90, 90, 90), font=font)
        out.paste(im, (x, head))
        x += im.width + gap
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, "steps-zoom.png")
    out.save(path)
    return path, said


# ---------------------------------------------------------------------------- the table

def pct(a: float, b: float) -> str:
    return f"{100.0 * (a / b - 1.0):+.2f}%" if b else "—"


def report(pictures: bool, wt: bool) -> list[str]:
    r1 = w.load(METHOD, tg.START)
    photo = pp.photographs()["S"][0]
    out = ["## 64 面（090）と 128 面（091）", "",
           "| λ / D | 1 サイクルの面 | Σℓ / (80λ) | ねじ（2 サイクル） | 1 サイクルに糸が回る角（平均、幅） | 束の W/T 中央値（幅） | "
           "輪郭の幅 / D | 帯 | 色の縦周期（サイクル） | 色の縦周期 ÷ 幅 | 最大めり込み | 解き |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    pairs, measured, notes = [], [], []
    for lam in LAMS:
        s64 = tg.load(lam)
        if not os.path.exists(run_path(lam)):
            notes.append(f"{lam:g} D の 128 面は解けていない")
            stop = run_path(lam, "stopped")
            if os.path.exists(stop):
                s_st, g = load(lam, "stopped")
                prob, p3 = tg.problem_at(s_st.t, s_st.nodes, s_st.psi)
                at = two87.placed(prob, p3, s_st.yarn_of, 1.0, lam * s_st.unit, s_st.unit)
                notes.append(f"  止まった形（{str(g['kind'])}、{float(g['seconds']):.0f} 秒）: {two87.said(at)}")
            continue
        s128, g = load(lam)
        m64 = tg.measure(lam, s64, wt)
        m128 = tg.measure(lam, s128, wt)
        pairs.append((s64, s128))
        measured.append((lam, s64, s128, g, m64, m128))
        for name, m, s, secs in (("64", m64, s64, f"090: {s64.seconds:.0f} 秒"),
                                 ("128", m128, s128, f"{s128.rounds} 回・{s128.seconds:.0f} 秒")):
            tn = np.concatenate([c.turns for c in m.rows])
            out.append(f"| {lam:g} | {name} | {np.mean([c.sigma for c in m.rows]):.4f} | {math.degrees(s.psi):+.2f}° | "
                       f"{tn.mean():+.1f}°（{tn.min():+.1f}〜{tn.max():+.1f}） | {np.median(m.wt):.2f}（{m.wt.min():.2f}〜{m.wt.max():.2f}） | "
                       f"{m.read.outline_d:.3f} | {m.read.reading.band:+.1f}° | {m.read.cycles:.2f} | {m.read.ratio:.3f} | "
                       f"{max(c.overlap for c in m.rows):.1e} | {secs} |")
    out.append("")
    out.append("差（128 面 − 64 面、64 面に対する割合。ねじと角は度の差）:")
    for lam, s64, s128, g, m64, m128 in measured:
        sg64, sg128 = np.mean([c.sigma for c in m64.rows]), np.mean([c.sigma for c in m128.rows])
        tn64 = np.concatenate([c.turns for c in m64.rows]).mean()
        tn128 = np.concatenate([c.turns for c in m128.rows]).mean()
        out.append(f"- {lam:g} D: Σℓ/(80λ) {pct(sg128, sg64)}、ねじ {math.degrees(s128.psi - s64.psi):+.2f}°、糸の回る角 "
                   f"{tn128 - tn64:+.2f}°、W/T 中央値 {pct(np.median(m128.wt), np.median(m64.wt))}、輪郭の幅 "
                   f"{pct(m128.read.outline_d, m64.read.outline_d)}、帯 {m128.read.reading.band - m64.read.reading.band:+.1f}°"
                   f"（{pct(m128.read.reading.band, m64.read.reading.band)}）、色の縦周期 ÷ 幅 {pct(m128.read.ratio, m64.read.ratio)}"
                   f"（読み 64: {m64.read.which}、128: {m128.read.which}）")
        out.append(f"  ねじ: 090 の解き {math.degrees(float(g['psi_start'])):+.3f}° → {math.degrees(s128.psi):+.3f}°")
    out.append(f"写真（p.8 の 7 S）: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}")
    if len(measured) == 2:
        rungs = [m for _, _, _, _, _, m in measured]
        out.append(f"128 面で、色の縦周期 ÷ 幅が写真と合う λ（2 つの λ のあいだをまっすぐ）: "
                   f"{tg.crossing_lam(rungs, lambda r: r.read.ratio, photo.ratio)}")
        out.append(f"128 面で、帯が写真と合う λ: {tg.crossing_lam(rungs, lambda r: r.read.reading.band, photo.band)}")
    out += notes
    out += ["", "## 跳び（面から次の面へ、x に垂直に動く量）", ""] + STEP_HEAD
    for lam, s64, s128, g, m64, m128 in measured:
        out.append(step_row(f"{lam:g} D、64 面（090）", s64))
        out.append(step_row(f"{lam:g} D、128 面に補間した初めの形", as_first(s128)))
        out.append(step_row(f"{lam:g} D、128 面（091）", s128))
    for lam, s64, s128, g, m64, m128 in measured:
        i, k = largest_step(s64)
        out.append(f"- {lam:g} D の 090 の最大の一歩: {same_place(s64, s128, i, k)}")
        i2, k2 = largest_step(s128)
        rad = np.linalg.norm(s128.nodes[i2, k2:k2 + 2], axis=-1) / s128.unit
        out.append(f"  128 面の最大の一歩: 絹糸 {i2}（糸 {s128.yarn_of[i2]}）、面 {k2}〜{k2 + 1}（090 の面 {k2 / FACTOR:g} の辺り。"
                   f"軸から {rad[0]:.2f} → {rad[1]:.2f} D）、{steps(s128)[i2, k2]:.2f} d_f")
        ra64 = sorted(runs_across(s64), key=lambda r: -r[3])[:3]
        ra128 = sorted(runs_across(s128), key=lambda r: -r[3])[:3]
        out.append("  横へ行く連なりの上位 3（絹糸、始まりの面、歩数、横へ d_f）: 64 面 "
                   + "; ".join(f"{a}・{b}・{c}・{d:.2f}" for a, b, c, d in ra64) + "。128 面 "
                   + "; ".join(f"{a}・{b}・{c}・{d:.2f}" for a, b, c, d in ra128))
    out += ["", "## 補間と解き"]
    for lam, s64, s128, g, m64, m128 in measured:
        prob0, p30 = tg.problem_at(s64.t, s64.nodes, s64.psi)
        at0 = two87.placed(prob0, p30, s64.yarn_of, 1.0, lam * s64.unit, s64.unit)
        out.append(f"### {lam:g} D")
        out.append(f"- 090 の解き（64 面）を測り直して: {two87.said(at0)}")
        out.append(f"- スプラインが通り抜けを作った所: {describe_passings(g['spline_passings'], s64)}")
        out.append(f"- 寄せ直した絹糸と隙間 {len(g['put_back'])}（{int(g['put_back_rounds'])} 回）、寄せ直したあとの通り抜け "
                   f"{int(g['twist_first'])} 組。スプラインが 090 の線分から離れた最大 {float(g['spline_off_line']):.3f} d_f")
        out.append(f"- 補間した形（1 d_f）: 同じ糸 {int(g['first_same_n'])} 組（最も深い {float(g['first_same']):.3f} d_f）、別の糸 "
                   f"{int(g['first_other_n'])} 組（{float(g['first_other']):.3f} d_f）。隣の区間の面 {int(g['copy'])}")
        out.append(f"- 解き: {s128.rounds} 回・{s128.seconds:.0f} 秒、めり込み {s128.overlap:.1e} d_f。めり込みの回ごと: "
                   + " ".join(f"{v:.1e}" for v in g["pens"]))
        out.append(f"- 解いた形が初めの形（補間）から動いた最大 {np.linalg.norm(s128.nodes - s128.first, axis=-1).max():.2f} d_f、"
                   f"中央値 {np.median(np.linalg.norm(s128.nodes - s128.first, axis=-1)):.3f} d_f")
        for name, ok, said in checks(s128, s64, r1):
            out.append(f"  {'OK' if ok else 'NG'}  {name}: {said}")
        if m128.flat:
            out.append(f"  64 面: {m64.flat}")
            out.append(f"  128 面: {m128.flat}")
    if pictures and measured:
        out.append("")
        path, said = zoom_picture(pairs)
        out.append(f"段差の拡大図: {path}")
        out += ["  " + v for v in said]
        s64, s128 = measured[0][1], measured[0][2]
        items = [(f"二段目 {s128.lam:g} D（128 面、091）", tg.standing_of(s128)),
                 (f"二段目 {s64.lam:g} D（64 面、090）", tg.standing_of(s64))]
        out.append(f"比較図: {pd.compare_picture(items)}")
    return out


# ------------------------------------------------------------------------------------- main

def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("first", "solve", "table"))
    ap.add_argument("--lam", type=float, default=3.0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--no-wt", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "first":
        print("\n".join(first_report(a.lam)))
    elif a.what == "solve":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), solve(a.lam, a.threads), time.strftime("%H:%M:%S"))
    else:
        print("\n".join(report(not a.no_pictures, not a.no_wt)))


if __name__ == "__main__":
    main(sys.argv[1:])
