"""Task 087: 八つ金剛組 solved a cycle at a time, the way the braider adds to the braid (stage one, the yarns as tubes).

    .build/task075/venv/bin/python Scripts/task087/windows.py run --lam 4 [--windows 8] [--threads 2] [--start copy|shift] [--tag shift]
    .build/task075/venv/bin/python Scripts/task087/windows.py table [--no-pictures]

**The window is two cycles and moves on one cycle at a time** (the instructions, 1.):

- **Window 0** is Task 085's stage one with two cycles instead of four (Task 083's `stage_one`: the first shape in the
  frame psi = 0, Task 084's reading `inside`, down Task 082's ladder from 16 D, the right end free to turn). Its left
  end is the ring the braid has always started from (the closest packing). Each rung is one solve, limited to 10
  minutes; the rungs are kept (`.build/task087/cache/inside`).
- **Window m >= 1** starts where window m - 1 froze: the last two frozen planes are held (`Held`), so the direction
  is carried over as well as the place. **One tube's width of the frozen planes before them is put in too, held**,
  only so that the window's yarns cannot go into a frozen yarn the window cannot see (at 4 D and 2 D, 11 planes:
  13 held in all). Nothing frozen moves.
- **The right end of every window is the ring of the braiding point**, as it has always been (the left end's ring:
  with psi = 0 every yarn comes back to its own place a cycle), **turned by phi, which is free**.
- **The cycle added** starts as the cycle before it turned by the turn the solve made over it (the screw: the turn
  that best takes that cycle's first plane to its last, Task 083's `end_turn`). Its last plane is then the ring
  turned by phi + the screw exactly, which is where the new right end starts (`--start copy`, the instructions').
  **At 2 D this jams** (window 2): the cycle before runs out from the braid (0.6 D about the axis) to the ring
  (1.31 D), so its copy starts 1.5 D from where it ends. `--start shift` moves the whole window on a cycle instead
  (`first_shape`): the last frozen cycle turned by its screw, then the cycle that runs out to the ring turned by the
  same screw, the gap at the frozen plane shared out over the first cycle; with the yarns relabelled (yarn i given
  yarn i + k's path) as fits best, and only if every pair then winds as the procedure's (`advance`, `tangle`).
  Window 1 is always `copy` (the last frozen cycle there runs in from the left end's ring). 4 D was solved with
  `copy` and again with `shift` (`--tag shift`) to see that the first shape does not change where it comes to rest.
- **A window is frozen only if it was solved** (overlap at most 1e-3 of the tube; else `Jammed`) and its pairs wind
  as its first shape's (else `Tangled`). Task 087's first 2 D run with `shift` and no relabelling took yarn 1
  through yarn 2 three times in windows 5-7 (kept as `runs/8S_lam2_tangled.npz`): its crossings then read 126 / 144.
- After a window is solved its first cycle is frozen and the window moves one cycle on. Everything else is Task
  083's and 078's: the objective (the sum of lengths, no overlap, no weight), the rounds, the tube (lambda / 5.75).

Each window is kept as it is solved (`.build/task087/runs/`), so a run that stops can go on.

**The table** (`table`): for every frozen cycle, how far it is from the cycle before it laid on it by the turn that
best takes the one to the other (all its planes, each yarn to itself; the largest distance, D), what each yarn
turns about the axis in it, Sigma l over the cycle / (8 lambda), and the loops that start in it (Task 084's turn-backs,
counted on the whole yarn and given to the cycle they start in). **Settled** is the first cycle less than D / 20
from the one before it. On the settled cycles, the band and the colour's period along the braid over its width,
read as Task 086 reads them, on a picture of those cycles as they are (no copying), the tubes at their solved
thickness. Beside them, Task 085's solve (four cycles at once) read the same way (it is too short to read without
copying its middle two cycles, as Task 083 did).

Units: d_f = 1 where not said; x along the braid from the left end of window 0.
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
sys.path.insert(0, os.path.join(_SCRIPTS, "task086"))
import photo_period as pp  # noqa: E402  (Task 086's: Task 085's table_tight, tight, 084's overin, 083's freeturn)

tt, oi, ft, br, kg = pp.tt, pp.oi, pp.ft, pp.br, pp.oi.kg
to, tf, ms2, mp = pp.to, pp.tf, pp.ms2, pp.mp
st, sv1 = tt.st, tt.sv1

READING = "inside"
PSI = 0.0
N = oi.N
TOP = 16.0                              # D: window 0's ladder starts here
WINDOW = 2                              # cycles
TIME_LIMIT = 10 * 60                    # s: one window (one rung of window 0's ladder)
SETTLE = 0.05                           # D: a cycle this close to the one before it is settled
TOLERANCE = 1e-3                        # of the tube: Task 084's overlap
SEED_085 = ft.CACHE                     # Task 085's cache, read before oi.BUILD is pointed here
BUILD = os.path.join(ft.REPO, ".build", "task087")
oi.BUILD = BUILD
oi.use(READING)
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")


# ------------------------------------------------------------------- the problem

class Held(ft.FreeTurn):
    """Task 083's FreeTurn with the first `held` planes held where `first` has them (held = 1 is FreeTurn). The
    left end's conditions (Task 076's, on the node next to the end) are left out when that node is held."""

    def __init__(self, stations: np.ndarray, first: np.ndarray, held: int, deadline: float = math.inf,
                 threads: int = 1) -> None:
        super().__init__(stations, first, deadline, threads)
        self.held = held
        if held >= 2:
            keep = self.root_node != 1
            for name in ("root_f", "root_node", "root_dir", "root_at", "root_lam", "root_dir0", "root_at0",
                         "right_root"):
                setattr(self, name, getattr(self, name)[keep])

    def coords(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        right = self._set_turn(self.turn_of(x))
        h = self.held
        body = x[:-1].reshape(self.f, self.k - h, 2)
        a = np.empty((self.f, self.k + 1))
        z = np.empty((self.f, self.k + 1))
        a[:, :h], z[:, :h] = self.first[:, :h, 0], self.first[:, :h, 1]
        a[:, h:-1], z[:, h:-1] = body[:, :, 0], body[:, :, 1]
        a[:, -1], z[:, -1] = right[:, 0], right[:, 1]
        return a, z

    def initial(self) -> np.ndarray:
        return np.append(self.first[:, self.held:-1].ravel(), 0.0)

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        val, g = super().fun(x)
        body = g[:-1].reshape(self.f, self.k - 1, 2)[:, self.held - 1:]
        return val, np.append(body.ravel(), g[-1])


# ------------------------------------------------------------------------ a run

def braid_of(method: str, lam: float, cycles: int) -> st.Braid:
    return kg.make_braid(N, lam, kg.METHODS[method], 1.0, cycles)


def per_cycle(method: str) -> int:
    return kg.PER_HAND_YARNS * len(kg.METHODS[method].hands)


def held_planes(braid: st.Braid, method: str) -> int:
    """The two planes that carry the direction, and before them one tube's width of frozen planes (seen only)."""
    h = braid.cycle / per_cycle(method)
    return max(2, int(math.ceil(ft.tube_of(braid) / h - 1e-9)) + 1)


def run_path(method: str, lam: float, tag: str = "") -> str:
    """tag: a second run of the same lambda kept apart (\"shift\": 4 D again with the shifted first shape, a check)."""
    return os.path.join(RUNS, f"{method}_lam{lam:g}{'_' + tag if tag else ''}.npz")


@dataclass
class Run:
    method: str
    lam: float
    unit: float                      # D, d_f
    tube: float                      # d_f
    k1: int                          # planes a cycle
    held: int                        # planes held in windows after the first
    nodes: np.ndarray                # (8, planes, 2) d_f: every plane solved so far (frozen, then the last window's rest)
    frozen: int                      # cycles frozen
    phi: float                       # rad: the last window's right end, from the ring
    ring: np.ndarray                 # (8, 2): the ends' ring (window 0's left end)
    windows: list                    # one dict a window

    @property
    def h(self) -> float:
        return self.lam * self.unit / self.k1

    @property
    def stations(self) -> np.ndarray:
        return np.arange(self.nodes.shape[1]) * self.h

    def save(self, tag: str = "") -> None:
        os.makedirs(RUNS, exist_ok=True)
        keys = sorted({k for w in self.windows for k in w})
        np.savez(run_path(self.method, self.lam, tag), method=self.method, lam=self.lam, unit=self.unit, tube=self.tube,
                 k1=self.k1, held=self.held, nodes=self.nodes, frozen=self.frozen, phi=self.phi, ring=self.ring,
                 **{"w_" + k: np.array([w.get(k, np.nan) for w in self.windows]) for k in keys})


def load(method: str, lam: float, tag: str = "") -> Run:
    with np.load(run_path(method, lam, tag)) as f:
        keys = [k[2:] for k in f.files if k.startswith("w_")]
        n = len(f["w_" + keys[0]]) if keys else 0
        windows = [{k: float(f["w_" + k][i]) for k in keys} for i in range(n)]
        return Run(method=str(f["method"]), lam=float(f["lam"]), unit=float(f["unit"]), tube=float(f["tube"]),
                   k1=int(f["k1"]), held=int(f["held"]), nodes=f["nodes"].copy(), frozen=int(f["frozen"]),
                   phi=float(f["phi"]), ring=f["ring"].copy(), windows=windows)


def first_window(method: str, lam: float, log, threads: int) -> Run:
    """Window 0: Task 085's stage one with two cycles, down the ladder, each rung its own 10 minutes."""
    b = braid_of(method, lam, WINDOW)
    clock = time.perf_counter()
    for q in ft.ladder_of(b, TOP):
        rb = braid_of(method, q, WINDOW)
        ft.stage_one(rb, PSI, log, deadline=time.perf_counter() + TIME_LIMIT, threads=threads, ladder_from=TOP)
    ys, phi = ft.stage_one(b, PSI, solve_missing=False, ladder_from=TOP)
    ring = ys.solved[:, 0].copy()
    off = float(np.abs(ys.solved[:, -1] - ft.turned(ring, phi)).max())
    if off > 1e-6:
        raise RuntimeError(f"window 0's right end is not the ring turned by phi ({off:.2e} d_f)")
    k1 = per_cycle(method)
    nodes = ys.solved.copy()
    w = dict(seconds=float(ys.report.seconds), wall=time.perf_counter() - clock, rounds=float(ys.report.rounds),
             overlap=float(ys.report.max_penetration / ys.tube), total=float(ys.report.total_length / ys.tube),
             phi=math.degrees(phi), screw=math.nan, delta=math.nan, fit=math.nan)
    return Run(method=method, lam=lam, unit=b.unit, tube=ys.tube, k1=k1, held=held_planes(b, method), nodes=nodes,
               frozen=1, phi=phi, ring=ring, windows=[w])


def ramp(k1: int) -> np.ndarray:
    """(k1,): 1 - j / k1 for j = 1..k1, the share of a seam's gap left at the j-th plane after it."""
    return 1.0 - np.arange(1, k1 + 1) / k1


def first_shape(r: Run, start: str, k: int = 0) -> tuple[np.ndarray, float, float]:
    """The window's first shape (planes m k1 - (held - 1) .. (m + 2) k1), the screw, and the gap it leaves (d_f).

    copy (the instructions): the window's first cycle as the window before solved it, then that cycle turned by its
      screw (the turn taking its first plane to its last). That cycle runs out to the ends' ring at its right end, so
      at 2 D (the braid 0.6 D about the axis, the ring 1.31 D) its copy starts 1.5 D from where it ends: a jump in the
      middle of the window (Task 087's 2 D window 2 never came out of it).
    straight, polar: the whole window one cycle on. The first cycle is the last frozen cycle turned by its screw, the
      second is the window before's second (the one running out to the ring) turned by the same screw, so the ring is
      only at the right end. With k, yarn i is given yarn i + k's path (and the screw is the turn taking yarn i + k's
      start onto yarn i's): the ring is the same turned by 45 deg a place, so the right end is still the ring turned,
      every yarn in its own place. The first cycle's start is then off the frozen plane it follows by a gap, shared out
      over the cycle (all of it at its first plane, none at its last), straight across in y and z, or about the axis
      in the angle and the distance from it. Not for window 1: the last frozen cycle there is cycle 0, which runs in
      from the left end's ring."""
    m, k1, hp = r.frozen, r.k1, r.held
    g0, g_end = m * k1 - (hp - 1), (m + 1) * k1
    known = r.nodes[:, g0:m * k1 + 1]
    if start == "copy" or m < 2:
        screw, fit = ft.end_turn(r.nodes[:, m * k1], r.nodes[:, g_end])
        body = np.concatenate([r.nodes[:, m * k1 + 1:g_end + 1], ft.turned(r.nodes[:, m * k1 + 1:g_end + 1], screw)],
                              axis=1)
        return np.concatenate([known, body], axis=1), screw, fit
    a, b = (m - 1) * k1, m * k1
    src = np.roll(r.nodes, -k, axis=0)
    screw, fit = ft.end_turn(src[:, a], r.nodes[:, b])
    copied = ft.turned(src[:, a + 1:b + 1], screw)
    held, begin = r.nodes[:, b], ft.turned(src[:, a], screw)
    if start == "straight":
        one = copied + ramp(k1)[None, :, None] * (held - begin)[:, None, :]
    else:
        d_psi = np.angle(np.exp(1j * (np.arctan2(held[:, 1], held[:, 0]) - np.arctan2(begin[:, 1], begin[:, 0]))))
        d_rho = np.linalg.norm(held, axis=1) - np.linalg.norm(begin, axis=1)
        psi = np.arctan2(copied[..., 1], copied[..., 0]) + ramp(k1)[None, :] * d_psi[:, None]
        rho = np.linalg.norm(copied, axis=-1) + ramp(k1)[None, :] * d_rho[:, None]
        one = np.stack([rho * np.cos(psi), rho * np.sin(psi)], axis=-1)
    two = ft.turned(src[:, b + 1:g_end + 1], screw)
    return np.concatenate([known, one, two], axis=1), screw, fit


def tangle(nodes: np.ndarray, method: str, lam: float, k1: int, h: float) -> tuple[float, tuple[int, int]]:
    """How far every pair's winding (Task 078's `windings`) from the left end to the last plane is from the
    procedure's over as many cycles, less what the right end's turn alone changes every pair by. Both ends are the
    ring (the last plane turned rigidly), so this is a whole number: not 0 where a yarn passed through another.
    (the largest, its pair)."""
    c = (nodes.shape[1] - 1) // k1
    b = braid_of(method, lam, c)
    t = np.arange(nodes.shape[1]) * h - b.length / 2.0
    pl = ft.plan_of(b, PSI, t)
    plan = br.plan_centres(pl)
    own = np.unwrap(np.arctan2(nodes[0, :, 1], nodes[0, :, 0]))
    theirs = np.unwrap(np.arctan2(plan[0, :, 1], plan[0, :, 0]))
    d = br.windings(nodes) - br.windings(plan) - ((own[-1] - own[0]) - (theirs[-1] - theirs[0])) / (2.0 * math.pi)
    np.fill_diagonal(d, 0.0)
    i, j = np.unravel_index(int(np.argmax(np.abs(d))), d.shape)
    return float(d[i, j]), (int(i), int(j))


class Tangled(RuntimeError):
    """A window's first shape, or its solve, winds a pair of yarns otherwise than the procedure does."""


def advance(r: Run, log, threads: int, start: str = "copy") -> None:
    """One more window (module docstring): solve cycles frozen..frozen + 1, freeze the first.

    With start = shift, the first shape is the first whose pairs wind as the procedure's (`tangle` 0, the frozen
    planes and the first shape together) of: every relabelling k (yarn i given yarn i + k's path), the smallest gap
    first, each shared out straight across and then about the axis (`first_shape`); and last, copy. Task 087's 2 D
    window 5 with k = 0 took yarn 1 through yarn 2 shared out straight across (+1 turn), yarns 3 and 6 about the
    axis (-1), yarns 2 and 4 copied (+1): its cycle before (the 5th) turns its yarns +30 to +207 deg. k = 4 (the
    4 D shape's own: yarn i to yarn i + 4's place) leaves a gap of 0.155 D, not 0.558, and winds as the procedure.
    A first shape that no way gets right is not solved, and a solve that winds a pair otherwise than its first shape
    is not frozen (`Tangled`)."""
    m, k1, hp = r.frozen, r.k1, r.held
    g0, g1 = m * k1 - (hp - 1), (m + 2) * k1
    if start == "copy" or m < 2:
        ways = [("copy", 0)]
    else:                                   # the smallest gap first (the screw's own fit), then straight before polar
        fits = sorted((ft.end_turn(np.roll(r.nodes, -k, axis=0)[:, (m - 1) * k1], r.nodes[:, m * k1])[1], k)
                      for k in range(len(r.nodes)))
        ways = [(how, k) for _, k in fits for how in ("straight", "polar")] + [("copy", 0)]
    tried = []
    for used, k in ways:
        first, screw, fit = first_shape(r, used, k)
        t_first, pair_first = tangle(np.concatenate([r.nodes[:, :g0], first], axis=1), r.method, r.lam, r.k1, r.h)
        tried.append(f"{used} k={k} gap {fit / r.unit:.3f} D: {t_first:+.2f} {pair_first}")
        if abs(t_first) < 0.5:
            break
    else:
        raise Tangled(f"window {m}: every first shape winds a pair otherwise than the procedure ({'; '.join(tried)})")
    # the right end: the ring turned by phi + the screw, and with yarns relabelled by k, 45 deg a place more (the ring
    # is the same turned by 45 deg a place); read off the first shape's last plane, near phi + the screw
    step = float(np.angle(np.exp(1j * (np.arctan2(r.ring[1, 1], r.ring[1, 0]) - np.arctan2(r.ring[0, 1], r.ring[0, 0])))))
    near = r.phi + screw + k * step               # yarn i at yarn i + k's place on the ring: 45 deg a place
    turn, off = ft.end_turn(r.ring, first[:, -1])
    phi0 = near + float(np.angle(np.exp(1j * (turn - near))))
    right = ft.turned(r.ring, phi0)
    if np.abs(first[:, -1] - right).max() > 1e-6:
        raise RuntimeError(f"the first shape's right end is not the ring turned ({np.abs(first[:, -1] - right).max():.1e})")
    first[:, -1] = right
    stations = np.arange(g0, g1 + 1) * r.h
    clock = time.perf_counter()
    prob = Held(stations / r.tube, first / r.tube, hp, clock + TIME_LIMIT, threads)
    if log is not None:
        log(f"  window {m} ({used}, k = {k}; tried {'; '.join(tried)}): planes {g0}-{g1} ({hp} held), screw {math.degrees(screw):+.2f} deg (the copied "
            f"cycle's ends {fit / r.unit:.3f} D apart after it), phi starts {math.degrees(phi0):.2f} deg")
    x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
    if pens[-1] > TOLERANCE:
        raise br.Jammed(f"window {m} ({used}): overlap {pens[-1]:.2e} of the tube left after {rounds} rounds")
    whole = np.concatenate([r.nodes[:, :g0], prob.positions(x)[:, :, 1:] * r.tube], axis=1)
    t_solved, pair_solved = tangle(whole, r.method, r.lam, r.k1, r.h)
    if log is not None:
        log(f"    window {m}: windings against the procedure from the left end to the window's right end: first shape "
            f"{t_first:+.2f} (pair {pair_first}), solved {t_solved:+.2f} (pair {pair_solved})")
    if abs(t_solved - t_first) > 0.5:
        raise Tangled(f"window {m}: the solve wound pair {pair_solved} {t_solved - t_first:+.2f} turns otherwise")
    solved = prob.positions(x)[:, :, 1:] * r.tube
    if np.abs(solved[:, :hp] - first[:, :hp]).max() > 1e-9:
        raise RuntimeError("a held plane moved")
    delta = prob.turn_of(x)
    if r.nodes.shape[1] < g1 + 1:
        grow = np.full((r.nodes.shape[0], g1 + 1 - r.nodes.shape[1], 2), np.nan)
        r.nodes = np.concatenate([r.nodes, grow], axis=1)
    r.nodes[:, m * k1 + 1:g1 + 1] = solved[:, hp:]
    r.phi = phi0 + delta
    r.frozen = m + 1
    r.windows.append(dict(seconds=time.perf_counter() - clock, wall=time.perf_counter() - clock, rounds=float(rounds),
                          overlap=pens[-1], total=history[-1], phi=math.degrees(r.phi), screw=math.degrees(screw),
                          delta=math.degrees(delta), fit=fit / r.unit,
                          start={"copy": 0.0, "straight": 1.0, "polar": 2.0}[used], relabel=float(k),
                          tangle_first=t_first, tangle_solved=t_solved))
    if log is not None:
        log(f"    window {m}: overlap {pens[-1]:.1e} of the tube, {rounds} rounds, phi {math.degrees(r.phi):.2f} deg "
            f"(delta {math.degrees(delta):+.2f}), {time.perf_counter() - clock:.0f} s")


def run(method: str, lam: float, windows: int, threads: int, start: str = "copy", tag: str = "") -> str:
    log, f = ft._logger(f"windows_{method}_lam{lam:g}{'_' + tag if tag else ''}.log")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method}, lambda = {lam:g} D, {windows} windows, over = {READING}, "
        f"psi = {PSI:g}, the added cycle: {start} (pid {os.getpid()}, {threads} threads, {TIME_LIMIT} s a window)")
    try:
        if os.path.exists(run_path(method, lam, tag)):
            r = load(method, lam, tag)
            log(f"  went on from {r.frozen} frozen cycles")
        else:
            r = first_window(method, lam, log, threads)
            log(f"  window 0: overlap {r.windows[0]['overlap']:.1e} of the tube, phi {r.windows[0]['phi']:.2f} deg, "
                f"the ladder {r.windows[0]['seconds']:.0f} s; {r.held} planes held after it")
            r.save(tag)
        while r.frozen < windows:
            advance(r, log, threads, start)
            r.save(tag)
            r.save(f"{tag + '_' if tag else ''}w{r.frozen}")       # every window's state, to go on from any
        msg = f"done: {r.frozen} cycles frozen, phi {math.degrees(r.phi):.2f} deg"
    except sv1.OutOfTime:
        msg = f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）"
    except (br.Jammed, Tangled) as e:
        msg = f"{type(e).__name__}: {e}"
    log(f"  {msg}")
    f.close()
    return f"{method} lambda = {lam:g} D: {msg}"


# ------------------------------------------------------------------- measures

def cycles_of(r: Run, upto: int | None = None) -> list[slice]:
    n = r.frozen if upto is None else upto
    return [slice(j * r.k1, (j + 1) * r.k1 + 1) for j in range(n)]


def angles(r: Run) -> np.ndarray:
    """Each yarn's angle about the axis along the braid, unwrapped (rad)."""
    c = r.nodes
    return np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)


def phi_of(r: Run) -> float:
    """deg: the right end's turn from the left end's ring, counted whole (yarn 0 starts on the ring and ends on it
    turned by phi, so its own turn about the axis is phi; `Run.phi` is only kept right mod 360 by relabelled windows)."""
    a = angles(r)
    return float(np.degrees(a[0, -1] - a[0, 0]))


def best_turn(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """(..., 2) and (..., 2): the turn taking a onto b best, and the largest distance left (d_f)."""
    return ft.end_turn(a.reshape(-1, 2), b.reshape(-1, 2))


@dataclass(frozen=True)
class Cycle:
    j: int
    diff: float                      # D: from the cycle before laid on it by the best turn, every yarn to itself
    turn_between: float              # deg: that turn
    shape: float                     # D: the same with the yarns relabelled (yarn i onto yarn i + shift), the best shift
    shift: int
    turn_shape: float                # deg: that turn
    turns: np.ndarray                # deg: each yarn about the axis over the cycle
    sigma: float                     # Sigma l over the cycle / (8 lambda)
    loops: np.ndarray                # each yarn: turn-backs starting in the cycle


def cycle_rows(r: Run) -> list[Cycle]:
    x = r.stations
    ang = angles(r)
    starts = []
    for c in r.nodes:
        # on every plane solved, the last window's second cycle too: Task 084's turning looks 2 D ahead, and cut at
        # the last frozen plane it reads the last frozen cycle short (Task 087's 2 D: 1 loop in its 8th cycle, 10 so)
        a = to.turning(c, x, r.unit)
        hit = a > to.TURN_BACK_DEG
        starts.append(np.nonzero(hit & ~np.concatenate([[False], hit[:-1]]))[0])
    out = []
    for j, s in enumerate(cycles_of(r)):
        here = r.nodes[:, s]
        if j:
            before = r.nodes[:, cycles_of(r)[j - 1]]
            t, d = best_turn(before, here)
            fits = [(best_turn(np.roll(before, -k, axis=0), here), k) for k in range(len(here))]
            (ts, ds), k = min(fits, key=lambda f: f[0][1])
        else:
            t, d, ts, ds, k = math.nan, math.nan, math.nan, math.nan, 0
        p = np.concatenate([np.broadcast_to(x[s][None, :, None], here.shape[:2] + (1,)), here], axis=2)
        sigma = float(np.linalg.norm(np.diff(p, axis=1), axis=2).sum()) / (len(here) * r.lam * r.unit)
        loops = np.array([np.count_nonzero((st_ >= s.start) & (st_ < s.stop - 1)) for st_ in starts])
        out.append(Cycle(j=j, diff=d / r.unit, turn_between=math.degrees(t), shape=ds / r.unit, shift=k,
                         turn_shape=math.degrees(ts),
                         turns=np.degrees(ang[:, s.stop - 1] - ang[:, s.start]), sigma=sigma, loops=loops))
    return out


def settled_at(rows: list[Cycle], same_yarn: bool = False) -> int | None:
    """The first cycle less than D / 20 from the one before it: as a shape (the yarns relabelled as fits best), or
    every yarn to itself. Task 087's 4 D: from its third cycle each cycle is the one before with yarn i in yarn
    i + 4's place turned -81.9 deg (0.001 D), but yarn i is 0.07 D from itself turned +98.1 deg: yarns i and i + 4
    are not each other turned half round, and a yarn's own shape comes back every two cycles."""
    for c in rows[1:]:
        if (c.diff if same_yarn else c.shape) < SETTLE:
            return c.j
    return None


# ------------------------------------------------------------------------ checks

def assembled(r: Run, planes: int | None = None):
    """The solved planes as Task 078's problem sees them (tube units), for the overlap and the orders."""
    p = r.nodes if planes is None else r.nodes[:, :planes]
    t = np.arange(p.shape[1]) * r.h
    return br._Problem(t / r.tube, p / r.tube), t, p


def overlap(r: Run) -> float:
    prob, _, p = assembled(r)
    q = np.concatenate([np.broadcast_to(prob.t[None, :, None], p.shape[:2] + (1,)), p / r.tube], axis=2)
    ij, dist = prob.overlaps(q)
    return float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0


def orders(r: Run) -> tuple[tuple[int, int, int, int], tuple[int, int]]:
    """Task 084's meetings and Task 082's pair orders, with the plan of a braid as long as the run."""
    cyc = r.nodes.shape[1] // r.k1
    b = braid_of(r.method, r.lam, cyc)
    t = np.arange(r.nodes.shape[1]) * r.h - b.length / 2.0
    pl = ft.plan_of(b, PSI, t)
    ang = angles(r)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(r.nodes, axis=-1)
    return oi.meeting_orders(t, ang, rho, pl), oi.crossing_orders(t, ang, rho, pl, READING)


def joints(r: Run) -> tuple[float, float]:
    """The largest step from a plane to the next of the same yarn (D): at the windows' joints, and elsewhere."""
    step = np.linalg.norm(np.diff(r.nodes, axis=1), axis=2) / r.unit
    at = np.zeros(step.shape[1], dtype=bool)
    for m in range(1, r.frozen + 1):
        for g in (m * r.k1 - 1, m * r.k1, m * r.k1 + 1):
            if 0 <= g < len(at):
                at[g] = True
    return float(step[:, at].max()), float(step[:, ~at].max())


def checks(r: Run) -> list[tuple[str, bool, str]]:
    out = []
    left = float(np.abs(r.nodes[:, 0] - r.ring).max())
    out.append(("左端は最密の並び（窓 0 の左端）のまま", left <= 1e-12, f"{left:.1e} d_f"))
    right = float(np.abs(r.nodes[:, -1] - ft.turned(r.ring, r.phi)).max())
    out.append(("右端は端の並びを φ だけ回したもの", right <= 1e-9, f"{right:.1e} d_f、φ {phi_of(r):.2f}°"))
    pen = overlap(r)
    out.append(("最大めり込み ≤ 管の 1e-3（解いた区間すべて、継ぎ目を含む）", pen <= TOLERANCE, f"管の {pen:.1e}"))
    (same, total, solved, planned), (pairs_ok, pairs) = orders(r)
    out.append(("どの交差も、出会う所すべてが順に初めの形と同じ上下（上＝内）", same == total and solved == planned,
                f"{same} / {total} 交差、出会い {solved}（初めの形 {planned}）"))
    out.append(("交差の上下の順が、どの組でも手順どおり（082 の読み、上＝内）", pairs_ok == pairs, f"{pairs_ok} / {pairs} 組"))
    wound, pair = tangle(r.nodes, r.method, r.lam, r.k1, r.h)
    out.append(("糸の絡みが手順と同じ（左端から右端まで、右端の回りのぶんを引いて）＝通り抜け 0", abs(wound) < 0.5,
                f"最大の差 {wound:+.2f} 回（糸 {pair[0]} と {pair[1]}）"))
    turns = np.degrees(angles(r)[:, -1] - angles(r)[:, 0])
    out.append(("8本とも同じ向きに回る（端から端まで）", bool(np.all(np.sign(turns) == np.sign(turns[0]))),
                " ".join(f"{v:+.0f}" for v in turns) + "°"))
    at, elsewhere = joints(r)
    out.append(("糸は継ぎ目で途切れない（継ぎ目の一歩が、ほかの一歩の 1.5 倍以下）", at <= 1.5 * elsewhere,
                f"継ぎ目 {at:.3f} D、ほか {elsewhere:.3f} D"))
    colour = np.repeat(np.arange(len(r.nodes))[:, None], r.nodes.shape[1], axis=1)
    one = bool(np.all(colour == colour[:, :1])) and not np.isnan(r.nodes).any()
    out.append(("どの管も端から端まで1色（節点ごとの色の番号が糸の中で変わらない）", one, f"{r.nodes.shape[1]} 面"))
    return out


# ---------------------------------------------------------------------- pictures

def drawn(r: Run, s: slice) -> SimpleNamespace:
    """The planes s as Task 078's drawing takes them, in tube units (so each yarn is drawn the tube's thickness)."""
    p = r.nodes[:, s] / r.tube
    x = np.arange(r.nodes.shape[1])[s] * r.h / r.tube
    nodes = np.concatenate([np.broadcast_to(x[None, :, None], p.shape[:2] + (1,)), p], axis=2)
    return SimpleNamespace(nodes=nodes, yarn_of=np.arange(len(p)), ply_of=np.zeros(len(p), dtype=int))


def outline(nodes: np.ndarray) -> float:
    """The outline from the side (z extent of the centres + one tube), median over the planes (tube units)."""
    z = nodes[..., 2]
    return float(np.median(z.max(0) - z.min(0)) + 1.0)


def render(s: SimpleNamespace, width_px: float, height_widths: float = 2.0) -> tuple[Image.Image, float]:
    """Lying (x right), from -y, parallel, on white, p.54's colouring in the photo's colours (Task 086's palette), as
    long as the planes given and nothing more. (image, px per tube)."""
    import pyvista as pv
    sh = ms2.lm.sheets079()
    nodes = s.nodes.copy()
    x0, x1 = float(nodes[..., 0].min()), float(nodes[..., 0].max())
    nodes[..., 0] -= (x0 + x1) / 2.0
    px = width_px / outline(nodes)
    image_w = int(round((x1 - x0) * px))
    image_h = int(round(height_widths * width_px)) // 2 * 2
    sh.v.paint(pp.palette())
    pl = pv.Plotter(off_screen=True, window_size=(image_w, image_h))
    pl.set_background((1.0, 1.0, 1.0))
    sh.v078.add_braid(pl, SimpleNamespace(nodes=nodes, yarn_of=s.yarn_of, ply_of=s.ply_of))
    sh.v075.light_the_silk(pl)
    view, up = sh.v075.view_direction("side")
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(view * (x1 - x0) * 3.0)
    pl.camera.up = up
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = image_h / 2.0 / px
    out = Image.fromarray(pl.screenshot(None, return_img=True)).convert("RGB")
    pl.close()
    return out, px


def check_colours(s: SimpleNamespace) -> None:
    """Before drawing: every node of a filament carries its filament's colour number (the instructions, 2.)."""
    colour = np.repeat(np.asarray(s.yarn_of)[:, None], s.nodes.shape[1], axis=1)
    if not np.all(colour == colour[:, :1]) or np.isnan(s.nodes).any():
        raise RuntimeError("a tube would change colour along its length")


def side_picture(r: Run, settled: int | None, width_px: float = 120.0) -> str:
    s = drawn(r, slice(0, r.nodes.shape[1]))
    check_colours(s)
    img, px = render(s, width_px)
    draw = ImageDraw.Draw(img)
    unit_px = r.lam * r.unit / r.tube * px                  # one cycle
    for j in range(r.nodes.shape[1] // r.k1 + 1):
        xp = j * unit_px
        draw.line([(xp, img.height - 18), (xp, img.height - 8)], fill=(90, 90, 90), width=1)
    if settled is not None:
        draw.rectangle([settled * unit_px, img.height - 6, r.frozen * unit_px, img.height - 2], fill=(40, 120, 200))
    draw.rectangle([r.frozen * unit_px, img.height - 6, img.width, img.height - 2], fill=(200, 200, 200))
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"stage-one-{r.method}-{r.lam:g}.png")
    img.save(path)
    return path


@dataclass(frozen=True)
class Read:
    reading: pp.Reading
    period_px: float                 # the colour's period used (Task 031's, or unsheared where 031's fails)
    which: str                       # which of the two, and why
    cycles: float                    # the colour's period in cycles
    outline_d: float                 # D

    @property
    def ratio(self) -> float:
        return self.period_px / self.reading.width


def period_of(r: pp.Reading) -> tuple[float, str]:
    """The colour's period (px). Task 031's (the tallest value of the autocorrelation past 60 px, the strip sheared
    by the surface step) where it is a peak, that is, where it agrees within 3 % with the tallest local maximum past
    60 px (Task 086's `_peaks`); else that local maximum. On tubes drawn at their solved thickness the autocorrelation
    can still be falling at 60 px, so 031's tallest value is the edge of its search and the parabola through it
    throws the lag anywhere (Task 085's 4 D solve: -42 px, its tallest local maximum 715 px; this task's 4 D
    settled cycles: -40 px and 678 px)."""
    if not r.peaks:
        return math.nan, f"読めない（{r.rows} 行の半分までに自己相関の峰が無い）"
    peak, height = r.peaks[0]
    if 60.0 < r.turn_px and abs(r.turn_px / peak - 1.0) < 0.03:
        return r.turn_px, "031 の読み"
    return peak, f"自己相関の 60 px より先で最も高い峰（高さ {height:.2f}。031 の読みは {r.turn_px:.0f} px で外れた）"


def read_section(nodes_ns: SimpleNamespace, cycle_tube: float, unit_tube: float, width_px: float) -> Read:
    """Task 086's reading (Task 031's steps) of the planes given, stood up, at the S photo's width."""
    check_colours(nodes_ns)
    img, px = render(nodes_ns, width_px, height_widths=2.5)
    standing = img.transpose(Image.Transpose.ROTATE_270)
    reading, _ = pp.read_standing(standing, width_px)
    period, which = period_of(reading)
    return Read(reading=reading, period_px=period, which=which, cycles=period / (cycle_tube * px),
                outline_d=outline(nodes_ns.nodes) / unit_tube)


def read_settled(r: Run, settled: int) -> Read:
    s = drawn(r, slice(settled * r.k1, r.frozen * r.k1 + 1))
    return read_section(s, r.lam * r.unit / r.tube, r.unit / r.tube, pp.photographs()["S"][0].width)


def run_085(method: str = "8S", lam: float = 4.0):
    """Task 085's stage one (c = 4 at once) as a Run, its braid, its yarns and phi."""
    b = kg.make_braid(N, lam, kg.METHODS[method])
    path = os.path.join(SEED_085, os.path.basename(ft.yarns_path(b, PSI, lam, TOP)))
    ys, phi = ft._assemble_one(b, PSI, path)
    r = Run(method=method, lam=lam, unit=b.unit, tube=ys.tube, k1=per_cycle(method), held=0, nodes=ys.solved,
            frozen=b.cycles, phi=phi, ring=ys.solved[:, 0], windows=[])
    return r, b, ys, phi


def against(r: Run, other: Run, settled: int) -> list[tuple[float, int, float, int]]:
    """Each of other's cycles laid on this run's settled shape: for each, (D, the shift k, the turn in deg, which of
    this run's cycles) of the best fit over this run's two cycles after `settled` (the settled shape and its next,
    the yarns at their places a cycle on), every shift of the yarns (yarn i onto yarn i + k) and every turn."""
    out = []
    for s_o in cycles_of(other):
        theirs = other.nodes[:, s_o]
        best = min(((best_turn(np.roll(theirs, -k, axis=0), r.nodes[:, cycles_of(r)[j]]), k, j)
                    for j in (settled, settled + 1) for k in range(len(theirs))), key=lambda f: f[0][1])
        (t, d), k, j = best
        out.append((d / r.unit, k, math.degrees(t), j))
    return out


def read_085(method: str = "8S", lam: float = 4.0):
    """Task 085's stage one (c = 4 at once), its per-cycle measures and its reading (middle two cycles copied by its
    own screw, Task 083's, at the tube's thickness)."""
    r, b, ys, phi = run_085(method, lam)
    tube = ys.tube
    s = SimpleNamespace(nodes=br._positions(ys.stations / tube, ys.solved / tube), stations=ys.stations / tube,
                        yarn_of=np.arange(len(ys.solved)), ply_of=np.zeros(len(ys.solved), dtype=int),
                        braid=SimpleNamespace(cycle=b.cycle / tube, length=b.length / tube, cycles=b.cycles))
    check_colours(s)
    width = pp.photographs()["S"][0].width
    lying, tiled = tf.picture(s, width, colours=pp.palette())
    reading, _ = pp.read_standing(lying.transpose(Image.Transpose.ROTATE_270), width)
    period, which = period_of(reading)
    side = ms2.side_width(s)
    rd = Read(reading=reading, period_px=period, which=which, cycles=period / (b.cycle / tube * width / side),
              outline_d=side * tube / b.unit)
    return r, cycle_rows(r), rd, math.degrees(phi), tiled.seam_max


# ------------------------------------------------------------------------- output

def table(r: Run, rows: list[Cycle]) -> list[str]:
    out = ["| サイクル | 前との形の差（D、糸をずらして最もよく重ねる） | ずらした数・重ねた回り（°） | 同じ糸どうしの差（D）・回り（°） "
           "| 1サイクルに回る角（°、8本の平均と幅） | Σℓ / (8λ) | 輪っか（8本の和） | 窓の時間（秒） | 窓のめり込み（管の） |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in rows:
        w = r.windows[c.j] if c.j < len(r.windows) else {}
        if math.isnan(c.diff):
            shape = moved = same = "—"
        else:
            shape = f"{c.shape:.3f}{'（< D/20）' if c.shape < SETTLE else ''}"
            moved = f"{c.shift}・{c.turn_shape:+.1f}"
            same = f"{c.diff:.3f}・{c.turn_between:+.1f}"
        out.append(f"| {c.j} | {shape} | {moved} | {same} | {c.turns.mean():+.1f}（{c.turns.min():+.1f}〜{c.turns.max():+.1f}） "
                   f"| {c.sigma:.4f} | {int(c.loops.sum())} | {w.get('seconds', math.nan):.0f} | {w.get('overlap', math.nan):.1e} |")
    return out


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "table"))
    ap.add_argument("--method", default="8S")
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--windows", type=int, default=8)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--lams", default="4,2")
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--start", choices=("copy", "shift"), default="copy")
    ap.add_argument("--tag", default="")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "run":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), run(a.method, a.lam, a.windows, a.threads, a.start, a.tag),
              time.strftime("%H:%M:%S"))
        return
    failed = 0
    for lam in (float(v) for v in a.lams.split(",")):
        if not os.path.exists(run_path(a.method, lam)):
            print(f"{a.method} λ = {lam:g} D: まだ解いていない")
            continue
        r = load(a.method, lam)
        rows = cycle_rows(r)
        at = settled_at(rows)
        print(f"## {a.method}、λ = {lam:g} D（管 {r.tube / r.unit:.3f} D、窓 0 の後は {r.held} 面を固定、"
              f"固めたサイクル {r.frozen}、φ {phi_of(r):.2f}°）")
        print("\n".join(table(r, rows)))
        own = settled_at(rows, same_yarn=True)
        print(f"落ち着いた（前との形の差 < D/20）: {'サイクル ' + str(at) if at is not None else '落ち着いていない'}。"
              f"同じ糸どうしで: {'サイクル ' + str(own) if own is not None else '落ち着いていない'}")
        for c in rows:
            print(f"  サイクル {c.j}: 回る角 " + " ".join(f"{v:+.1f}" for v in c.turns) + "°、輪っか "
                  + " ".join(str(int(v)) for v in c.loops))
        phis = np.degrees(np.unwrap(np.radians([w['phi'] for w in r.windows])))   # kept mod 360 by relabelled windows
        for w_i, w in enumerate(r.windows):
            st = w.get("start", math.nan)        # not kept by the windows solved before --start was added: copy then
            how = "写し（初めの形を記録する前に解いた窓。そのころは写ししか無かった）" if math.isnan(st) else \
                {0.0: "写し", 1.0: "ずらし・まっすぐならす", 2.0: "ずらし・軸まわりにならす"}.get(st, "?")
            if not math.isnan(st) and st and not math.isnan(w.get("relabel", math.nan)):
                how += f"・糸を {w['relabel']:.0f} ずらす"
            print(f"  窓 {w_i}: {w['seconds']:.0f} 秒、{w['rounds']:.0f} 回、めり込み 管の {w['overlap']:.1e}、φ {phis[w_i]:.2f}°"
                  + ("" if math.isnan(w['screw']) else f"（初めの形 {how}、写したねじ {w['screw']:+.2f}°、解いて "
                                                       f"{w['delta']:+.2f}°、写したサイクルの両端の差 {w['fit']:.3f} D）"))
        for name, ok, said in checks(r):
            failed += not ok
            print(f"  {'OK' if ok else 'NG'}  {name}: {said}")
        rd = None
        if at is not None and r.frozen - at < 3:
            print(f"落ち着いた区間（サイクル {at}〜{r.frozen - 1}）は 3 サイクルに満たず、帯と周期を読まない")
        elif at is not None:
            try:
                rd = read_settled(r, at)
            except (ZeroDivisionError, ValueError) as e:
                print(f"落ち着いた区間（サイクル {at}〜{r.frozen - 1}）の帯と周期は読めない（{type(e).__name__}: {e}）")
        if rd is not None:
            print(f"落ち着いた区間（サイクル {at}〜{r.frozen - 1}）を 086 の測り方で: 帯 {rd.reading.band:+.1f}°、色の縦周期 "
                  f"{rd.cycles:.2f} サイクル、色の縦周期 ÷ 幅 {rd.ratio:.3f}（{rd.which}）、輪郭の幅 "
                  f"{rd.outline_d:.3f} D、1サイクル ÷ 幅 {lam / rd.outline_d:.3f}（管の太さで描いた。写真と比べる根拠にはしない）")
            print("  " + pp.describe("読み", rd.reading))
        if not a.no_pictures:
            print("絵:", side_picture(r, at))
        if os.path.exists(run_path(a.method, lam, "shift")):
            r2 = load(a.method, lam, "shift")
            rows2 = cycle_rows(r2)
            at2 = settled_at(rows2)
            j = min(r.frozen, r2.frozen) - 1
            one, two = r.nodes[:, cycles_of(r)[j]], r2.nodes[:, cycles_of(r2)[j]]
            (t2, d2), k2 = min(((best_turn(np.roll(two, -k, axis=0), one), k) for k in range(len(one))),
                               key=lambda f: f[0][1])
            print(f"ずらす写し方で解き直した {lam:g} D（固めたサイクル {r2.frozen}、落ち着いたのはサイクル {at2}）と、サイクル {j} の形の差 "
                  f"{d2 / r.unit:.4f} D（糸を {k2} ずらし {math.degrees(t2):+.1f}° 回して）、Σℓ / (8λ) {rows[j].sigma:.4f} と "
                  f"{rows2[j].sigma:.4f}、回る角の平均 {rows[j].turns.mean():+.2f}° と {rows2[j].turns.mean():+.2f}°")
        if lam == 4.0:
            r85, rows85, rd85, phi85, seam85 = read_085(a.method, lam)
            print(f"085（c = 4 を一度に、λ = 4 D）: φ {phi85:.2f}°（1サイクル {phi85 / 4:.2f}°）、中央2サイクルを写した絵の継ぎ目 "
                  f"{seam85:.3f}（管）、帯 {rd85.reading.band:+.1f}°、色の縦周期 {rd85.cycles:.2f} サイクル、色の縦周期 ÷ 幅 "
                  f"{rd85.ratio:.3f}（{rd85.which}）、輪郭の幅 {rd85.outline_d:.3f} D")
            print("  " + pp.describe("085", rd85.reading))
            print("\n".join(table(r85, rows85)[2:]))
        else:
            r85 = run_085(a.method, lam)[0]
            rows85 = cycle_rows(r85)
            print(f"085（c = 4 を一度に、λ = {lam:g} D）: φ {math.degrees(r85.phi):.2f}°")
            print("\n".join(table(r85, rows85)[2:]))
            for c in rows85:
                print(f"  085 サイクル {c.j}: 回る角 " + " ".join(f"{v:+.1f}" for v in c.turns) + "°、輪っか "
                      + " ".join(str(int(v)) for v in c.loops))
        if at is not None and at + 1 < r.frozen:
            for j, (d, k, t, jj) in enumerate(against(r, r85, at)):
                print(f"  085 のサイクル {j} を窓の落ち着いた形（サイクル {jj}）に重ねて: 最大のずれ {d:.3f} D（糸を {k} ずらし {t:+.1f}° 回して）")
        print()
    print("all checks passed" if failed == 0 else f"{failed} checks failed")


if __name__ == "__main__":
    main(sys.argv[1:])
