"""Task 095: a repeat of silks solved with every node free in three dimensions (no planes square to the axis).

**What is the same as Tasks 078-094**: the least sum of the silks' lengths, no silk inside another (silks d_f = 1 thick),
no weight, no bending (the author, 2026-12-15: l_b = 0), the repeat (Task 089: the section's end is its start turned by
psi and moved on by L, relabelled by `src` as in Task 092; psi is free). Augmented Lagrangian rounds with Task 078's
targets and stiffening.

**What is new**: where the nodes may be.

- **The nodes** (`Shape`): silk f has its own number of nodes M_f, each with its own (x, y, z). Segment k of the list
  starts at node k. The last segment of a silk ends at the image of the first node of the silk that goes on from it:
  S(p) = R(psi) p + (L, 0, 0), S(first node of src[f]). **The first node of each silk (the cut) is free too.** The
  instructions allow it to keep x = 0 (`hold_cut`), and the first solves did; but a silk that runs along the plane or turns back there is then held
  by it: 1.7 times its tension on 丸源氏 (`cut_force`). Where a silk is cut is now only where its list of nodes begins.
- **Overlaps**: a silk is a chain of capsules. Pairs of segments: both in the section, or one in the section and one in
  the next (the same pairs as the previous section's). Near ones by a KD tree on the midpoints (a Verlet list), the
  distance by `crossing.segment_distances`. Segments of one silk closer than SELF_GAP along it are not a pair; farther
  ones are (a silk may now come back on itself).
- **The spacing**: each round ends with the nodes put back at equal distances along each silk (`resampled`, a cubic
  through the nodes), and a silk whose spacing has grown over s_max gets more. Within a round the sum of lengths does
  not say where along the silk a node sits, so the nodes slide to the bends; a weak spring on the segments' lengths about
  their silk's mean, (k / 2) sum (l - mean)^2, holds them. It is 0 for evenly spaced nodes; `spring_tension` says how far it is
  from that where the solve stops.
- **Passing through**: no node moves more than STEP = d_f / 4 in one update. Between two updates every point of a silk
  moves in a straight line by at most the largest node's move, so two silks (least distance `near`) cannot have
  crossed while near > 2 x move: checked at every update (`margin`, the least near - 2 move of the run) and at every
  resampling. After every round the silks' windings about each other are also compared with the first shape's
  (`windings`, for silks that may turn back along the axis: Berger & Prior's sum over the monotone pieces).

Units: d_f = 1.
"""
from __future__ import annotations

import math
import os
import sys
import time
from dataclasses import dataclass, replace

import numpy as np
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task076"))
sys.path.insert(0, os.path.join(_SCRIPTS, "task075"))
import crossing as cr  # noqa: E402

S_MAX = 0.5                             # d_f: the longest a segment may be (Task 081's spacing)
STEP = 0.25                             # d_f: the farthest a node may move in one update (Task 041)
SPRING = 200.0                          # per d_f: the spacing's spring (2, 10, 50, 200 tried on 八つ金剛 4 D; the results)
SELF_GAP = 2.0                          # d_f along a silk: nearer segments of the same silk are not a pair
MARGIN = 0.4                            # d_f: the Verlet list's slack
MU_START, MU_GROWTH, MU_MAX = 640.0, 4.0, 2e5     # Task 090's first stiffness; Task 078's growth and end
TARGET = cr.PENETRATION_TARGET          # 1e-3 d_f
SETTLED = cr.SETTLED                    # 2e-6
MEMORY = 30
CHUNKS = 8


class OutOfTime(RuntimeError):
    pass


class PassedThrough(RuntimeError):
    pass


def rotated(p: np.ndarray, psi: float) -> np.ndarray:
    c, s = math.cos(psi), math.sin(psi)
    return np.stack([p[..., 0], c * p[..., 1] - s * p[..., 2], s * p[..., 1] + c * p[..., 2]], axis=-1)


# ------------------------------------------------------------------------------------ the shape

@dataclass
class Shape:
    p: np.ndarray                       # (N, 3): the nodes, silk after silk
    off: np.ndarray                     # (F + 1,): silk f's nodes are off[f] .. off[f + 1] - 1
    src: np.ndarray                     # (F,): silk f goes on as silk src[f] of the next section
    psi: float                          # rad
    L: float                            # d_f: the section's length along the axis

    @property
    def count(self) -> np.ndarray:
        return np.diff(self.off)

    @property
    def silks(self) -> int:
        return len(self.off) - 1

    def image(self, q: np.ndarray, copies: int = 1) -> np.ndarray:
        out = rotated(q, copies * self.psi)
        out[..., 0] += copies * self.L
        return out

    def ends(self) -> np.ndarray:
        """(F, 3): each silk's last point, the image of the first node of the silk it goes on as."""
        return self.image(self.p[self.off[self.src]])

    def chain(self, f: int) -> np.ndarray:
        """(M_f + 1, 3): the silk's nodes and its last point."""
        return np.concatenate([self.p[self.off[f]:self.off[f + 1]], self.image(self.p[self.off[self.src[f]]][None])])

    def followed(self, f: int, copies: int) -> np.ndarray:
        """The silk that starts as f, followed through `copies` sections."""
        out, g = [], f
        for c in range(copies):
            out.append(self.image(self.p[self.off[g]:self.off[g + 1]], c))
            g = int(self.src[g])
        out.append(self.image(self.p[self.off[g]][None], copies))
        return np.concatenate(out)

    def lengths(self) -> np.ndarray:
        a, b = self.segments()
        ell = np.linalg.norm(np.concatenate([self.p, self.ends()])[b] - self.p[a], axis=1)
        return np.add.reduceat(ell, self.off[:-1])

    def spacings(self) -> np.ndarray:
        a, b = self.segments()
        return np.linalg.norm(np.concatenate([self.p, self.ends()])[b] - self.p[a], axis=1)

    def segments(self) -> tuple[np.ndarray, np.ndarray]:
        """Segment k runs from node k to node b[k]; the ends are numbered N + f."""
        n = len(self.p)
        b = np.arange(1, n + 1)
        b[self.off[1:] - 1] = n + np.arange(self.silks)
        return np.arange(n), b


def from_chains(chains: list[np.ndarray], src: np.ndarray, psi: float, L: float) -> Shape:
    """Each chain with its last point (which is dropped: the repeat gives it)."""
    off = np.concatenate([[0], np.cumsum([len(c) - 1 for c in chains])])
    return Shape(np.concatenate([c[:-1] for c in chains]), off, np.asarray(src, dtype=int), float(psi), float(L))


def from_planes(t: np.ndarray, yz: np.ndarray, psi: float, src: np.ndarray, s_max: float = S_MAX) -> Shape:
    """A solve on planes (nodes (F, n + 1, 2) at x = t) with new nodes at equal distances along each silk's own straight
    pieces."""
    chains = []
    for q in yz:
        p = np.column_stack([t - t[0], q])
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        m = int(math.ceil(u[-1] / s_max - 1e-9))
        at = np.linspace(0.0, u[-1], m + 1)
        chains.append(np.stack([np.interp(at, u, p[:, c]) for c in range(3)], axis=1))
    return from_chains(chains, src, psi, float(t[-1] - t[0]))


def _hermite(u: np.ndarray, q: np.ndarray, at: np.ndarray) -> np.ndarray:
    """The cubic through q(u) with each node's slope that of the parabola through it and its two neighbours (u, q with a
    node more at either end than is read)."""
    h = np.diff(u)
    d = np.diff(q, axis=0) / h[:, None]
    m = np.zeros_like(q)
    m[1:-1] = (h[1:, None] * d[:-1] + h[:-1, None] * d[1:]) / (h[:-1] + h[1:])[:, None]
    m[0], m[-1] = d[0], d[-1]
    k = np.clip(np.searchsorted(u, at, side="right") - 1, 0, len(u) - 2)
    w = ((at - u[k]) / h[k])[:, None]
    hk = h[k][:, None]
    return ((1 + 2 * w) * (1 - w) ** 2 * q[k] + w * (1 - w) ** 2 * hk * m[k]
            + w * w * (3 - 2 * w) * q[k + 1] - w * w * (1 - w) * hk * m[k + 1])


@dataclass
class Resampled:
    shape: Shape
    moved: float                        # the farthest a point of a silk went (the two polylines, distance along alike)
    slid: float                         # the farthest a node went along
    added: int                          # nodes
    changed: np.ndarray                 # silks whose number of nodes changed


def resampled(sh: Shape, s_max: float = S_MAX, cubic: bool = True) -> Resampled:
    """The nodes put back at equal distances along each silk, the cut where it is; more of them where the spacing has
    grown over s_max (and fewer where it has shrunk under 0.8 s_max)."""
    before = np.empty(sh.silks, dtype=int)
    before[sh.src] = np.arange(sh.silks)
    chains, moved, slid, changed = [], 0.0, 0.0, []
    for f in range(sh.silks):
        c = sh.chain(f)
        g = before[f]
        prev = sh.image(sh.p[sh.off[g + 1] - 1][None], -1)                       # S^-1 of the silk's node before
        nxt = sh.image(sh.p[sh.off[sh.src[f]] + 1][None])
        q = np.concatenate([prev, c, nxt])
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        u -= u[1]
        ell = u[-2]
        m = len(c) - 1
        new = m
        if ell / m > s_max * (1 + 1e-9) or ell / m < 0.8 * s_max:
            new = int(math.ceil(ell / s_max - 1e-9))
        if new != m:
            changed.append(f)
        at = np.linspace(0.0, ell, new + 1)
        if cubic:
            out = _hermite(u, q, at)
        else:
            out = np.stack([np.interp(at, u, q[:, k]) for k in range(3)], axis=1)
        out[0], out[-1] = c[0], c[-1]
        uc = u[1:-1]
        old_at = np.stack([np.interp(at, uc, c[:, k]) for k in range(3)], axis=1)
        new_at = np.stack([np.interp(uc, at, out[:, k]) for k in range(3)], axis=1)
        moved = max(moved, float(np.linalg.norm(out - old_at, axis=1).max()), float(np.linalg.norm(new_at - c, axis=1).max()))
        if new == m:
            slid = max(slid, float(np.abs(at - uc).max()))
        chains.append(out)
    shape = from_chains(chains, sh.src, sh.psi, sh.L)
    return Resampled(shape, moved, slid, len(shape.p) - len(sh.p), np.array(changed, dtype=int))


# ---------------------------------------------------------------------------------- the windings

def _pieces(line: np.ndarray) -> list[tuple[int, int, int]]:
    """The monotone pieces of a line along x: (first node, last node, +1 or -1)."""
    sg = np.sign(np.diff(line[:, 0]))
    sg[sg == 0] = 1
    cut = np.nonzero(sg[1:] != sg[:-1])[0] + 1
    edge = np.concatenate([[0], cut, [len(sg)]])
    return [(int(a), int(b), int(sg[a])) for a, b in zip(edge[:-1], edge[1:])]


def cut_planes(shapes: list[Shape], tries: int = 200) -> tuple[list[tuple[float, np.ndarray]], int]:
    """Planes x0 such that every pair of silks has one that both cross once in every shape: [(x0, (F,) the silks that do)],
    and the pairs left without one. Most often one plane does for all."""
    L, n = shapes[0].L, shapes[0].silks
    at = (np.arange(tries) + 0.5) / tries * L + 0.5 * L
    once = np.ones((tries, n), dtype=bool)
    for s in shapes:
        for f in range(n):
            x = s.followed(f, 3)[:, 0]
            lo, hi = np.minimum(x[:-1], x[1:]), np.maximum(x[:-1], x[1:])
            once[:, f] &= np.count_nonzero((lo[None] <= at[:, None]) & (at[:, None] < hi[None]), axis=1) == 1
    need = np.triu(np.ones((n, n), dtype=bool), 1)
    out = []
    while need.any() and len(out) < 12:
        gain = [int((need & (o[:, None] & o[None, :])).sum()) for o in once]
        i = int(np.argmax(gain))
        if gain[i] == 0:
            break
        out.append((float(at[i]), once[i].copy()))
        need &= ~(once[i][:, None] & once[i][None, :])
    return out, int(need.sum())


def windings(sh: Shape, x0: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """((F, F) turns of the line from silk i to silk j over the axis from x0 to x0 + L, the silks' (y, z) at x0 and at
    x0 + L). Silks named as at x = 0. A silk that turns back along the axis is cut into monotone pieces, each pair of
    pieces counted over the x they share, with the product of their signs (Berger & Prior 2006): the net winding, which
    does not change unless one silk goes through the other."""
    x1 = x0 + sh.L
    owner, sign, data, marks = [], [], [], [np.array([x0, x1])]
    for f in range(sh.silks):
        line = sh.followed(f, 3)
        for a, b, s in _pieces(line):
            q = line[a:b + 1][::s]
            if q[-1, 0] <= x0 or q[0, 0] >= x1 or q[-1, 0] - q[0, 0] < 1e-12:
                continue
            owner.append(f)
            sign.append(s)
            data.append(q)
            marks.append(q[(q[:, 0] > x0) & (q[:, 0] < x1), 0])
    grid = np.unique(np.concatenate(marks))
    owner, sign = np.array(owner), np.array(sign, dtype=float)
    yz = np.full((len(data), len(grid), 2), np.nan)
    for i, q in enumerate(data):
        on = (grid >= q[0, 0] - 1e-12) & (grid <= q[-1, 0] + 1e-12)
        for c in (0, 1):
            yz[i, on, c] = np.interp(grid[on], q[:, 0], q[:, 1 + c])
    w = np.zeros((len(data), len(data)))
    for a in range(0, len(grid) - 1, 400):
        part = yz[:, a:min(a + 401, len(grid))]
        for i in range(len(data)):
            rel = part[i + 1:] - part[i]
            u, v = rel[:, :-1], rel[:, 1:]
            t = np.arctan2(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0], (u * v).sum(axis=-1))
            w[i, i + 1:] += np.nansum(t, axis=1)
    w = (w + w.T) * sign[:, None] * sign[None, :] / (2.0 * math.pi)
    out = np.zeros((sh.silks, sh.silks))
    np.add.at(out, (owner[:, None], owner[None, :]), w)
    np.fill_diagonal(out, 0.0)
    at0, at1 = np.zeros((sh.silks, 2)), np.zeros((sh.silks, 2))
    for i in range(len(data)):
        if not np.isnan(yz[i, 0, 0]):
            at0[owner[i]] = yz[i, 0]
        if not np.isnan(yz[i, -1, 0]):
            at1[owner[i]] = yz[i, -1]
    return out, at0, at1


def twist(a: Shape, b: Shape) -> tuple[float, int, str]:
    """Task 089's `twist` for silks that may turn back: each pair's winding in a less in b, the ends closed the short way:
    whole numbers, not 0 where the way from b to a takes a silk through another. Each pair is cut at a plane that both
    its silks cross once (`cut_planes`). (the largest, pairs off by 1/2 or more and pairs that could not be cut, where)."""
    planes, left = cut_planes([a, b])
    n = a.silks
    d = np.zeros((n, n))
    have = np.eye(n, dtype=bool)
    for x0, on in planes:
        wa, a0, a1 = windings(a, x0)
        wb, b0, b1 = windings(b, x0)
        e = wa - wb
        for pa, pb, s in ((a0, b0, 1.0), (a1, b1, -1.0)):
            ra, rb = pa[None] - pa[:, None], pb[None] - pb[:, None]
            e = e + s * np.angle(np.exp(1j * (np.arctan2(ra[..., 1], ra[..., 0]) - np.arctan2(rb[..., 1], rb[..., 0])))) / (2 * math.pi)
        new = on[:, None] & on[None, :] & ~have
        d[new] = e[new]
        have |= new
    np.fill_diagonal(d, 0.0)
    return (float(np.abs(d).max()), int(np.count_nonzero(np.triu(np.abs(d) > 0.5))) + left,
            f"planes {len(planes)}" + (f", {left} pairs not cut" if left else ""))


# ------------------------------------------------------------------------------------ the problem

_POOL = None


def _pool(threads: int):
    global _POOL
    if _POOL is None or _POOL._max_workers != threads:
        from concurrent.futures import ThreadPoolExecutor
        _POOL = ThreadPoolExecutor(threads)
    return _POOL


class Free:
    """The minimisation over every node's (x, y, z) and psi: v = (nodes, psi's change x scale)."""

    def __init__(self, sh: Shape, s_max: float = S_MAX, spring: float = SPRING, threads: int = 1,
                 deadline: float = math.inf, hold_cut: bool = False) -> None:
        self.hold_cut = hold_cut
        self.s_max, self.spring, self.threads, self.deadline = s_max, spring, threads, deadline
        self.mu, self.dia = MU_START, 1.0
        self.lam = {}                               # (i, j) arrays and their multipliers
        self.pair_i = self.pair_j = np.zeros(0, dtype=int)
        self.pair_lam = np.zeros(0)
        self.evaluations = 0
        self.take(sh)

    def take(self, sh: Shape) -> None:
        self.sh = sh
        self.n = len(sh.p)
        self.f = sh.silks
        self.a, self.b = sh.segments()
        self.silk = np.repeat(np.arange(self.f), sh.count)
        self.k = np.arange(self.n) - sh.off[self.silk]
        self.first = sh.off[:-1]
        self.scale = float(np.sqrt((sh.p[self.first, 1:] ** 2).sum()))
        self.near_list = None
        self.q_nodes = self.n + self.f               # nodes of one section with its silks' last points
        self.a2 = np.concatenate([self.a, self.a + self.q_nodes])
        self.b2 = np.concatenate([self.b, self.b + self.q_nodes])
        self.gap = int(math.ceil(SELF_GAP / max(1e-9, float(np.median(sh.spacings())))))

    # ---- the variables

    def start(self) -> np.ndarray:
        return np.append(self.sh.p.ravel(), 0.0)

    def psi_of(self, v: np.ndarray) -> float:
        return self.sh.psi + float(v[-1]) / self.scale

    def shape_of(self, v: np.ndarray) -> Shape:
        return replace(self.sh, p=v[:-1].reshape(-1, 3).copy(), psi=self.psi_of(v))

    def points(self, v: np.ndarray) -> np.ndarray:
        """(2 (N + F), 3): the section's nodes, its silks' last points, and the next section's of both."""
        p = v[:-1].reshape(-1, 3)
        psi, L = self.psi_of(v), self.sh.L
        e = rotated(p[self.first[self.sh.src]], psi)
        e[:, 0] += L
        one = np.concatenate([p, e])
        two = rotated(one, psi)
        two[:, 0] += L
        return np.concatenate([one, two])

    # ---- the pairs

    def pairs(self, q: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
        """(i, j): segment i of the section and segment j (j >= N: segment j - N of the next section) whose midpoints are
        within reach of each other; each pair of silks' places counted once."""
        mid = 0.5 * (q[self.a2] + q[self.b2])
        n = self.n
        far = mid[:n, 0].max() + reach
        use = np.concatenate([np.arange(n), n + np.nonzero(mid[n:, 0] < far)[0]])
        ij = cKDTree(mid[use]).query_pairs(reach, output_type="ndarray")
        i, j = use[ij[:, 0]], use[ij[:, 1]]
        i, j = np.minimum(i, j), np.maximum(i, j)
        on = i < n
        i, j = i[on], j[on]
        nxt = j >= n
        jj = j - n * nxt
        si, sj = self.silk[i], self.silk[jj]
        apart = np.where(nxt, np.where(sj == self.sh.src[si], self.sh.count[si] - self.k[i] + self.k[jj], 10 ** 9),
                         np.where(si == sj, np.abs(self.k[i] - self.k[jj]), 10 ** 9))
        on = apart > self.gap
        return i[on], j[on]

    def listed(self, q: np.ndarray) -> dict:
        c = self.near_list
        ell = np.linalg.norm(q[self.b] - q[self.a], axis=1)
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        if (c is None or extra > c["extra"] + 1e-12 or float(((q - c["q"]) ** 2).sum(axis=1).max()) > (MARGIN / 4.0) ** 2
                or float((ell - c["ell"]).max()) > MARGIN / 4.0):
            reach = self.dia + float(ell.max()) + extra + MARGIN
            i, j = self.pairs(q, reach)
            lam = np.zeros(len(i))
            if len(self.pair_i) and len(i):
                key, have = i * (2 * self.n) + j, self.pair_i * (2 * self.n) + self.pair_j
                at = np.clip(np.searchsorted(have, key), 0, len(have) - 1)
                hit = have[at] == key
                lam[hit] = self.pair_lam[at[hit]]
            c = self.near_list = dict(q=q.copy(), ell=ell, extra=extra, i=i, j=j, lam=lam)
        return c

    def _piece(self, q: np.ndarray, mid: np.ndarray, half: np.ndarray, c: dict, sl: slice, extra: float):
        i, j, lam = c["i"][sl], c["j"][sl], c["lam"][sl]
        n = self.n
        gap = mid[i] - mid[j]
        reach = self.dia + half[i] + half[j - n * (j >= n)] + extra + 1e-9
        on = np.einsum("ij,ij->i", gap, gap) < reach * reach
        i, j, lam = i[on], j[on], lam[on]
        if not len(i):
            return 0.0, None, math.inf, None
        ia, ib, ja, jb = self.a2[i], self.b2[i], self.a2[j], self.b2[j]
        dist, v, s, t = cr.segment_distances(q[ia], q[ib], q[ja], q[jb])
        low = float(dist.min())
        force = np.maximum(0.0, lam + self.mu * (self.dia - dist))
        on = force > 0.0
        kept = (i, j, dist, force, s, t)
        if not on.any():
            return 0.0, None, low, kept
        fo = force[on]
        u = v[on] * (fo / np.maximum(dist[on], 1e-12))[:, None]
        so, to = s[on][:, None], t[on][:, None]
        idx = np.concatenate([ia[on], ib[on], ja[on], jb[on]])
        vec = np.concatenate([-(1.0 - so) * u, -so * u, (1.0 - to) * u, to * u])
        g = np.stack([np.bincount(idx, weights=vec[:, k], minlength=len(q)) for k in range(3)], axis=1)
        return float((fo ** 2).sum() / (2.0 * self.mu)), g, low, kept

    def contacts(self, q: np.ndarray):
        c = self.listed(q)
        mid = 0.5 * (q[self.a2] + q[self.b2])
        half = 0.5 * np.linalg.norm(q[self.b] - q[self.a], axis=1)
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        cut = np.linspace(0, len(c["i"]), CHUNKS + 1).astype(int)
        parts = [slice(x, y) for x, y in zip(cut[:-1], cut[1:])]
        if self.threads > 1:
            return list(_pool(self.threads).map(lambda sl: self._piece(q, mid, half, c, sl, extra), parts))
        return [self._piece(q, mid, half, c, sl, extra) for sl in parts]

    # ---- the function

    def fun(self, v: np.ndarray) -> tuple[float, np.ndarray]:
        if time.perf_counter() > self.deadline:
            raise OutOfTime()
        self.evaluations += 1
        q = self.points(v)
        n, m = self.n, self.q_nodes
        seg = q[self.b] - q[self.a]
        ell = np.linalg.norm(seg, axis=1)
        mean = np.add.reduceat(ell, self.first) / self.sh.count
        off = ell - mean[self.silk]
        val = float(ell.sum()) + 0.5 * self.spring * float((off ** 2).sum())
        unit = seg * ((1.0 + self.spring * off) / ell)[:, None]
        g = np.zeros_like(q)
        g[self.a] -= unit
        np.add.at(g, self.b, unit)
        self.near = 1.0
        for val_, g_, low, _ in self.contacts(q):
            val += val_
            self.near = min(self.near, low)
            if g_ is not None:
                g += g_
        return val, self._back(g, q, self.psi_of(v))

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        """The gradient on the nodes and psi from the one on all the points (the next section's are the section's turned,
        a silk's last point the first of another turned)."""
        n, m = self.n, self.q_nodes
        two, at = g[m:], q[m:]
        d_psi = float((two[:, 2] * at[:, 1] - two[:, 1] * at[:, 2]).sum())
        one = g[:m] + rotated(two, -psi)
        e, at = one[n:], q[n:m]
        d_psi += float((e[:, 2] * at[:, 1] - e[:, 1] * at[:, 2]).sum())
        body = one[:n]
        np.add.at(body, self.first[self.sh.src], rotated(e, -psi))
        self.cut_pull = body[self.first, 0].copy()
        if self.hold_cut:
            body[self.first, 0] = 0.0
        return np.append(body.ravel(), d_psi / self.scale)

    # ---- one round: L-BFGS with the step held

    def descend(self, v: np.ndarray, iterations: int, ftol: float = 1e-11, window: int = 100):
        """L-BFGS from v. Every update: no point moves more than STEP, and near - 2 x its move stays over 0.
        (v, value, iterations, the least near - 2 move, why it stopped)."""
        val, g = self.fun(v)
        near = self.near
        S, Y, rho = [], [], []
        vals = [val]
        margin = math.inf
        self.best = v
        why = "回数"
        it = 0
        for it in range(1, iterations + 1):
            d = -g
            al = []
            for s, y, r in zip(reversed(S), reversed(Y), reversed(rho)):
                a = r * float(s @ d)
                al.append(a)
                d -= a * y
            if S:
                d *= 1.0 / (rho[-1] * float(Y[-1] @ Y[-1]))
            else:
                d *= min(1.0, 1.0 / max(1e-12, float(np.abs(g).max()))) * 0.01
            for (s, y, r), a in zip(zip(S, Y, rho), reversed(al)):
                d += s * (a - r * float(y @ d))
            slope = float(g @ d)
            if slope >= 0.0:
                S, Y, rho = [], [], []
                d = -g * 1e-4
                slope = float(g @ d)
            q0 = self.points(v)
            t = 1.0
            far = float(np.linalg.norm(self.points(v + d) - q0, axis=1).max())
            cap = min(STEP, 0.45 * near)
            if far > cap:
                t = cap / far * 0.999
            ok = False
            for _ in range(25):
                w = v + t * d
                move = float(np.linalg.norm(self.points(w) - q0, axis=1).max())
                if move > cap:
                    t *= 0.9 * cap / move
                    continue
                new, gn = self.fun(w)
                if new <= val + 1e-4 * t * slope:
                    ok = True
                    break
                q = -slope * t * t / (2.0 * max(1e-300, new - val - slope * t))
                t = min(0.5 * t, max(0.1 * t, q))
            if not ok:
                if S:
                    S, Y, rho = [], [], []
                    continue
                why = "下がらない"
                break
            margin = min(margin, near - 2.0 * move)
            s, y = w - v, gn - g
            sy = float(s @ y)
            if sy > 1e-10 * float(np.linalg.norm(s) * np.linalg.norm(y)):
                S.append(s)
                Y.append(y)
                rho.append(1.0 / sy)
                if len(S) > MEMORY:
                    S.pop(0), Y.pop(0), rho.pop(0)
            v, val, g, near = w, new, gn, self.near
            self.best = v
            vals.append(val)
            if len(vals) > window and vals[-window - 1] - val < ftol * window * abs(val):
                why = "落ち着いた"
                break
        return v, val, it, margin, why

    # ---- the multipliers

    def overlap(self, v: np.ndarray) -> float:
        low = min(part[2] for part in self.contacts(self.points(v)))
        return max(0.0, self.dia - low)

    def update(self, v: np.ndarray) -> None:
        """The multipliers from this round's forces (Task 076's: lambda = max(0, lambda + mu (d_f - dist)))."""
        i, j, f = [], [], []
        for part in self.contacts(self.points(v)):
            if part[3] is None:
                continue
            on = part[3][3] > 0.0
            i.append(part[3][0][on])
            j.append(part[3][1][on])
            f.append(part[3][3][on])
        self._keep(np.concatenate(i), np.concatenate(j), np.concatenate(f))

    def _keep(self, i: np.ndarray, j: np.ndarray, lam: np.ndarray) -> None:
        key = i * (2 * self.n) + j
        key, inv = np.unique(key, return_inverse=True)
        self.pair_lam = np.bincount(inv, weights=lam, minlength=len(key))
        self.pair_i, self.pair_j = key // (2 * self.n), key % (2 * self.n)
        self.near_list = None

    def respaced(self, v: np.ndarray, cubic: bool = True) -> Resampled:
        """The shape with its nodes put back at equal distances, the multipliers carried to the segments now there."""
        old = self.shape_of(v)
        r = resampled(old, self.s_max, cubic)
        i, j, lam = self.pair_i, self.pair_j, self.pair_lam
        n0, silk, k, m0 = self.n, self.silk, self.k, old.count
        self.take(r.shape)
        if len(i):
            m1 = r.shape.count
            to = r.shape.off[silk] + np.minimum(((k + 0.5) / m0[silk] * m1[silk]).astype(int), m1[silk] - 1)
            nxt = j >= n0
            i2, j2 = to[i], to[j - n0 * nxt] + self.n * nxt
            same = ~nxt
            i2, j2 = np.where(same, np.minimum(i2, j2), i2), np.where(same, np.maximum(i2, j2), j2)
            self._keep(i2, j2, lam)
        return r

    # ---- what the devices hold back

    def spring_tension(self, v: np.ndarray) -> float:
        """The largest |k (l - mean)|: how far a silk's tension is from 1 where the spacing's spring pulls."""
        sh = self.shape_of(v)
        ell = sh.spacings()
        return self.spring * float(np.abs(ell - (np.add.reduceat(ell, sh.off[:-1]) / sh.count)[self.silk]).max())

    def cut_force(self, v: np.ndarray) -> float:
        """The largest force along x left on the cut nodes (the silk's tension is 1): what holding their x holds back, or
        (free) how far from rest they are."""
        self.fun(v)
        return float(np.abs(self.cut_pull).max())


# --------------------------------------------------------------------------------------- the solve

@dataclass
class Done:
    shape: Shape
    why: str                            # settled / time / rounds / passed
    rounds: list                        # one dict a round
    seconds: float
    evaluations: int
    margin: float                       # the least near - 2 move over every update and resampling


def solve(sh: Shape, log, limit: float, threads: int = 1, s_max: float = S_MAX, spring: float = SPRING, mu: float = MU_START,
          iterations: int = 2000, max_rounds: int = 60, first: Shape | None = None, keep=None, cubic: bool = True,
          hold_cut: bool = False) -> Done:
    """Rounds until the overlap is under TARGET / 2 and the sum of lengths has settled (Task 078's rule). `first`: the
    shape the windings are compared with; `keep(shape, rounds)`: called after every round."""
    clock = time.perf_counter()
    prob = Free(sh, s_max, spring, threads, clock + limit, hold_cut)
    prob.mu = mu
    first = first or sh
    v = prob.start()
    rounds, margin, prev_pen, prev_sum = [], math.inf, math.inf, None
    why = "rounds"
    for r in range(1, max_rounds + 1):
        t0 = time.perf_counter()
        try:
            v, val, its, m, stop = prob.descend(v, iterations)
        except OutOfTime:
            why = "time"
            v = prob.best
            prob.deadline = math.inf
            its, m, stop = 0, math.inf, "時間切れ"
        margin = min(margin, m)
        pen = prob.overlap(v)
        shape = prob.shape_of(v)
        total = float(shape.lengths().sum())
        tens, cut = prob.spring_tension(v), prob.cut_force(v)
        tw = twist(shape, first)
        back = int(np.count_nonzero(np.diff(np.concatenate([shape.p, shape.ends()])[:, 0][np.stack(shape.segments())], axis=0) < 0))
        row = dict(round=r, mu=prob.mu, iterations=its, sum=total, overlap=pen, spring=tens, cut=cut, twist=tw[1], twist_max=tw[0],
                   back=back, nodes=len(shape.p), margin=m, seconds=time.perf_counter() - clock)
        mu_was = prob.mu
        if why != "time":
            prob.update(v)
            res = prob.respaced(v, cubic)
            v2 = prob.start()
            pen2 = prob.overlap(v2)
            near = prob.dia - pen
            margin = min(margin, near - 2.0 * res.moved)
            row.update(moved=res.moved, slid=res.slid, added=res.added, sum_after=float(res.shape.lengths().sum()), overlap_after=pen2)
            v = v2
        rounds.append(row)
        log(f"    round {r}: mu {mu_was:g}, {its} iterations ({stop}), sum {total:.3f}, overlap {pen:.2e}, nodes {row['nodes']}, "
            f"spring {tens:.3f}, cut {cut:.3f}, backward segments {back}, wound otherwise {tw[1]} ({tw[0]:.2f}; {tw[2]}), margin {margin:.2f}"
            + (f"; respaced: sum {row['sum_after'] - total:+.4f}, overlap {row['overlap_after']:.2e}, moved {row['moved']:.3f}, "
               f"slid {row['slid']:.3f}, nodes {row['added']:+d}" if "moved" in row else "")
            + f"; {time.perf_counter() - t0:.0f} s, {time.perf_counter() - clock:.0f} s so far")
        if keep is not None:
            keep(shape, rounds)
        if tw[1] > 0 or margin <= 0.0:
            return Done(shape, "passed", rounds, time.perf_counter() - clock, prob.evaluations, margin)
        if why == "time":
            break
        settled = prev_sum is not None and abs(total - prev_sum) <= SETTLED * total
        if pen <= TARGET / 2.0 and settled:
            why = "settled"
            break
        if pen > TARGET / 2.0 and pen > 0.25 * prev_pen and prob.mu < MU_MAX:
            prob.mu = min(MU_MAX, prob.mu * MU_GROWTH)
        prev_pen, prev_sum = pen, total
    return Done(shape, why, rounds, time.perf_counter() - clock, prob.evaluations, margin)


# ---------------------------------------------------------------------------------------- the files

def save(path: str, sh: Shape, **more) -> None:
    np.savez(path, p=sh.p, off=sh.off, src=sh.src, psi=sh.psi, L=sh.L, **more)


def load(path: str) -> tuple[Shape, dict]:
    with np.load(path, allow_pickle=False) as f:
        g = {k: (f[k].item() if f[k].ndim == 0 else f[k]) for k in f.files}
    return Shape(g.pop("p"), g.pop("off"), g.pop("src"), g.pop("psi"), g.pop("L")), g
