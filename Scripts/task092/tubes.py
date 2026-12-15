"""Task 092: 十六平源氏組's stage one (each yarn a round tube), down a ladder in lambda and then a dan at a time.

    .build/task075/venv/bin/python Scripts/task092/tubes.py first                       # the first shape's checks
    .build/task075/venv/bin/python Scripts/task092/tubes.py ladder --to 4 [--threads 3]   # window 0, 16 D down to 4 D
    .build/task075/venv/bin/python Scripts/task092/tubes.py ladder --to 16 --dans 6 --threads 4   # window 0 of 6 dans
    .build/task075/venv/bin/python Scripts/task092/tubes.py windows --lam 4 --windows 8 [--threads 3]

**Windows did not go on at 4 D** (window 1 jammed; the results): the run that carries on is `tube_repeat.py`, seeded
from the middle dan of a 6-dan window 0 here. The windows are kept as they were.

**The yarns** (the recipe book p.72: 組糸 1/16 (45 本) x 8 and 1/24 (30 本) x 8): the vertical yarns (faces 1 and 3,
青 155) are the 45-strand ones, the horizontal (faces 2 and 4, 白 169) the 30-strand ones (the book does not pair
them: read from the photo, its blue ground 0.72 of the width with thin white edges; the results say more).
A yarn's diameter goes as the square root of its strands (the instructions): D for the vertical yarns, the unit of
length here, sqrt(30 / 45) D = 0.816 D for the horizontal. **A tube is at most lambda / TUBE_LAM** (Task 082's rule,
for both kinds in proportion): stage one is in units of the vertical tube, with the contact distance of each pair
the sum of its two tubes' radii (`Mixed`).

**The ends** (both, the instructions): the best known packing of 16 equal circles in a circle (Packomania N = 16,
Task 075's table, 5 inside and 11 round them), circles of diameter D, turned so that the yarns can go from it to the
ring of the first shape without passing one another: the yarns in the stand's order round the axis, given the
packing's circles in the order of their angles, the turn and the start chosen to move them least (`packing_ends`).
The right end is the same packing with the yarns that are at those places then, turned by phi (free, Task 083).

**The first shape** (genji.py's ring): lead-in (a hand's length: the yarns go from the packing out to the ring of
sixteen places, no yarn passing another), the dans (a hand is PER_HAND planes; the two takes of a hand eased together;
the reading `inside` of Task 084: the movers go in toward the axis, the others make room outside them), lead-out.

**Window 0** is the lead-in, WINDOW dan and the lead-out, solved down the ladder from 16 D (each rung the last one's
x shortened, y and z kept; Task 082's), each rung limited to RUNG_LIMIT. **Window m >= 1** (Task 087's copy, `advance`):
dan m as the window before solved it, then dan m and the lead-out moved on a dan **with the yarns relabelled by the
dan's permutation** (the yarn at place p after the dan does what the yarn at place p did in it; genji.dan_permutation)
and turned by the screw; the gap at the seam shared out back over dan m and on over the copy (`share_gap`, the first
of SHARES whose first shape winds no pair otherwise than the procedure); the last HELD frozen planes held. A yarn
pulled straight between two ends is pulled by both all along it, so a 2-dan window 0 is far from its own copy
(1.4-1.6 D at 4 D) and the windows carry the ends away. A window is frozen only if it solved (overlap at most 1e-3
of the tube) and wound no pair otherwise than its first shape (`twist`, Task 089's).

Units: D (the vertical yarn's diameter) where not said; the problems are in units of the vertical tube.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from dataclasses import dataclass, field

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
import genji as gj  # noqa: E402


def _load(name: str, path: str):
    path = os.path.abspath(path)
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


oi = _load("overin", os.path.join(_SCRIPTS, "task084", "overin.py"))     # Task 084: through it 083, 082, 081, 078
ft, br, sv1 = oi.ft, oi.br, oi.sv1
cr = br.cr

REPO = os.path.abspath(os.path.join(_SCRIPTS, ".."))
BUILD = os.path.join(REPO, ".build", "task092")
RUNS = os.path.join(BUILD, "runs")
LOGS = os.path.join(BUILD, "logs")
PACKINGS = os.path.join(_SCRIPTS, "task075", "packings.json")

H_OVER_V = math.sqrt(30.0 / 45.0)       # the horizontal yarn's diameter, in D
PER_HAND = 8                            # planes a hand (Task 082's stage one)
HANDS = len(gj.HANDS)                   # 6 a dan
K1 = PER_HAND * HANDS                   # planes a dan
LEAD = PER_HAND                         # planes of the lead-in and of the lead-out
WINDOW = 2                              # dan
MARGIN = 0.05
TUBE_LAM = 5.75                         # a tube is at most lambda / TUBE_LAM (Task 082's)
TOP = 16.0
LADDER = (16.0, 13.0, 10.5, 8.5, 7.0, 5.75, 4.75, 4.0, 3.5, 3.0, 2.5, 2.0)
RUNG_LIMIT = 15 * 60
WINDOW_LIMIT = 15 * 60
TOLERANCE = 1e-3                        # of the tube
READING = "inside"


def tube_scale(lam: float) -> float:
    """The vertical tube's diameter, D."""
    return min(1.0, lam / TUBE_LAM)


def diameters(lam: float) -> np.ndarray:
    """(16,) each yarn's tube, D."""
    s = tube_scale(lam)
    return np.array([s if y in gj.VERTICAL else s * H_OVER_V for y in range(gj.YARNS)])


# ------------------------------------------------------------------------------------- the ends

def packing16() -> np.ndarray:
    with open(PACKINGS) as f:
        t = json.load(f)
    return np.array(t["packings"]["16"]["centres"], dtype=float)


def packing_ends(samples: int = 1440) -> tuple[np.ndarray, float, int]:
    """((16, 2) the packing's centre for the yarn at place p (circles of diameter D), the packing's turn (rad), the
    start): the circles in the order of their angles given to the places in the stand's order round the axis
    (counter-clockwise from place 15), turned and started so that the sum of squared angle changes to the ring is
    least."""
    c = packing16()
    ring_order = [int(p) for p in np.argsort(np.mod(gj.PLACE_ANGLES - gj.PLACE_ANGLES[15] + 1e-9, 2.0 * math.pi))]
    best = None
    for turn in np.linspace(0.0, 2.0 * math.pi, samples, endpoint=False):
        cc = ft.turned(c, turn)
        ang = np.arctan2(cc[:, 1], cc[:, 0])
        circ = list(np.argsort(np.mod(ang - gj.PLACE_ANGLES[15], 2.0 * math.pi)))
        for s in range(gj.YARNS):
            d = np.array([np.angle(np.exp(1j * (gj.PLACE_ANGLES[p] - ang[circ[(q + s) % gj.YARNS]])))
                          for q, p in enumerate(ring_order)])
            cost = float((d ** 2).sum())
            if best is None or cost < best[0]:
                out = np.zeros((gj.YARNS, 2))
                for q, p in enumerate(ring_order):
                    out[p] = cc[circ[(q + s) % gj.YARNS]]
                best = (cost, out, float(turn), s)
    return best[1], best[2], best[3]


# ------------------------------------------------------------------------------- the first shape

@dataclass
class Plan:
    stations: np.ndarray            # (K + 1,) x, D
    psi: np.ndarray                 # (16, K + 1) unwound
    rho: np.ndarray                 # (16, K + 1) D
    crossings: tuple                # br.PlannedCrossing, the procedure's passes (over = the mover)
    at_place_left: np.ndarray       # (16,) the yarn at place p at the left end
    at_place_right: np.ndarray      # (16,) at the right end
    r0: float
    r_m: float
    r_s: float

    def centres(self) -> np.ndarray:
        return np.stack([self.rho * np.cos(self.psi), self.rho * np.sin(self.psi)], axis=-1)


def at_place_after(dans: int) -> np.ndarray:
    """(16,) the yarn at place p after `dans` dan (genji's permutation composed)."""
    after = gj.dan_permutation()
    cur = np.arange(gj.YARNS)
    for _ in range(dans):
        cur = cur[after]
    return cur


def _meet_levels(d0: float, d1: float) -> list[int]:
    lo, hi = min(d0, d1), max(d0, d1)
    return [L for L in range(math.floor(lo / (2 * math.pi)) - 1, math.ceil(hi / (2 * math.pi)) + 2)
            if lo < 2.0 * math.pi * L < hi]


def plan(lam: float, dans: int, d0: int = 0, lead_in: bool = True, lead_out: bool = True,
         margin: float = MARGIN, reading: str = READING) -> Plan:
    """The first shape of dans dan (from dan d0 on) between the lead-in and the lead-out, x from 0, D."""
    ends, _, _ = packing_ends()
    hands = gj.ring_hands(d0 + dans)[6 * d0:]
    dy = float(diameters(lam).max())
    r0 = br.ring_radius(dy, gj.PLACE_ANGLES)
    hl = lam / HANDS
    n_in = LEAD if lead_in else 0
    n_out = LEAD if lead_out else 0
    k = n_in + K1 * dans + n_out
    t = np.arange(k + 1) * hl / PER_HAND
    psi = np.zeros((gj.YARNS, k + 1))
    rho = np.zeros((gj.YARNS, k + 1))
    left = at_place_after(d0)
    right = at_place_after(d0 + dans)
    start_angle = hands[0].start                         # unwound angles at the start of the first hand
    crossings = []
    r_m_all, r_s_all = [], []
    # lead-in: from the packing to the ring
    if lead_in:
        u = np.arange(n_in + 1) / n_in
        g = br.ease(u)
        for p in range(gj.YARNS):
            y = left[p]
            e = ends[p]
            a_end = start_angle[y]
            a_pack = a_end + np.angle(np.exp(1j * (math.atan2(e[1], e[0]) - a_end)))
            psi[y, :n_in + 1] = a_pack + (a_end - a_pack) * g
            rho[y, :n_in + 1] = np.hypot(*e) + (r0 - np.hypot(*e)) * g
    for j, rh in enumerate(hands):
        j0 = n_in + PER_HAND * j
        u = np.arange(PER_HAND + 1) / PER_HAND
        g = br.ease(u)
        bump = np.sin(math.pi * u)
        movers = list(rh.movers)
        stayers = [i for i in range(gj.YARNS) if i not in movers]
        r_in = max(br.ring_radius(dy * (1.0 + margin), rh.start[stayers]),
                   br.ring_radius(dy * (1.0 + margin), (rh.start + rh.change)[stayers]))
        paths = rh.start[movers][:, None] + rh.change[movers][:, None] * br.ease(np.linspace(0, 1, 129))[None, :]
        r_m = max([dy * (1.0 + margin) / 2.0] + [br.ring_radius(dy * (1.0 + margin), paths[:, q]) for q in range(129)])
        if reading == "inside":
            to_mover, to_other = r_m, max(r_in, r_m + dy * (1.0 + margin))
        else:
            to_mover, to_other = r_in + dy * (1.0 + margin), r_in
        r_m_all.append(to_mover)
        r_s_all.append(to_other)
        for i in range(gj.YARNS):
            psi[i, j0:j0 + PER_HAND + 1] = rh.start[i] + rh.change[i] * g
            target = to_mover if i in movers else to_other
            rho[i, j0:j0 + PER_HAND + 1] = r0 + (target - r0) * bump
        # every pair's meetings in the hand: one for each pass, none else
        passed = {(m, q) for m, ps in zip(rh.movers, rh.passed) for q in ps}
        for a in range(gj.YARNS):
            for b in range(a + 1, gj.YARNS):
                dd0 = rh.start[a] - rh.start[b]
                levels = _meet_levels(dd0, dd0 + rh.change[a] - rh.change[b])
                want = (a, b) in passed or (b, a) in passed
                if len(levels) != int(want):
                    raise AssertionError(f"hand {j}: yarns {a}, {b} meet {len(levels)} times (passed: {want})")
                if levels:
                    over, under = ((a, b) if (a, b) in passed else (b, a))
                    da = rh.start[over] - rh.start[under]
                    dc = rh.change[over] - rh.change[under]
                    level = _meet_levels(da, da + dc)[0]
                    frac = (2.0 * math.pi * level - da) / dc
                    crossings.append(br.PlannedCrossing(hand=j, cycle=(6 * d0 + j) // 6, over=over, under=under,
                                                        x=float(t[j0] + br._ease_inverse(frac) * hl), level=level))
    if lead_out:
        j0 = n_in + K1 * dans
        end_angle = hands[-1].start + hands[-1].change
        u = np.arange(n_out + 1) / n_out
        g = br.ease(u)
        for p in range(gj.YARNS):
            y = right[p]
            e = ends[p]
            a0 = end_angle[y]
            a_pack = a0 + np.angle(np.exp(1j * (math.atan2(e[1], e[0]) - a0)))
            psi[y, j0:] = a0 + (a_pack - a0) * g
            rho[y, j0:] = r0 + (np.hypot(*e) - r0) * g
    # no yarn passes another in the leads
    for sl in ([slice(0, n_in + 1)] if lead_in else []) + ([slice(k - n_out, k + 1)] if lead_out else []):
        dpsi = psi[:, None, sl] - psi[None, :, sl]
        for a in range(gj.YARNS):
            for b in range(a + 1, gj.YARNS):
                if _meet_levels(dpsi[a, b, 0], dpsi[a, b, -1]):
                    raise AssertionError(f"yarns {a}, {b} pass each other in a lead")
    crossings.sort(key=lambda c: (c.x, c.over, c.under))
    return Plan(stations=t, psi=psi, rho=rho, crossings=tuple(crossings), at_place_left=left, at_place_right=right,
                r0=r0, r_m=float(np.max(r_m_all)), r_s=float(np.max(r_s_all)))


# ---------------------------------------------------------------------------------- the problem

class Mixed(ft.FreeTurn):
    """Task 083's FreeTurn (Task 081's problem, the right end free to turn) with the first `held` planes held (Task
    087's Held) and **each pair's contact distance the sum of its two tubes' radii** (`rad`, in the problem's units):
    the pieces push a pair apart below it, and `overlaps` gives each pair's distance less (its contact distance - dia),
    so that everything that reads dia - distance (the rounds, the multipliers, the report) reads the pair's overlap."""

    def __init__(self, stations: np.ndarray, first: np.ndarray, rad: np.ndarray, held: int = 1,
                 deadline: float = math.inf, threads: int = 1) -> None:
        super().__init__(stations, first, deadline, threads)
        self.rad = np.asarray(rad, dtype=float)
        self.dia = 1.0
        self.held = held
        if held >= 2:
            keep = self.root_node != 1
            for name in ("root_f", "root_node", "root_dir", "root_at", "root_lam", "root_dir0", "root_at0",
                         "right_root"):
                setattr(self, name, getattr(self, name)[keep])

    def pair_dia(self, ij: np.ndarray) -> np.ndarray:
        return self.rad[self.seg_fil[ij[:, 0]]] + self.rad[self.seg_fil[ij[:, 1]]]

    def _piece(self, p, ij, length, mid, extra):
        if not len(ij):
            return 0.0, None
        i, j = ij[:, 0], ij[:, 1]
        reach = self.dia + (length[i] + length[j]) / 2.0 + extra + 1e-9
        gap = mid[i] - mid[j]
        ij = ij[np.einsum("ij,ij->i", gap, gap) < reach * reach]
        if not len(ij):
            return 0.0, None
        dist, v, s_, t_ = self.distances(p, ij)
        force = np.maximum(0.0, self.lam_of(ij) + self.mu * (self.pair_dia(ij) - dist))
        on = force > 0.0
        if not on.any():
            return 0.0, None
        val = float((force[on] ** 2).sum() / (2.0 * self.mu))
        fo = force[on]
        n = v[on] / np.maximum(dist[on], 1e-12)[:, None]
        so, to = s_[on], t_[on]
        ni = self.seg_node[ij[on, 0]]
        nj = self.seg_node[ij[on, 1]]
        idx = np.concatenate([ni, ni + 1, nj, nj + 1])
        coef = np.concatenate([-(1.0 - so), -so, 1.0 - to, to]) * np.tile(fo, 4)
        vec = coef[:, None] * np.tile(n, (4, 1))
        size = p.shape[0] * p.shape[1]
        return val, np.stack([np.bincount(idx, weights=vec[:, c], minlength=size) for c in range(3)], axis=1)

    def overlaps(self, p):
        ij, dist = super().overlaps(p)
        if not len(ij):
            return ij, dist
        return ij, dist + (self.dia - self.pair_dia(ij))

    def coords(self, x):
        right = self._set_turn(self.turn_of(x))
        h = self.held
        body = x[:-1].reshape(self.f, self.k - h, 2)
        a = np.empty((self.f, self.k + 1))
        z = np.empty((self.f, self.k + 1))
        a[:, :h], z[:, :h] = self.first[:, :h, 0], self.first[:, :h, 1]
        a[:, h:-1], z[:, h:-1] = body[:, :, 0], body[:, :, 1]
        a[:, -1], z[:, -1] = right[:, 0], right[:, 1]
        return a, z

    def initial(self):
        return np.append(self.first[:, self.held:-1].ravel(), 0.0)

    def fun(self, x):
        """FreeTurn.fun through this class's coords (the held planes from `first`), the held planes' gradient dropped
        (Task 087's Held.fun)."""
        val, g = super().fun(x)
        if self.held == 1:
            return val, g
        body = g[:-1].reshape(self.f, self.k - 1, 2)[:, self.held - 1:]
        return val, np.append(body.ravel(), g[-1])


def problem(lam: float, stations_d: np.ndarray, nodes_d: np.ndarray, held: int = 1, deadline: float = math.inf,
            threads: int = 1) -> tuple[Mixed, float]:
    """A Mixed problem in units of the vertical tube from stations and nodes in D: (problem, the tube in D)."""
    s = tube_scale(lam)
    rad = diameters(lam) / s / 2.0
    return Mixed(stations_d / s, nodes_d / s, rad, held, deadline, threads), s


# ------------------------------------------------------------------------------------------ a run

@dataclass
class Run:
    lam: float
    nodes: np.ndarray                # (16, planes, 2) D, x = plane * h
    frozen: int                      # planes frozen (0 .. frozen - 1 kept); window 0 not yet solved: 0
    phi: float                       # the right end's turn
    dans: int                        # dans the nodes cover (lead-in + dans + lead-out)
    windows: list = field(default_factory=list)

    @property
    def h(self) -> float:
        return self.lam / HANDS / PER_HAND

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, lam=self.lam, nodes=self.nodes, frozen=self.frozen, phi=self.phi, dans=self.dans,
                 windows=json.dumps(self.windows))


def load_run(path: str) -> Run:
    with np.load(path) as f:
        return Run(lam=float(f["lam"]), nodes=f["nodes"], frozen=int(f["frozen"]), phi=float(f["phi"]),
                   dans=int(f["dans"]), windows=json.loads(str(f["windows"])))


def rung_path(lam: float, reading: str = READING, dans: int = WINDOW) -> str:
    return os.path.join(RUNS, f"ladder_lam{lam:g}{'' if reading == READING else '_' + reading}"
                              f"{'' if dans == WINDOW else f'_d{dans}'}.npz")


def windows_path(lam: float, dans: int = WINDOW) -> str:
    return os.path.join(RUNS, f"windows_lam{lam:g}{'' if dans == WINDOW else f'_d{dans}'}.npz")


def logger(name: str):
    os.makedirs(LOGS, exist_ok=True)
    f = open(os.path.join(LOGS, name), "a")

    def log(line: str) -> None:
        f.write(line + "\n")
        f.flush()
        print(line, flush=True)
    return log, f


def twist(a: np.ndarray, b: np.ndarray) -> tuple[float, int]:
    """Task 089's twist: (largest |difference| of the pairs' windings, closed at both ends the short way; pairs off by
    half a turn or more)."""
    d = br.windings(a) - br.windings(b)
    for j, sign in ((0, 1.0), (-1, -1.0)):
        ra = a[None, :, j] - a[:, None, j]
        rb = b[None, :, j] - b[:, None, j]
        d = d + sign * np.angle(np.exp(1j * (np.arctan2(ra[..., 1], ra[..., 0])
                                              - np.arctan2(rb[..., 1], rb[..., 0])))) / (2.0 * math.pi)
    np.fill_diagonal(d, 0.0)
    return float(np.abs(d).max()), int(np.count_nonzero(np.triu(np.abs(d) > 0.5)))


def solve_rung(lam: float, first_d: np.ndarray, log, threads: int, held: int = 1, deadline: float | None = None):
    """(solved nodes D, phi delta, rounds, pens, history, seconds)."""
    clock = time.perf_counter()
    t = np.arange(first_d.shape[1]) * lam / HANDS / PER_HAND
    prob, s = problem(lam, t, first_d, held, deadline or clock + RUNG_LIMIT, threads)
    x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
    solved = prob.positions(x)[:, :, 1:] * s
    return solved, prob.turn_of(x), rounds, pens, history, time.perf_counter() - clock


def ladder(to: float, threads: int, reading: str = READING, dans: int = WINDOW) -> None:
    """Window 0 (lead-in, WINDOW dan, lead-out) down the ladder from 16 D to `to`, each rung kept. The reading other
    than READING is for the check of the book's 特徴 only (no windows)."""
    log, f = logger("ladder.log" if reading == READING and dans == WINDOW else
                    f"ladder{'' if reading == READING else '_' + reading}{'' if dans == WINDOW else f'_d{dans}'}.log")
    rungs = [q for q in LADDER if q >= to - 1e-9]
    prev = None
    phi = 0.0
    for q in rungs:
        path = rung_path(q, reading, dans)
        if os.path.exists(path):
            r = load_run(path)
            prev, phi = r, r.phi
            log(f"rung {q:g} D: kept ({path})")
            continue
        if prev is None:
            pl = plan(q, dans, reading=reading)
            first = pl.centres()
        else:
            first = prev.nodes.copy()          # x shortened: the same planes, y and z kept
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} rung {q:g} D (tube {tube_scale(q):.3f} D, pid {os.getpid()}, "
            f"{threads} threads)")
        try:
            solved, delta, rounds, pens, history, secs = solve_rung(q, first, log, threads)
        except sv1.OutOfTime:
            log(f"rung {q:g} D: out of time ({RUNG_LIMIT} s)")
            break
        if pens[-1] > TOLERANCE:
            log(f"rung {q:g} D: jammed, overlap {pens[-1]:.2e} of the tube")
            np.savez(path.replace(".npz", "_jammed.npz"), nodes=solved)
            break
        tw = twist(solved, first)
        log(f"rung {q:g} D: overlap {pens[-1]:.1e} of the tube, {rounds} rounds, {secs:.0f} s, phi {math.degrees(phi + delta):+.2f} deg, "
            f"pairs wound otherwise than the first shape: {tw[1]} ({tw[0]:.2f})")
        if tw[1]:
            log(f"rung {q:g} D: a tube went through another; stopped")
            break
        prev = Run(lam=q, nodes=solved, frozen=0, phi=phi + delta, dans=dans,
                   windows=[dict(seconds=secs, rounds=rounds, overlap=pens[-1], total=history[-1], phi=math.degrees(phi + delta))])
        phi = prev.phi
        prev.save(path)
    f.close()


# ------------------------------------------------------------------------------------- windows

def held_planes(lam: float) -> int:
    h = lam / HANDS / PER_HAND
    return max(2, int(math.ceil(tube_scale(lam) / h - 1e-9)) + 1)


def right_end(at_place: np.ndarray, phi: float) -> np.ndarray:
    ends, _, _ = packing_ends()
    out = np.zeros((gj.YARNS, 2))
    for p in range(gj.YARNS):
        out[at_place[p]] = ends[p]
    return ft.turned(out, phi)


def start_windows(lam: float) -> Run:
    r = load_run(rung_path(lam))
    return Run(lam=lam, nodes=r.nodes.copy(), frozen=LEAD + K1 + 1, phi=r.phi, dans=WINDOW, windows=list(r.windows))


SHARES = (("polar", 0.5), ("straight", 0.5), ("polar", 0.25), ("straight", 0.75), ("polar", 0.75), ("straight", 0.25))


def share_gap(dan_m: np.ndarray, moved: np.ndarray, kind: str, back: float) -> tuple[np.ndarray, np.ndarray]:
    """The gap between dan m's last plane and the moved copy's first, shared out: `back` of it over dan m (none at
    its first plane, all at its last) and the rest over the copy's first dan (all at its first plane, none at its
    last), straight across (y, z) or about the axis (the angle and the distance from it; Task 087's polar)."""
    k = dan_m.shape[1] - 1
    w_back = np.arange(k + 1) / k * back
    w_fwd = np.zeros(moved.shape[1])
    w_fwd[:k + 1] = (1.0 - np.arange(k + 1) / k) * (1.0 - back)
    end, begin = dan_m[:, -1], moved[:, 0]
    if kind == "straight":
        gap = end - begin
        return dan_m - w_back[None, :, None] * gap[:, None, :], moved + w_fwd[None, :, None] * gap[:, None, :]
    d_psi = np.angle(np.exp(1j * (np.arctan2(end[:, 1], end[:, 0]) - np.arctan2(begin[:, 1], begin[:, 0]))))
    d_rho = np.linalg.norm(end, axis=1) - np.linalg.norm(begin, axis=1)

    def polar(x, dp, dr, w):
        psi = np.unwrap(np.arctan2(x[..., 1], x[..., 0]), axis=1) + w[None, :] * dp[:, None]
        rho = np.linalg.norm(x, axis=-1) + w[None, :] * dr[:, None]
        return np.stack([rho * np.cos(psi), rho * np.sin(psi)], axis=-1)
    a = polar(dan_m, -d_psi, -d_rho, w_back)
    a[:, 0] = dan_m[:, 0]
    b = polar(moved, d_psi, d_rho, w_fwd)
    b[:, k + 1:] = moved[:, k + 1:]
    return a, b


def advance(r: Run, log, threads: int) -> None:
    """One more window: dans m, m + 1 (m = the dans frozen) and the lead-out; freeze dan m."""
    m = (r.frozen - 1 - LEAD) // K1                       # dans frozen
    hp = held_planes(r.lam)
    g0 = LEAD + K1 * m - (hp - 1)                          # first plane of the problem
    j_frozen = LEAD + K1 * m                               # the last frozen plane
    # Task 087's copy, for every window: dan m as the window before solved it (its first plane frozen), then dan m
    # and the lead-out moved on a dan, the yarns relabelled (the yarn at place p after dan m + 1 does what the yarn at
    # place p after dan m did) and turned by the screw that takes its first plane best onto dan m's last. The gap
    # left there is shared out, part back over dan m and part on over the copied dan (`share_gap`): put all on one
    # side, the 4 D window 1 takes 5 pairs through one another (`first`'s check).
    dan_m = r.nodes[:, j_frozen:LEAD + K1 * (m + 1) + 1]
    src = r.nodes[:, j_frozen:LEAD + K1 * (m + 1) + LEAD + 1]
    moved = np.zeros_like(src)
    moved[at_place_after(m + 1)] = src[at_place_after(m)]
    screw, fit = ft.end_turn(moved[:, 0], dan_m[:, -1])
    moved = ft.turned(moved, screw)
    gap = dan_m[:, -1] - moved[:, 0]
    phi0 = r.phi + screw
    right = right_end(at_place_after(m + 2), phi0)
    if np.abs(moved[:, -1] - right).max() > 1e-6:
        raise RuntimeError(f"the first shape's right end is off the packing ({np.abs(moved[:, -1] - right).max():.1e} D)")
    pl = plan(r.lam, m + 2)
    tried = []
    for kind, back in SHARES:
        a_, b_ = share_gap(dan_m, moved, kind, back)
        first = np.concatenate([r.nodes[:, g0:j_frozen], a_, b_[:, 1:]], axis=1)
        first[:, -1] = right
        t_first = twist(np.concatenate([r.nodes[:, :g0], first], axis=1), pl.centres())
        tried.append(f"{kind} {back:g}: {t_first[1]}")
        if not t_first[1]:
            break
    log(f"  window {m}: planes {g0}-{g0 + first.shape[1] - 1} ({hp} held), screw {math.degrees(screw):+.3f} deg, the copy "
        f"{fit:.3f} D off dan {m}'s last plane; gap shared (back share: pairs wound otherwise than the procedure) "
        + ", ".join(tried))
    if t_first[1]:
        raise RuntimeError(f"window {m}: the first shape winds {t_first[1]} pairs otherwise than the procedure")
    clock = time.perf_counter()
    solved, delta, rounds, pens, history, secs = solve_rung(r.lam, first, log, threads, held=hp,
                                                            deadline=clock + WINDOW_LIMIT)
    if pens[-1] > TOLERANCE:
        raise br.Jammed(f"window {m}: overlap {pens[-1]:.2e} of the tube left")
    tw = twist(solved, first)
    if tw[1]:
        raise RuntimeError(f"window {m}: the solve wound {tw[1]} pairs otherwise")
    if np.abs(solved[:, :hp] - first[:, :hp]).max() > 1e-9:
        raise RuntimeError("a held plane moved")
    need = g0 + solved.shape[1]
    if r.nodes.shape[1] < need:
        r.nodes = np.concatenate([r.nodes, np.full((gj.YARNS, need - r.nodes.shape[1], 2), np.nan)], axis=1)
    r.nodes[:, j_frozen + 1:need] = solved[:, hp:]
    r.phi = phi0 + delta
    r.frozen = LEAD + K1 * (m + 1) + 1
    r.dans = m + 2
    r.windows.append(dict(seconds=secs, rounds=rounds, overlap=pens[-1], total=history[-1], phi=math.degrees(r.phi),
                          screw=math.degrees(screw), fit=fit, gap=float(np.linalg.norm(gap, axis=1).max())))
    log(f"  window {m}: overlap {pens[-1]:.1e} of the tube, {rounds} rounds, {secs:.0f} s, phi {math.degrees(r.phi):+.2f} deg")


def dan_start(d: int) -> int:
    return LEAD + K1 * d


def insert(r: Run, log, threads: int) -> None:
    """One more window on a run of more than WINDOW dans: a copy of the most settled unfrozen dan c (not the last,
    which runs out to the lead-out) put in after it, the yarns relabelled and turned by the screw that takes its first
    plane best onto dan c's last; the dans after c and the lead-out moved on a dan the same way, so they follow the
    copy without a gap. The one gap, at dan c's last plane, shared out as `advance` does. The window is every dan
    from the first unfrozen one to the lead-out; dan m (the first unfrozen) is frozen after it."""
    m = (r.frozen - 1 - LEAD) // K1
    hp = held_planes(r.lam)
    g0 = dan_start(m) - (hp - 1)
    after = gj.dan_permutation()
    best = None
    for c in range(m, r.dans - 1):
        a, b = r.nodes[:, dan_start(c)], r.nodes[:, dan_start(c + 1)]
        moved0 = np.zeros_like(a)
        moved0[after] = a
        screw, fit = ft.end_turn(moved0, b)
        if best is None or fit < best[2]:
            best = (c, screw, fit)
    c, screw, fit = best
    src = r.nodes[:, dan_start(c):]
    moved = np.zeros_like(src)
    moved[after] = src
    moved = ft.turned(moved, screw)
    dan_c = r.nodes[:, dan_start(c):dan_start(c + 1) + 1]
    phi0 = r.phi + screw
    right = right_end(at_place_after(r.dans + 1), phi0)
    if np.abs(moved[:, -1] - right).max() > 1e-6:
        raise RuntimeError(f"the first shape's right end is off the packing ({np.abs(moved[:, -1] - right).max():.1e} D)")
    pl = plan(r.lam, r.dans + 1)
    tried = []
    for kind, back in SHARES:
        a_, b_ = share_gap(dan_c, moved, kind, back)
        first = np.concatenate([r.nodes[:, g0:dan_start(c)], a_, b_[:, 1:]], axis=1)
        first[:, -1] = right
        t_first = twist(np.concatenate([r.nodes[:, :g0], first], axis=1), pl.centres())
        tried.append(f"{kind} {back:g}: {t_first[1]}")
        if not t_first[1]:
            break
    log(f"  window {m}: dans {m}-{r.dans} (the copy of dan {c} put in after it), planes {g0}-{g0 + first.shape[1] - 1} "
        f"({hp} held), screw {math.degrees(screw):+.3f} deg, gap {fit:.3f} D; gap shared (back share: pairs wound "
        "otherwise than the procedure) " + ", ".join(tried))
    if t_first[1]:
        raise RuntimeError(f"window {m}: the first shape winds {t_first[1]} pairs otherwise than the procedure")
    clock = time.perf_counter()
    solved, delta, rounds, pens, history, secs = solve_rung(r.lam, first, log, threads, held=hp,
                                                            deadline=clock + WINDOW_LIMIT)
    if pens[-1] > TOLERANCE:
        raise br.Jammed(f"window {m}: overlap {pens[-1]:.2e} of the tube left")
    tw = twist(solved, first)
    if tw[1]:
        raise RuntimeError(f"window {m}: the solve wound {tw[1]} pairs otherwise")
    if np.abs(solved[:, :hp] - first[:, :hp]).max() > 1e-9:
        raise RuntimeError("a held plane moved")
    r.nodes = np.concatenate([r.nodes[:, :g0], solved], axis=1)
    r.phi = phi0 + delta
    r.frozen = dan_start(m + 1) + 1
    r.dans += 1
    r.windows.append(dict(seconds=secs, rounds=rounds, overlap=pens[-1], total=history[-1], phi=math.degrees(r.phi),
                          screw=math.degrees(screw), fit=fit, copied=c))
    log(f"  window {m}: overlap {pens[-1]:.1e} of the tube, {rounds} rounds, {secs:.0f} s, phi {math.degrees(r.phi):+.2f} deg")


def windows(lam: float, count: int, threads: int, dans: int = WINDOW) -> None:
    """count: the dans frozen to reach. A run of WINDOW dans goes on by `advance`, a longer one by `insert`."""
    log, f = logger(f"windows_lam{lam:g}{'' if dans == WINDOW else f'_d{dans}'}.log")
    path = windows_path(lam, dans)
    if os.path.exists(path):
        r = load_run(path)
    else:
        r0 = load_run(rung_path(lam, READING, dans))
        r = Run(lam=lam, nodes=r0.nodes.copy(), frozen=dan_start(1) + 1, phi=r0.phi, dans=dans, windows=list(r0.windows))
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} windows at {lam:g} D from {dans} dans (pid {os.getpid()}, "
        f"{threads} threads), {(r.frozen - 1 - LEAD) // K1} dans frozen")
    while (r.frozen - 1 - LEAD) // K1 < count:
        try:
            (advance if dans == WINDOW else insert)(r, log, threads)
        except (sv1.OutOfTime, br.Jammed, RuntimeError) as e:
            log(f"  stopped: {type(e).__name__}: {e}")
            break
        r.save(path)
    f.close()


# ------------------------------------------------------------------------------------------ main

def check_first(lam: float = 16.0) -> None:
    ends, turn, s = packing_ends()
    print(f"packing: turned {math.degrees(turn):.2f} deg, start {s}; inside (r < 1.2 D): "
          + " ".join(gj.name(p) for p in range(gj.YARNS) if np.hypot(*ends[p]) < 1.2))
    for p in range(gj.YARNS):
        print(f"  {gj.name(p)}: ring {math.degrees(gj.PLACE_ANGLES[p]):7.2f} deg, packing "
              f"{math.degrees(math.atan2(ends[p][1], ends[p][0])):7.2f} deg at {np.hypot(*ends[p]):.3f} D")
    pl = plan(lam, WINDOW)
    print(f"first shape {lam:g} D, {WINDOW} dan: {pl.stations.size} planes, r0 {pl.r0:.3f} D, movers in to {pl.r_m:.3f} D, "
          f"the others out to {pl.r_s:.3f} D, {len(pl.crossings)} crossings")
    c = pl.centres()
    prob, sc = problem(lam, pl.stations, c)
    p3 = prob.positions(prob.initial())
    ij, dist = prob.overlaps(p3)
    print(f"  deepest overlap in the first shape {max(0.0, (1.0 - dist).max()) if len(dist) else 0.0:.3f} of the tube; "
          f"pairs overlapping {int(np.sum(dist < 1.0))}")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("first", "ladder", "windows"))
    ap.add_argument("--to", type=float, default=4.0)
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--windows", type=int, default=8)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--reading", choices=("inside", "outside"), default=READING)
    ap.add_argument("--dans", type=int, default=WINDOW)
    a = ap.parse_args(argv)
    if a.what == "first":
        check_first()
    elif a.what == "ladder":
        ladder(a.to, a.threads, a.reading, a.dans)
    else:
        windows(a.lam, a.windows, a.threads, a.dans)


if __name__ == "__main__":
    main(sys.argv[1:])
