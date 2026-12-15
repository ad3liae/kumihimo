"""Task 088: 八つ金剛組's stage two (the silks, N = 10) a cycle at a time, the silks grown to d_f.

    .build/task075/venv/bin/python Scripts/task088/silk_windows.py run --lam 4 [--windows 8] [--threads 4]
    .build/task075/venv/bin/python Scripts/task088/silk_windows.py table [--lams 4,2] [--no-pictures]

**Window 0** is laid the way Task 078 lays (`lay_on_paths`: each yarn's section, Task 081's closest ten, swept
square to the yarn's path, flat in the end planes, shrunk to the tube) on Task 087's stage one window 0 (two cycles,
inside, psi = 0, read from Task 087's cache), and grown from the tube's size by 1.1 a step to d_f (Task 078's
rounds, targets and jammed rule, through Task 087's `grow`), the right end free to turn (Task 083's). 60 minutes.

**Window m >= 1** is Task 087's stage one window (`windows.Held`): the window's first 13 planes held (the last two
frozen planes, and one tube's width of frozen planes before them, as stage one held them), the silks d_f from the
start, the right end the laid ring turned. 15 minutes. The window's first shape is made as stage one's was (Task
087's `advance`): window 1 is the window's first cycle as solved, then that cycle turned by its screw; from window 2
the whole window moves a cycle on: the last frozen cycle turned by its screw, then the cycle running out to the
ring turned the same, **the yarns relabelled by k (yarn i given yarn i + k's path), each silk given the silk of the
same number in that yarn** (so no silk changes place in its bundle), the gap at the held plane shared out over the
first cycle (straight across, else about the axis). Of the relabellings, the smallest gap first, the first shape
used is the first whose yarns (the silks' centroids) wind about each other as the procedure's (Task 087's `tangle`)
and whose silks wind about each other over the cycle added as over the cycle it was copied from (`ramp_twist`: the
sharing out took no silk through another). A window is frozen only if it was solved (overlap at most 1e-3 d_f), its
yarns wind as its first shape's, and no silk passed through another in the solve (Task 078's `passed_through`, the
solve against its first shape). A window out of time is kept as it stood (`*_stopped.npz`) and the run stops.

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
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task087"))
import windows as w  # noqa: E402  (Task 087's stage one; it points oi.BUILD at .build/task087)
import stage_two as two87  # noqa: E402  (Task 087's stage two: the laying, the overlaps as laid, grow)

ft, br, st, kg, pp, oi = w.ft, w.br, w.st, w.kg, w.pp, w.oi
sv1 = w.sv1

METHOD = "8S"
YARNS = 8
LAY = "swept"                           # Task 078's lay_on_paths (Task 087's `laid`)
LIMIT_FIRST = 60 * 60                   # s: window 0 (the silks grown from the tube's size to d_f)
LIMIT_NEXT = 15 * 60                    # s: every window after it
TOLERANCE = 1e-3                        # d_f
THROWN = 2.0                            # D from the axis: a silk further out than this is thrown out (Task 086's)
SETTLE = w.SETTLE                       # D
CACHE_087 = ft.CACHE                    # Task 087's stage one (window 0's ladder), read before oi.BUILD moves
BUILD = os.path.join(ft.REPO, ".build", "task088")
oi.BUILD = BUILD
oi.use(w.READING)                       # logs to .build/task088/logs/inside
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")


class PassedThrough(RuntimeError):
    """A window's solve took a silk through another (Task 078's passed_through, against its first shape)."""


# ----------------------------------------------------------------------------- a run

@dataclass
class SilkRun:
    lam: float
    unit: float                      # D in d_f
    k1: int                          # planes a cycle
    held: int                        # planes held in windows after window 0
    nodes: np.ndarray                # (80, planes, 2)
    yarn_of: np.ndarray
    ply_of: np.ndarray
    frozen: int
    phi: float                       # rad: the right end's turn from the ring (kept mod 360 by relabelled windows)
    ring: np.ndarray                 # (80, 2): the laid left end
    windows: list

    @property
    def h(self) -> float:
        return self.lam * self.unit / self.k1

    @property
    def stations(self) -> np.ndarray:
        return np.arange(self.nodes.shape[1]) * self.h

    def save(self, tag: str = "") -> None:
        os.makedirs(RUNS, exist_ok=True)
        keys = sorted({k for v in self.windows for k in v})
        np.savez(run_path(self.lam, tag), lam=self.lam, unit=self.unit, k1=self.k1, held=self.held, nodes=self.nodes,
                 yarn_of=self.yarn_of, ply_of=self.ply_of, frozen=self.frozen, phi=self.phi, ring=self.ring,
                 **{"w_" + k: np.array([v.get(k, np.nan) for v in self.windows], dtype=float) for k in keys})


def run_path(lam: float, tag: str = "") -> str:
    return os.path.join(RUNS, f"silks_{METHOD}_lam{lam:g}_n{w.N}{'_' + tag if tag else ''}.npz")


def stopped_path(lam: float) -> str:
    return run_path(lam, "stopped")


def load(lam: float, tag: str = "") -> SilkRun:
    with np.load(run_path(lam, tag)) as f:
        keys = [k[2:] for k in f.files if k.startswith("w_")]
        n = len(f["w_" + keys[0]]) if keys else 0
        windows = [{k: float(f["w_" + k][i]) for k in keys} for i in range(n)]
        return SilkRun(lam=float(f["lam"]), unit=float(f["unit"]), k1=int(f["k1"]), held=int(f["held"]),
                       nodes=f["nodes"].copy(), yarn_of=f["yarn_of"].copy(), ply_of=f["ply_of"].copy(),
                       frozen=int(f["frozen"]), phi=float(f["phi"]), ring=f["ring"].copy(), windows=windows)


def p3_of(x: np.ndarray, yz: np.ndarray) -> np.ndarray:
    return np.concatenate([np.broadcast_to(x[None, :, None], yz.shape[:2] + (1,)), yz], axis=2)


def centroids(nodes: np.ndarray, yarn_of: np.ndarray) -> np.ndarray:
    """(8, planes, 2): each yarn's centroid (the mean of its silks) in every plane."""
    return np.stack([nodes[yarn_of == i].mean(axis=0) for i in range(YARNS)])


def numbers(yarn_of: np.ndarray) -> np.ndarray:
    """(F,): each silk's number in its yarn, in the order the laying gives them (Task 081's closest ten; `ply_of` is
    the ply, 0 for every silk of an untwisted yarn). On the laid ring the yarns' sections are one section turned with
    the yarn's angle, so silk j of yarn i + k is silk j of yarn i turned 45 deg a place (Task 088: to 2e-15 d_f)."""
    out = np.empty(len(yarn_of), dtype=int)
    for i in np.unique(yarn_of):
        on = np.nonzero(yarn_of == i)[0]
        out[on] = np.arange(len(on))
    return out


def relabel(yarn_of: np.ndarray, k: int) -> np.ndarray:
    """(F,): for each silk, the silk of yarn + k with the same number (whose path it is given)."""
    num = numbers(yarn_of)
    where = {(int(y), int(n)): f for f, (y, n) in enumerate(zip(yarn_of, num))}
    return np.array([where[((int(y) + k) % YARNS, int(n))] for y, n in zip(yarn_of, num)])


def as_run(s: SilkRun) -> w.Run:
    """The yarns' centroids as a stage-one run (Task 087's orders, joints, tangle and cycle rows)."""
    c = centroids(s.nodes, s.yarn_of)
    return w.Run(method=METHOD, lam=s.lam, unit=s.unit, tube=1.0, k1=s.k1, held=s.held, nodes=c, frozen=s.frozen,
                 phi=s.phi, ring=c[:, 0], windows=s.windows)


def tangle_of(nodes: np.ndarray, s: SilkRun) -> tuple[float, tuple[int, int]]:
    return w.tangle(centroids(nodes, s.yarn_of), METHOD, s.lam, s.k1, s.h)


def ramp_twist(source: np.ndarray, new: np.ndarray) -> tuple[float, int]:
    """source: the cycle copied, as turned by the screw (F, k1 + 1, 2); new: the first shape's cycle made from it,
    the gap shared out (the same last plane). Each pair's winding over new less over source, plus the turn of the line
    between them at the first plane taken the short way (the gap is shared out along a straight line, so the line
    turns the short way unless the two silks meet): a whole number, not 0 where the sharing out took a silk through
    another. (largest |difference|, pairs off by half a turn or more)."""
    d = br.windings(new) - br.windings(source)
    rn = new[None, :, 0] - new[:, None, 0]
    rs = source[None, :, 0] - source[:, None, 0]
    start = np.angle(np.exp(1j * (np.arctan2(rn[..., 1], rn[..., 0]) - np.arctan2(rs[..., 1], rs[..., 0]))))
    d = d + start / (2.0 * math.pi)
    np.fill_diagonal(d, 0.0)
    return float(np.abs(d).max()), int(np.count_nonzero(np.triu(np.abs(d) > 0.5)))


def passed_through(solved: np.ndarray, first: np.ndarray) -> int:
    """Task 078's passed_through: pairs of silks winding about each other otherwise than in the first shape."""
    d = br.windings(solved) - br.windings(first)
    return int(np.count_nonzero(np.triu(np.abs(d) > 0.5)))


# ---------------------------------------------------------------------------- window 0

def stage_one_window(lam: float):
    """Task 087's stage one window 0 (two cycles) as its cache keeps it, and stage one's run (k1, h, held)."""
    one = w.load(METHOD, lam)
    b = w.braid_of(METHOD, lam, w.WINDOW)
    path = os.path.join(CACHE_087, os.path.basename(ft.yarns_path(b, w.PSI, lam, w.TOP)))
    ys, phi_one = ft._assemble_one(b, w.PSI, path)
    return one, b, ys, phi_one


def grow(prob, x: np.ndarray, sizes: list[float], log) -> tuple[np.ndarray, int, list, list]:
    """Task 087's `grow` (Task 083's stage-two loop over the sizes, Task 078's rounds, targets and jammed rule), the
    same but for one thing: a jammed size keeps the shape it stopped at (`e.nodes`, `e.size`, `e.pens`), as a size
    out of time does, so that where it jammed can be said."""
    rounds, history, pens = 0, [], []
    clock = time.perf_counter()
    for dia in sizes:
        prob.dia = dia
        last = dia >= 1.0
        try:
            x, r, _, h, q = prob.solve(x, log=log, max_rounds=30 if last else br.GROW_ROUNDS,
                                       target=br.PENETRATION_TARGET if last else br.GROW_TARGET * dia,
                                       settle=br.cr.SETTLED if last else math.inf, give_up=br.JAMMED * dia)
        except sv1.OutOfTime as e:
            e.size, e.pens, e.seconds = dia, pens, time.perf_counter() - clock
            e.nodes = prob.positions(prob.last_x if prob.last_x is not None else x)[:, :, 1:]
            raise
        rounds, history, pens = rounds + r, history + h, pens + q
        if log is not None:
            log(f"    silks {dia:.3f} d_f: overlap {q[-1]:.1e} d_f, {r} rounds, {time.perf_counter() - clock:.0f} s so far")
        if q[-1] > br.JAMMED * dia:
            e = br.Jammed(f"詰まった: 絹糸 {dia:.3f} d_f で {r} 回解いても重なり {q[-1]:.3f} d_f")
            e.size, e.pens, e.seconds = dia, pens, time.perf_counter() - clock
            e.nodes = prob.positions(x)[:, :, 1:]
            raise e
    return x, rounds, history, pens


def sizes_from(shrink: float) -> list[float]:
    out, d = [], shrink
    while d < 1.0 - 1e-9:
        out.append(d)
        d *= br.GROW_STEP
    return out + [1.0]


def first_window(lam: float, log, threads: int) -> SilkRun:
    clock = time.perf_counter()
    one, b, ys, phi_one = stage_one_window(lam)
    k1 = one.k1
    x = np.arange(2 * k1 + 1) * one.h
    if np.abs(ys.stations - ys.stations[0] - x).max() > 1e-9:
        raise RuntimeError("stage one's planes are not the window's")
    first, yarn_of, ply_of, shrink = two87.laid(b, ys, x, LAY)
    off = float(np.abs(first[:, -1] - ft.turned(first[:, 0], phi_one)).max())
    if off > 1e-9:
        raise RuntimeError(f"the laid right end is not the laid left end turned by phi ({off:.1e} d_f)")
    prob = w.Held(x, first, 1, clock + LIMIT_FIRST, threads)
    p3 = p3_of(x, first)
    at_laid = two87.placed(prob, p3, yarn_of, shrink, b.cycle, b.unit)
    at_full = two87.placed(prob, p3, yarn_of, 1.0, b.cycle, b.unit)
    sizes = sizes_from(shrink)
    if log is not None:
        log(f"  window 0 laid ({LAY}; tube {ys.tube / b.unit:.3f} D, shrink {shrink:.3f}; sizes "
            f"{' '.join(f'{v:.3f}' for v in sizes)}): {two87.said(at_laid)}")
        log(f"    at full size: {two87.said(at_full)}")
    try:
        xs, rounds, history, pens = grow(prob, prob.initial(), sizes, log)
    except (sv1.OutOfTime, br.Jammed) as e:
        os.makedirs(RUNS, exist_ok=True)
        np.savez(stopped_path(lam), x=x, nodes=e.nodes, first=first, yarn_of=yarn_of, ply_of=ply_of, size=e.size,
                 seconds=time.perf_counter() - clock, window=0, last_pen=e.pens[-1] if e.pens else math.nan,
                 jammed=isinstance(e, br.Jammed))
        raise
    solved = prob.positions(xs)[:, :, 1:]
    passed = passed_through(solved, first)
    delta = prob.turn_of(xs)
    s = SilkRun(lam=lam, unit=b.unit, k1=k1, held=one.held, nodes=solved, yarn_of=yarn_of, ply_of=ply_of, frozen=1,
                phi=phi_one + delta, ring=first[:, 0].copy(), windows=[])
    s.windows.append(dict(seconds=time.perf_counter() - clock, rounds=float(rounds), overlap=pens[-1],
                          total=history[-1], phi=math.degrees(s.phi), screw=math.nan, delta=math.degrees(delta),
                          size=1.0, shrink=shrink, laid_same=at_laid.same_deepest, laid_other=at_laid.other_deepest,
                          laid_same_n=float(at_laid.same), laid_other_n=float(at_laid.other),
                          full_same=at_full.same_deepest, full_other=at_full.other_deepest, passed=float(passed),
                          twist=0.0, start=math.nan, relabel=math.nan))
    if passed:
        raise PassedThrough(f"window 0: {passed} pairs of silks passed through each other in the solve")
    return s


# ------------------------------------------------------------------------ windows 1..

def first_shape(s: SilkRun, start: str, k: int) -> tuple[np.ndarray, float, float, np.ndarray | None]:
    """Task 087's `first_shape` with the silks: (first shape, screw, the copied cycle's end gap, the copied cycle as
    turned, for `ramp_twist`; None for copy)."""
    m, k1, hp = s.frozen, s.k1, s.held
    g0, g_end = m * k1 - (hp - 1), (m + 1) * k1
    known = s.nodes[:, g0:m * k1 + 1]
    if start == "copy":
        screw, fit = ft.end_turn(s.nodes[:, m * k1], s.nodes[:, g_end])
        body = s.nodes[:, m * k1 + 1:g_end + 1]
        return np.concatenate([known, body, ft.turned(body, screw)], axis=1), screw, fit, None
    a, b = (m - 1) * k1, m * k1
    src = s.nodes[relabel(s.yarn_of, k)]
    screw, fit = ft.end_turn(src[:, a], s.nodes[:, b])
    copied = ft.turned(src[:, a + 1:b + 1], screw)
    held, begin = s.nodes[:, b], ft.turned(src[:, a], screw)
    if start == "straight":
        one = copied + w.ramp(k1)[None, :, None] * (held - begin)[:, None, :]
    else:
        d_psi = np.angle(np.exp(1j * (np.arctan2(held[:, 1], held[:, 0]) - np.arctan2(begin[:, 1], begin[:, 0]))))
        d_rho = np.linalg.norm(held, axis=1) - np.linalg.norm(begin, axis=1)
        psi = np.arctan2(copied[..., 1], copied[..., 0]) + w.ramp(k1)[None, :] * d_psi[:, None]
        rho = np.linalg.norm(copied, axis=-1) + w.ramp(k1)[None, :] * d_rho[:, None]
        one = np.stack([rho * np.cos(psi), rho * np.sin(psi)], axis=-1)
    two = ft.turned(src[:, b + 1:g_end + 1], screw)
    source = np.concatenate([begin[:, None], copied], axis=1)
    return np.concatenate([known, one, two], axis=1), screw, fit, source


def ring_step(s: SilkRun) -> float:
    """rad: from yarn 0's place on the ring to yarn 1's (45 deg)."""
    c = centroids(s.ring[:, None], s.yarn_of)[:, 0]
    return float(np.angle(np.exp(1j * (math.atan2(c[1, 1], c[1, 0]) - math.atan2(c[0, 1], c[0, 0])))))


def advance(s: SilkRun, log, threads: int) -> None:
    """One more window (module docstring): solve cycles frozen..frozen + 1, freeze the first."""
    m, k1, hp = s.frozen, s.k1, s.held
    g0, g1 = m * k1 - (hp - 1), (m + 2) * k1
    clock = time.perf_counter()
    if m < 2:
        ways = [("copy", 0)]
    else:
        fits = sorted((ft.end_turn(s.nodes[relabel(s.yarn_of, k)][:, (m - 1) * k1], s.nodes[:, m * k1])[1], k)
                      for k in range(YARNS))
        ways = [(how, k) for _, k in fits for how in ("straight", "polar")] + [("copy", 0)]
    tried = []
    for used, k in ways:
        first, screw, fit, source = first_shape(s, used, k)
        t_first, pair = tangle_of(np.concatenate([s.nodes[:, :g0], first], axis=1), s)
        twist, twisted = (0.0, 0) if source is None else ramp_twist(source, first[:, hp - 1:hp + k1])
        tried.append(f"{used} k={k} gap {fit / s.unit:.3f} D: yarns {t_first:+.2f} {pair}, silks {twisted} pairs "
                     f"({twist:.2f})")
        if abs(t_first) < 0.5 and twisted == 0:
            break
    else:
        raise w.Tangled(f"window {m}: no first shape winds as the procedure with no silk through another "
                        f"({'; '.join(tried)})")
    step = ring_step(s)
    near = s.phi + screw + k * step                 # yarn i at yarn i + k's place on the ring: 45 deg a place
    turn, _ = ft.end_turn(s.ring, first[:, -1])
    phi0 = near + float(np.angle(np.exp(1j * (turn - near))))
    right = ft.turned(s.ring, phi0)
    if np.abs(first[:, -1] - right).max() > 1e-6:
        raise RuntimeError(f"the first shape's right end is not the ring turned ({np.abs(first[:, -1] - right).max():.1e})")
    first[:, -1] = right
    x = np.arange(g0, g1 + 1) * s.h
    prob = w.Held(x, first, hp, clock + LIMIT_NEXT, threads)
    at = two87.placed(prob, p3_of(x, first), s.yarn_of, 1.0, s.lam * s.unit, s.unit)
    if log is not None:
        log(f"  window {m} ({used}, k = {k}; tried {'; '.join(tried)}): planes {g0}-{g1} ({hp} held), screw "
            f"{math.degrees(screw):+.2f} deg, phi starts {math.degrees(phi0):.2f} deg; as made: {two87.said(at)}")
    try:
        xs, rounds, history, pens = grow(prob, prob.initial(), [1.0], log)
    except (sv1.OutOfTime, br.Jammed) as e:
        os.makedirs(RUNS, exist_ok=True)
        np.savez(stopped_path(s.lam), x=x, nodes=e.nodes, first=first, yarn_of=s.yarn_of, ply_of=s.ply_of,
                 size=e.size, seconds=time.perf_counter() - clock, window=m,
                 last_pen=e.pens[-1] if e.pens else math.nan, jammed=isinstance(e, br.Jammed))
        raise
    if pens[-1] > TOLERANCE:
        raise br.Jammed(f"window {m}: overlap {pens[-1]:.1e} d_f left")
    solved = prob.positions(xs)[:, :, 1:]
    if np.abs(solved[:, :hp] - first[:, :hp]).max() > 1e-9:
        raise RuntimeError("a held plane moved")
    passed = passed_through(solved, first)
    whole = np.concatenate([s.nodes[:, :g0], solved], axis=1)
    t_solved, pair_s = tangle_of(whole, s)
    if log is not None:
        log(f"    window {m}: yarns wind against the procedure: first shape {t_first:+.2f}, solved {t_solved:+.2f} "
            f"{pair_s}; silks passed through in the solve: {passed}")
    if abs(t_solved - t_first) > 0.5:
        raise w.Tangled(f"window {m}: the solve wound yarns {pair_s} otherwise than its first shape "
                        f"({t_first:+.2f} -> {t_solved:+.2f})")
    if passed:
        raise PassedThrough(f"window {m}: {passed} pairs of silks passed through each other in the solve")
    if s.nodes.shape[1] < g1 + 1:
        s.nodes = np.concatenate([s.nodes, np.full((len(s.nodes), g1 + 1 - s.nodes.shape[1], 2), np.nan)], axis=1)
    s.nodes[:, m * k1 + 1:g1 + 1] = solved[:, hp:]
    delta = prob.turn_of(xs)
    s.phi = phi0 + delta
    s.frozen = m + 1
    s.windows.append(dict(seconds=time.perf_counter() - clock, rounds=float(rounds), overlap=pens[-1],
                          total=history[-1], phi=math.degrees(s.phi), screw=math.degrees(screw),
                          delta=math.degrees(delta), fit=fit / s.unit, size=1.0,
                          start={"copy": 0.0, "straight": 1.0, "polar": 2.0}[used], relabel=float(k),
                          made_same=at.same_deepest, made_other=at.other_deepest, made_same_n=float(at.same),
                          made_other_n=float(at.other), tangle_first=t_first, tangle_solved=t_solved,
                          passed=float(passed), twist=float(twist)))
    if log is not None:
        log(f"    window {m}: overlap {pens[-1]:.1e} d_f, {rounds} rounds, phi {math.degrees(s.phi):.2f} deg "
            f"(delta {math.degrees(delta):+.2f}), {time.perf_counter() - clock:.0f} s")


def run(lam: float, windows: int, threads: int) -> str:
    log, f = ft._logger(f"silks_{METHOD}_lam{lam:g}_n{w.N}.log")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks N = {w.N}, {METHOD}, lambda = {lam:g} D, {windows} windows, "
        f"laid {LAY} (pid {os.getpid()}, {threads} threads, window 0 {LIMIT_FIRST} s, then {LIMIT_NEXT} s a window)")
    try:
        if os.path.exists(run_path(lam)):
            s = load(lam)
            log(f"  went on from {s.frozen} frozen cycles")
        else:
            s = first_window(lam, log, threads)
            s.save()
            s.save(f"w{s.frozen}")
            v = s.windows[0]
            log(f"  window 0: overlap {v['overlap']:.1e} d_f, phi {v['phi']:.2f} deg, {v['seconds']:.0f} s; "
                f"{s.held} planes held after it")
        while s.frozen < windows:
            advance(s, log, threads)
            s.save()
            s.save(f"w{s.frozen}")
        msg = f"done: {s.frozen} cycles frozen"
    except sv1.OutOfTime as e:
        last = f"、その前の大きさの最後のめり込み {e.pens[-1]:.3f} d_f" if getattr(e, "pens", None) else ""
        msg = (f"OutOfTime: 時間切れ、絹糸 {getattr(e, 'size', math.nan):.3f} d_f を解いている途中"
               f"（{getattr(e, 'seconds', math.nan):.0f} 秒）{last}")
    except (br.Jammed, w.Tangled, PassedThrough) as e:
        msg = f"{type(e).__name__}: {e}"
    log(f"  {msg}")
    f.close()
    return f"silks lambda = {lam:g} D: {msg}"


# -------------------------------------------------------------------------- measures

def drawn(s: SilkRun, sl: slice) -> SimpleNamespace:
    x = s.stations[sl]
    return SimpleNamespace(nodes=p3_of(x, s.nodes[:, sl]), yarn_of=s.yarn_of, ply_of=s.ply_of)


def as_solved(s: SilkRun) -> SimpleNamespace:
    """What Task 078's yarn_section reads."""
    return SimpleNamespace(stations=s.stations, nodes=p3_of(s.stations, s.nodes), yarn_of=s.yarn_of, ply_of=s.ply_of,
                           braid=SimpleNamespace(yarns=range(YARNS)))


@dataclass(frozen=True)
class Row:
    j: int
    shape: float                     # D: the cycle before laid on it, the yarns relabelled (silk by silk), best shift
    shift: int
    turn: float                      # deg
    same: float                      # D: the same with no relabelling
    turns: np.ndarray                # deg: each yarn's centroid about the axis over the cycle
    sigma: float                     # the silks' lengths over the cycle / (80 lambda)
    wt: np.ndarray                   # every yarn's W/T square to its path, at every plane of the cycle
    thrown: int                      # silks further than THROWN D from the axis somewhere in the cycle
    reach: float                     # D: the furthest silk from the axis in the cycle
    overlap: float                   # d_f: the deepest overlap with a node of the cycle


def cycle_overlaps(s: SilkRun) -> np.ndarray:
    """(frozen,): the deepest overlap (d_f) of capsule pairs with a node in each frozen cycle."""
    x = s.stations
    prob = br._Problem(x, s.nodes)
    ij, dist = prob.overlaps(p3_of(x, s.nodes))
    out = np.zeros(s.frozen)
    if not len(dist):
        return out
    pen = 1.0 - dist
    on = pen > 0.0
    k = s.nodes.shape[1]
    for col in (0, 1):
        cyc = (prob.seg_node[ij[on, col]] % k) // s.k1
        for j in range(s.frozen):
            hit = cyc == j
            if hit.any():
                out[j] = max(out[j], float(pen[on][hit].max()))
    return out


def rows_of(s: SilkRun, wt: bool = True) -> list[Row]:
    k1, x = s.k1, s.stations
    cent = as_run(s)
    ang = w.angles(cent)
    solved = as_solved(s)
    over = cycle_overlaps(s)
    perms = [relabel(s.yarn_of, k) for k in range(YARNS)]
    out = []
    for j in range(s.frozen):
        sl = slice(j * k1, (j + 1) * k1 + 1)
        here = s.nodes[:, sl]
        if j:
            before = s.nodes[:, (j - 1) * k1:j * k1 + 1]
            fits = [(w.best_turn(before[p], here), k) for k, p in enumerate(perms)]
            (t, d), k = min(fits, key=lambda q: q[0][1])
            same = fits[0][0][1]
        else:
            t, d, k, same = math.nan, math.nan, 0, math.nan
        p = p3_of(x[sl], here)
        sigma = float(np.linalg.norm(np.diff(p, axis=1), axis=2).sum()) / (len(here) * s.lam * s.unit)
        reach = np.linalg.norm(here, axis=-1).max(axis=1) / s.unit
        ratios = np.array([br.yarn_section(solved, i, xx).ratio for i in range(YARNS) for xx in x[j * k1:(j + 1) * k1]]) \
            if wt else np.array([math.nan])
        out.append(Row(j=j, shape=d / s.unit, shift=k, turn=math.degrees(t), same=same / s.unit,
                       turns=np.degrees(ang[:, (j + 1) * k1] - ang[:, j * k1]), sigma=sigma, wt=ratios,
                       thrown=int(np.sum(reach > THROWN)), reach=float(reach.max()), overlap=float(over[j])))
    return out


def settled_at(rows: list[Row]) -> int | None:
    for c in rows[1:]:
        if c.shape < SETTLE:
            return c.j
    return None


def phi_of(s: SilkRun) -> float:
    return w.phi_of(as_run(s))


def checks(s: SilkRun) -> list[tuple[str, bool, str]]:
    r = as_run(s)
    out = []
    left = float(np.abs(s.nodes[:, 0] - s.ring).max())
    out.append(("左端は置いた並びのまま", left <= 1e-12, f"{left:.1e} d_f"))
    turn, off = ft.end_turn(s.ring, s.nodes[:, -1])
    out.append(("右端は置いた並びを回したもの", off <= 1e-9, f"{off:.1e} d_f、φ {phi_of(s):.2f}°"))
    pen = float(cycle_overlaps(s).max()) if s.frozen else math.nan
    x = s.stations
    prob = br._Problem(x, s.nodes)
    ij, dist = prob.overlaps(p3_of(x, s.nodes))
    pen_all = float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0
    out.append(("最大めり込み ≤ 1e-3 d_f（解いた区間すべて、継ぎ目を含む）", pen_all <= TOLERANCE,
                f"{pen_all:.1e} d_f（固めたサイクルの中は {pen:.1e}）"))
    (same, total, solved, planned), (pairs_ok, pairs) = w.orders(r)
    out.append(("どの交差も、出会う所すべてが順に初めの形と同じ上下（上＝内、糸の重心で）",
                same == total and solved == planned, f"{same} / {total} 交差、出会い {solved}（初めの形 {planned}）"))
    out.append(("交差の上下の順が、どの組でも手順どおり（糸の重心で）", pairs_ok == pairs, f"{pairs_ok} / {pairs} 組"))
    wound, pair = w.tangle(r.nodes, METHOD, s.lam, s.k1, s.h)
    out.append(("糸の絡みが手順と同じ（糸の重心で、左端から右端まで）＝糸の通り抜け 0", abs(wound) < 0.5,
                f"最大の差 {wound:+.2f} 回（糸 {pair[0]} と {pair[1]}）"))
    passed = [int(v.get("passed", 0)) for v in s.windows]
    out.append(("絹糸どうしの通り抜け 0（窓ごとに、解いた形を初めの形と比べて。078 の passed_through）", sum(passed) == 0,
                "窓ごとに " + " ".join(str(v) for v in passed) + " 組"))
    twists = [v.get("twist", 0.0) for v in s.windows]
    out.append(("継ぎ足した初めの形で、絹糸が絹糸を通っていない（写したサイクルとの巻き数の差）",
                max(twists) < 0.5, f"最大の差 {max(twists):.2f} 回"))
    turns = np.degrees(w.angles(r)[:, -1] - w.angles(r)[:, 0])
    out.append(("8本とも同じ向きに回る（糸の重心、端から端まで）", bool(np.all(np.sign(turns) == np.sign(turns[0]))),
                " ".join(f"{v:+.0f}" for v in turns) + "°"))
    at, elsewhere = w.joints(r)
    out.append(("糸は継ぎ目で途切れない（重心の一歩が、ほかの一歩の 1.5 倍以下）", at <= 1.5 * elsewhere,
                f"継ぎ目 {at:.3f} D、ほか {elsewhere:.3f} D"))
    one = not np.isnan(s.nodes).any() and len(np.unique(s.yarn_of)) == YARNS
    out.append(("どの絹糸も端から端まで1色（色は糸ごと、節点ごとに変わらない）", one, f"{len(s.nodes)} 本、{s.nodes.shape[1]} 面"))
    return out


# -------------------------------------------------------------------------- pictures

def side_picture(s: SilkRun, settled: int | None, width_px: float = 160.0) -> str:
    ns = drawn(s, slice(0, s.nodes.shape[1]))
    w.check_colours(ns)
    img, px = w.render(ns, width_px)
    draw = ImageDraw.Draw(img)
    unit_px = s.lam * s.unit * px
    for j in range(s.nodes.shape[1] // s.k1 + 1):
        xp = j * unit_px
        draw.line([(xp, img.height - 18), (xp, img.height - 8)], fill=(90, 90, 90), width=1)
    if settled is not None:
        draw.rectangle([settled * unit_px, img.height - 6, s.frozen * unit_px, img.height - 2], fill=(40, 120, 200))
    draw.rectangle([s.frozen * unit_px, img.height - 6, img.width, img.height - 2], fill=(200, 200, 200))
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"stage-two-{METHOD}-{s.lam:g}.png")
    img.save(path)
    return path


def stopped_picture(lam: float, width_px: float = 160.0) -> str | None:
    """The stopped window's shape from the side (its planes only), the silks drawn at the size the window stopped at: the
    coordinates are divided by that size, so that Task 078's drawing (a silk one node unit thick) draws them at it."""
    if not os.path.exists(stopped_path(lam)):
        return None
    with np.load(stopped_path(lam)) as f:
        x, nodes, yarn_of, ply_of, size, win = (f["x"], f["nodes"], f["yarn_of"], f["ply_of"], float(f["size"]),
                                                int(f["window"]))
    ns = SimpleNamespace(nodes=p3_of(x, nodes) / size, yarn_of=yarn_of, ply_of=ply_of)
    w.check_colours(ns)
    img, _ = w.render(ns, width_px)
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"stopped-{METHOD}-{lam:g}-w{win}.png")
    img.save(path)
    return path


def standing(ns: SimpleNamespace, width_px: float) -> Image.Image:
    w.check_colours(ns)
    img, _ = w.render(ns, width_px, height_widths=2.5)
    return img.transpose(Image.Transpose.ROTATE_270)


def read_settled(s: SilkRun, settled: int) -> w.Read:
    ns = drawn(s, slice(settled * s.k1, s.frozen * s.k1 + 1))
    return w.read_section(ns, s.lam * s.unit, s.unit, pp.photographs()["S"][0].width)


def compare_picture(items: list[tuple[str, Image.Image]]) -> str:
    """Task 086's compare_picture (the S photo and the solves standing, each the photo's width), into this task's peek."""
    saved = pp.PEEK
    pp.PEEK = PEEK
    try:
        os.makedirs(PEEK, exist_ok=True)
        return pp.compare_picture(items)
    finally:
        pp.PEEK = saved


# ---------------------------------------------------------------------------- output

def stopped_line(lam: float) -> str | None:
    if not os.path.exists(stopped_path(lam)):
        return None
    with np.load(stopped_path(lam)) as f:
        x, nodes, yarn_of, size, secs, win = (f["x"], f["nodes"], f["yarn_of"], float(f["size"]), float(f["seconds"]),
                                              int(f["window"]))
        jammed = bool(f["jammed"]) if "jammed" in f.files else False
    prob = br._Problem(x, nodes)
    unit = w.load(METHOD, lam).unit
    p3 = p3_of(x, nodes)
    at = two87.placed(prob, p3, yarn_of, size, lam * unit, unit)
    reach = np.linalg.norm(nodes, axis=-1).max(axis=1) / unit
    why = "詰まって（078 の決まり: 8 回解いても太さの 1/4 を超える重なり）" if jammed else "時間切れで"
    out = (f"{why}止めた窓 {win}（{secs:.0f} 秒、絹糸 {size:.3f} d_f）の形: {two87.said(at)}。"
           f"軸から {THROWN:g} D を超えた絹糸 {int(np.sum(reach > THROWN))} 本（最も遠い {reach.max():.2f} D）")
    if win == 0:
        _, _, ys, _ = stage_one_window(lam)
        lean = two87.lean_of(ys.solved, x)
        out += f"\n  {two87.where_same(prob, p3, yarn_of, size, lean)}\n  {two87.where_other(prob, p3, yarn_of, size, lean)}"
    return out


HEADER = ("| サイクル（窓） | 届いた太さ（d_f） | 窓のめり込み（d_f） | サイクルの最大めり込み（d_f） | Σℓ / (80λ) "
          "| 前との形の差（D、名札をずらして） | ずらした数・回り | 同じ名札どうしの差（D） | 束の W/T 中央値（幅） "
          f"| 軸から {THROWN:g} D を超えた絹糸（最も遠い） | 1サイクルに糸が回る角（°、平均と幅） | 窓の時間（秒） |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def table(s: SilkRun, rows: list[Row]) -> list[str]:
    out = [HEADER]
    for c in rows:
        v = s.windows[c.j] if c.j < len(s.windows) else {}
        settled = "（< D/20）" if c.j and c.shape < SETTLE else ""
        wt = f"{np.median(c.wt):.2f}（{c.wt.min():.2f}〜{c.wt.max():.2f}）" if np.isfinite(c.wt).all() else "—"
        out.append(f"| {c.j} | {v.get('size', math.nan):.3f} | {v.get('overlap', math.nan):.1e} | {c.overlap:.1e} "
                   f"| {c.sigma:.4f} | {'—' if not c.j else f'{c.shape:.3f}{settled}'} "
                   f"| {'—' if not c.j else f'{c.shift}・{c.turn:+.1f}'} | {'—' if not c.j else f'{c.same:.3f}'} | {wt} "
                   f"| {c.thrown}（{c.reach:.2f} D） | {c.turns.mean():+.1f}（{c.turns.min():+.1f}〜{c.turns.max():+.1f}） "
                   f"| {v.get('seconds', math.nan):.0f} |")
    return out


def report(lam: float, pictures: bool, wt: bool) -> tuple[int, int, list[tuple[str, Image.Image]]]:
    print(f"## 二段目 N = {w.N}、{METHOD}、λ = {lam:g} D（078 の置き方、窓 0 の後は固定 13 面、名札を 4 ずらす写し方）")
    stop = stopped_line(lam)
    if not os.path.exists(run_path(lam)):
        print(stop or "窓 0 を解いていない")
        print("窓 0 が解けていない。検査はしていない")
        if pictures and stop:
            print("止めた窓の絵:", stopped_picture(lam))
        return 0, 0, []
    s = load(lam)
    v0 = s.windows[0]
    print(f"窓 0 に置いた時点（{v0['shrink']:.3f} d_f）: 同じ糸どうし {v0['laid_same_n']:.0f} 組（最も深い {v0['laid_same']:.3f} d_f）、"
          f"別の糸どうし {v0['laid_other_n']:.0f} 組（最も深い {v0['laid_other']:.3f} d_f）。満の太さでは同じ糸 {v0['full_same']:.3f}・"
          f"別の糸 {v0['full_other']:.3f} d_f")
    rows = rows_of(s, wt)
    at = settled_at(rows)
    print(f"固めたサイクル {s.frozen}、φ {phi_of(s):.2f}°")
    print("\n".join(table(s, rows)))
    print(f"落ち着いた（名札をずらした前との形の差 < D/20）: {'サイクル ' + str(at) if at is not None else '落ち着いていない'}")
    for c in rows:
        print(f"  サイクル {c.j}: 糸の回る角 " + " ".join(f"{q:+.1f}" for q in c.turns) + "°")
    for i, v in enumerate(s.windows):
        how = {0.0: "写し", 1.0: "ずらし・まっすぐならす", 2.0: "ずらし・軸まわりにならす"}.get(v.get("start", math.nan), "")
        if v.get("start", 0.0) and not math.isnan(v.get("relabel", math.nan)):
            how += f"・糸を {v['relabel']:.0f} ずらす"
        made = "" if math.isnan(v.get("made_same", math.nan)) else (
            f"、作った形のめり込み 同じ糸 {v['made_same']:.3f}・別の糸 {v['made_other']:.3f} d_f")
        print(f"  窓 {i}: {v['seconds']:.0f} 秒、{v['rounds']:.0f} 回、めり込み {v['overlap']:.1e} d_f、通り抜け {v['passed']:.0f} 組"
              + ("" if math.isnan(v.get("screw", math.nan)) else
                 f"（初めの形 {how}、ねじ {v['screw']:+.2f}°、解いて {v['delta']:+.2f}°、両端の差 {v['fit']:.3f} D、"
                 f"糸の絡み 初め {v['tangle_first']:+.2f}・解いて {v['tangle_solved']:+.2f}{made}）"))
    if stop:
        print(stop)
    run_, failed = 0, 0
    for name, ok, said in checks(s):
        run_ += 1
        failed += not ok
        print(f"  {'OK' if ok else 'NG'}  {name}: {said}")
    items = []
    photo = pp.photographs()["S"][0]
    if at is not None and s.frozen - at >= 3:
        rd = read_settled(s, at)
        print(f"落ち着いた区間（サイクル {at}〜{s.frozen - 1}）を 086 の測り方で: 帯 {rd.reading.band:+.1f}°、色の縦周期 "
              f"{rd.cycles:.2f} サイクル、色の縦周期 ÷ 幅 {rd.ratio:.3f}（{rd.which}）、輪郭の幅 {rd.outline_d:.3f} D")
        print("  " + pp.describe("二段目", rd.reading))
        print(f"  写真（p.8 の 7 S、031 の手順）: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}。"
              f"差: 帯 {rd.reading.band - photo.band:+.1f}°、色の縦周期 ÷ 幅 {rd.ratio - photo.ratio:+.3f}"
              f"（{100 * (rd.ratio / photo.ratio - 1):+.1f}%）")
        r1 = w.load(METHOD, lam)
        at1 = w.settled_at(w.cycle_rows(r1))
        rd1 = w.read_settled(r1, at1)
        print(f"  一段目（087、λ = {lam:g} D、サイクル {at1}〜{r1.frozen - 1}、管の太さ）: 帯 {rd1.reading.band:+.1f}°、"
              f"色の縦周期 ÷ 幅 {rd1.ratio:.3f}（{rd1.which}）")
        if pictures:
            width = photo.width
            items = [(f"二段目 {lam:g} D（絹糸）", standing(drawn(s, slice(at * s.k1, s.frozen * s.k1 + 1)), width)),
                     (f"一段目 {lam:g} D（管、087）", standing(w.drawn(r1, slice(at1 * r1.k1, r1.frozen * r1.k1 + 1)), width))]
    else:
        print("落ち着いた区間が 3 サイクルに満たないので、帯と周期を読まない")
    if pictures:
        print("絵:", side_picture(s, at))
        if stop:
            print("止めた窓の絵:", stopped_picture(lam))
    return run_, failed, items


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "table"))
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--windows", type=int, default=8)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--lams", default="4,2")
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--no-wt", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "run":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), run(a.lam, a.windows, a.threads), time.strftime("%H:%M:%S"))
        return
    said, items = [], []
    for lam in (float(v) for v in a.lams.split(",")):
        n, f, it = report(lam, not a.no_pictures, not a.no_wt)
        items += it
        said.append(f"{lam:g} D: " + ("no checks run (nothing solved)" if n == 0 else
                                      "all checks passed" if f == 0 else f"{f} of {n} checks failed"))
        print()
    if items:
        print("比較図:", compare_picture(items))
    print("; ".join(said))


if __name__ == "__main__":
    main(sys.argv[1:])
