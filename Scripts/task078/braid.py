"""Task 078: a braid built up from silks: the procedure gives the first shape, the least sum
of filament lengths gives the rest.

    python3 Scripts/task078/braid.py                         # one solve: N = 10, untwisted, lambda = 2 D
    python3 Scripts/task078/braid.py --kind two-ply          # the same with two-ply yarns
    python3 Scripts/task078/braid.py table --jobs 6          # the results table (kept in .build/task078/cache)

The four stages are in strands.py. Nothing here asks what kind of yarn it braids: a yarn is
only its number of silks, the circle round its end and its section in its own frame.

**The ends.** At x = -L/2 and x = +L/2 the k yarns' circles (diameter D_y, the circle round
a yarn's end) sit in a ring, each touching its neighbours (for four yarns the square
packing of four circles, outer diameter (1 + sqrt 2) D_y), yarn i in slot i. Inside each
circle the yarn's own section (strands.py), in the yarn's frame (e_r, e_t).

**The first shape follows the procedure** (the only thing that decides which yarn lies over
which), with each yarn one round tube. Each hand has the length lambda / (hands per cycle).
Within a hand, at progress u from 0 to 1, every moving yarn turns about the axis by its
sweep times g(u) and goes out to R_out and back (R0 + (R_out - R0) sin(pi u)); every yarn
that stays goes in toward the axis and back (R0 - (R0 - R_in) sin(pi u)) and keeps its
angle. g(u) = u - sin(2 pi u)/(2 pi) starts and stops with no turning, so the yarns leave
and reach the ring of the ends before they turn. R_in lets the staying yarns touch each
other at the axis, R_out = R_in + D_y, so a moving yarn passes over a staying one with a
spare gap of MARGIN D_y.

**Two stages, both Task 076/077's solve** (the sum of all centre-line lengths, least, with no
two capsules of different chains overlapping: an augmented Lagrangian with L-BFGS-B, near
pairs from a KD tree, the held-end conditions; the nodes stay on the planes x = t_k; no
time, speed, mass, weight or gravity; each chain's two ends are its own, Task 077 note 10).

1. The yarns, each one round tube of diameter min(D_y, 0.9 lambda / 2), from the procedure's
   first shape. (The procedure's shape turns a moving yarn half way round at R_out within
   lambda / 2, so it leans 80 deg or more; laid out as silks it puts the silks of one yarn
   0.1 d_f apart square to their lean, and the silk solve from there did not get out of it
   in 10 minutes at N = 3. As tubes it solves in a minute or two.)
2. The silks: each yarn's section swept along its path from stage one, square to the path,
   and cut by every node plane (an oblique cut), in its own frame (e_r out from the
   braid's axis, e_t = path x e_r) so that it does not turn there: a thread laid face up on
   the stand keeps that face outward in the braid. A two-ply yarn's pair turns with its
   twist on top. Then the silk solve.

Nothing passes through anything in either stage (checked with the windings of every pair of
centre lines), so which yarn lies over which is the procedure's.

Units: d_f = 1. Axes as in strands.py: x along the braid toward the braiding point, y east,
z north; seen from above (from +x), counter-clockwise is positive.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import strands as st  # noqa: E402

sys.path.append(os.path.join(_HERE, "..", "task076"))   # after this folder: all have a view.py
import crossing as cr  # noqa: E402

b075 = st.b075
TABLE_N = 10                    # silks in each yarn in the table
TUBE_SPARE = 0.9                # stage one's tube: at most this x lambda / 2 (lambda / 2 itself jammed at 1.5 D)
PER_HAND_YARNS = 24             # stage one: node planes in each hand (a half turn: 7.5 deg a plane;
                                # at 12 the tubes kinked up to 48 deg at one node, which folded a yarn swept along them)
PER_HAND = 6                    # stage two: node planes in each hand, at least (and L / s at least)
YARN_ROUNDS = 30                # stage one: rounds of the augmented Lagrangian, at most
MARGIN = 0.05                   # spare gap, in D_y, where the first shape passes a yarn over another
PENETRATION_TARGET = cr.PENETRATION_TARGET
REPO = os.path.abspath(os.path.join(_HERE, "..", ".."))
CACHE = os.path.join(REPO, ".build", "task078", "cache")
X = np.array([1.0, 0.0, 0.0])


# ----------------------------------------------------------------- the procedure

@dataclass(frozen=True)
class PlannedCrossing:
    """Where the procedure passes one yarn over another."""
    hand: int                       # 0, 1, ... along x
    cycle: int
    over: int                       # the moving yarn
    under: int                      # the yarn that stays
    x: float                        # where it happens in the first shape (d_f)
    level: int                      # psi_over - psi_under = 2 pi level there


@dataclass(frozen=True)
class Plan:
    """The first shape's yarn centres, from the procedure, at every node plane."""
    stations: np.ndarray            # (K + 1,): x of each node plane
    psi: np.ndarray                 # (k, K + 1): each yarn centre's angle about x, unwound
    rho: np.ndarray                 # (k, K + 1): its distance from the axis
    moving: np.ndarray              # (k, K + 1) bool: the yarn is moving in this hand
    crossings: tuple[PlannedCrossing, ...]
    slots_at_end: tuple[int, ...]   # where each yarn is at x = +L/2
    r0: float
    r_in: float
    r_out: float
    hand_length: float


def stations_of(braid: st.Braid, per_hand: int) -> np.ndarray:
    """Node planes from -L/2 to +L/2: the whole number nearest L / s, but at least per_hand
    in every hand, and a whole number in every hand (the hands start and end on planes)."""
    hands = len(braid.method.hands) * braid.cycles
    k = max(round(braid.length / braid.silk.spacing), per_hand * hands)
    k = hands * math.ceil(k / hands)
    return np.linspace(-braid.length / 2.0, braid.length / 2.0, k + 1)


def ring_radius(diameter: float, angles) -> float:
    """The least radius at which circles of this diameter at these angles do not overlap."""
    a = np.sort(np.mod(np.asarray(angles, dtype=float), 2.0 * math.pi))
    if len(a) < 2:
        return 0.0
    gaps = np.diff(np.concatenate([a, [a[0] + 2.0 * math.pi]]))
    return float(diameter / (2.0 * np.sin(np.minimum(gaps, math.pi) / 2.0)).max())


def ease(u):
    """0 to 1, with no slope at either end."""
    return u - np.sin(2.0 * math.pi * u) / (2.0 * math.pi)


def plan(braid: st.Braid, stations: np.ndarray | None = None, margin: float = MARGIN,
         width: float | None = None) -> Plan:
    """The procedure's first shape. The ends' ring is set by the yarns' circles; how far in
    and out the yarns go within a hand by width (default the yarns' circles)."""
    m = braid.method
    t = stations_of(braid, PER_HAND_YARNS) if stations is None else stations
    hands = len(m.hands) * braid.cycles
    h_len = braid.length / hands
    r0 = ring_radius(max(y.diameter for y in braid.yarns), m.slots)
    dy = max(y.diameter for y in braid.yarns) if width is None else width
    k = m.yarns
    psi = np.zeros((k, len(t)))
    rho = np.zeros((k, len(t)))
    moving = np.zeros((k, len(t)), dtype=bool)
    slot = list(range(k))
    angle = [m.slots[i] for i in range(k)]
    crossings = []
    r_in = r_out = r0
    for j in range(hands):
        moves = {mv.start: mv for mv in m.hands[j % len(m.hands)]}
        movers = [i for i in range(k) if slot[i] in moves]
        stayers = [i for i in range(k) if slot[i] not in moves]
        hin = max(ring_radius(dy * (1.0 + margin), [m.slots[slot[i]] for i in stayers]),
                  dy * (1.0 + margin) / 2.0) if stayers else 0.0
        hout = hin + dy * (1.0 + margin)
        r_in, r_out = (hin, hout) if j == 0 else (max(r_in, hin), max(r_out, hout))
        x0 = -braid.length / 2.0 + j * h_len
        last = j == hands - 1
        sel = (t >= x0 - 1e-9) & ((t <= x0 + h_len + 1e-9) if last else (t < x0 + h_len - 1e-9))
        u = np.clip((t[sel] - x0) / h_len, 0.0, 1.0)
        bump = np.sin(math.pi * u)
        for i in range(k):
            if i in movers:
                sweep = m.sweep(moves[slot[i]])
                psi[i, sel] = angle[i] + sweep * ease(u)
                rho[i, sel] = r0 + (hout - r0) * bump
                moving[i, sel] = True
            else:
                psi[i, sel] = angle[i]
                rho[i, sel] = r0 - (r0 - hin) * bump
        for i in movers:
            sweep = m.sweep(moves[slot[i]])
            for s in stayers:
                # the stayer's angle, reached on the way? (the yarn passes over it)
                d = (angle[s] - angle[i]) * np.sign(sweep)
                d = d % (2.0 * math.pi)
                if 1e-9 < d < abs(sweep) - 1e-9:
                    frac = d / abs(sweep)
                    uu = _ease_inverse(frac)
                    reach = angle[i] + math.copysign(d, sweep)
                    level = round((reach - angle[s]) / (2.0 * math.pi))
                    crossings.append(PlannedCrossing(hand=j, cycle=j // len(m.hands), over=i,
                                                     under=s, x=x0 + uu * h_len, level=level))
        for i in movers:
            mv = moves[slot[i]]
            angle[i] += m.sweep(mv)
            slot[i] = mv.end
    return Plan(stations=t, psi=psi, rho=rho, moving=moving, crossings=tuple(crossings),
                slots_at_end=tuple(slot), r0=r0, r_in=r_in, r_out=r_out, hand_length=h_len)


def _ease_inverse(v: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if ease(mid) < v:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def plan_centres(pl: Plan) -> np.ndarray:
    """(k, K + 1, 2): the yarn centres of the first shape, (y, z) at every node plane."""
    return np.stack([pl.rho * np.cos(pl.psi), pl.rho * np.sin(pl.psi)], axis=-1)


# -------------------------------------------------------------------- the problem

class _Problem(cr._Problem):
    """Task 076's minimisation (objective, near pairs, rounds) for any filaments along x,
    each held at its own two ends (left and right separately), starting from a given
    shape. Sets what 076's methods use; does not call 076's __init__."""

    def __init__(self, stations: np.ndarray, first: np.ndarray) -> None:
        self.setup = None
        self.t = stations
        self.k = k = len(stations) - 1
        self.f = f = len(first)
        self.n = f
        self.u = np.tile(X, (f, 1))
        self.v = np.tile(np.array([0.0, 1.0, 0.0]), (f, 1))
        self.thread_of = np.zeros(f, dtype=int)
        self.w = np.ones(f)
        self.first = first
        self.ends = (first[:, 0].copy(), first[:, -1].copy())
        self.end_a, self.end_z = self.ends[0][:, 0], self.ends[0][:, 1]
        self.axial = self.t[None, :, None] * self.u[:, None, :]
        self.seg_fil = np.repeat(np.arange(f), k)
        self.seg_node = (np.arange(f)[:, None] * (k + 1) + np.arange(k)[None, :]).ravel()
        self.lam_keys = np.zeros(0, dtype=np.int64)
        self.lam_vals = np.zeros(0)
        self._held_ends()
        self._verlet = None
        self.mu = cr.MU_START
        self.evaluations = 0
        self.dia = 1.0                  # the contact distance: d_f, or less while the silks grow (solve)

    def _held_ends(self) -> None:
        """Task 076's linear conditions at the held ends (crossing._Problem._roots), each
        with its own end point (Task 077's _TwistProblem._held_ends)."""
        f, node, direction, at = [], [], [], []
        if self.k >= 2:
            for e, free in ((self.ends[0], 1), (self.ends[1], self.k - 1)):
                dist = np.linalg.norm(e[:, None] - e[None], axis=-1)
                ii, jj = np.nonzero((dist <= 1.0 + b075.CONTACT_TOLERANCE) & ~np.eye(self.f, dtype=bool))
                for i, j in zip(ii, jj):
                    f.append(i)
                    node.append(free)
                    direction.append((e[i] - e[j]) / dist[i, j])
                    at.append(e[i])
        self.root_f = np.array(f, dtype=int)
        self.root_node = np.array(node, dtype=int)
        self.root_dir = np.array(direction, dtype=float).reshape(-1, 2)
        self.root_at = np.array(at, dtype=float).reshape(-1, 2)
        self.root_lam = np.zeros(len(f))

    def root_values(self, a: np.ndarray, z: np.ndarray) -> np.ndarray:
        fi, nd = self.root_f, self.root_node
        return (self.root_dir[:, 0] * (a[fi, nd] - self.root_at[:, 0])
                + self.root_dir[:, 1] * (z[fi, nd] - self.root_at[:, 1]))

    def coords(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        x = x.reshape(self.f, self.k - 1, 2)
        a = np.empty((self.f, self.k + 1))
        z = np.empty((self.f, self.k + 1))
        a[:, 0], z[:, 0] = self.ends[0][:, 0], self.ends[0][:, 1]
        a[:, -1], z[:, -1] = self.ends[1][:, 0], self.ends[1][:, 1]
        a[:, 1:-1] = x[:, :, 0]
        z[:, 1:-1] = x[:, :, 1]
        return a, z

    def initial(self) -> np.ndarray:
        return self.first[:, 1:-1].ravel().copy()

    # Near pairs. Task 076 keeps every pair whose midpoints are closer than d_f + the
    # longest segment of all; in a braid a yarn leaning 70-80 deg at mid-hand makes a few
    # segments 4-5 d_f long while the median is 0.5 d_f, and that one length then sets the
    # reach of every pair (N = 3 at the first shape: 67 697 pairs to measure, against 4 965
    # within d_f + half of each of the two segments). Here each pair's reach is its own:
    # two segments closer than d_f + extra have midpoints at most d_f + extra + half of
    # each segment apart, so the same pairs are found and the objective is the same.

    def pairs(self, p: np.ndarray, extra: float = 0.0, margin: float = 0.0) -> np.ndarray:
        p0 = p[:, :-1].reshape(-1, 3)
        p1 = p[:, 1:].reshape(-1, 3)
        length = np.linalg.norm(p1 - p0, axis=1)
        mid = (p0 + p1) / 2.0
        ij = cKDTree(mid).query_pairs(self.dia + length.max() + extra + margin + 1e-9, output_type="ndarray")
        if len(ij) == 0:
            return np.zeros((0, 2), dtype=int)
        i, j = ij[:, 0], ij[:, 1]
        reach = self.dia + (length[i] + length[j]) / 2.0 + extra + margin + 1e-9
        gap = mid[i] - mid[j]
        keep = (self.seg_fil[i] != self.seg_fil[j]) & (np.einsum("ij,ij->i", gap, gap) < reach * reach)
        return ij[keep]

    def near_pairs(self, p: np.ndarray, extra: float) -> np.ndarray:
        """pairs(p, extra) from a list made with a margin (a Verlet list, as Task 076's), made
        again when a node has moved more than a quarter of the margin, or a segment has
        grown by more than half of it, since it was made."""
        length = np.linalg.norm(np.diff(p, axis=1), axis=2).ravel()
        mid = (p[:, :-1] + p[:, 1:]).reshape(-1, 3) / 2.0
        c = self._verlet
        if (c is None or extra > c["extra"]
                or np.abs(p - c["p"]).max() > cr.VERLET_MARGIN / 4.0
                or (length - c["length"]).max() > cr.VERLET_MARGIN / 2.0):
            ij = self.pairs(p, extra, cr.VERLET_MARGIN)
            c = self._verlet = dict(p=p.copy(), ij=ij, extra=extra, length=length)
        ij = c["ij"]
        if not len(ij):
            return ij
        i, j = ij[:, 0], ij[:, 1]
        reach = self.dia + (length[i] + length[j]) / 2.0 + extra + 1e-9
        gap = mid[i] - mid[j]
        return ij[np.einsum("ij,ij->i", gap, gap) < reach * reach]

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        """Task 076's objective (crossing._Problem.fun) with the contact distance self.dia
        in place of d_f = 1."""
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
        ij = self.near_pairs(p, lam_max / self.mu)
        if len(ij):
            dist, v, s_, t_ = self.distances(p, ij)
            force = np.maximum(0.0, self.lam_of(ij) + self.mu * (self.dia - dist))
            on = force > 0.0
            if on.any():
                val += float((force[on] ** 2).sum() / (2.0 * self.mu))
                fo = force[on]
                n = v[on] / np.maximum(dist[on], 1e-12)[:, None]
                so, to = s_[on], t_[on]
                ni = self.seg_node[ij[on, 0]]
                nj = self.seg_node[ij[on, 1]]
                flat = g.reshape(-1, 3)
                size = len(flat)
                for idx, coef in ((ni, -(1.0 - so)), (ni + 1, -so), (nj, 1.0 - to), (nj + 1, to)):
                    vec = (fo * coef)[:, None] * n
                    for c in range(3):
                        flat[:, c] += np.bincount(idx, weights=vec[:, c], minlength=size)
        ga = np.einsum("fkc,fc->fk", g, self.v)
        gz = g[:, :, 2].copy()
        if len(self.root_f):
            push = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            if push.any():
                val += float((push ** 2).sum() / (2.0 * self.mu))
                np.add.at(ga, (self.root_f, self.root_node), -push * self.root_dir[:, 0])
                np.add.at(gz, (self.root_f, self.root_node), -push * self.root_dir[:, 1])
        return val, np.stack([ga[:, 1:-1], gz[:, 1:-1]], axis=2).ravel()

    def solve(self, x0: np.ndarray, max_rounds: int = 30, target: float = PENETRATION_TARGET,
              settle: float = cr.SETTLED, growth: float = 4.0, mu_max: float = 2e5,
              log=None, maxiter: int = 4000, give_up: float = math.inf):
        """Task 076's rounds (crossing._Problem.solve), the same multipliers, stiffening and
        stopping, with a line per round to `log` (a callable) when it is given; and it stops
        once GROW_ROUNDS rounds have left an overlap above give_up (see Jammed)."""
        from scipy.optimize import minimize
        x = x0.copy()
        rounds = iters = 0
        history, pens = [], []
        prev_pen = math.inf
        clock = time.perf_counter()
        for rounds in range(1, max_rounds + 1):
            res = minimize(self.fun, x, jac=True, method="L-BFGS-B",
                           options=dict(maxiter=maxiter, maxcor=30, ftol=1e-13, gtol=1e-7))
            x = res.x
            iters += int(res.nit)
            p = self.positions(x)
            ij, dist = self.overlaps(p)
            pen = float(max(0.0, (self.dia - dist).max())) if len(dist) else 0.0
            total = float(self.lengths(p).sum())
            history.append(total)
            pens.append(pen)
            if log is not None:
                grow = f"silks {self.dia:.3f} d_f, " if self.dia < 1.0 else ""
                log(f"    round {rounds}: {grow}mu {self.mu:g}, {res.nit} iterations, sum {total:.3f}, "
                    f"overlap {pen:.2e}, {time.perf_counter() - clock:.0f} s")
            if len(self.root_f):
                a_, z_ = self.coords(x)
                self.root_lam = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            if len(ij):
                lam = np.maximum(0.0, self.lam_of(ij) + self.mu * (self.dia - dist))
                key = self.key(ij)
                on = lam > 0.0
                order = np.argsort(key[on])
                self.lam_keys, self.lam_vals = key[on][order], lam[on][order]
            else:
                self.lam_keys, self.lam_vals = np.zeros(0, dtype=np.int64), np.zeros(0)
            settled = len(history) >= 2 and abs(history[-1] - history[-2]) <= settle * total
            if pen <= target / 2.0 and settled:
                break
            if rounds >= GROW_ROUNDS and pen > give_up:
                break
            if pen > target / 2.0 and pen > 0.25 * prev_pen and self.mu < mu_max:
                self.mu = min(mu_max, self.mu * growth)
            prev_pen = pen
        return x, rounds, iters, history, pens


# ------------------------------------------------------------ stage one: the yarns

@dataclass(frozen=True)
class YarnStage:
    """The yarns solved as one round tube each, from the procedure's first shape."""
    stations: np.ndarray            # (K_A + 1,)
    first: np.ndarray               # (k, K_A + 1, 2): the procedure's yarn centres
    solved: np.ndarray              # (k, K_A + 1, 2)
    tube: float                     # the tube's diameter, d_f
    report: cr.SolveReport          # lengths in d_f
    free: np.ndarray                # in tube diameters


def tube_of(braid: st.Braid) -> float:
    """The round tube a yarn is solved as in stage one: the circle round its end, but no
    wider than TUBE_SPARE x lambda / 2 (each cycle every yarn passes under one and over one,
    so round tubes need lambda >= 2 x their diameter; below that they cannot be braided at
    all, and at lambda / 2 exactly the tubes jammed at lambda = 1.5 D: overlap 0.085 of the
    tube left while the sum of lengths grew 4-fold; at 0.9 x lambda / 2 it solved in 90 s)."""
    return min(max(y.diameter for y in braid.yarns), TUBE_SPARE * braid.cycle / 2.0)


def _report(prob: _Problem, x: np.ndarray, done: dict, scale: float) -> cr.SolveReport:
    p = prob.positions(x)
    closest = cr.closest_distance(p, prob)
    lengths = prob.lengths(p)
    near = prob.overlaps(p)[1]
    return cr.SolveReport(
        total_length=float(lengths.sum()) * scale, objective=float((prob.w * lengths).sum()) * scale,
        max_penetration=max(0.0, 1.0 - closest) * scale, closest=closest * scale,
        rounds=int(done["rounds"]), iterations=int(done["iterations"]),
        evaluations=int(done["evaluations"]), seconds=float(done["seconds"]),
        history=tuple(float(h) * scale for h in done["history"]),
        penetrations=tuple(float(q) * scale for q in done["penetrations"]),
        contacts=int((near <= 1.0 + 1e-3).sum()))


def _yarn_problem(braid: st.Braid, pl: Plan) -> tuple[_Problem, float]:
    tube = tube_of(braid)
    return _Problem(pl.stations / tube, plan_centres(pl) / tube), tube


def solve_yarns(braid: st.Braid, pl: Plan, log=None, x: np.ndarray | None = None,
                done: dict | None = None) -> YarnStage:
    """Stage one: every yarn one round tube (diameter tube_of), the least sum of lengths
    with no two tubes overlapping, from the procedure's first shape (Task 076's solve, in
    units of the tube). With x and done given (a kept solve), only assembles."""
    prob, tube = _yarn_problem(braid, pl)
    if x is None:
        start = time.perf_counter()
        x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=YARN_ROUNDS)
        done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations,
                    seconds=time.perf_counter() - start, history=history, penetrations=pens)
    return YarnStage(stations=pl.stations, first=plan_centres(pl),
                     solved=prob.positions(x)[:, :, 1:] * tube, tube=tube,
                     report=_report(prob, x, done, tube), free=x)


# ------------------------------------------------------- the silks on the yarns' paths

SWEEP_FINE = 16                    # the yarn's path is sampled this many times per stage-one capsule


def _swept_frame(stations: np.ndarray, centre: np.ndarray):
    """The yarn's path from stage one as a smooth curve, sampled finely: (G,) x, (G, 3)
    the centre, and the frame (n out from the braid's axis square to the path, w = tan x n).
    The curve is a shape-keeping (PCHIP) interpolation in arc length through the nodes, so x
    only grows along it. Not a cubic spline in x: where a yarn leans 85 deg, y(x) and z(x)
    climb 11 d_f per d_f and such a spline turns with a radius of 0.07 d_f between nodes,
    which folds a 10-silk yarn swept along it; nor a cubic spline in arc length, whose end
    tangent went back along x. Past both ends the path goes on straight along its end
    capsules, so that a silk whose swept line starts or ends inside the braid (offset along
    x) still meets the planes next to the ends."""
    p = np.concatenate([stations[:, None], centre], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    curve = PchipInterpolator(s, p, axis=0)
    g = np.linspace(0.0, s[-1], (len(stations) - 1) * SWEEP_FINE + 1)
    c = curve(g)
    tan = curve(g, 1)
    tan /= np.maximum(np.linalg.norm(tan, axis=1), 1e-12)[:, None]
    reach = 2.0 * float(np.abs(centre).max()) + 2.0
    steps = np.linspace(reach, 0.0, SWEEP_FINE * 4, endpoint=False)[:, None]
    head = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
    tail = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
    c = np.concatenate([p[:1] - steps * head, c, p[-1:] + steps[::-1] * tail])
    tan = np.concatenate([np.repeat(head[None], len(steps), 0), tan, np.repeat(tail[None], len(steps), 0)])
    rad = c * np.array([0.0, 1.0, 1.0])
    n = rad - (rad * tan).sum(axis=1)[:, None] * tan
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return c[:, 0], c, n, np.cross(tan, n)


def lay_on_paths(braid: st.Braid, ys: YarnStage, t: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(F, K + 1, 2): the silks' first shape for stage two, with (F,) the yarn and (F,) the
    ply of every silk. Each yarn's section (strands.py, in its own frame) is swept along the
    yarn's path from stage one, square to the path, with e_r the direction out from the
    braid's axis and e_t = path x e_r; every silk is cut where its swept line meets the node
    plane (so silks of a leaning yarn are d_f apart square to it, not in the plane; a yarn
    leans 70-80 deg at mid-hand, so carrying the section along a straight tangent instead
    throws a silk 1 d_f off the centre several d_f round the braid). The section is the one
    at the plane's distance from the old end. Where the tube was narrower than the yarn's
    circle the section is shrunk to the tube. The two end planes keep the ends exactly (the
    section in the plane, turned with the yarn's angle), and within a hand of either end
    the swept cut gives way to that flat one (ease): the ends' ring is narrower than the
    braid, and stage one's tube opens out from it in its first capsule (from 2.7 to 4.4 d_f
    in 0.32 d_f at N = 10, lambda = 2 D), which a yarn 3.4 d_f thick cannot be swept along."""
    out, yarn_of, ply_of = [], [], []
    along = t - t[0]
    end = np.minimum(t - t[0], t[-1] - t)
    flat = ease(np.clip(end / (braid.cycle / len(braid.method.hands)), 0.0, 1.0))   # 0 at the ends, 1 a hand in
    for i, yarn in enumerate(braid.yarns):
        g, c, n, w = _swept_frame(ys.stations, ys.solved[i])
        shrink = min(1.0, ys.tube / yarn.diameter)
        yz = np.empty((len(t), yarn.filaments, 2))
        for k, x in enumerate(t):
            sec = yarn.section(along[k])
            centre = np.array([np.interp(x, g, c[:, 1]), np.interp(x, g, c[:, 2])])
            if k in (0, len(t) - 1):
                yz[k] = centre + st.rotate(sec, math.atan2(centre[1], centre[0]))
                continue
            sec = sec * shrink
            swept = np.empty_like(sec)
            for j, (r, q) in enumerate(sec):
                xs = np.maximum.accumulate(g + r * n[:, 0] + q * w[:, 0])   # the silk's swept line
                u = np.interp(x, xs, np.arange(len(g)))
                a = int(min(u, len(g) - 2))
                f = u - a
                p = (1 - f) * (c[a] + r * n[a] + q * w[a]) + f * (c[a + 1] + r * n[a + 1] + q * w[a + 1])
                swept[j] = p[1:]
            in_plane = centre + st.rotate(sec, math.atan2(centre[1], centre[0]))
            yz[k] = (1.0 - flat[k]) * in_plane + flat[k] * swept
        out.append(np.transpose(yz, (1, 0, 2)))
        yarn_of += [i] * yarn.filaments
        ply_of += list(yarn.ply_of)
    return np.concatenate(out), np.array(yarn_of), np.array(ply_of)


# ------------------------------------------------------------------------ results

@dataclass(frozen=True)
class Solved:
    braid: st.Braid
    plan: Plan                      # the procedure (at stage one's node planes)
    yarns: YarnStage                # stage one
    stations: np.ndarray            # (K + 1,): stage two's node planes
    first: np.ndarray               # (F, K + 1, 3): stage two's first shape
    nodes: np.ndarray               # (F, K + 1, 3): the solved silks, in d_f
    yarn_of: np.ndarray             # (F,)
    ply_of: np.ndarray              # (F,)
    report: cr.SolveReport          # stage two, lengths in d_f
    free: np.ndarray

    @property
    def seconds(self) -> float:
        """Both stages."""
        return self.yarns.report.seconds + self.report.seconds


def _positions(stations: np.ndarray, yz: np.ndarray) -> np.ndarray:
    return np.concatenate([np.broadcast_to(stations[None, :, None], yz.shape[:2] + (1,)), yz], axis=2)


def _silk_problem(braid: st.Braid, ys: YarnStage, per_hand: int):
    t = stations_of(braid, per_hand)
    first, yarn_of, ply_of = lay_on_paths(braid, ys, t)
    return _Problem(t, first), first, yarn_of, ply_of


GROW_STEP = 1.1                 # stage two: the silks grow by this factor a step
GROW_ROUNDS = 8                 # rounds at each smaller size, at most
GROW_TARGET = 0.02              # overlap (of the size) at which a smaller size is left
JAMMED = 0.25                   # overlap (of the size) still left after GROW_ROUNDS rounds: jammed


class Jammed(RuntimeError):
    """Stage two could not pull the silks apart: after GROW_ROUNDS rounds at one size an
    overlap above JAMMED of the size was left. (Solved at lambda = 1 D, the overlap stayed at
    0.37-0.43 d_f of 0.45 for 6 rounds while the sum of lengths grew from 1178 to 2684 d_f.
    The rows that were solved were below 0.01 of the size by their 8th round at every size.)"""


def growth_of(braid: st.Braid, ys: YarnStage) -> list[float]:
    """The contact distances stage two solves at, ending at d_f = 1. Where the yarns' sections
    were shrunk to the tube (shrink < 1), the silks there start that far apart; solved at once
    at d_f, a compressed yarn pushed a silk through a silk of another yarn (N = 10, lambda =
    2 D, shrink 0.635: a silk of the north yarn and one of the south yarn wound once more
    about each other). So the silks start at the shrink and grow by GROW_STEP a step; a
    smaller size is left once its overlap is below GROW_TARGET of it."""
    shrink = min(1.0, min(ys.tube / y.diameter for y in braid.yarns))
    out = []
    d = shrink
    while d < 1.0 - 1e-9:
        out.append(d)
        d *= GROW_STEP
    return out + [1.0]


def solve(braid: st.Braid, log=None) -> Solved:
    """Stage one (the yarns as tubes, from the procedure), then stage two (the silks laid on
    the yarns' paths): both Task 076's solve."""
    pl = plan(braid, stations_of(braid, PER_HAND_YARNS))
    ys = solve_yarns(braid, pl, log)
    if log is not None:
        log(f"  stage one done: {ys.report.seconds:.0f} s, overlap {ys.report.max_penetration:.2e} d_f")
    prob, first, yarn_of, ply_of = _silk_problem(braid, ys, PER_HAND)
    start = time.perf_counter()
    x = prob.initial()
    rounds = iters = 0
    history, pens = [], []
    for dia in growth_of(braid, ys):
        prob.dia = dia
        last = dia >= 1.0
        x, r, i, h, q = prob.solve(x, log=log, max_rounds=30 if last else GROW_ROUNDS,
                                   target=PENETRATION_TARGET if last else GROW_TARGET * dia,
                                   settle=cr.SETTLED if last else math.inf,
                                   give_up=JAMMED * dia)
        rounds, iters, history, pens = rounds + r, iters + i, history + h, pens + q
        if q[-1] > JAMMED * dia:
            raise Jammed(f"二段目が詰まった: 絹糸 {dia:.2f} d_f で {r} 回解いても重なり {q[-1]:.2f} d_f"
                         f"（Σℓ {h[0]:.0f} → {h[-1]:.0f} d_f、{time.perf_counter() - start:.0f} 秒）")
    done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations,
                seconds=time.perf_counter() - start, history=history, penetrations=pens)
    return Solved(braid=braid, plan=pl, yarns=ys, stations=prob.t,
                  first=_positions(prob.t, first), nodes=prob.positions(x), yarn_of=yarn_of,
                  ply_of=ply_of, report=_report(prob, x, done, 1.0), free=x)


# -------------------------------------------------------------------------- cache

_COUNTS = ("rounds", "iterations", "evaluations", "seconds", "history", "penetrations")


def cache_name(braid: st.Braid) -> str:
    ka = len(stations_of(braid, PER_HAND_YARNS)) - 1
    kc = len(stations_of(braid, PER_HAND)) - 1
    yarns = "-".join(sorted({y.key for y in braid.yarns}))
    return (f"maru-yotsu_{yarns}_lam{braid.cycle / braid.unit:g}_c{braid.cycles}"
            f"_s{braid.silk.spacing:g}_ka{ka}_kc{kc}.npz")


def load_or_solve(braid: st.Braid, cache: str | None = CACHE, refresh: bool = False,
                  log=None) -> Solved:
    """A solve kept in .build/task078/cache/ (both stages' free coordinates and counts).
    The file name holds every input; delete the folder after changing how a braid is solved."""
    if cache is None:
        return solve(braid, log)
    path = os.path.join(cache, cache_name(braid))
    jammed = path.replace(".npz", ".jammed.txt")
    if os.path.exists(jammed) and not refresh:
        with open(jammed) as f:
            raise Jammed(f.read().strip())
    if os.path.exists(path) and not refresh:
        with np.load(path) as f:
            da = {k: f["a_" + k] for k in _COUNTS}
            dc = {k: f["c_" + k] for k in _COUNTS}
            xa, xc = f["a_free"], f["c_free"]
        pl = plan(braid, stations_of(braid, PER_HAND_YARNS))
        ys = solve_yarns(braid, pl, x=xa, done=da)
        prob, first, yarn_of, ply_of = _silk_problem(braid, ys, PER_HAND)
        return Solved(braid=braid, plan=pl, yarns=ys, stations=prob.t,
                      first=_positions(prob.t, first), nodes=prob.positions(xc), yarn_of=yarn_of,
                      ply_of=ply_of, report=_report(prob, xc, dc, 1.0), free=xc)
    os.makedirs(cache, exist_ok=True)
    try:
        out = solve(braid, log)
    except Jammed as e:
        with open(jammed, "w") as f:
            f.write(str(e) + "\n")
        raise
    keep = {}
    for tag, r, x in (("a", out.yarns.report, out.yarns.free), ("c", out.report, out.free)):
        keep[tag + "_free"] = x
        for k in _COUNTS:
            v = getattr(r, k)
            keep[tag + "_" + k] = np.array(v) if k in ("history", "penetrations") else v
    # the yarn stage's history is in d_f already; keep it in tube units like its free coordinates
    keep["a_history"] = np.array(out.yarns.report.history) / out.yarns.tube
    keep["a_penetrations"] = np.array(out.yarns.report.penetrations) / out.yarns.tube
    np.savez(path, **keep)
    return out


# ----------------------------------------------------------------------- measures

def windings(yz: np.ndarray) -> np.ndarray:
    """(F, F): how many turns each centre line makes about each other one, end to end.
    From one node plane to the next both centre lines are straight, so the line between
    them turns by exactly the angle between its two ends there (Task 077's pair_windings).
    It changes only if one centre line passes through another."""
    rel = yz[None, :, :, :] - yz[:, None, :, :]
    a, c = rel[:, :, :-1], rel[:, :, 1:]
    cross = a[..., 0] * c[..., 1] - a[..., 1] * c[..., 0]
    dot = (a * c).sum(axis=-1)
    out = np.arctan2(cross, dot).sum(axis=-1) / (2.0 * math.pi)
    np.fill_diagonal(out, 0.0)
    return out


def centroids(s: Solved, which: str = "nodes") -> np.ndarray:
    """(k, K + 1, 2): each yarn's centroid (the mean of its filaments) in every plane."""
    p = getattr(s, which)
    return np.stack([p[s.yarn_of == i, :, 1:].mean(axis=0) for i in range(len(s.braid.yarns))])


def yarn_angles(s: Solved, which: str = "nodes") -> tuple[np.ndarray, np.ndarray]:
    """(psi, rho), each (k, K + 1): the centroids' angle about x (unwound) and distance."""
    c = centroids(s, which)
    psi = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    psi += 2.0 * math.pi * np.round((s.plan.psi[:, :1] - psi[:, :1]) / (2.0 * math.pi))
    return psi, np.linalg.norm(c, axis=-1)


def middle(s: Solved) -> np.ndarray:
    """The node planes of the middle two cycles (all of them if c < 2)."""
    t = s.stations
    half = min(s.braid.cycle, s.braid.length / 2.0)
    return np.abs(t) <= half + 1e-9


def _at(t, values, x):
    return np.interp(x, t, values)


@dataclass(frozen=True)
class CrossingCheck:
    planned: PlannedCrossing
    x: float                        # where the solved centroids reach the same angle
    rho_over: float
    rho_under: float

    @property
    def ok(self) -> bool:
        return self.rho_over > self.rho_under


def crossing_checks(s: Solved) -> list[CrossingCheck]:
    """For every crossing the procedure makes: the plane where the solved yarns' centroids
    are at the same angle (psi_over - psi_under = 2 pi level, nearest the planned place),
    and how far each is from the axis there. The yarn that passed over should be further."""
    t = s.stations
    psi, rho = yarn_angles(s)
    out = []
    for c in s.plan.crossings:
        g = psi[c.over] - psi[c.under] - 2.0 * math.pi * c.level
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) <= 0)[0]
        if not len(j):
            out.append(CrossingCheck(c, math.nan, math.nan, math.nan))
            continue
        xs = t[j] + (t[j + 1] - t[j]) * g[j] / np.where(g[j] == g[j + 1], 1.0, g[j] - g[j + 1])
        x = float(xs[np.argmin(np.abs(xs - c.x))])
        out.append(CrossingCheck(c, x, float(_at(t, rho[c.over], x)), float(_at(t, rho[c.under], x))))
    return out


@dataclass(frozen=True)
class YarnSection:
    """One yarn cut square to its centroid's path at the plane x: T along the outward
    direction from the braid's axis (made square to the path), W across it."""
    yarn: int
    x: float
    centre: np.ndarray
    tangent: np.ndarray
    outward: np.ndarray
    across: np.ndarray
    centres: np.ndarray             # (n, 2): (across, outward) of each filament
    plies: np.ndarray

    @property
    def width(self) -> float:
        return float(np.ptp(self.centres[:, 0])) + 1.0

    @property
    def thickness(self) -> float:
        return float(np.ptp(self.centres[:, 1])) + 1.0

    @property
    def ratio(self) -> float:
        return self.width / self.thickness


def yarn_section(s: Solved, i: int, x: float) -> YarnSection:
    t = s.stations
    h = float(t[1] - t[0])
    x = float(np.clip(x, t[0] + h, t[-1] - h))
    c = centroids(s)[i]
    def at(xx):
        return np.array([xx, _at(t, c[:, 0], xx), _at(t, c[:, 1], xx)])
    centre = at(x)
    tan = at(x + h) - at(x - h)
    tan /= np.linalg.norm(tan)
    out = np.array([0.0, centre[1], centre[2]])
    out = out - (out @ tan) * tan
    out /= np.linalg.norm(out)
    across = np.cross(tan, out)
    pts, plies = [], []
    rows = np.nonzero(s.yarn_of == i)[0]
    for f in rows:
        nodes = s.nodes[f]
        d = (nodes - centre) @ tan
        j = np.nonzero(d[:-1] * d[1:] <= 0.0)[0]
        if not len(j):
            continue
        a = d[j] / np.where(d[j] == d[j + 1], 1.0, d[j] - d[j + 1])
        q = nodes[j] + a[:, None] * (nodes[j + 1] - nodes[j])
        pts.append(q[np.argmin(np.linalg.norm(q - centre, axis=1))])
        plies.append(s.ply_of[f])
    rel = np.array(pts) - centre
    return YarnSection(yarn=i, x=x, centre=centre, tangent=tan, outward=out, across=across,
                       centres=np.column_stack([rel @ across, rel @ out]), plies=np.array(plies))


@dataclass(frozen=True)
class Measures:
    """Means over the middle two cycles (|x| <= lambda)."""
    turns: np.ndarray               # (k,): each yarn's turns about x over the middle two cycles
    turns_all: np.ndarray           # (k,): end to end
    cycle: float                    # one cycle, measured from the centroids' turning (mean of the yarns)
    outer: float                    # the braid's outer diameter (2 x the furthest filament + d_f)
    yarn_radius: float              # the centroids' mean distance from the axis
    alpha: float                    # the yarns' angle to the axis, degrees
    ratio: float                    # a yarn's W/T, square to its path (mean of all)
    width: float
    thickness: float
    ratios: np.ndarray              # (k,): W/T of each yarn
    total_over_fl: float            # sum of lengths / (F L)


def measure(s: Solved) -> Measures:
    t = s.stations
    mid = middle(s)
    psi, rho = yarn_angles(s)
    pp, _ = (s.plan.psi, s.plan.rho)
    lam = s.braid.cycle
    per_cycle = (pp[:, -1] - pp[:, 0]) / s.braid.cycles               # the sweep of a cycle
    slopes = np.array([np.polyfit(t[mid], psi[i, mid], 1)[0] for i in range(len(psi))])
    cycles = np.abs(per_cycle / slopes)
    turns = np.array([(_at(t, psi[i], lam) - _at(t, psi[i], -lam)) / (2.0 * math.pi)
                      for i in range(len(psi))])
    turns_all = (psi[:, -1] - psi[:, 0]) / (2.0 * math.pi)
    reach = np.linalg.norm(s.nodes[:, :, 1:], axis=2).max(axis=0)          # (K + 1,)
    outer = float((2.0 * reach[mid] + 1.0).mean())
    r = rho[:, mid].mean(axis=1)
    alpha = np.degrees(np.arctan(r * np.abs(slopes)))
    secs = [[yarn_section(s, i, xx) for xx in t[mid]] for i in range(len(psi))]
    ratios = np.array([np.mean([q.ratio for q in row]) for row in secs])
    return Measures(turns=turns, turns_all=turns_all, cycle=float(cycles.mean()), outer=outer,
                    yarn_radius=float(r.mean()), alpha=float(alpha.mean()),
                    ratio=float(ratios.mean()),
                    width=float(np.mean([q.width for row in secs for q in row])),
                    thickness=float(np.mean([q.thickness for row in secs for q in row])),
                    ratios=ratios,
                    total_over_fl=s.report.total_length / (s.braid.filaments * s.braid.length))


def half_turn_deviation(s: Solved) -> float:
    """How far the shape is from its image under the half turn about x (yarn in slot i to
    the yarn in the opposite slot), in d_f; nan when the slots are not paired so."""
    m = s.braid.method
    pair = []
    for a in m.slots:
        hit = [j for j, bb in enumerate(m.slots)
               if abs(math.remainder(bb - a - math.pi, 2.0 * math.pi)) < 1e-9]
        if not hit:
            return math.nan
        pair.append(hit[0])
    dev = 0.0
    for i, j in enumerate(pair):
        a = s.nodes[s.yarn_of == i]
        bnodes = s.nodes[s.yarn_of == j]
        if a.shape != bnodes.shape:
            return math.nan
        dev = max(dev, float(np.abs(a * np.array([1.0, -1.0, -1.0]) - bnodes).max()))
    return dev


# -------------------------------------------------------------------------- table

def describe(s: Solved) -> str:
    b = s.braid
    big_d = b.unit
    m = measure(s)
    r = s.report
    pw = windings(s.nodes[:, :, 1:]) - windings(s.first[:, :, 1:])
    checks = crossing_checks(s)
    ok = sum(c.ok for c in checks)
    changes = ", ".join(f"{q:+.1e}" for q in r.last_changes)
    turns = " ".join(f"{name}{v:+.3f}" for name, v in zip(b.method.slot_names, m.turns))
    return (f"{b.method.name}  {b.yarns[0].label}  N = {b.filaments // b.method.yarns}  "
            f"lambda = {b.cycle / big_d:g} D  c = {b.cycles}  L = {b.length / big_d:g} D  "
            f"K = {len(s.stations) - 1}  (D = {big_d:.3f} d_f)\n"
            f"  procedure's first shape: R0 {s.plan.r0 / big_d:.3f} D, R_in {s.plan.r_in / big_d:.3f} D, "
            f"R_out {s.plan.r_out / big_d:.3f} D, {len(s.plan.stations) - 1} planes\n"
            f"  stage one (tubes of {s.yarns.tube / big_d:.3f} D): overlap {s.yarns.report.max_penetration:.1e} d_f, "
            f"yarn windings changed by {np.abs(windings(s.yarns.solved) - windings(s.yarns.first)).max():.1e}, "
            f"{s.yarns.report.rounds} rounds, {s.yarns.report.seconds:.0f} s\n"
            f"  turns of each yarn over the middle two cycles: {turns}  (end to end "
            f"{' '.join(f'{v:+.3f}' for v in m.turns_all)})\n"
            f"  crossings with the right yarn outside: {ok} / {len(checks)}; "
            f"windings changed by at most {np.abs(pw).max():.1e} turns\n"
            f"  outer diameter {m.outer / big_d:.3f} D = {m.outer:.3f} d_f; "
            f"cycle {m.cycle / big_d:.3f} D (lambda {b.cycle / big_d:g} D); "
            f"cycle / outer {m.cycle / m.outer:.3f}\n"
            f"  yarns {m.yarn_radius / big_d:.3f} D from the axis, at {m.alpha:.1f} deg; "
            f"W/T {m.ratio:.3f} ({' '.join(f'{q:.3f}' for q in m.ratios)})\n"
            f"  sum of lengths {r.total_length:.3f} d_f = {m.total_over_fl:.6f} x F L; "
            f"largest overlap {r.max_penetration:.2e} d_f; half-turn deviation "
            f"{half_turn_deviation(s):.1e} d_f\n"
            f"  stage two: rounds {r.rounds}  L-BFGS-B iterations {r.iterations}  {r.seconds:.1f} s "
            f"(both stages {s.seconds:.0f} s); "
            f"last changes of the sum: {changes or '-'} d_f")


TABLE_HEADER = ("| 糸 | λ / D | 組みの外径 / D | 1サイクル ÷ 組みの外径 | 糸の撚りの角（°） | 糸1本の断面の W/T "
                "| Σℓ / (4 N L) | 最大めり込み / d_f | 通り抜けた絹糸の組 | 時間 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def passed_through(s: Solved) -> int:
    """How many pairs of silks wind about each other a different number of turns than in
    the first shape: each is a silk that passed through another during the solve."""
    d = windings(s.nodes[:, :, 1:]) - windings(s.first[:, :, 1:])
    return int(np.count_nonzero(np.triu(np.abs(d) > 0.5)))


def table_row(s: Solved) -> str:
    b = s.braid
    m = measure(s)
    return (f"| {st.KIND_NAMES[b.yarn_kind]} N = {b.filaments // b.method.yarns} | {b.cycle / b.unit:g} "
            f"| {m.outer / b.unit:.3f} | {m.cycle / m.outer:.3f} | {m.alpha:.1f} | {m.ratio:.3f} "
            f"| {m.total_over_fl:.6f} | {s.report.max_penetration:.1e} | {passed_through(s)} "
            f"| {s.seconds:.0f} 秒 |")


TABLE = tuple((TABLE_N, st.UNTWISTED, lam) for lam in (1.0, 1.5, 2.0, 3.0, 4.0)) + ((TABLE_N, st.TWO_PLY, 2.0),)
FIRST = ((TABLE_N, st.UNTWISTED, 2.0), (TABLE_N, st.TWO_PLY, 2.0))     # the sheets' rows: started first


LOGS = os.path.join(REPO, ".build", "task078", "logs")


def _job(job: tuple) -> str:
    """One row; the solve's rounds go to .build/task078/logs/<the cache's name>.log."""
    n, kind, lam, refresh = job
    braid = st.make_braid(n, kind, lam)
    os.makedirs(LOGS, exist_ok=True)
    with open(os.path.join(LOGS, cache_name(braid).replace(".npz", ".log")), "a") as f:
        def log(line: str) -> None:
            f.write(line + "\n")
            f.flush()
        try:
            return table_row(load_or_solve(braid, refresh=refresh, log=log))
        except Jammed as e:
            return (f"| {st.KIND_NAMES[braid.yarn_kind]} N = {n} | {lam:g} | {e} "
                    f"| — | — | — | — | — | — | — |")


def table(rows=TABLE, jobs: int = 1, refresh: bool = False) -> None:
    """The rows in the order of rows; with jobs > 1 the sheets' rows (FIRST) are started first."""
    print(TABLE_HEADER, flush=True)
    work = [r + (refresh,) for r in rows]
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        order = sorted(work, key=lambda w: (w[:3] not in FIRST, work.index(w)))
        with ProcessPoolExecutor(jobs) as ex:
            futures = {w: ex.submit(_job, w) for w in order}
            for w in work:
                print(futures[w].result(), flush=True)
    else:
        for job in work:
            print(_job(job), flush=True)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="?", default="one", choices=("one", "table", "first"))
    ap.add_argument("--n", type=int, default=TABLE_N, help="silks in each yarn N")
    ap.add_argument("--kind", default=st.UNTWISTED, choices=st.KINDS)
    ap.add_argument("--lam", type=float, default=2.0, help="one cycle lambda, in D")
    ap.add_argument("--cycles", type=int, default=4, help="cycles c")
    ap.add_argument("--twist", type=float, default=st.DEFAULT_TWIST, help="two-ply: turns per D")
    ap.add_argument("--spacing", type=float, default=1.0, help="node spacing s, in d_f")
    ap.add_argument("--jobs", type=int, default=1, help="table: solve this many at once")
    ap.add_argument("--refresh", action="store_true", help="solve again what the cache holds")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--verbose", action="store_true", help="a line per round")
    a = ap.parse_args(argv)
    log = (lambda m: print(m, flush=True)) if a.verbose else None
    if a.what == "table":
        table(jobs=a.jobs, refresh=a.refresh)
        return
    braid = st.make_braid(a.n, a.kind, a.lam, a.cycles, a.twist, a.spacing)
    if a.what == "first":
        pl = plan(braid, stations_of(braid, PER_HAND_YARNS))
        prob, tube = _yarn_problem(braid, pl)
        p = prob.positions(prob.initial())
        print(f"K_A = {len(pl.stations) - 1}, tube {tube:.3f} d_f, closest tubes in the first shape "
              f"{cr.closest_distance(p, prob) * tube:.4f} d_f, R0 {pl.r0:.3f} R_in {pl.r_in:.3f} "
              f"R_out {pl.r_out:.3f} d_f, crossings {len(pl.crossings)}")
        for c in pl.crossings:
            print(f"  hand {c.hand} cycle {c.cycle}: yarn {c.over} over {c.under} at x = "
                  f"{c.x / braid.unit:+.3f} D (level {c.level})")
        return
    cache = None if a.no_cache else CACHE
    try:
        print(describe(load_or_solve(braid, cache=cache, refresh=a.refresh, log=log)))
    except Jammed as e:
        print(f"{braid.method.name}  N = {a.n}  lambda = {a.lam:g} D: {e}")
        sys.exit(1)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
