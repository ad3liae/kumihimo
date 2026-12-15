"""Task 077: can two bundles, held at both ends and turned at one, make a two-ply yarn?

    python3 Scripts/task077/yarn.py                      # one solve: N = 10, T = 1
    python3 Scripts/task077/yarn.py --n 10 --turns 2     # another
    python3 Scripts/task077/yarn.py table --jobs 5       # the results table (kept in .build/task077/cache)

Each bundle is one thread of Task 075: N silk filaments, each a chain of capsules
(Scripts/task075/bundle.py). Bundle P and bundle Q run along x from -L/2 to +L/2.

**The ends.** At x = -L/2 each bundle's section is the best known circle packing
(Task 075's round end); the two packings' circles (diameter D) touch, side by side along y:
P's centre at y = -D/2, Q's at +D/2, z = 0. Q's packing is P's turned half way round the x
axis, so that the whole problem is the same seen from P or from Q. At x = +L/2 the same
arrangement as a whole is turned about the x axis by 2 pi T: the grip that holds both
ends, turned T times. T > 0 turns y toward z (right-handed about +x; seen from the +x end
looking back, counter-clockwise).

**No weight, no gravity, no time.** As in Task 076: every filament is pulled with the same
tension and the contacts are frictionless, so the resting shape is the one with the least
sum of filament lengths among those where no two capsules of different filaments overlap.
It is solved once with Task 076's augmented Lagrangian (L-BFGS-B, near pairs from a KD
tree); its rounds and iterations are steps of the minimisation, not instants.

**Which way round is set by the first shape.** The ends alone cannot tell 2 pi T from
2 pi T +- 2 pi, so the first shape is P and Q wound T times round the x axis: every
section is the end's arrangement turned by the angle reached there (a double helix of
radius D/2, each bundle's section turned with it). Nothing passes through anything while
it is solved (the overlap is kept below 1e-3 d_f), so the winding stays.

The nodes of a filament stay on the planes x = t_k (Task 076's stations): a node moves in
y and z, not along x. There are as many capsules as the whole number nearest L / s, but at
least CAPSULES_PER_TURN for every turn, so that the grip turns by at most 15 deg from one
node plane to the next (a chain of straight capsules cuts the corners of a helix).

Units of the arguments and the results are those of the gauge's d_f (mm). Inside, d_f = 1.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_HERE, "..", "task076"))   # after this folder: all have a view.py
import crossing as cr  # noqa: E402

b = cr.b
DEFAULT_TURNS = 1.0
TURNS_RANGE = (0.0, 4.0)
DEFAULT_LENGTH_IN_D = 8.0
CAPSULES_PER_TURN = 24          # at least this many capsules for every turn of the grip
PENETRATION_TARGET = cr.PENETRATION_TARGET
MIDDLE = 0.5                    # the measures use the middle half of the length
STEP_CAP = 0.25                 # no node moves further than this (d_f) in one Newton step
INNER = "lbfgsb"                # the minimisation inside a round: Task 076's L-BFGS-B
REPO = os.path.abspath(os.path.join(_HERE, "..", ".."))
CACHE = os.path.join(REPO, ".build", "task077", "cache")
X = np.array([1.0, 0.0, 0.0])


# ------------------------------------------------------------------------------ setup

@dataclass(frozen=True)
class Setup:
    """What is asked for. Lengths in mm (the gauge's units)."""
    gauge: b.Gauge
    turns: float                    # T: the grip at x = +L/2 is turned by 2 pi T
    length: float                   # L
    spacing: float                  # the requested node spacing s
    per_turn: int = CAPSULES_PER_TURN

    @property
    def round_diameter(self) -> float:
        """D: the diameter of the round end."""
        return b.round_ratio(self.gauge.filaments) * self.gauge.diameter

    @property
    def capsules(self) -> int:
        """K, capsules per filament: the whole number nearest L / s, but at least per_turn
        for every turn."""
        k = max(1, round(self.length / self.spacing))
        return max(k, math.ceil(abs(self.turns) * self.per_turn - 1e-9))


def make_setup(n: int = 10, turns: float = DEFAULT_TURNS, length_in_d: float = DEFAULT_LENGTH_IN_D,
               spacing_in_df: float = 1.0, per_turn: int = CAPSULES_PER_TURN) -> Setup:
    """A setup with L in round diameters D and s in d_f."""
    g = b.gauge_for(n)
    big_d = b.round_ratio(n) * g.diameter
    return Setup(gauge=g, turns=float(turns), length=length_in_d * big_d,
                 spacing=spacing_in_df * g.diameter, per_turn=int(per_turn))


def turn(yz: np.ndarray, angle) -> np.ndarray:
    """(y, z) points (..., 2) turned about the x axis by angle (y toward z)."""
    c, s = np.cos(angle), np.sin(angle)
    y, z = yz[..., 0], yz[..., 1]
    return np.stack([c * y - s * z, s * y + c * z], axis=-1)


def packing(n: int) -> np.ndarray:
    """(N, 2): Task 075's round end, centred on its enclosing circle, in d_f."""
    sec = b.cross_section(n, None, 1.0)
    c = sec.centres
    if sec.enclosing_centre is not None:
        c = c - np.array(sec.enclosing_centre)
    return c


def left_ends(n: int) -> tuple[np.ndarray, np.ndarray]:
    """(y, z) of P's and of Q's filaments at x = -L/2, in d_f: the two packings' circles
    touch on the x axis; Q's is P's turned half way round it."""
    p = packing(n) + np.array([-b.round_ratio(n) / 2.0, 0.0])
    return p, -p


# ------------------------------------------------------------------------- results

@dataclass(frozen=True)
class Bundle:
    name: str                       # "P" or "Q"
    left: np.ndarray                # (N, 2): (y, z) of each filament at x = -L/2, mm
    right: np.ndarray               # (N, 2): at x = +L/2
    stations: np.ndarray            # (K + 1,): x of each node plane, mm
    filaments: tuple[b.CapsuleChain, ...]

    @property
    def diameter(self) -> float:
        return 2.0 * self.filaments[0].radius

    def nodes(self) -> np.ndarray:
        """(N, K + 1, 3)."""
        return np.stack([ch.nodes for ch in self.filaments])


@dataclass(frozen=True)
class Yarn:
    setup: Setup
    bundles: tuple[Bundle, Bundle]
    report: cr.SolveReport
    free: np.ndarray                # the solution's free coordinates, in d_f

    @property
    def p(self) -> Bundle:
        return self.bundles[0]

    @property
    def q(self) -> Bundle:
        return self.bundles[1]


# -------------------------------------------------------------------- the problem

class _TwistProblem(cr._Problem):
    """Task 076's minimisation (the objective, the near pairs, the rounds) with these ends:
    all 2N filaments along x, P's first; the ends at x = +L/2 are those at -L/2 turned."""

    def __init__(self, setup: Setup) -> None:      # sets what 076's methods use; does not call 076's
        self.setup = setup
        d = setup.gauge.diameter
        n = setup.gauge.filaments
        self.n = n
        self.k = k = setup.capsules
        self.t = np.linspace(-setup.length / d / 2.0, setup.length / d / 2.0, k + 1)
        self.f = f = 2 * n
        self.u = np.tile(X, (f, 1))
        self.v = np.tile(np.array([0.0, 1.0, 0.0]), (f, 1))
        self.thread_of = np.array([0] * n + [1] * n)
        self.w = np.ones(f)
        self.twist = 2.0 * math.pi * setup.turns
        left = np.concatenate(left_ends(n))
        right = turn(left, self.twist)
        self.ends = (left, right)
        self.end_a, self.end_z = left[:, 0], left[:, 1]           # (076's names: the left end)
        self.axial = self.t[None, :, None] * self.u[:, None, :]
        self.seg_fil = np.repeat(np.arange(f), k)
        self.seg_node = (np.arange(f)[:, None] * (k + 1) + np.arange(k)[None, :]).ravel()
        self.lam_keys = np.zeros(0, dtype=np.int64)
        self.lam_vals = np.zeros(0)
        self._held_ends()
        self._verlet = None
        self.mu = cr.MU_START
        self.evaluations = 0

    def _held_ends(self) -> None:
        """Task 076's linear conditions at the held ends (crossing._Problem._roots): where
        two filaments touch at an end, neither may leave the end toward the other's end
        point. Here the two ends differ (the right one is turned), so each condition keeps
        its own end point."""
        f, node, direction, at = [], [], [], []
        if self.k >= 2:
            for e, free in ((self.ends[0], 1), (self.ends[1], self.k - 1)):
                dist = np.linalg.norm(e[:, None] - e[None], axis=-1)
                for i in range(self.f):
                    for j in range(self.f):
                        if i != j and dist[i, j] <= 1.0 + b.CONTACT_TOLERANCE:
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
        """Every section is the left end's arrangement turned by the angle the grip reaches
        there: P and Q wound T times round the x axis, each bundle turning with them."""
        phi = self.twist * np.arange(1, self.k) / self.k
        x = turn(self.ends[0][:, None, :], phi[None, :])            # (F, K - 1, 2)
        return x.ravel()

    # ------------------------------------------------- the inner solve: Newton
    def _var_index(self) -> np.ndarray:
        """(F, K + 1): the index of a node's first free coordinate (y), or -1 at the ends."""
        idx = np.full((self.f, self.k + 1), -1, dtype=np.int64)
        idx[:, 1:-1] = (np.arange(self.f)[:, None] * (self.k - 1) + np.arange(self.k - 1)[None, :]) * 2
        return idx

    def hessian(self, x: np.ndarray):
        """A positive semi-definite stand-in for the Hessian of fun at x (sparse, CSC).

        The lengths' part is exact: a segment of length l and direction u (weight w) adds
        w (I - u u^T) / l on its two nodes' (y, z), with the signs of a difference. A
        pressing capsule pair adds mu J^T J, J the gradient of its distance (Gauss-Newton:
        the curvature of the distance itself, which lowers the stiffness sideways, is left
        out, so the matrix never loses positiveness). A pressing held-end condition adds
        mu d d^T."""
        from scipy import sparse
        idx = self._var_index()
        a_, z_ = self.coords(x)
        p = self.axial + a_[:, :, None] * self.v[:, None, :] + z_[:, :, None] * cr.ZUP
        rows, cols, vals = [], [], []

        def add_blocks(n0, n1, blocks):
            """blocks (M, 2, 2) between variable nodes n0 and n1 (flat node numbers)."""
            i0, i1 = idx.ravel()[n0], idx.ravel()[n1]
            ok = (i0 >= 0) & (i1 >= 0)
            i0, i1, blk = i0[ok], i1[ok], blocks[ok]
            for r in range(2):
                for c in range(2):
                    rows.append(i0 + r)
                    cols.append(i1 + c)
                    vals.append(blk[:, r, c])

        seg = np.diff(p, axis=1)
        ell = np.linalg.norm(seg, axis=2)
        u = (seg / ell[:, :, None])[:, :, 1:]                      # (F, K, 2): (y, z)
        h = (self.w[:, None, None, None] / ell[:, :, None, None]
             * (np.eye(2)[None, None] - u[..., :, None] * u[..., None, :])).reshape(-1, 2, 2)
        n0 = (np.arange(self.f)[:, None] * (self.k + 1) + np.arange(self.k)[None, :]).ravel()
        add_blocks(n0, n0, h)
        add_blocks(n0 + 1, n0 + 1, h)
        add_blocks(n0, n0 + 1, -h)
        add_blocks(n0 + 1, n0, -h)

        lam_max = float(self.lam_vals.max()) if len(self.lam_vals) else 0.0
        ij = self.near_pairs(p, lam_max / self.mu)
        if len(ij):
            dist, v, s, t = self.distances(p, ij)
            force = np.maximum(0.0, self.lam_of(ij) + self.mu * (1.0 - dist))
            on = force > 0.0
            if on.any():
                nrm = (v[on] / np.maximum(dist[on], 1e-12)[:, None])[:, 1:]   # (M, 2)
                so, to = s[on], t[on]
                ni, nj = self.seg_node[ij[on, 0]], self.seg_node[ij[on, 1]]
                nodes = (ni, ni + 1, nj, nj + 1)
                coefs = (1.0 - so, so, -(1.0 - to), -to)
                outer = self.mu * nrm[:, :, None] * nrm[:, None, :]
                for na, ca in zip(nodes, coefs):
                    for nb, cb in zip(nodes, coefs):
                        add_blocks(na, nb, (ca * cb)[:, None, None] * outer)
        if len(self.root_f):
            push = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            on = push > 0.0
            if on.any():
                dvec = self.root_dir[on]
                nflat = self.root_f[on] * (self.k + 1) + self.root_node[on]
                add_blocks(nflat, nflat, self.mu * dvec[:, :, None] * dvec[:, None, :])
        size = self.f * (self.k - 1) * 2
        hm = sparse.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                               shape=(size, size)).tocsc()
        return hm

    def newton(self, x: np.ndarray, max_iter: int = 300, step_cap: float = STEP_CAP,
               ftol: float = 1e-13, gtol: float = 1e-7) -> tuple[np.ndarray, int]:
        """Minimise fun from x with Newton steps on the stand-in Hessian, each step no
        longer than step_cap for any node (so no filament can jump through another between
        two looks) and cut back by halves until the value falls enough (Armijo)."""
        from scipy.sparse.linalg import spsolve
        val, grad = self.fun(x)
        it = 0
        for it in range(1, max_iter + 1):
            if np.abs(grad).max() <= gtol:
                break
            hm = self.hessian(x)
            reg = 1e-10 * max(1.0, float(np.abs(hm.diagonal()).max()))
            step = spsolve(hm + reg * _identity(hm.shape[0]), -grad)
            slope = float(grad @ step)
            if not np.all(np.isfinite(step)) or slope >= 0.0:
                step, slope = -grad, -float(grad @ grad)
            longest = float(np.linalg.norm(step.reshape(-1, 2), axis=1).max())
            if longest > step_cap:
                step *= step_cap / longest
                slope *= step_cap / longest
            alpha = 1.0
            for _ in range(40):
                new_val, new_grad = self.fun(x + alpha * step)
                if new_val <= val + 1e-4 * alpha * slope:
                    break
                alpha *= 0.5
            else:
                break
            x = x + alpha * step
            drop = val - new_val
            val, grad = new_val, new_grad
            if drop <= ftol * max(1.0, abs(val)):
                break
        return x, it

    def solve(self, x0: np.ndarray, max_rounds: int = 30, target: float = PENETRATION_TARGET,
              settle: float = cr.SETTLED, growth: float = 4.0, mu_max: float = 2e5,
              inner: str = INNER):
        """Task 076's rounds of the augmented Lagrangian (crossing._Problem.solve): the
        same multipliers, stiffening and stopping. The minimisation inside a round is
        L-BFGS-B (inner="lbfgsb", Task 076's, the default) or Newton's (inner="newton",
        only to compare: it lands in other local minima, see the task's results)."""
        if inner == "lbfgsb":
            return super().solve(x0, max_rounds=max_rounds, target=target, settle=settle,
                                 growth=growth, mu_max=mu_max)
        if inner != "newton":
            raise ValueError(f"inner must be lbfgsb or newton, got {inner!r}")
        x = x0.copy()
        rounds = iters = 0
        history, pens = [], []
        prev_pen = math.inf
        for rounds in range(1, max_rounds + 1):
            x, nit = self.newton(x)
            iters += nit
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


def _identity(n: int):
    from scipy import sparse
    return sparse.identity(n, format="csc")


def solve(setup: Setup, initial: np.ndarray | None = None, options: dict | None = None) -> Yarn:
    """Solve the yarn. initial: a previous solution's free coordinates (same N and K).
    options: passed to the rounds (target, settle, max_rounds, inner, ...)."""
    start = time.perf_counter()
    prob = _TwistProblem(setup)
    x0 = prob.initial()
    if setup.turns == 0.0 and cr.closest_distance(prob.positions(x0), prob) >= 1.0 - 1e-9:
        # Not turned: every filament straight from end to end, and none overlap. Straight
        # is shortest, so that is the answer.
        x, rounds, iters = x0, 0, 0
        history, pens = [float(prob.lengths(prob.positions(x0)).sum())], [0.0]
    else:
        if initial is not None and initial.shape == x0.shape:
            x0 = initial.copy()
        x, rounds, iters, history, pens = prob.solve(x0, **(options or {}))
    seconds = time.perf_counter() - start
    d = setup.gauge.diameter
    report = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations, seconds=seconds,
                  history=tuple(h * d for h in history), penetrations=tuple(q * d for q in pens))
    return _assemble(setup, prob, x, report)


def _assemble(setup: Setup, prob: _TwistProblem, x: np.ndarray, done: dict) -> Yarn:
    """The Yarn of the free coordinates x (d_f), with the counts of the solve that made it."""
    d = setup.gauge.diameter
    p = prob.positions(x)
    closest = cr.closest_distance(p, prob)
    lengths = prob.lengths(p)
    near = prob.overlaps(p)[1]
    report = cr.SolveReport(
        total_length=float(lengths.sum()) * d, objective=float((prob.w * lengths).sum()) * d,
        max_penetration=max(0.0, 1.0 - closest) * d, closest=closest * d,
        rounds=int(done["rounds"]), iterations=int(done["iterations"]),
        evaluations=int(done["evaluations"]), seconds=float(done["seconds"]),
        history=tuple(done["history"]), penetrations=tuple(done["penetrations"]),
        contacts=int((near <= 1.0 + 1e-3).sum()))
    n = prob.n
    bundles = []
    for which, name in enumerate(("P", "Q")):
        rows = slice(which * n, (which + 1) * n)
        chains = tuple(b.CapsuleChain(nodes=p[i] * d, radius=d / 2.0) for i in range(rows.start, rows.stop))
        bundles.append(Bundle(name=name, left=prob.ends[0][rows] * d, right=prob.ends[1][rows] * d,
                              stations=prob.t * d, filaments=chains))
    return Yarn(setup=setup, bundles=(bundles[0], bundles[1]), report=report, free=x)


# --------------------------------------------------------------------------- cache

def cache_path(setup: Setup, inner: str = INNER, cache: str = CACHE) -> str:
    d = setup.gauge.diameter
    big_d = setup.round_diameter
    name = (f"n{setup.gauge.filaments}_t{setup.turns:g}_l{setup.length / big_d:g}"
            f"_s{setup.spacing / d:g}_k{setup.capsules}_{inner}.npz")
    return os.path.join(cache, name)


def load_or_solve(setup: Setup, inner: str = INNER, cache: str | None = CACHE,
                  refresh: bool = False) -> Yarn:
    """A solve kept in .build/task077/cache/ (the free coordinates and the solve's counts),
    so that the view and the sheets need not solve again what the table solved. The file
    name holds every input; delete the folder after changing how the yarn is solved."""
    if cache is None:
        return solve(setup, options=dict(inner=inner))
    path = cache_path(setup, inner, cache)
    if os.path.exists(path) and not refresh:
        with np.load(path) as f:
            done = {k: f[k] for k in ("rounds", "iterations", "evaluations", "seconds",
                                      "history", "penetrations")}
            x = f["free"]
        return _assemble(setup, _TwistProblem(setup), x, done)
    yarn = solve(setup, options=dict(inner=inner))
    os.makedirs(cache, exist_ok=True)
    r = yarn.report
    np.savez(path, free=yarn.free, rounds=r.rounds, iterations=r.iterations,
             evaluations=r.evaluations, seconds=r.seconds, history=np.array(r.history),
             penetrations=np.array(r.penetrations))
    return yarn


# ------------------------------------------------------------------------ measures

def plane_cut(bundle: Bundle, x: float) -> np.ndarray:
    """(N, 2): (y, z) of each filament's centre line in the plane x (between two node planes
    a centre line is straight, so this is the blend of its two nodes)."""
    st = bundle.stations
    k = int(np.clip(np.searchsorted(st, x) - 1, 0, len(st) - 2))
    w = (x - st[k]) / (st[k + 1] - st[k])
    nodes = bundle.nodes()
    pts = (1.0 - w) * nodes[:, k] + w * nodes[:, k + 1]
    return pts[:, 1:]


def centroid(bundle: Bundle, x: float) -> np.ndarray:
    """(y, z) of the bundle's centroid (the mean of its filaments' centres) in the plane x."""
    return plane_cut(bundle, x).mean(axis=0)


def centroid_path(bundle: Bundle) -> tuple[np.ndarray, np.ndarray]:
    """(x, (y, z)) of the centroid at every node plane."""
    return bundle.stations, bundle.nodes()[:, :, 1:].mean(axis=0)


def winding(bundle: Bundle) -> tuple[np.ndarray, np.ndarray]:
    """(x, psi): the centroid's angle about the x axis, unwound, at every node plane."""
    x, c = centroid_path(bundle)
    return x, np.unwrap(np.arctan2(c[:, 1], c[:, 0]))


def pair_windings(yarn: Yarn) -> np.ndarray:
    """(2N, 2N): how many turns each filament makes about each other one, end to end (P's
    filaments first). From one node plane to the next both centre lines are straight, so
    the line between them turns by exactly the angle between its two ends there; the sum
    of those angles is exact. Turning the grip T times turns every pair T times, so every
    entry is T unless something passed through something while it was solved."""
    nodes = np.concatenate([bd.nodes() for bd in yarn.bundles])[:, :, 1:]      # (F, K + 1, 2)
    rel = nodes[None, :, :, :] - nodes[:, None, :, :]                         # (F, F, K + 1, 2)
    a, c = rel[:, :, :-1], rel[:, :, 1:]
    cross = a[..., 0] * c[..., 1] - a[..., 1] * c[..., 0]
    dot = (a * c).sum(axis=-1)
    out = np.arctan2(cross, dot).sum(axis=-1) / (2.0 * math.pi)
    np.fill_diagonal(out, yarn.setup.turns)
    return out


@dataclass(frozen=True)
class PlySection:
    """A bundle cut square to its centroid's path, at the centroid in the plane x.

    n points from this bundle's centroid toward the other's (made square to the path);
    w = t x n. T is measured along n (toward the partner), W along w, both as the extent of
    the filaments' centres plus d_f (Task 075's way)."""
    x: float
    centre: np.ndarray              # (3,)
    tangent: np.ndarray             # (3,) unit
    toward: np.ndarray              # (3,) unit, n
    across: np.ndarray              # (3,) unit, w
    centres: np.ndarray             # (N, 2): (w, n) of each filament, about the centre
    diameter: float

    @property
    def width(self) -> float:
        return float(np.ptp(self.centres[:, 0])) + self.diameter

    @property
    def thickness(self) -> float:
        return float(np.ptp(self.centres[:, 1])) + self.diameter

    @property
    def ratio(self) -> float:
        return self.width / self.thickness


def ply_section(yarn: Yarn, which: str, x: float) -> PlySection:
    """Cut bundle `which` ("P" or "Q") square to its centroid's path at the plane x."""
    me, other = (yarn.p, yarn.q) if which == "P" else (yarn.q, yarn.p)
    st = me.stations
    h = float(st[1] - st[0])
    x = float(np.clip(x, st[0] + h, st[-1] - h))
    c = np.concatenate([[x], centroid(me, x)])
    ahead = np.concatenate([[x + h], centroid(me, x + h)])
    behind = np.concatenate([[x - h], centroid(me, x - h)])
    t = ahead - behind
    t /= np.linalg.norm(t)
    to = np.concatenate([[x], centroid(other, x)]) - c
    n = to - (to @ t) * t
    n /= np.linalg.norm(n)
    w = np.cross(t, n)
    pts = []
    for nodes in me.nodes():
        s = (nodes - c) @ t
        j = np.nonzero(s[:-1] * s[1:] <= 0.0)[0]
        if not len(j):
            continue
        a = s[j] / np.where(s[j] == s[j + 1], 1.0, s[j] - s[j + 1])
        q = nodes[j] + a[:, None] * (nodes[j + 1] - nodes[j])
        pts.append(q[np.argmin(np.linalg.norm(q - c, axis=1))])
    rel = np.array(pts) - c
    return PlySection(x=x, centre=c, tangent=t, toward=n, across=w,
                      centres=np.column_stack([rel @ w, rel @ n]), diameter=me.diameter)


@dataclass(frozen=True)
class Measures:
    """Means over the middle half of the length (|x| <= L/4), so the ends do not count."""
    turns_wound: float              # P's centroid's turns about x, end to end (= T if it held)
    pitch: float                    # x for one turn of P's centroid (from the slope), mm
    radius: float                   # r: the centroids' distance from the x axis, mm
    alpha: float                    # the twist angle, degrees: tan(alpha) = 2 pi r / pitch
    width: float                    # P's W, mm
    thickness: float                # P's T, mm
    ratio: float                    # mean of P's W/T
    q_ratio: float                  # mean of Q's W/T (the same, by the symmetry)
    total_over_2nl: float           # sum of lengths / (2 N L)
    hand: str                       # "Z" (right-handed helix), "S", or "-" (not wound)


def measure(yarn: Yarn) -> Measures:
    s = yarn.setup
    x, psi = winding(yarn.p)
    mid = np.abs(x) <= MIDDLE * s.length / 2.0 + 1e-9
    slope = float(np.polyfit(x[mid], psi[mid], 1)[0])
    pitch = 2.0 * math.pi / abs(slope) if abs(slope) > 1e-12 else math.inf
    cp = centroid_path(yarn.p)[1][mid]
    cq = centroid_path(yarn.q)[1][mid]
    radius = float(np.concatenate([np.linalg.norm(cp, axis=1), np.linalg.norm(cq, axis=1)]).mean())
    alpha = math.degrees(math.atan2(2.0 * math.pi * radius, pitch)) if math.isfinite(pitch) else 0.0
    sp = [ply_section(yarn, "P", xi) for xi in x[mid]]
    sq = [ply_section(yarn, "Q", xi) for xi in x[mid]]
    wound = float(psi[-1] - psi[0]) / (2.0 * math.pi)
    hand = "-" if abs(wound) < 1e-6 else ("Z" if slope > 0 else "S")
    return Measures(turns_wound=wound, pitch=pitch, radius=radius, alpha=alpha,
                    width=float(np.mean([q.width for q in sp])),
                    thickness=float(np.mean([q.thickness for q in sp])),
                    ratio=float(np.mean([q.ratio for q in sp])),
                    q_ratio=float(np.mean([q.ratio for q in sq])),
                    total_over_2nl=yarn.report.total_length / (2 * s.gauge.filaments * s.length),
                    hand=hand)


# --------------------------------------------------------------------------- table

def describe(y: Yarn, inner: str = INNER) -> str:
    s = y.setup
    d = s.gauge.diameter
    big_d = s.round_diameter
    m = measure(y)
    r = y.report
    changes = ", ".join(f"{q / d:+.1e}" for q in r.last_changes)
    pitch = f"{m.pitch / big_d:.3f} D" if math.isfinite(m.pitch) else "-"
    even = f"{s.length / s.turns / big_d:.3f} D" if s.turns else "-"
    off = float(np.abs(pair_windings(y) - s.turns).max())
    return (f"N = {s.gauge.filaments}  T = {s.turns:g}  L = {s.length / big_d:g} D  K = {s.capsules}"
            f"  (D = {big_d / d:.3f} d_f)\n"
            f"  wound {m.turns_wound:+.4f} turns ({m.hand}); every pair of filaments within "
            f"{off:.1e} turns of T\n"
            f"  pitch {pitch} (L/T = {even})  r = {m.radius / big_d:.4f} D  alpha = {m.alpha:.2f} deg\n"
            f"  P square to its path: W = {m.width / d:.3f} d_f  T = {m.thickness / d:.3f} d_f  "
            f"W/T = {m.ratio:.3f}  (Q {m.q_ratio:.3f})\n"
            f"  sum of lengths = {r.total_length / d:.4f} d_f = {m.total_over_2nl:.6f} x 2NL\n"
            f"  largest overlap = {r.max_penetration / d:.2e} d_f  (closest {r.closest / d:.6f} d_f)  "
            f"contacts {r.contacts}\n"
            f"  rounds {r.rounds}  {inner} iterations {r.iterations}  evaluations {r.evaluations}  "
            f"{r.seconds:.1f} s\n"
            f"  last changes of the sum of lengths: {changes or '-'} d_f")


TABLE_TURNS = (0.0, 0.5, 1.0, 2.0, 3.0, 4.0)
TABLE_HEADER = ("| T（回） | ピッチ / D | r / D | α（°） | P の W/T | Σℓ / 2NL | 最大めり込み / d_f | 時間 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- |")


def table_row(y: Yarn) -> str:
    s = y.setup
    d = s.gauge.diameter
    big_d = s.round_diameter
    m = measure(y)
    pitch = f"{m.pitch / big_d:.3f}" if math.isfinite(m.pitch) else "—"
    return (f"| {s.turns:g} | {pitch} | {m.radius / big_d:.4f} | {m.alpha:.1f} | {m.ratio:.3f} | "
            f"{m.total_over_2nl:.6f} | {y.report.max_penetration / d:.1e} | {y.report.seconds:.0f} 秒 |")


def _table_job(job: tuple) -> str:
    n, t, inner, refresh = job
    y = load_or_solve(make_setup(n, t), inner=inner, refresh=refresh)
    return table_row(y)


def table(n: int = 10, turns=TABLE_TURNS, inner: str = INNER, jobs: int = 1,
          refresh: bool = False) -> None:
    """The results table (N = 10, L = 8 D). Solves are kept in the cache; jobs > 1 solves
    that many T at once, each in its own process (the times are then measured side by side)."""
    print(TABLE_HEADER, flush=True)
    work = [(n, t, inner, refresh) for t in turns]
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(jobs) as ex:
            for row in ex.map(_table_job, work):
                print(row, flush=True)
    else:
        for job in work:
            print(_table_job(job), flush=True)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="?", default="one", choices=("one", "table"))
    ap.add_argument("--n", type=int, default=10, help="filaments in each bundle N")
    ap.add_argument("--turns", type=float, default=DEFAULT_TURNS, help="turns of the grip T")
    ap.add_argument("--length", type=float, default=DEFAULT_LENGTH_IN_D, help="length L, in D")
    ap.add_argument("--spacing", type=float, default=1.0, help="node spacing s, in d_f")
    ap.add_argument("--per-turn", type=int, default=CAPSULES_PER_TURN, help="capsules per turn, at least")
    ap.add_argument("--inner", default=INNER, choices=("lbfgsb", "newton"),
                    help="the minimisation inside a round (default Task 076's L-BFGS-B)")
    ap.add_argument("--jobs", type=int, default=1, help="table: solve this many T at once")
    ap.add_argument("--refresh", action="store_true", help="table: solve again what the cache holds")
    a = ap.parse_args(argv)
    if a.what == "table":
        table(a.n, inner=a.inner, jobs=a.jobs, refresh=a.refresh)
        return
    setup = make_setup(a.n, a.turns, a.length, a.spacing, a.per_turn)
    print(describe(solve(setup, options=dict(inner=a.inner)), a.inner))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
