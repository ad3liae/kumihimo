"""Task 076: two taut threads crossing; flat only where they press on each other.

    python3 Scripts/task076/crossing.py                # one solve: N = 10, theta = 90, h = 0
    python3 Scripts/task076/crossing.py table          # the results table of the task

Each thread is one braiding thread of Task 075: N silk filaments, each a chain of capsules
(Scripts/task075/bundle.py). Both ends of every filament are held in the best known circle
packing, and every filament is pulled from both ends with the same tension.

**No weight, no gravity, no time.** With a constant tension tau in every filament and
frictionless contacts, the resting shape is the one that makes the sum of the filament
lengths least, subject to no two capsules of different filaments overlapping. That one
minimisation is solved here (an augmented Lagrangian with L-BFGS-B); its iterations are
steps of the minimisation, not instants.

Thread A runs along x with its ends at z = -h/2. Thread B runs in the xy plane at the angle
theta to A, its ends at z = +h/2; the two middles are over the origin. B's ends are the
image of A's under the half turn about the bisector of the two axes (in the xy plane), so
that the whole problem is the same seen from A or from B; B starts on top.

The nodes of a filament stay on fixed planes square to its thread's axis (station t_k): a
node moves across and up or down, not along. Sliding a node along a straight filament does
not change its length, so this only removes a direction the minimisation could not see; the
filament can still slide sideways in the bundle and change neighbours.

Units of the arguments and the results are those of the gauge's d_f (mm). Inside, d_f = 1.
Axes: x along A, z up.
"""
from __future__ import annotations

import math
import os
import sys
import time
from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_HERE, "..", "task075"))   # after this folder: both have a view.py
import bundle as b  # noqa: E402

DEFAULT_LENGTH_IN_D = 8.0
DEFAULT_ANGLE = 90.0
ANGLE_RANGE = (30.0, 90.0)
PENETRATION_TARGET = 1e-3       # the largest overlap allowed, in d_f
MU_START = 10.0                 # the first stiffness of the augmented Lagrangian (per d_f)
VERLET_MARGIN = 0.5             # slack of the list of near segment pairs, in d_f
SETTLED = 2e-6                  # stop when the sum of lengths moves less than this (relative)
ROUND_AGAIN = 1.05              # W/T at or below this counts as round again
ZUP = np.array([0.0, 0.0, 1.0])


# ------------------------------------------------------------------------------ setup

@dataclass(frozen=True)
class Setup:
    """What is asked for. Lengths in mm (the gauge's units)."""
    gauge: b.Gauge
    angle: float                    # theta, degrees: B's axis from A's, in the xy plane
    push: float                     # h: A's ends at z = -h/2, B's at +h/2
    length: float                   # L, end to end along each axis
    spacing: float                  # the requested node spacing s
    weights: tuple[float, float] = (1.0, 1.0)   # tension of A and of B (tau_A, tau_B)

    @property
    def round_diameter(self) -> float:
        """D: the diameter of the round end."""
        return b.round_ratio(self.gauge.filaments) * self.gauge.diameter


def make_setup(n: int = 10, angle: float = DEFAULT_ANGLE, push_in_d: float = 0.0,
               length_in_d: float = DEFAULT_LENGTH_IN_D, spacing_in_df: float = 1.0,
               weights: tuple[float, float] = (1.0, 1.0)) -> Setup:
    """A setup with h and L in round diameters D and s in d_f."""
    g = b.gauge_for(n)
    big_d = b.round_ratio(n) * g.diameter
    return Setup(gauge=g, angle=float(angle), push=push_in_d * big_d,
                 length=length_in_d * big_d, spacing=spacing_in_df * g.diameter,
                 weights=(float(weights[0]), float(weights[1])))


def thread_frames(angle: float) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    """(axis, across) of A and of B. Both are horizontal unit vectors.

    B's frame is A's turned half way round the bisector n = (cos theta/2, sin theta/2, 0):
    x goes to B's axis, y to B's across, z to -z.
    """
    th = math.radians(angle)
    a = (np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    bb = (np.array([math.cos(th), math.sin(th), 0.0]), np.array([math.sin(th), -math.cos(th), 0.0]))
    return a, bb


def half_turn(points: np.ndarray, angle: float) -> np.ndarray:
    """Points (..., 3) turned half way round the bisector of A's and B's axes: the map that
    takes A's setup to B's (x -> B's axis, y -> B's across, z -> -z)."""
    th = math.radians(angle) / 2.0
    n = np.array([math.cos(th), math.sin(th), 0.0])
    return 2.0 * (points @ n)[..., None] * n - points


def end_sections(n: int) -> tuple[np.ndarray, np.ndarray]:
    """(across, z) of each filament at the ends of A and of B, in d_f, about the thread's
    centre line. A's is Task 075's round end (bounding box centred, width along y); B's is
    its image under the half turn: (across, z) -> (across, -z)."""
    c = b.cross_section(n, None, 1.0, round_at_max=True).centres
    return c.copy(), c * np.array([1.0, -1.0])


def stations(length: float, spacing: float) -> np.ndarray:
    """Axial coordinates of the node planes, from -L/2 to +L/2: as many capsules as the whole
    number nearest L / s (Task 075's taut_chain), so a thread that is not pressed has the
    nodes of Task 075's round thread."""
    k = max(1, round(length / spacing))
    return np.linspace(-length / 2.0, length / 2.0, k + 1)


# ------------------------------------------------------------------------- results

@dataclass(frozen=True)
class CrossedThread:
    name: str                       # "A" or "B"
    axis: np.ndarray                # unit, horizontal
    across: np.ndarray              # unit, horizontal, square to the axis: the W direction
    end_height: float               # z of the centre line at both ends
    end_centres: np.ndarray         # (N, 2): (across, z - end_height) at both ends, mm
    stations: np.ndarray            # (K + 1,): axial coordinate of each node plane, mm
    filaments: tuple[b.CapsuleChain, ...]
    weight: float

    @property
    def diameter(self) -> float:
        return 2.0 * self.filaments[0].radius

    @property
    def length(self) -> float:
        """The sum of the lengths of its filaments."""
        return float(sum(np.linalg.norm(np.diff(ch.nodes, axis=0), axis=1).sum()
                         for ch in self.filaments))

    def nodes(self) -> np.ndarray:
        """(N, K + 1, 3)."""
        return np.stack([ch.nodes for ch in self.filaments])


@dataclass(frozen=True)
class SolveReport:
    total_length: float             # sum of all filament lengths (unweighted), mm
    objective: float                # sum of weight * length, mm
    max_penetration: float          # d_f - the closest capsule pair's distance, >= 0, mm
    closest: float                  # the closest capsule pair's distance, mm
    rounds: int                     # rounds of the augmented Lagrangian
    iterations: int                 # L-BFGS-B iterations, all rounds
    evaluations: int                # function evaluations, all rounds
    seconds: float
    history: tuple[float, ...]      # total length after each round, mm
    penetrations: tuple[float, ...] # largest overlap after each round, mm
    contacts: int                   # capsule pairs within 1e-3 d_f of touching

    @property
    def last_changes(self) -> tuple[float, ...]:
        """Changes of the total length over the last rounds (the convergence)."""
        h = self.history
        return tuple(h[i + 1] - h[i] for i in range(max(0, len(h) - 4), len(h) - 1))


@dataclass(frozen=True)
class Crossing:
    setup: Setup
    threads: tuple[CrossedThread, CrossedThread]
    report: SolveReport
    free: np.ndarray                # the solution's free coordinates, in d_f (warm start)

    @property
    def a(self) -> CrossedThread:
        return self.threads[0]

    @property
    def b(self) -> CrossedThread:
        return self.threads[1]


# ------------------------------------------------------------------------ geometry

def closest_points(p1, q1, p2, q2):
    """Closest points of segments p1q1 and p2q2 (arrays (M, 3)): (s, t) with
    c1 = p1 + s (q1 - p1) and c2 = p2 + t (q2 - p2). Segments must have length > 0.

    Ericson, Real-Time Collision Detection, 5.1.9. Parallel segments take the middle of the
    overlap of the second's shadow on the first, so that their pressure is shared by both
    ends instead of falling on one.
    """
    d1 = q1 - p1
    d2 = q2 - p2
    r = p1 - p2
    a = np.einsum("ij,ij->i", d1, d1)
    e = np.einsum("ij,ij->i", d2, d2)
    f = np.einsum("ij,ij->i", d2, r)
    c = np.einsum("ij,ij->i", d1, r)
    bb = np.einsum("ij,ij->i", d1, d2)
    denom = a * e - bb * bb
    par = denom <= 1e-10 * a * e
    s = np.clip((bb * f - c * e) / np.where(par, 1.0, denom), 0.0, 1.0)
    s0, s1 = -c / a, (bb - c) / a
    lo = np.clip(np.minimum(s0, s1), 0.0, 1.0)
    hi = np.clip(np.maximum(s0, s1), 0.0, 1.0)
    s = np.where(par, (lo + hi) / 2.0, s)
    t = (bb * s + f) / e
    tc = np.clip(t, 0.0, 1.0)
    s = np.where(t != tc, np.clip((bb * tc - c) / a, 0.0, 1.0), s)
    return s, tc


def segment_distances(p1, q1, p2, q2):
    s, t = closest_points(p1, q1, p2, q2)
    c1 = p1 + s[:, None] * (q1 - p1)
    c2 = p2 + t[:, None] * (q2 - p2)
    v = c1 - c2
    dist = np.linalg.norm(v, axis=1)
    return dist, v, s, t


# -------------------------------------------------------------------- the problem

class _Problem:
    """The minimisation in d_f units. Free variables: (across, z) of every interior node."""

    def __init__(self, setup: Setup) -> None:
        self.setup = setup
        d = setup.gauge.diameter
        n = setup.gauge.filaments
        self.n = n
        self.t = stations(setup.length / d, setup.spacing / d)
        self.k = len(self.t) - 1
        (ua, va), (ub, vb) = thread_frames(setup.angle)
        ca, cb = end_sections(n)
        h = setup.push / d
        self.end_heights = (-h / 2.0, h / 2.0)
        self.end_centres = (ca, cb)
        self.f = 2 * n                                      # filaments, A's first
        self.u = np.array([ua] * n + [ub] * n)              # (F, 3)
        self.v = np.array([va] * n + [vb] * n)
        self.thread_of = np.array([0] * n + [1] * n)
        self.w = np.array([setup.weights[0]] * n + [setup.weights[1]] * n)
        ends = np.concatenate([ca, cb])                     # (F, 2)
        heights = np.array([self.end_heights[0]] * n + [self.end_heights[1]] * n)
        self.end_a = ends[:, 0]
        self.end_z = ends[:, 1] + heights
        self.axial = self.t[None, :, None] * self.u[:, None, :]      # (F, K+1, 3)
        k = self.k
        self.seg_fil = np.repeat(np.arange(self.f), k)
        self.seg_node = (np.arange(self.f)[:, None] * (k + 1) + np.arange(k)[None, :]).ravel()
        self.lam_keys = np.zeros(0, dtype=np.int64)         # sorted pair keys
        self.lam_vals = np.zeros(0)                         # their multipliers
        self._roots(ca, cb)
        self._verlet = None
        self.mu = MU_START
        self.evaluations = 0

    def _roots(self, ca: np.ndarray, cb: np.ndarray) -> None:
        """The held ends: where two filaments of a thread touch at an end, neither may leave
        the end toward the other's end point.

        For capsules whose end points P_i, P_j are d_f apart, the squared distance
        |P_i - P_j + s d_i - t d_j|^2 is a convex quadratic in (s, t) and equals d_f^2 at
        (0, 0), so the capsules are clear exactly when (0, 0) is its least point on the box:
        (P_i - P_j) . d_i >= 0 and (P_j - P_i) . d_j >= 0. The distance itself has no slope
        there (it falls only with the square of the tilt), which stalls the multipliers;
        these linear conditions say the same thing with a slope, and are used beside it.
        The distance is still what is checked.
        """
        n, k = self.n, self.k
        f, node, end, direction = [], [], [], []
        for which, c in enumerate((ca, cb)):
            dist = np.linalg.norm(c[:, None] - c[None], axis=-1)
            for i in range(n):
                for j in range(n):
                    if i != j and dist[i, j] <= 1.0 + b.CONTACT_TOLERANCE:
                        for fixed, free in ((0, 1), (k, k - 1)):
                            f.append(which * n + i)
                            node.append(free)
                            end.append(fixed)
                            direction.append((c[i] - c[j]) / dist[i, j])
        self.root_f = np.array(f, dtype=int)
        self.root_node = np.array(node, dtype=int)
        self.root_dir = np.array(direction, dtype=float).reshape(-1, 2)
        self.root_lam = np.zeros(len(f))
        if k < 2:
            self.root_f = self.root_f[:0]
            self.root_node = self.root_node[:0]
            self.root_dir = self.root_dir[:0]
            self.root_lam = self.root_lam[:0]

    def root_values(self, a: np.ndarray, z: np.ndarray) -> np.ndarray:
        """(P_i - P_j)/|P_i - P_j| . (node next to the end - end), in (across, z)."""
        fi, nd = self.root_f, self.root_node
        da = a[fi, nd] - self.end_a[fi]
        dz = z[fi, nd] - self.end_z[fi]
        return self.root_dir[:, 0] * da + self.root_dir[:, 1] * dz

    # ------------------------------------------------------------ coordinates
    def coords(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(across, z), each (F, K + 1), with the fixed ends filled in."""
        x = x.reshape(self.f, self.k - 1, 2)
        a = np.empty((self.f, self.k + 1))
        z = np.empty((self.f, self.k + 1))
        a[:, 0] = a[:, -1] = self.end_a
        z[:, 0] = z[:, -1] = self.end_z
        a[:, 1:-1] = x[:, :, 0]
        z[:, 1:-1] = x[:, :, 1]
        return a, z

    def positions(self, x: np.ndarray) -> np.ndarray:
        a, z = self.coords(x)
        return self.axial + a[:, :, None] * self.v[:, None, :] + z[:, :, None] * ZUP

    def straight(self) -> np.ndarray:
        x = np.empty((self.f, self.k - 1, 2))
        x[:, :, 0] = self.end_a[:, None]
        x[:, :, 1] = self.end_z[:, None]
        return x.ravel()

    def initial(self) -> np.ndarray:
        """Each bundle moved rigidly, A down and B up, along a flat-topped tent: level where
        the two could meet, straight from there to the ends. Clear of the other thread."""
        sec = b.cross_section(self.n, None, 1.0)
        width, thick = sec.width, sec.thickness
        h = self.end_heights[1] - self.end_heights[0]
        lift = max(0.0, (thick + 0.05 - h) / 2.0)
        th = math.radians(self.setup.angle)
        plateau = width / 2.0 * (1.0 + abs(math.cos(th))) / max(math.sin(th), 1e-6) + 1.0
        half = self.t[-1]
        plateau = min(plateau, 0.8 * half)
        tent = np.clip((half - np.abs(self.t)) / (half - plateau), 0.0, 1.0)[1:-1]
        x = self.straight().reshape(self.f, self.k - 1, 2)
        sign = np.where(self.thread_of == 0, -1.0, 1.0)
        x[:, :, 1] += sign[:, None] * lift * tent[None, :]
        return x.ravel()

    # ------------------------------------------------------------- contacts
    def pairs(self, p: np.ndarray, extra: float = 0.0, margin: float = 0.0) -> np.ndarray:
        """Every pair of segments of different filaments whose midpoints are closer than
        d_f + (the longest segment) + extra + margin, as an (M, 2) array of segment
        indices. Two segments closer than d_f + extra are always among them: their
        midpoints are at most half of each segment's length further apart."""
        p0 = p[:, :-1].reshape(-1, 3)
        p1 = p[:, 1:].reshape(-1, 3)
        longest = float(np.linalg.norm(p1 - p0, axis=1).max())
        tree = cKDTree((p0 + p1) / 2.0)
        ij = tree.query_pairs(1.0 + longest + extra + margin + 1e-9, output_type="ndarray")
        if len(ij) == 0:
            return np.zeros((0, 2), dtype=int)
        keep = self.seg_fil[ij[:, 0]] != self.seg_fil[ij[:, 1]]
        return ij[keep]

    def near_pairs(self, p: np.ndarray, extra: float) -> np.ndarray:
        """pairs(p, extra), from a list made with a margin and kept while it still holds
        (a Verlet list): it is made again when a node has moved more than a quarter of the
        margin, or the longest segment has grown by more than half of it, since it was made.
        Then a midpoint that is now within reach was within the list's radius."""
        mid = (p[:, :-1] + p[:, 1:]).reshape(-1, 3) / 2.0
        longest = float(np.linalg.norm(np.diff(p, axis=1), axis=2).max())
        c = self._verlet
        if (c is None or extra > c["extra"]
                or np.abs(p - c["p"]).max() > VERLET_MARGIN / 4.0
                or longest > c["longest"] + VERLET_MARGIN / 2.0):
            ij = self.pairs(p, extra, VERLET_MARGIN)
            c = self._verlet = dict(p=p.copy(), ij=ij, extra=extra, longest=longest)
        ij = c["ij"]
        if not len(ij):
            return ij
        reach = 1.0 + longest + extra + 1e-9
        gap = mid[ij[:, 0]] - mid[ij[:, 1]]
        return ij[np.einsum("ij,ij->i", gap, gap) < reach * reach]

    def distances(self, p: np.ndarray, ij: np.ndarray):
        p0 = p[:, :-1].reshape(-1, 3)
        p1 = p[:, 1:].reshape(-1, 3)
        i, j = ij[:, 0], ij[:, 1]
        return segment_distances(p0[i], p1[i], p0[j], p1[j])

    def key(self, ij: np.ndarray) -> np.ndarray:
        return ij[:, 0].astype(np.int64) * (self.f * self.k) + ij[:, 1]

    def lam_of(self, ij: np.ndarray) -> np.ndarray:
        out = np.zeros(len(ij))
        if not len(self.lam_keys) or not len(ij):
            return out
        key = self.key(ij)
        at = np.clip(np.searchsorted(self.lam_keys, key), 0, len(self.lam_keys) - 1)
        hit = self.lam_keys[at] == key
        out[hit] = self.lam_vals[at[hit]]
        return out

    # ------------------------------------------------------------- objective
    def lengths(self, p: np.ndarray) -> np.ndarray:
        """(F,) filament lengths."""
        return np.linalg.norm(np.diff(p, axis=1), axis=2).sum(axis=1)

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        self.evaluations += 1
        a_, z_ = self.coords(x)
        p = self.axial + a_[:, :, None] * self.v[:, None, :] + z_[:, :, None] * ZUP
        seg = np.diff(p, axis=1)                            # (F, K, 3)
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
            dist, v, s, t = self.distances(p, ij)
            force = np.maximum(0.0, self.lam_of(ij) + self.mu * (1.0 - dist))
            on = force > 0.0
            if on.any():
                val += float((force[on] ** 2).sum() / (2.0 * self.mu))
                fo = force[on]
                n = v[on] / np.maximum(dist[on], 1e-12)[:, None]
                so, to = s[on], t[on]
                ni = self.seg_node[ij[on, 0]]
                nj = self.seg_node[ij[on, 1]]
                # d(value)/d(node) = -force * d(dist)/d(node)
                contrib = [(ni, -(1.0 - so)), (ni + 1, -so), (nj, 1.0 - to), (nj + 1, to)]
                flat = g.reshape(-1, 3)
                size = len(flat)
                for idx, coef in contrib:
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

    # ------------------------------------------------------------- the solve
    def overlaps(self, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        ij = self.pairs(p)
        if not len(ij):
            return ij, np.zeros(0)
        dist = self.distances(p, ij)[0]
        return ij, dist

    def solve(self, x0: np.ndarray, max_rounds: int = 30, target: float = PENETRATION_TARGET,
              settle: float = SETTLED, growth: float = 4.0, mu_max: float = 2e5):
        """Rounds of the augmented Lagrangian. Each round minimises with L-BFGS-B, then
        moves the multipliers (lam <- max(0, lam + mu (d_f - distance))) and, while the
        largest overlap is above target / 2 and did not fall to a quarter, makes mu stiffer.
        Stops when the largest overlap is at most target / 2 and the sum of lengths moved by
        at most settle (relative) in the last round."""
        x = x0.copy()
        rounds = iters = 0
        history, pens = [], []
        prev_pen = math.inf
        for rounds in range(1, max_rounds + 1):
            res = minimize(self.fun, x, jac=True, method="L-BFGS-B",
                           options=dict(maxiter=4000, maxcor=30, ftol=1e-13, gtol=1e-7))
            x = res.x
            iters += int(res.nit)
            p = self.positions(x)
            ij, dist = self.overlaps(p)
            pen = float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0
            total = float(self.lengths(p).sum())
            history.append(total)
            pens.append(pen)
            if len(self.root_f):
                a_, z_ = self.coords(x)
                self.root_lam = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            if len(ij):
                lam = np.maximum(0.0, self.lam_of(ij) + self.mu * (1.0 - dist))
                key = self.key(ij)
                on = lam > 0.0
                order = np.argsort(key[on])
                self.lam_keys, self.lam_vals = key[on][order], lam[on][order]
            else:
                self.lam_keys, self.lam_vals = np.zeros(0, dtype=np.int64), np.zeros(0)
            settled = len(history) >= 2 and abs(history[-1] - history[-2]) <= settle * total
            if pen <= target / 2.0 and settled:
                break
            if pen > target / 2.0 and pen > 0.25 * prev_pen and self.mu < mu_max:
                self.mu = min(mu_max, self.mu * growth)
            prev_pen = pen
        return x, rounds, iters, history, pens


def solve(setup: Setup, initial: np.ndarray | None = None, options: dict | None = None) -> Crossing:
    """Solve the crossing. initial: a previous solution's free coordinates (same N and K).
    options: passed to the rounds (target, settle, max_rounds, ...)."""
    start = time.perf_counter()
    prob = _Problem(setup)
    straight = prob.straight()
    if closest_distance(prob.positions(straight), prob) >= 1.0:
        # A taut filament is straight when nothing is in its way, and straight is shortest:
        # if no two straight filaments overlap, that is the answer.
        x, rounds, iters = straight, 0, 0
        history, pens = [float(prob.lengths(prob.positions(straight)).sum())], [0.0]
    else:
        x0 = prob.initial()
        if initial is not None and initial.shape == x0.shape:
            x0 = initial.copy()
        x, rounds, iters, history, pens = prob.solve(x0, **(options or {}))
    seconds = time.perf_counter() - start
    d = setup.gauge.diameter
    p = prob.positions(x)
    closest = closest_distance(p, prob)
    lengths = prob.lengths(p)
    near = prob.overlaps(p)[1]
    report = SolveReport(
        total_length=float(lengths.sum()) * d,
        objective=float((prob.w * lengths).sum()) * d,
        max_penetration=max(0.0, 1.0 - closest) * d,
        closest=closest * d,
        rounds=rounds, iterations=iters, evaluations=prob.evaluations, seconds=seconds,
        history=tuple(h * d for h in history), penetrations=tuple(q * d for q in pens),
        contacts=int((near <= 1.0 + 1e-3).sum()))
    threads = []
    n = prob.n
    for which, name in enumerate(("A", "B")):
        rows = slice(which * n, (which + 1) * n)
        chains = tuple(b.CapsuleChain(nodes=p[f] * d, radius=d / 2.0)
                       for f in range(rows.start, rows.stop))
        threads.append(CrossedThread(
            name=name, axis=prob.u[rows.start], across=prob.v[rows.start],
            end_height=prob.end_heights[which] * d,
            end_centres=prob.end_centres[which] * d, stations=prob.t * d,
            filaments=chains, weight=setup.weights[which]))
    return Crossing(setup=setup, threads=(threads[0], threads[1]), report=report, free=x)


def closest_distance(p: np.ndarray, prob: _Problem) -> float:
    """The least distance between capsule axes of different filaments, in d_f. Exact: every
    pair closer than d_f is among the KD tree's candidates."""
    ij, dist = prob.overlaps(p)
    return float(dist.min()) if len(dist) else math.inf


# --------------------------------------------------------------- cross-sections

@dataclass(frozen=True)
class Section:
    """A thread cut square to its axis at axial coordinate t."""
    t: float
    centres: np.ndarray             # (N, 2): (across, z) of each filament's centre line
    diameter: float                 # d_f

    @property
    def width(self) -> float:
        return float(np.ptp(self.centres[:, 0])) + self.diameter

    @property
    def thickness(self) -> float:
        return float(np.ptp(self.centres[:, 1])) + self.diameter

    @property
    def ratio(self) -> float:
        return self.width / self.thickness

    @property
    def centre(self) -> tuple[float, float]:
        """The middle of the outline (the bounding box)."""
        c = self.centres
        return (float(c[:, 0].min() + c[:, 0].max()) / 2.0, float(c[:, 1].min() + c[:, 1].max()) / 2.0)


def section_at(thread: CrossedThread, t: float) -> Section:
    """Thread cut by the plane square to its axis at axial coordinate t (mm from the middle).

    Each filament's centre line is a straight segment between two node planes, so its
    crossing point is the linear blend of those two nodes. W is measured along the thread's
    across direction (horizontal), T along z; both are the extent of the centres plus d_f,
    as in Task 075.
    """
    st = thread.stations
    k = int(np.clip(np.searchsorted(st, t) - 1, 0, len(st) - 2))
    w = (t - st[k]) / (st[k + 1] - st[k])
    nodes = thread.nodes()
    pts = (1.0 - w) * nodes[:, k] + w * nodes[:, k + 1]
    centres = np.column_stack([pts @ thread.across, pts[:, 2]])
    return Section(t=float(t), centres=centres, diameter=thread.diameter)


def ratio_profile(thread: CrossedThread, step: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(t, W/T) from one end to the other, every step (default d_f / 4)."""
    half = thread.stations[-1]
    step = thread.diameter / 4.0 if step is None else step
    ts = np.linspace(-half, half, int(round(2 * half / step)) + 1)
    return ts, np.array([section_at(thread, t).ratio for t in ts])


def round_again_at(thread: CrossedThread, limit: float = ROUND_AGAIN) -> float:
    """How far from the middle the section is round again: the least |t| beyond which W/T
    stays at or below limit, on both sides (the larger of the two), in mm."""
    ts, r = ratio_profile(thread)
    out = 0.0
    for side in (ts >= 0.0, ts <= 0.0):
        tt, rr = np.abs(ts[side]), r[side]
        order = np.argsort(tt)
        tt, rr = tt[order], rr[order]
        bad = np.nonzero(rr > limit)[0]
        if len(bad):
            i = bad[-1]
            out = max(out, float(tt[min(i + 1, len(tt) - 1)]))
    return out


# --------------------------------------------------------------------------- table

def describe(c: Crossing) -> str:
    s = c.setup
    d = s.gauge.diameter
    big_d = s.round_diameter
    sec = section_at(c.a, 0.0)
    r = c.report
    changes = ", ".join(f"{q / d:+.1e}" for q in r.last_changes)
    return (f"N = {s.gauge.filaments}  theta = {s.angle:g}  h = {s.push / big_d:g} D  "
            f"L = {s.length / big_d:g} D  K = {len(c.a.stations) - 1}\n"
            f"  A at the crossing: W = {sec.width / d:.3f} d_f  T = {sec.thickness / d:.3f} d_f  "
            f"W/T = {sec.ratio:.3f}  round again at {round_again_at(c.a) / big_d:.2f} D\n"
            f"  sum of lengths = {r.total_length / d:.4f} d_f = {r.total_length / (2 * s.gauge.filaments * s.length):.6f} x 2NL\n"
            f"  largest overlap = {r.max_penetration / d:.2e} d_f  (closest {r.closest / d:.6f} d_f)  "
            f"contacts {r.contacts}\n"
            f"  rounds {r.rounds}  L-BFGS-B iterations {r.iterations}  evaluations {r.evaluations}  "
            f"{r.seconds:.1f} s\n"
            f"  last changes of the sum of lengths: {changes} d_f")


def table() -> None:
    rows = [(90.0, h) for h in (0.0, 0.25, 0.5, 0.75, 1.0)] + [(30.0, 0.0), (60.0, 0.0)]
    print("| θ | h / D | A の W/d_f | T/d_f | W/T | 丸へ戻る距離 x / D | 最大めり込み / d_f | Σℓ / (2NL) | 時間 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for angle, h in rows:
        c = solve(make_setup(10, angle, h))
        s = c.setup
        d = s.gauge.diameter
        sec = section_at(c.a, 0.0)
        r = c.report
        print(f"| {angle:g}° | {h:g} | {sec.width / d:.3f} | {sec.thickness / d:.3f} | {sec.ratio:.3f} | "
              f"{round_again_at(c.a) / s.round_diameter:.2f} | {r.max_penetration / d:.1e} | "
              f"{r.total_length / (2 * s.gauge.filaments * s.length):.6f} | {r.seconds:.1f} 秒 |",
              flush=True)


def main(argv: list[str]) -> None:
    if argv[:1] == ["table"]:
        table()
        return
    c = solve(make_setup())
    print(describe(c))


if __name__ == "__main__":
    main(sys.argv[1:])
