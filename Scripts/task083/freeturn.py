"""Task 083: 八つ金剛組 solved with the braid free to turn: the right end's turn about the axis is one more unknown.

    .build/task075/venv/bin/python Scripts/task083/freeturn.py psi --lam 4 --jobs 3            # stage one for every psi
    .build/task075/venv/bin/python Scripts/task083/freeturn.py one --n 3 --lam 4 --psi 90      # both stages (kept)
    .build/task075/venv/bin/python Scripts/task083/freeturn.py rows --rows 10:3:90,10:4:90 --jobs 2 --threads 2
    .build/task075/venv/bin/python Scripts/task083/freeturn.py maru --n 10 --lam 3             # 丸四つ組, the check

**What is new: phi.** Task 082 held the right end (天) at the left end's ring turned by c x 157.5 deg = 630 deg,
which is how far the yarns go round on the disk: the braid itself did not turn. The book says the braid turns
under the mirror as it is made, so whatever twist is not wanted goes out through it. Here the right end is the
left end's ring turned by phi, and **phi is solved for with the nodes** (`FreeTurn`): the right end's nodes are the
left end's turned rigidly about the braid's axis (their shape is held, only the turn is free), so the sum of
lengths is least also over phi, that is the torque on the right end is nil. Both stages, phi carried from the one
to the other. The rest is Task 082's (and 078's, 081's) unchanged: the ends' ring, the moves, the tube, the
ladder, the two stages, the time limit.

**The first shape in a turning frame** (`frame_plan`): Task 082's `kongo.plan` puts the moves on a ring that turns
by the disk's mean, 157.5 deg / 8 a move. Here the ring turns psi / 8 a move instead (the mover still goes two
places on, the two it passes one place back): psi = 0 leaves every yarn in its own place after a cycle, psi =
157.5 deg is Task 082's. Every yarn turns psi a cycle, the right end starts at phi = c psi. Only the whole ring's
turn differs, so which yarn passes over which, and where, is Task 082's (the same crossings, the same levels).

**Stage two has 8 planes a move** (Task 082's `--per-hand 8`, the same as stage one's): from them the silks of
different yarns start clear of each other (Task 082's results, 7.).

Task 082's modules import each other by their bare names (`kongo`, `solve`, `measure`, `check`) and its solve.py
loads Task 081's as `solve081`. Task 082 once picked up Task 081's solve.py through the import order, so they are
loaded here by path under those names before anything can take them (`_load` checks the file), and this folder's
modules have names of their own.

Units: d_f = 1. Axes as Task 078's: x along the braid from 地 (-L/2) to 天 (+L/2), y east, z north, an angle about x
counter-clockwise seen from above (from +x) positive.
"""
from __future__ import annotations

import argparse
import dataclasses
import importlib.util
import math
import os
import sys
import time
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.abspath(os.path.join(_HERE, ".."))


def _load(name: str, path: str):
    """Task 082's module `name` from `path`, registered under that name (its siblings import it so)."""
    path = os.path.abspath(path)
    if name in sys.modules:
        have = os.path.abspath(getattr(sys.modules[name], "__file__", "") or "")
        if have != path:
            raise ImportError(f"module {name!r} is already {have}, not {path}")
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


kg = _load("kongo", os.path.join(_SCRIPTS, "task082", "kongo.py"))
sv2 = _load("solve", os.path.join(_SCRIPTS, "task082", "solve.py"))
sv1 = sys.modules["solve081"]                     # Task 081's solve.py, as Task 082's solve.py loaded it
if os.path.abspath(sv1.__file__) != os.path.join(_SCRIPTS, "task081", "solve.py"):
    raise ImportError(f"solve081 is {sv1.__file__}")
sk, br, st = kg.sk, kg.br, kg.st
cr = br.cr

REPO = br.REPO
CACHE = os.path.join(REPO, ".build", "task083", "cache")
LOGS = os.path.join(REPO, ".build", "task083", "logs")
TIME_LIMIT = 45 * 60                         # seconds: stage one's ladder, and stage two, each (as Task 082)
PER_HAND_SILKS = 8                           # stage two's planes a move (the instructions, 3.)
kg.PER_HAND = PER_HAND_SILKS                 # kongo.silk_stations reads it
PSIS_DEG = (0.0, 45.0, 90.0, 135.0, 157.5)   # the frames tried (the instructions, 2.)
LADDER = sv2.LADDER                          # 16 ... 2 D
START_MARGIN = sv2.START_MARGIN


# ------------------------------------------------------------------- the problem

def turned(yz: np.ndarray, a: float) -> np.ndarray:
    """(..., 2) points turned by a about the braid's axis (counter-clockwise seen from above +)."""
    c, s = math.cos(a), math.sin(a)
    out = np.empty_like(yz)
    out[..., 0] = c * yz[..., 0] - s * yz[..., 1]
    out[..., 1] = s * yz[..., 0] + c * yz[..., 1]
    return out


class FreeTurn(sv1.Problem):
    """Task 081's problem (076's objective, 078's near pairs and held ends, 081's pieces, threads and clock)
    with one more free coordinate, the last of x: the right end turned rigidly about the axis by delta from
    where `first` has it, x[-1] = delta x scale. scale = sqrt(sum |end node|^2), so that x[-1] moving by 1
    moves the right end's nodes by 1 in all (as one node's coordinate moves one node). The held ends' conditions
    at the right end (Task 076's roots: a node next to an end does not go into the neighbour it touches there)
    turn with it. The gradient in delta: every right-end node moves by (-z, y) a radian; a right-end condition's
    value dir . (p - at), both dir and at turned, changes by (J dir) . p, J the quarter turn."""

    def __init__(self, stations: np.ndarray, first: np.ndarray, deadline: float = math.inf,
                 threads: int = 1) -> None:
        super().__init__(stations, first, deadline, threads)
        self.right0 = self.ends[1].copy()
        self.scale = float(np.sqrt((self.right0 ** 2).sum()))
        self.right_root = self.root_node == self.k - 1          # the right end's conditions (the left's are at node 1)
        self.root_dir0 = self.root_dir.copy()
        self.root_at0 = self.root_at.copy()
        self.delta = 0.0

    def turn_of(self, x: np.ndarray) -> float:
        """delta, radians."""
        return float(x[-1]) / self.scale

    def _set_turn(self, delta: float) -> np.ndarray:
        if delta != self.delta:
            self.delta = delta
            r = self.right_root
            self.root_dir[r] = turned(self.root_dir0[r], delta)
            self.root_at[r] = turned(self.root_at0[r], delta)
        return turned(self.right0, delta)

    def coords(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        right = self._set_turn(self.turn_of(x))
        body = x[:-1].reshape(self.f, self.k - 1, 2)
        a = np.empty((self.f, self.k + 1))
        z = np.empty((self.f, self.k + 1))
        a[:, 0], z[:, 0] = self.ends[0][:, 0], self.ends[0][:, 1]
        a[:, -1], z[:, -1] = right[:, 0], right[:, 1]
        a[:, 1:-1] = body[:, :, 0]
        z[:, 1:-1] = body[:, :, 1]
        return a, z

    def initial(self) -> np.ndarray:
        return np.append(self.first[:, 1:-1].ravel(), 0.0)

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        """Task 081's Problem.fun line for line, with the gradient in delta added."""
        if time.perf_counter() > self.deadline:
            raise sv1.OutOfTime()
        self.last_x = x
        self.evaluations += 1
        a_, z_ = self.coords(x)
        p = self.axial + a_[:, :, None] * self.v[:, None, :] + z_[:, :, None] * cr.ZUP
        seg = np.diff(p, axis=1)
        ell = np.linalg.norm(seg, axis=2)
        unit = seg / ell[:, :, None]
        val = float((self.w[:, None] * ell).sum())
        g = np.zeros_like(p)
        wu = self.w[:, None, None] * unit
        g[:, :-1] -= wu
        g[:, 1:] += wu
        lam_max = float(self.lam_vals.max()) if len(self.lam_vals) else 0.0
        extra = lam_max / self.mu
        ij, length, mid = self._verlet_list(p, extra)
        cuts = np.linspace(0, len(ij), sv1.CHUNKS + 1).astype(int)
        pieces = [ij[a:b] for a, b in zip(cuts[:-1], cuts[1:])]
        if self.threads > 1 and len(ij):
            out = list(sv1._pool(self.threads).map(lambda q: self._piece(p, q, length, mid, extra), pieces))
        else:
            out = [self._piece(p, q, length, mid, extra) for q in pieces]
        flat = g.reshape(-1, 3)
        for v_, gp in out:
            val += v_
            if gp is not None:
                flat += gp
        ga = np.einsum("fkc,fc->fk", g, self.v)
        gz = g[:, :, 2].copy()
        d_turn = float((-ga[:, -1] * z_[:, -1] + gz[:, -1] * a_[:, -1]).sum())
        if len(self.root_f):
            push = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            if push.any():
                val += float((push ** 2).sum() / (2.0 * self.mu))
                np.add.at(ga, (self.root_f, self.root_node), -push * self.root_dir[:, 0])
                np.add.at(gz, (self.root_f, self.root_node), -push * self.root_dir[:, 1])
                r = self.right_root & (push > 0.0)
                if r.any():
                    fi, nd, d = self.root_f[r], self.root_node[r], self.root_dir[r]
                    d_turn += float((-push[r] * (-d[:, 1] * a_[fi, nd] + d[:, 0] * z_[fi, nd])).sum())
        return val, np.append(np.stack([ga[:, 1:-1], gz[:, 1:-1]], axis=2).ravel(), d_turn / self.scale)


class HeldTurn(sv1.Problem):
    """Task 081's problem as it is (the right end held where `first` has it), with FreeTurn's turn_of: for stage
    two with phi held at stage one's (`--hold-two`, a comparison only)."""

    def turn_of(self, x: np.ndarray) -> float:
        return 0.0


def end_turn(left: np.ndarray, right: np.ndarray) -> tuple[float, float]:
    """(F, 2) and (F, 2): the turn that best takes the left end's points to the right end's (radians, in
    (-pi, pi]), and how far the right end is from the left turned so (the largest distance, d_f)."""
    cross = float((left[:, 0] * right[:, 1] - left[:, 1] * right[:, 0]).sum())
    dot = float((left * right).sum())
    a = math.atan2(cross, dot)
    return a, float(np.linalg.norm(turned(left, a) - right, axis=1).max())


# ---------------------------------------------------------------- the first shape

def frame_plan(braid: st.Braid, psi: float, stations: np.ndarray | None = None,
               margin: float = kg.MARGIN) -> br.Plan:
    """Task 082's first shape (`kongo.plan`) with the ring turning psi a cycle instead of the disk's mean
    (module docstring). kongo.plan turns every yarn by the same mean x ease(u) in each move on top of its own
    change; here that mean is psi / 8 a move: every angle is moved by (psi - mean) / 8 x (moves done, eased)."""
    pl = kg.plan(braid, stations, margin)
    m = braid.method
    t = pl.stations
    hands = kg.hands_of(braid)
    h_len = braid.length / hands
    s = t + braid.length / 2.0
    j = np.clip(np.floor(s / h_len + 1e-9), 0, hands - 1)
    u = np.clip(s / h_len - j, 0.0, 1.0)
    done = j + br.ease(u)
    mean = float(np.mean(kg.turn_per_cycle(m)))
    shift = (psi - mean) / len(m.hands) * done
    return dataclasses.replace(pl, psi=pl.psi + shift[None, :])


def maru_plan(braid: st.Braid, stations: np.ndarray | None = None, margin: float = br.MARGIN) -> br.Plan:
    return br.plan(braid, stations, margin)


def is_kongo(braid: st.Braid) -> bool:
    return isinstance(braid.method, kg.DiskMethod)


def yarn_stations(braid: st.Braid) -> np.ndarray:
    return kg.yarn_stations(braid) if is_kongo(braid) else sk.yarn_stations(braid)


def silk_stations(braid: st.Braid) -> np.ndarray:
    return kg.silk_stations(braid) if is_kongo(braid) else sk.silk_stations(braid)


def tube_of(braid: st.Braid) -> float:
    """Task 082's tube for kongo (D, at most lambda / 5.75), Task 078's for maru-yotsu."""
    return sv2.tube_of(braid) if is_kongo(braid) else br.tube_of(braid)


def plan_of(braid: st.Braid, psi: float, stations: np.ndarray | None = None, margin: float | None = None) -> br.Plan:
    if is_kongo(braid):
        return frame_plan(braid, psi, stations, kg.MARGIN if margin is None else margin)
    return maru_plan(braid, stations, br.MARGIN if margin is None else margin)


def deg(a: float) -> float:
    return round(math.degrees(a), 6)


# ------------------------------------------------------------------- stage one

@dataclass(frozen=True)
class Free:
    """A solve with the right end free to turn."""
    solved: br.Solved
    psi: float                  # the frame's turn a cycle (radians): the first shape's
    phi_first: float            # the first shape's right end: c psi (radians)
    phi_one: float              # stage one's solved turn of the right end
    phi: float                  # stage two's
    ends_left: float            # d_f: how far the left end moved (0)
    ends_shape: float           # d_f: how far the right end is from the left end turned by phi

    @property
    def braid(self) -> st.Braid:
        return self.solved.braid


def _name(braid: st.Braid, psi: float, ladder_from: float | None) -> str:
    if is_kongo(braid):
        return f"yatsu-kongo-{braid.method.key}_psi{deg(psi):g}_from{ladder_from:g}"
    return "maru-yotsu_text"


def yarns_path(braid: st.Braid, psi: float, lam: float, ladder_from: float | None) -> str:
    ka = len(yarn_stations(braid)) - 1
    return os.path.join(CACHE, f"{_name(braid, psi, ladder_from)}_free_lam{lam:g}_c{braid.cycles}_ka{ka}.yarns.npz")


def _assemble_one(braid: st.Braid, psi: float, path: str) -> tuple[br.YarnStage, float]:
    with np.load(path) as f:
        solved = f["solved_D"] * braid.unit
        phi = float(f["phi"])
        done = {k: f["a_" + k] for k in br._COUNTS}
    t = yarn_stations(braid)
    tube = tube_of(braid)
    prob = FreeTurn(t / tube, solved / tube)
    x = prob.initial()
    ys = br.YarnStage(stations=t, first=br.plan_centres(plan_of(braid, psi, t)), solved=solved, tube=tube,
                      report=br._report(prob, x, done, tube), free=x)
    return ys, phi


def ladder_of(braid: st.Braid, ladder_from: float | None) -> tuple[float, ...]:
    lam = round(braid.cycle / braid.unit, 9)
    if not is_kongo(braid) or ladder_from is None:
        return (lam,)
    if lam not in LADDER or ladder_from not in LADDER or LADDER.index(ladder_from) > LADDER.index(lam):
        raise ValueError(f"lambda = {lam:g} D from {ladder_from:g} D is not down the ladder {LADDER}")
    return LADDER[LADDER.index(ladder_from):LADDER.index(lam) + 1]


def stage_one(braid: st.Braid, psi: float = 0.0, log=None, deadline: float = math.inf, threads: int = 1,
              solve_missing: bool = True, ladder_from: float | None = 16.0) -> tuple[br.YarnStage, float]:
    """Stage one (the yarns as tubes) with the right end free to turn: (the stage, phi). Kongo: from the first
    shape in the frame psi at the top rung (margin START_MARGIN), then down Task 082's ladder to lambda, every
    rung kept; ladder_from = None starts at lambda itself (margin MARGIN). Maru-yotsu: Task 078's first shape at
    lambda (no ladder; psi unused). Every rung starts with delta = 0 where the last left phi. Its seconds are the
    whole ladder's."""
    lam = round(braid.cycle / braid.unit, 9)
    m, n, c = braid.method, braid.yarns[0].filaments, braid.cycles
    top = ladder_from if is_kongo(braid) else None
    rungs = ladder_of(braid, top)
    start = rungs[0] if (is_kongo(braid) and top is not None) else lam

    def rung_braid(q: float) -> st.Braid:
        if is_kongo(braid):
            return kg.make_braid(n, q, m, braid.silk.spacing, c)
        return sk.make_braid(n, q, braid.silk.spacing, c)

    def path(q: float) -> str:
        return yarns_path(rung_braid(q), psi, q, start)

    if os.path.exists(path(lam)):
        return _assemble_one(braid, psi, path(lam))
    if not solve_missing:
        raise FileNotFoundError(f"stage one not solved yet: {path(lam)}")
    prev, spent = None, 0.0
    for q in rungs:
        if os.path.exists(path(q)):
            rb = rung_braid(q)
            with np.load(path(q)) as f:
                prev = (f["solved_D"].copy(), float(f["phi"]), q)
                spent = float(f["a_seconds"])
    os.makedirs(CACHE, exist_ok=True)
    for q in rungs:
        if os.path.exists(path(q)):
            continue
        rb = rung_braid(q)
        tube = tube_of(rb)
        t = yarn_stations(rb)
        if prev is None:
            margin = START_MARGIN if (is_kongo(rb) and top is not None) else None
            first = br.plan_centres(plan_of(rb, psi, t, margin))
            phi0 = c * psi if is_kongo(rb) else 0.0
            how = (f"the first shape (frame psi = {deg(psi):g} deg, margin "
                   f"{START_MARGIN if margin is not None else (kg.MARGIN if is_kongo(rb) else br.MARGIN):g})")
        else:
            first = prev[0] * rb.unit
            phi0 = prev[1]
            how = f"lambda = {prev[2]:g} D's solve, x shrunk"
        prob = FreeTurn(t / tube, first / tube, deadline, threads)
        if log is not None:
            log(f"  stage one, lambda = {q:g} D: {len(t) - 1} planes, tubes of {tube / rb.unit:.3f} D, from {how}, "
                f"phi {math.degrees(phi0):.2f} deg")
        clock = time.perf_counter()
        x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
        spent += time.perf_counter() - clock
        phi = phi0 + prob.turn_of(x)
        solved = prob.positions(x)[:, :, 1:] * tube
        done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations, seconds=spent,
                    history=history, penetrations=pens)
        keep = {"solved_D": solved / rb.unit, "phi": phi, "phi_start": phi0, "psi": psi}
        for k in br._COUNTS:
            v = done[k]
            keep["a_" + k] = np.array(v) if k in ("history", "penetrations") else v
        np.savez(path(q), **keep)    # history and overlaps in tube units
        prev = (solved / rb.unit, phi, q)
        if log is not None:
            log(f"    rung lambda = {q:g} D: overlap {pens[-1]:.1e} of the tube, sum {history[-1]:.3f} tubes, "
                f"phi {math.degrees(phi0):.2f} -> {math.degrees(phi):.2f} deg, "
                f"{time.perf_counter() - clock:.0f} s (the ladder so far {spent:.0f} s)")
    return _assemble_one(braid, psi, path(lam))


# ------------------------------------------------------------------- stage two

def _ends(prob: FreeTurn, x: np.ndarray, phi: float) -> tuple[float, float]:
    p = prob.positions(x)
    left = float(np.abs(p[:, 0, 1:] - prob.first[:, 0]).max())
    _, shape = end_turn(p[:, 0, 1:], p[:, -1, 1:])
    return left, shape


def solve(braid: st.Braid, psi: float = 0.0, log=None, limit: float = TIME_LIMIT, threads: int = 1,
          ladder_from: float | None = 16.0, hold_two: bool = False) -> tuple[br.Solved, float, float]:
    """Both stages: (the solve, stage one's phi, stage two's phi). Task 082's stage two (its growth, rounds,
    Jammed, clock) with the right end free to turn (held at stage one's phi with hold_two: a comparison)."""
    clock = time.perf_counter()
    ys, phi_one = stage_one(braid, psi, log, deadline=clock + limit, threads=threads, ladder_from=ladder_from)
    if log is not None:
        log(f"  stage one: overlap {ys.report.max_penetration:.2e} d_f, {ys.report.rounds} rounds, "
            f"{ys.report.seconds:.0f} s (kept), phi {math.degrees(phi_one):.2f} deg")
    start = time.perf_counter()
    t = silk_stations(braid)
    first, yarn_of, ply_of = br.lay_on_paths(braid, ys, t)
    prob = (HeldTurn if hold_two else FreeTurn)(t, first, start + limit, threads)
    if log is not None:
        log(f"  stage two{' (phi held)' if hold_two else ''}: {len(t) - 1} planes, {prob.f} silks, {prob.f * prob.k} capsules, {threads} threads")
    x = prob.initial()
    rounds = iters = 0
    history, pens = [], []
    try:
        for dia in br.growth_of(braid, ys):
            prob.dia = dia
            last = dia >= 1.0
            x, r, i, h, q = prob.solve(x, log=log, max_rounds=30 if last else br.GROW_ROUNDS,
                                       target=br.PENETRATION_TARGET if last else br.GROW_TARGET * dia,
                                       settle=cr.SETTLED if last else math.inf,
                                       give_up=br.JAMMED * dia)
            rounds, iters, history, pens = rounds + r, iters + i, history + h, pens + q
            if log is not None:
                log(f"    silks {dia:.3f} d_f: phi {math.degrees(phi_one + prob.turn_of(x)):.2f} deg")
            if q[-1] > br.JAMMED * dia:
                raise br.Jammed(f"二段目が詰まった: 絹糸 {dia:.2f} d_f で {r} 回解いても重なり {q[-1]:.2f} d_f"
                                f"（Σℓ {h[0]:.0f} → {h[-1]:.0f} d_f、{time.perf_counter() - start:.0f} 秒）")
    except sv1.OutOfTime as e:
        e.partial = sv1.Partial(x=prob.last_x.copy() if prob.last_x is not None else x, rounds=rounds,
                                history=history, penetrations=pens, seconds=time.perf_counter() - start,
                                size=prob.dia)
        raise
    done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations,
                seconds=time.perf_counter() - start, history=history, penetrations=pens)
    s = br.Solved(braid=braid, plan=plan_of(braid, psi, ys.stations), yarns=ys, stations=t,
                  first=br._positions(t, first), nodes=prob.positions(x), yarn_of=yarn_of, ply_of=ply_of,
                  report=br._report(prob, x, done, 1.0), free=x)
    return s, phi_one, phi_one + prob.turn_of(x)


# ----------------------------------------------------------------------- cache

def make(n: int, lam: float, method: str = "8S") -> st.Braid:
    if method == "maru":
        return sk.make_braid(n, lam)
    return kg.make_braid(n, lam, kg.METHODS[method])


def cache_path(braid: st.Braid, psi: float, ladder_from: float | None, hold_two: bool = False) -> str:
    ka = len(yarn_stations(braid)) - 1
    kc = len(silk_stations(braid)) - 1
    start = (ladder_from if ladder_from is not None else braid.cycle / braid.unit) if is_kongo(braid) else None
    return os.path.join(CACHE, f"{_name(braid, psi, start)}_free{'_held2' if hold_two else ''}_untwisted{braid.yarns[0].filaments}"
                               f"_lam{braid.cycle / braid.unit:g}_c{braid.cycles}_s{braid.silk.spacing:g}"
                               f"_ka{ka}_kc{kc}.npz")


def _free(braid: st.Braid, psi: float, s: br.Solved, phi_one: float, phi: float) -> Free:
    left = float(np.abs(s.nodes[:, 0] - s.first[:, 0]).max())
    turn, shape = end_turn(s.nodes[:, 0, 1:], s.nodes[:, -1, 1:])
    if abs(math.remainder(turn - phi, 2.0 * math.pi)) > 1e-9:
        raise AssertionError(f"the right end is turned {math.degrees(turn):.6f} deg mod 360, phi says "
                             f"{math.degrees(phi):.6f}")
    return Free(solved=s, psi=psi, phi_first=braid.cycles * psi if is_kongo(braid) else 0.0, phi_one=phi_one,
                phi=phi, ends_left=left, ends_shape=shape)


def load(n: int, lam: float, method: str = "8S", psi_deg: float = 0.0, solve_missing: bool = False, log=None,
         refresh: bool = False, threads: int = 1, limit: float = TIME_LIMIT,
         ladder_from: float | None = 16.0, hold_two: bool = False) -> Free:
    """The solve from .build/task083/cache; solved and kept when missing and solve_missing. Raises br.Jammed or
    OutOfTime as kept. method "maru" is Task 081's maru-yotsu (the text's way; psi and ladder unused)."""
    braid = make(n, lam, method)
    psi = math.radians(psi_deg)
    path = cache_path(braid, psi, ladder_from, hold_two)
    jammed = path.replace(".npz", ".jammed.txt")
    timeout = path.replace(".npz", ".timeout.npz")
    if not refresh and os.path.exists(jammed):
        with open(jammed) as f:
            raise br.Jammed(f.read().strip())
    if not refresh and os.path.exists(timeout):
        with np.load(timeout) as f:
            e = sv1.OutOfTime(f"時間切れ: {float(f['seconds']):.0f} 秒で止めた（{int(f['rounds'])} 回まで、"
                              f"絹糸 {float(f['size']):.2f} d_f）")
        e.partial = None
        raise e
    if not refresh and os.path.exists(path):
        with np.load(path) as f:
            dc = {k: f["c_" + k] for k in br._COUNTS}
            xc = f["c_free"]
            phi_one, phi = float(f["phi_one"]), float(f["phi"])
        ys, _ = stage_one(braid, psi, solve_missing=False, ladder_from=ladder_from)
        t = silk_stations(braid)
        first, yarn_of, ply_of = br.lay_on_paths(braid, ys, t)
        prob = (HeldTurn if hold_two else FreeTurn)(t, first)
        s = br.Solved(braid=braid, plan=plan_of(braid, psi, ys.stations), yarns=ys, stations=t,
                      first=br._positions(t, first), nodes=prob.positions(xc), yarn_of=yarn_of, ply_of=ply_of,
                      report=br._report(prob, xc, dc, 1.0), free=xc)
        return _free(braid, psi, s, phi_one, phi)
    if not solve_missing:
        raise FileNotFoundError(f"not solved yet: {path}")
    os.makedirs(CACHE, exist_ok=True)
    try:
        s, phi_one, phi = solve(braid, psi, log, limit=limit, threads=threads, ladder_from=ladder_from,
                                hold_two=hold_two)
    except br.Jammed as e:
        with open(jammed, "w") as f:
            f.write(str(e) + "\n")
        raise
    except sv1.OutOfTime as e:
        p = getattr(e, "partial", None)
        if p is not None:
            np.savez(timeout, x=p.x, rounds=p.rounds, history=np.array(p.history),
                     penetrations=np.array(p.penetrations), seconds=p.seconds, size=p.size)
        else:
            np.savez(timeout, x=np.zeros(0), rounds=0, history=np.zeros(0), penetrations=np.zeros(0),
                     seconds=limit, size=0.0)
        raise
    keep = {"c_free": s.free, "phi_one": phi_one, "phi": phi}
    for k in br._COUNTS:
        v = getattr(s.report, k)
        keep["c_" + k] = np.array(v) if k in ("history", "penetrations") else v
    np.savez(path, **keep)
    return _free(braid, psi, s, phi_one, phi)


# ------------------------------------------------------------------------ jobs

def _logger(name: str):
    os.makedirs(LOGS, exist_ok=True)
    f = open(os.path.join(LOGS, name), "a")

    def log(line: str) -> None:
        f.write(line + "\n")
        f.flush()
    return log, f


def _job_one(job: tuple) -> str:
    """Stage one only, for (method, lambda, psi deg, ladder_from)."""
    method, lam, psi_deg, ladder_from, threads = job
    braid = make(10, lam, method)
    psi = math.radians(psi_deg)
    log, f = _logger(os.path.basename(yarns_path(braid, psi, lam, ladder_from or lam)).replace(".yarns.npz", ".log"))
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} stage one, psi = {psi_deg:g} deg, lambda = {lam:g} D "
        f"(pid {os.getpid()})")
    try:
        ys, phi = stage_one(braid, psi, log, deadline=clock + TIME_LIMIT, threads=threads, ladder_from=ladder_from)
        tube = ys.tube
        total = float(ys.report.total_length / tube)
        msg = (f"done: sum {total:.3f} tubes ({ys.report.total_length / braid.unit:.3f} D), overlap "
               f"{ys.report.max_penetration / tube:.1e} of the tube, phi {math.degrees(phi):.2f} deg, "
               f"{ys.report.seconds:.0f} s")
    except sv1.OutOfTime:
        msg = f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）"
    log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    f.close()
    return f"{method} psi = {psi_deg:g} deg, lambda = {lam:g} D: {msg}"


def _job_two(job: tuple) -> str:
    n, lam, method, psi_deg, ladder_from, refresh, threads, hold_two = job
    braid = make(n, lam, method)
    psi = math.radians(psi_deg)
    log, f = _logger(os.path.basename(cache_path(braid, psi, ladder_from, hold_two)).replace(".npz", ".log"))
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} N = {n}, lambda = {lam:g} D, psi = {psi_deg:g} deg "
        f"(pid {os.getpid()})")
    try:
        fr = load(n, lam, method, psi_deg, solve_missing=True, log=log, refresh=refresh, threads=threads,
                  ladder_from=ladder_from, hold_two=hold_two)
        s = fr.solved
        msg = (f"solved: overlap {s.report.max_penetration:.2e} d_f, phi {math.degrees(fr.phi_one):.2f} -> "
               f"{math.degrees(fr.phi):.2f} deg, stage one {s.yarns.report.seconds:.0f} s, "
               f"stage two {s.report.seconds:.0f} s")
    except (br.Jammed, sv1.OutOfTime) as e:
        msg = f"{type(e).__name__}: {e}"
    log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    f.close()
    return f"{method} N = {n}, lambda = {lam:g} D, psi = {psi_deg:g}: {msg}"


def run(fn, jobs: list, processes: int = 1) -> None:
    if processes > 1:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(processes) as ex:
            for fu in as_completed([ex.submit(fn, j) for j in jobs]):
                print(fu.result(), flush=True)
    else:
        for j in jobs:
            print(fn(j), flush=True)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("psi", "one", "rows", "maru"))
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--method", default="8S", choices=tuple(kg.METHODS))
    ap.add_argument("--psi", type=float, default=None, help="the frame's turn a cycle, degrees")
    ap.add_argument("--psis", default=",".join(f"{p:g}" for p in PSIS_DEG))
    ap.add_argument("--from", dest="ladder_from", default="16", help="the ladder's top rung (D), or 'none'")
    ap.add_argument("--rows", default="", help="rows: N:lambda:psi,...")
    ap.add_argument("--jobs", type=int, default=1, help="solves at once (processes)")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--hold-two", action="store_true", help="stage two with phi held at stage one's (a comparison)")
    a = ap.parse_args(argv)
    top = None if a.ladder_from == "none" else float(a.ladder_from)
    if a.what == "psi":
        run(_job_one, [(a.method, a.lam, float(p), top, a.threads) for p in a.psis.split(",")], a.jobs)
    elif a.what == "one":
        run(_job_two, [(a.n, a.lam, a.method, a.psi or 0.0, top, a.refresh, a.threads, a.hold_two)])
    elif a.what == "rows":
        rows = [r.split(":") for r in a.rows.split(",")]
        run(_job_two, [(int(q[0]), float(q[1]), a.method, float(q[2]), top, a.refresh, a.threads, a.hold_two)
                       for q in rows], a.jobs)
    else:
        run(_job_two, [(a.n, a.lam, "maru", 0.0, None, a.refresh, a.threads, a.hold_two)])


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
