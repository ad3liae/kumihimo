"""Task 089: 八つ金剛組's stage two (the silks, N = 10) solved as the repeat of the braid's settled middle.

    .build/task075/venv/bin/python Scripts/task089/periodic.py solve --lam 4 [--threads 4]
    .build/task075/venv/bin/python Scripts/task089/periodic.py table [--lam 4] [--no-pictures]
    .build/task075/venv/bin/python Scripts/task089/periodic.py bends

**The section** is two cycles of Task 087's stage one (4 D, inside, psi = 0) where it has settled: of the cycle
pairs a, a + 1 from 087's settled cycle on (the pair after it inside the frozen cycles too), the one whose next pair is
its own copy most closely. Two cycles take every yarn back to its own place (one takes yarn i to yarn i + 4's).

**The repeat**: the section's last plane is its first plane turned by psi (and 2 lambda on). Planes 0 .. 2 k1 - 1 are
free, psi is free too (x[-1], scaled as Task 083's free turn), and plane 2 k1 is plane 0 turned by psi. The lengths are
summed over the section only. The overlaps are summed over the section and the next section's first COPY planes
(plane 0 .. COPY turned by psi, 2 lambda on): each pair of capsules counted once, with one capsule at least in the
section. Nothing is held: no end conditions (Task 076's roots).

**The first shape**: the silks laid the way Task 078 lays (`lay_on_paths`, swept square to the path) on the whole of
087's run, and the section cut out of it (so that the laying's flat ends are far away). The laid section's last
plane is not quite its first turned by 087's psi; the difference is shared out along the section in a straight line
(each silk by its own), and the sharing out is checked to take no silk through another. Every silk is then the silk
of the same number in the same yarn at both ends. The silks are grown from the tube's size by 1.1 a step to d_f
(Task 088's window 0, Task 078's rounds and jammed rule). 60 minutes.

**Bends** (the instructions' 2.): the radius of each yarn's centre line, Task 087's 2 D and 4 D stage one, against the
bundle's radius D / 2; and where Task 088's 2 D window 0 jammed.

Units: d_f = 1; x along the section from its first plane.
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
sys.path.insert(0, os.path.join(_SCRIPTS, "task088"))
import silk_windows as sw  # noqa: E402  (Task 088; through it Task 087's stage one and stage two)

w, two87, ft, br, pp, oi, sv1 = sw.w, sw.two87, sw.ft, sw.br, sw.pp, sw.oi, sw.sv1
cr = br.cr

METHOD = "8S"
YARNS = 8
CYCLES = 2                              # the section: two cycles take every yarn back to its own place
COPY = 8                                # planes of the next section beside it (a capsule reaches 1 / h = 4.2 planes)
LIMIT = 60 * 60                         # s: a solve
TOLERANCE = 1e-3                        # d_f
THROWN = sw.THROWN                      # D
SECTIONS_READ = 5                       # sections copied for the band and colour period (10 cycles)
BUILD = os.path.join(ft.REPO, ".build", "task089")
oi.BUILD = BUILD
oi.use(w.READING)                       # logs to .build/task089/logs/inside
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")
STOPPED_088_2D = os.path.join(sw.RUNS, "silks_8S_lam2_n10_stopped.npz")


class PassedThrough(RuntimeError):
    """A silk went through another: in making the first shape, or in the solve."""


# ----------------------------------------------------------------------------- the problem

class Periodic(sv1.Problem):
    """Task 081's problem (076's objective, 078's pairs, 081's pieces, threads and clock) over one section of a
    repeat. x = planes 0 .. n - 1 of every silk, then psi's change x scale (Task 083's: x[-1] moving by 1 moves plane
    0's nodes by 1 in all). The problem's own planes are the section's n + 1 and the next section's COPY after it:
    plane n + i is plane i turned by psi."""

    def __init__(self, stations: np.ndarray, first: np.ndarray, psi0: float, deadline: float = math.inf,
                 threads: int = 1, copy: int = COPY) -> None:
        n = len(stations) - 1
        h = float(stations[1] - stations[0])
        ext_t = np.concatenate([stations, stations[-1] + h * np.arange(1, copy + 1)])
        ext = np.concatenate([first[:, :n], ft.turned(first[:, :copy + 1], psi0)], axis=1)
        super().__init__(ext_t, ext, deadline, threads)
        self.home, self.copy, self.psi0 = n, copy, psi0
        self.scale = float(np.sqrt((first[:, 0] ** 2).sum()))
        self.root_f = np.zeros(0, dtype=int)
        self.root_node = np.zeros(0, dtype=int)
        self.root_dir = np.zeros((0, 2))
        self.root_at = np.zeros((0, 2))
        self.root_lam = np.zeros(0)
        self.in_home = (np.arange(self.f * self.k) % self.k) < n      # capsule j of a silk: planes j, j + 1

    def psi_of(self, x: np.ndarray) -> float:
        return self.psi0 + float(x[-1]) / self.scale

    def coords(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        body = x[:-1].reshape(self.f, self.home, 2)
        yz = np.concatenate([body, ft.turned(body[:, :self.copy + 1], self.psi_of(x))], axis=1)
        return yz[..., 0], yz[..., 1]

    def section(self, x: np.ndarray) -> np.ndarray:
        """(F, n + 1, 2): the section, its last plane the first turned by psi."""
        a, z = self.coords(x)
        return np.stack([a, z], axis=2)[:, :self.home + 1]

    def initial(self) -> np.ndarray:
        return np.append(self.first[:, :self.home].ravel(), 0.0)

    def pairs(self, p: np.ndarray, extra: float = 0.0, margin: float = 0.0) -> np.ndarray:
        ij = super().pairs(p, extra, margin)
        if not len(ij):
            return ij
        return ij[self.in_home[ij[:, 0]] | self.in_home[ij[:, 1]]]

    def lengths(self, p: np.ndarray) -> np.ndarray:
        return np.linalg.norm(np.diff(p[:, :self.home + 1], axis=1), axis=2).sum(axis=1)

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        """Task 081's Problem.fun with the lengths over the section only, the next section's planes moved with plane
        0 .. COPY and psi, and no end conditions."""
        if time.perf_counter() > self.deadline:
            raise sv1.OutOfTime()
        self.last_x = x
        self.evaluations += 1
        n = self.home
        a_, z_ = self.coords(x)
        p = self.axial + a_[:, :, None] * self.v[:, None, :] + z_[:, :, None] * cr.ZUP
        seg = np.diff(p[:, :n + 1], axis=1)
        ell = np.linalg.norm(seg, axis=2)
        unit = seg / ell[:, :, None]
        val = float(ell.sum())
        g = np.zeros_like(p)
        g[:, :n] -= unit
        g[:, 1:n + 1] += unit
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
        gyz = np.stack([np.einsum("fkc,fc->fk", g, self.v), g[:, :, 2]], axis=2)
        psi = self.psi_of(x)
        body = gyz[:, :n].copy()
        moved = gyz[:, n:]
        body[:, :self.copy + 1] += ft.turned(moved, -psi)
        d_psi = float((-moved[..., 0] * z_[:, n:] + moved[..., 1] * a_[:, n:]).sum())
        return val, np.append(body.ravel(), d_psi / self.scale)


def problem_at(t: np.ndarray, yz: np.ndarray, psi: float, size: float = 1.0) -> tuple[Periodic, np.ndarray]:
    """A Periodic problem at a solved section (psi as solved): (problem, its p3)."""
    prob = Periodic(t, yz, psi)
    prob.dia = size
    return prob, prob.positions(prob.initial())


# ---------------------------------------------------------------------- the section, the first shape

def stage_one(lam: float) -> w.Run:
    return w.load(METHOD, lam)


def plane_misfit(r: w.Run, a: int) -> tuple[float, float]:
    """(psi, the largest distance over the pair's planes between the next pair and this pair turned by psi, d_f):
    psi from the pair's first planes."""
    k1 = r.k1
    psi, _ = ft.end_turn(r.nodes[:, a * k1], r.nodes[:, (a + CYCLES) * k1])
    here = r.nodes[:, a * k1:(a + CYCLES) * k1 + 1]
    there = r.nodes[:, (a + CYCLES) * k1:(a + 2 * CYCLES) * k1 + 1]
    return psi, float(np.linalg.norm(ft.turned(here, psi) - there, axis=-1).max())


def section_of(lam: float) -> tuple[w.Run, int, float, float, list]:
    """(stage one, the section's first cycle a, psi (rad, 087's over two cycles), its misfit d_f, all tried)."""
    r = stage_one(lam)
    at = w.settled_at(w.cycle_rows(r))
    tried = [(a,) + plane_misfit(r, a) for a in range(at, r.frozen - 2 * CYCLES + 1)]
    a, psi, fit = min(tried, key=lambda q: q[2])
    return r, a, psi, fit, tried


def laid_section(lam: float, r: w.Run, a: int):
    """The silks laid on the whole of 087's run, cut to the section: (laid (F, n + 1, 2), x (from the section's first
    plane), yarn_of, ply_of, shrink)."""
    planes = r.nodes.shape[1]
    b = w.braid_of(METHOD, lam, (planes - 1) // r.k1)
    t = np.arange(planes) * r.h
    laid, yarn_of, ply_of = br.lay_on_paths(b, SimpleNamespace(stations=t, solved=r.nodes, tube=r.tube), t)
    sl = slice(a * r.k1, (a + CYCLES) * r.k1 + 1)
    return laid[:, sl].copy(), t[sl] - t[sl][0], yarn_of, ply_of, min(1.0, r.tube / r.unit)


def periodic_first(laid: np.ndarray, psi: float) -> tuple[np.ndarray, np.ndarray]:
    """(first, the misfit shared out (F, 2)): the laid section with its last plane moved onto its first turned by psi,
    the move shared out along the section in a straight line, silk by silk."""
    e = laid[:, -1] - ft.turned(laid[:, 0], psi)
    n = laid.shape[1] - 1
    return laid - (np.arange(n + 1) / n)[None, :, None] * e[:, None, :], e


def twist(a: np.ndarray, b: np.ndarray) -> tuple[float, int]:
    """a, b: (F, P, 2) over the same planes. Each pair's winding over a less over b, closed at both ends by the turn
    of the line between the two silks taken the short way (b's end to a's): a whole number, not 0 where the change
    from b to a took a silk through another (Task 088's ramp_twist with both ends free; Task 078's passed_through when
    the ends are the same). (largest |difference|, pairs off by half a turn or more)."""
    d = br.windings(a) - br.windings(b)
    for j, sign in ((0, 1.0), (-1, -1.0)):
        ra = a[None, :, j] - a[:, None, j]
        rb = b[None, :, j] - b[:, None, j]
        d = d + sign * np.angle(np.exp(1j * (np.arctan2(ra[..., 1], ra[..., 0])
                                              - np.arctan2(rb[..., 1], rb[..., 0])))) / (2.0 * math.pi)
    np.fill_diagonal(d, 0.0)
    return float(np.abs(d).max()), int(np.count_nonzero(np.triu(np.abs(d) > 0.5)))


# ------------------------------------------------------------------------------------ solve

def run_path(lam: float, tag: str = "") -> str:
    return os.path.join(RUNS, f"periodic_{METHOD}_lam{lam:g}_n{w.N}{'_' + tag if tag else ''}.npz")


def solve(lam: float, threads: int) -> str:
    log, f = ft._logger(f"periodic_{METHOD}_lam{lam:g}_n{w.N}.log")
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} periodic N = {w.N}, {METHOD}, lambda = {lam:g} D, {CYCLES} cycles "
        f"(pid {os.getpid()}, {threads} threads, {LIMIT} s)")
    r, a, psi087, fit, tried = section_of(lam)
    log("  sections tried (first cycle: psi, misfit of the next pair): "
        + "; ".join(f"{q[0]}: {math.degrees(q[1]):+.3f} deg, {q[2] / r.unit:.5f} D" for q in tried))
    laid, t, yarn_of, ply_of, shrink = laid_section(lam, r, a)
    first, e = periodic_first(laid, psi087)
    tw = twist(first, laid)
    log(f"  section: cycles {a}-{a + CYCLES - 1} of 087's (planes {a * r.k1}-{(a + CYCLES) * r.k1}), psi {math.degrees(psi087):+.3f} deg; "
        f"the laid section's last plane is off its first turned by {np.linalg.norm(e, axis=1).max():.3f} d_f at most "
        f"(median {np.median(np.linalg.norm(e, axis=1)):.3f}); shared out: silks through silks {tw[1]} pairs ({tw[0]:.2f})")
    meta = dict(lam=lam, unit=r.unit, k1=r.k1, a=a, psi087=psi087, t=t, laid=laid, first=first, yarn_of=yarn_of,
                ply_of=ply_of, shrink=shrink, misfit=np.linalg.norm(e, axis=1).max(), twist_first=tw[1])
    if tw[1]:
        log("  PassedThrough: the first shape took a silk through another")
        f.close()
        raise PassedThrough(f"初めの形で絹糸が絹糸を通った（{tw[1]} 組）")
    prob = Periodic(t, first, psi087, deadline=clock + LIMIT, threads=threads)
    p3 = prob.positions(prob.initial())
    cyc = lam * r.unit
    at_laid = two87.placed(prob, p3, yarn_of, shrink, cyc, r.unit)
    at_full = two87.placed(prob, p3, yarn_of, 1.0, cyc, r.unit)
    log(f"  laid: {two87.said(at_laid)}")
    log(f"    at full size: {two87.said(at_full)}")
    sizes = sw.sizes_from(shrink)
    log(f"  sizes {' '.join(f'{v:.3f}' for v in sizes)}")
    meta.update(laid_same=at_laid.same_deepest, laid_other=at_laid.other_deepest, laid_same_n=at_laid.same,
                laid_other_n=at_laid.other, full_same=at_full.same_deepest, full_other=at_full.other_deepest,
                full_same_n=at_full.same, full_other_n=at_full.other)
    os.makedirs(RUNS, exist_ok=True)
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), sizes, log)
    except (sv1.OutOfTime, br.Jammed) as e_:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        np.savez(run_path(lam, "stopped"), nodes=prob.section(xl), psi=prob.psi_of(xl), size=e_.size,
                 seconds=time.perf_counter() - clock, jammed=isinstance(e_, br.Jammed),
                 last_pen=e_.pens[-1] if e_.pens else math.nan, **meta)
        msg = (f"{type(e_).__name__}: 絹糸 {e_.size:.3f} d_f で止まった"
               f"（{time.perf_counter() - clock:.0f} 秒、最後のめり込み {e_.pens[-1] if e_.pens else math.nan:.3f} d_f）")
        log(f"  {msg}")
        f.close()
        return f"periodic lambda = {lam:g} D: {msg}"
    yz = prob.section(xs)
    psi = prob.psi_of(xs)
    passed = twist(yz, first)
    secs = time.perf_counter() - clock
    np.savez(run_path(lam), nodes=yz, psi=psi, seconds=secs, rounds=rounds, history=np.array(history),
             pens=np.array(pens), overlap=pens[-1], passed=passed[1], **meta)
    msg = (f"solved: overlap {pens[-1]:.1e} d_f, psi {math.degrees(psi):+.3f} deg (087 {math.degrees(psi087):+.3f}), "
           f"silks through silks {passed[1]} pairs, {rounds} rounds, {secs:.0f} s")
    log(f"  {msg}")
    f.close()
    return f"periodic lambda = {lam:g} D: {msg}"


# ----------------------------------------------------------------------------------- measures

@dataclass
class Solved:
    lam: float
    unit: float
    k1: int
    a: int
    psi087: float
    psi: float
    t: np.ndarray
    nodes: np.ndarray                # (80, n + 1, 2)
    first: np.ndarray
    laid: np.ndarray
    yarn_of: np.ndarray
    ply_of: np.ndarray
    seconds: float
    rounds: int
    overlap: float
    passed: int
    twist_first: int
    misfit: float
    shrink: float
    laid_same: float
    laid_other: float
    full_same: float
    full_other: float

    @property
    def n(self) -> int:
        return self.nodes.shape[1] - 1

    @property
    def h(self) -> float:
        return float(self.t[1] - self.t[0])


def load(lam: float) -> Solved:
    with np.load(run_path(lam)) as f:
        g = {k: f[k] for k in f.files}
    keep = {k: (g[k].item() if g[k].ndim == 0 else g[k]) for k in Solved.__dataclass_fields__ if k in g}
    keep["k1"], keep["a"], keep["rounds"], keep["passed"], keep["twist_first"] = (
        int(keep["k1"]), int(keep["a"]), int(keep["rounds"]), int(keep["passed"]), int(keep["twist_first"]))
    return Solved(**keep)


def copied(s: Solved, sections: int) -> tuple[np.ndarray, np.ndarray]:
    """(x, nodes (F, sections n + 1, 2)): the section copied sections times along the braid, each turned by psi."""
    n = s.n
    parts = [ft.turned(s.nodes[:, :n], j * s.psi) for j in range(sections)]
    parts.append(ft.turned(s.nodes[:, n:], (sections - 1) * s.psi))
    nodes = np.concatenate(parts, axis=1)
    return np.arange(nodes.shape[1]) * s.h, nodes


def centroids(nodes: np.ndarray, yarn_of: np.ndarray) -> np.ndarray:
    return sw.centroids(nodes, yarn_of)


@dataclass
class CycleRow:
    j: int
    sigma: float                     # the silks' lengths over the cycle / (80 lambda)
    wt: np.ndarray                   # W/T of the 8 yarns at every plane of the cycle
    thrown: int
    reach: float                     # D
    overlap: float                   # d_f: deepest overlap with a capsule in the cycle (the next section's beside)
    turns: np.ndarray                # deg: each yarn's centroid over the cycle


def cycle_rows(s: Solved, wt: bool = True) -> list[CycleRow]:
    """Per cycle of the section. W/T (Task 078's yarn_section, square to the path) is measured on the middle of three
    copies, so that the section square to a leaning yarn does not run off the section's ends."""
    k1, n = s.k1, s.n
    x3, n3 = copied(s, 3)
    solved3 = SimpleNamespace(stations=x3, nodes=sw.p3_of(x3, n3), yarn_of=s.yarn_of, ply_of=s.ply_of,
                              braid=SimpleNamespace(yarns=range(YARNS)))
    prob, p3 = problem_at(s.t, s.nodes, s.psi)
    ij, dist = prob.overlaps(p3)
    pen = 1.0 - dist
    seg = ij % prob.k
    cent = centroids(s.nodes, s.yarn_of)
    ang = np.unwrap(np.arctan2(cent[..., 1], cent[..., 0]), axis=1)
    out = []
    for j in range(CYCLES):
        sl = slice(j * k1, (j + 1) * k1 + 1)
        here = s.nodes[:, sl]
        p = sw.p3_of(s.t[sl], here)
        sigma = float(np.linalg.norm(np.diff(p, axis=1), axis=2).sum()) / (len(here) * s.lam * s.unit)
        reach = np.linalg.norm(here, axis=-1).max(axis=1) / s.unit
        ratios = (np.array([br.yarn_section(solved3, i, xx).ratio for i in range(YARNS)
                            for xx in x3[n + j * k1:n + (j + 1) * k1]]) if wt else np.array([math.nan]))
        hit = ((seg >= j * k1) & (seg < (j + 1) * k1)).any(axis=1) if len(seg) else np.zeros(0, dtype=bool)
        deep = float(max(0.0, pen[hit].max())) if hit.any() else 0.0
        out.append(CycleRow(j=j, sigma=sigma, wt=ratios, thrown=int(np.sum(reach > THROWN)), reach=float(reach.max()),
                            overlap=deep, turns=np.degrees(ang[:, (j + 1) * k1] - ang[:, j * k1])))
    return out


def seam(s: Solved) -> tuple[float, float, float, float, float]:
    """(the last plane's distance from the first turned by psi, the deepest overlap of all (the section and the next
    section beside it), of the pairs across the seam only (a capsule in each section), the largest step of a silk
    across the seam, the largest elsewhere; d_f). Measured again on the solved shape, not read from the solve."""
    end = float(np.linalg.norm(s.nodes[:, -1] - ft.turned(s.nodes[:, 0], s.psi), axis=1).max())
    prob, p3 = problem_at(s.t, s.nodes, s.psi)
    ij, dist = prob.overlaps(p3)
    deepest = float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0
    across = ~(prob.in_home[ij[:, 0]] & prob.in_home[ij[:, 1]]) if len(ij) else np.zeros(0, dtype=bool)
    deep = float(max(0.0, (1.0 - dist[across]).max())) if across.any() else 0.0
    step = np.linalg.norm(np.diff(p3, axis=1), axis=2)
    n = s.n
    at = np.zeros(step.shape[1], dtype=bool)
    at[[n - 1, n]] = True
    return end, deepest, deep, float(step[:, at].max()), float(step[:, ~at].max())


def meetings(s: Solved, r: w.Run) -> tuple[int, int, int, int]:
    """Task 084's meetings of the yarns (the silks' centroids) in the section, against stage one's over the same planes
    (which are the procedure's, Task 087). The procedure crosses the same two yarns at the same level again and again
    along the braid, and 084's `meetings` lists, for each of those crossings, all the pair's meetings at that level:
    counted once a pair and level. (pairs and levels whose meetings and their orders are stage one's, pairs and levels
    meeting in the section, meetings here, meetings in stage one)."""
    planes = r.nodes.shape[1]
    b = w.braid_of(METHOD, s.lam, (planes - 1) // r.k1)
    t = np.arange(planes) * r.h - b.length / 2.0
    pl = ft.plan_of(b, w.PSI, t)
    ang = w.angles(r)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    sl = slice(s.a * r.k1, (s.a + CYCLES) * r.k1 + 1)
    one = oi.meetings(t[sl], ang[:, sl], np.linalg.norm(r.nodes[:, sl], axis=-1), pl)
    c = centroids(s.nodes, s.yarn_of)
    a2 = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    a2 += 2.0 * math.pi * np.round((ang[:, sl][:, :1] - a2[:, :1]) / (2.0 * math.pi))
    two = oi.meetings(t[sl], a2, np.linalg.norm(c, axis=-1), pl)
    seen, pairs = set(), []
    for cr_, x, y in zip(pl.crossings, one, two):
        lo, hi = sorted((cr_.over, cr_.under))
        key = (lo, hi, cr_.level if cr_.over == lo else -cr_.level)
        if key in seen or not (len(x) or len(y)):
            continue
        seen.add(key)
        flip = 1 if cr_.over == lo else -1          # the same sign whichever of the two the crossing calls over
        pairs.append((tuple(flip * v for v in x), tuple(flip * v for v in y)))
    return sum(x == y for x, y in pairs), len(pairs), sum(len(y) for _, y in pairs), sum(len(x) for x, _ in pairs)


def checks(s: Solved, r: w.Run) -> list[tuple[str, bool, str]]:
    out = []
    end, deepest, deep_seam, step_seam, step_else = seam(s)
    out.append(("継ぎ目で絹糸が切れていない（区間の終わりの面と、次の区間の始まりの面の差）", end <= 1e-9,
                f"{end:.1e} d_f。継ぎ目をまたぐ絹糸の一歩は最大 {step_seam:.3f} d_f（ほかの一歩は最大 {step_else:.3f} d_f）"))
    out.append(("最大めり込み ≤ 1e-3 d_f（区間の中と、写した隣の区間とのあいだ。解いた形で測り直す）", deepest <= TOLERANCE,
                f"{deepest:.1e} d_f（継ぎ目をまたぐ組だけでは {deep_seam:.1e}。解きの記録では {s.overlap:.1e}）"))
    out.append(("初めの形を作る段で、絹糸が絹糸を通っていない（置いた形と、継ぎ目を合わせた初めの形）", s.twist_first == 0,
                f"{s.twist_first} 組"))
    out.append(("解きで、絹糸が絹糸を通っていない（解いた形と初めの形。両端の回りも数える）", s.passed == 0, f"{s.passed} 組"))
    same, n, m2, m1 = meetings(s, r)
    out.append(("交差で出会う所すべてが、一段目の同じ区間と同じ順・同じ上下（上＝内、糸の重心で）", same == n and m2 == m1,
                f"{same} / {n}（2 本と段の組）、出会い {m2}（一段目 {m1}）"))
    cent = centroids(s.nodes, s.yarn_of)
    ang = np.unwrap(np.arctan2(cent[..., 1], cent[..., 0]), axis=1)
    turn = np.degrees(ang[:, -1] - ang[:, 0])
    out.append(("8本とも同じ向きに回る（糸の重心、区間の端から端まで）", bool(np.all(turn > 0) or np.all(turn < 0)),
                " ".join(f"{v:+.1f}" for v in turn) + "°"))
    one = r.nodes[:, s.a * r.k1:(s.a + CYCLES) * r.k1 + 1]
    tw = twist(cent, one)
    out.append(("糸（重心）どうしの巻き合いが一段目の同じ区間と同じ（両端の回りも数える）", tw[1] == 0,
                f"最大の差 {tw[0]:.2f} 回、{tw[1]} 組"))
    return out


# ----------------------------------------------------------------------------------- pictures

def drawn(x: np.ndarray, nodes: np.ndarray, s: Solved) -> SimpleNamespace:
    return SimpleNamespace(nodes=sw.p3_of(x, nodes), yarn_of=s.yarn_of, ply_of=s.ply_of)


def side_picture(s: Solved, sections: int = 2, width_px: float = 160.0) -> str:
    """The section copied `sections` times, from the side, the silks d_f thick, a colour a yarn; ticks at the cycles,
    a longer one at each seam."""
    x, nodes = copied(s, sections)
    ns = drawn(x, nodes, s)
    w.check_colours(ns)
    img, px = w.render(ns, width_px)
    draw = ImageDraw.Draw(img)
    unit_px = s.lam * s.unit * px
    for j in range(sections * CYCLES + 1):
        top = img.height - (26 if j % CYCLES == 0 else 18)
        draw.line([(j * unit_px, top), (j * unit_px, img.height - 8)], fill=(90, 90, 90), width=1)
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"stage-two-{METHOD}-{s.lam:g}.png")
    img.save(path)
    return path


def standing(ns: SimpleNamespace, width: float) -> Image.Image:
    return sw.standing(ns, width)


def compare_picture(items: list[tuple[str, Image.Image]]) -> str:
    saved = pp.PEEK
    pp.PEEK = PEEK
    try:
        os.makedirs(PEEK, exist_ok=True)
        return pp.compare_picture(items)
    finally:
        pp.PEEK = saved


def stopped_picture(lam: float, width_px: float = 160.0) -> str | None:
    path = run_path(lam, "stopped")
    if not os.path.exists(path):
        return None
    with np.load(path) as f:
        t, nodes, yarn_of, ply_of, size = f["t"], f["nodes"], f["yarn_of"], f["ply_of"], float(f["size"])
    ns = SimpleNamespace(nodes=sw.p3_of(t, nodes) / size, yarn_of=yarn_of, ply_of=ply_of)
    w.check_colours(ns)
    img, _ = w.render(ns, width_px)
    os.makedirs(PEEK, exist_ok=True)
    out = os.path.join(PEEK, f"stopped-{METHOD}-{lam:g}.png")
    img.save(out)
    return out


# --------------------------------------------------------------------------------- the table

def stage_088(lam: float):
    """Task 088's window 0, cycle 0 (by the ring): (sigma, W/T median, W/T min, W/T max), or None if not kept."""
    try:
        s88 = sw.load(lam)
    except (FileNotFoundError, OSError):
        return None
    row = sw.rows_of(s88)[0]
    return row.sigma, float(np.median(row.wt)), float(row.wt.min()), float(row.wt.max())


def report(lam: float, pictures: bool, wt: bool) -> list[str]:
    out = [f"## 二段目 N = {w.N}、{METHOD}、λ = {lam:g} D、落ち着いた区間の繰り返し（{CYCLES} サイクル）"]
    if not os.path.exists(run_path(lam)):
        stop = run_path(lam, "stopped")
        if os.path.exists(stop):
            with np.load(stop) as f:
                out.append(f"止まった: 絹糸 {float(f['size']):.3f} d_f、{float(f['seconds']):.0f} 秒、"
                           f"{'詰まり' if bool(f['jammed']) else '時間切れ'}、最後のめり込み {float(f['last_pen']):.3f} d_f")
            if pictures:
                out.append(f"止まった形の絵: {stopped_picture(lam)}")
        else:
            out.append("解いていない")
        return out
    s = load(lam)
    r = stage_one(lam)
    out.append(f"区間: 087 の一段目のサイクル {s.a}〜{s.a + CYCLES - 1}。置いた区間の終わりの面と、始まりの面を 087 のねじで回したものとの差は "
               f"最大 {s.misfit:.3f} d_f（区間に沿ってまっすぐならした）")
    out.append(f"置いた時点（{s.shrink:.3f} d_f）: 同じ糸 最も深い {s.laid_same:.3f}、別の糸 {s.laid_other:.3f} d_f。"
               f"そのまま 1 d_f にすると 同じ糸 {s.full_same:.3f}、別の糸 {s.full_other:.3f} d_f")
    rows = cycle_rows(s, wt)
    out.append("| サイクル | 届いた太さ | 最大めり込み（d_f） | Σℓ / (80λ) | 束の W/T 中央値（幅） | 軸から 2 D を超えた絹糸（最も遠い） | 糸が回る角（°、平均と幅） |")
    out.append("| --- | --- | --- | --- | --- | --- | --- |")
    for c in rows:
        out.append(f"| {c.j} | 1.000 | {c.overlap:.1e} | {c.sigma:.4f} | {np.median(c.wt):.2f}（{c.wt.min():.2f}〜{c.wt.max():.2f}） | "
                   f"{c.thrown}（{c.reach:.2f} D） | {c.turns.mean():+.1f}（{c.turns.min():+.1f}〜{c.turns.max():+.1f}） |")
    allwt = np.concatenate([c.wt for c in rows])
    out.append(f"区間全体: Σℓ / (80λ) {np.mean([c.sigma for c in rows]):.4f}、W/T 中央値 {np.median(allwt):.2f}"
               f"（{allwt.min():.2f}〜{allwt.max():.2f}）、めり込み {s.overlap:.1e} d_f、{s.rounds} 回、{s.seconds:.0f} 秒")
    out.append(f"ねじ（2 サイクル）: 解いて {math.degrees(s.psi):+.3f}°、087 の一段目 {math.degrees(s.psi087):+.3f}°"
               f"（差 {math.degrees(s.psi - s.psi087):+.3f}°）")
    c88 = stage_088(lam)
    if c88 is not None:
        out.append(f"088 の窓 0 のサイクル 0（端の近く）: Σℓ / (80λ) {c88[0]:.4f}、W/T 中央値 {c88[1]:.2f}（{c88[2]:.2f}〜{c88[3]:.2f}）")
    failed = 0
    for name, ok, said in checks(s, r):
        failed += not ok
        out.append(f"  {'OK' if ok else 'NG'}  {name}: {said}")
    photo = pp.photographs()["S"][0]
    x, nodes = copied(s, SECTIONS_READ)
    ns = drawn(x, nodes, s)
    rd = w.read_section(ns, s.lam * s.unit, s.unit, photo.width)
    out.append(f"区間を {SECTIONS_READ} 回写した紐（{SECTIONS_READ * CYCLES} サイクル）を 086 の測り方で: 帯 {rd.reading.band:+.1f}°、"
               f"色の縦周期 {rd.cycles:.2f} サイクル、色の縦周期 ÷ 幅 {rd.ratio:.3f}（{rd.which}）、輪郭の幅 {rd.outline_d:.3f} D")
    out.append("  " + pp.describe("二段目", rd.reading))
    out.append(f"  写真（p.8 の 7 S）: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}。差: 帯 {rd.reading.band - photo.band:+.1f}°、"
               f"色の縦周期 ÷ 幅 {rd.ratio - photo.ratio:+.3f}（{100 * (rd.ratio / photo.ratio - 1):+.1f}%）")
    at1 = w.settled_at(w.cycle_rows(r))
    rd1 = w.read_settled(r, at1)
    out.append(f"  一段目（087、サイクル {at1}〜{r.frozen - 1}、管の太さ）: 帯 {rd1.reading.band:+.1f}°、色の縦周期 {rd1.cycles:.2f} サイクル、"
               f"色の縦周期 ÷ 幅 {rd1.ratio:.3f}（{rd1.which}）、輪郭の幅 {rd1.outline_d:.3f} D")
    if pictures:
        out.append(f"絵: {side_picture(s)}")
        items = [(f"二段目 {lam:g} D（絹糸、区間を写した紐）", standing(ns, photo.width)),
                 (f"一段目 {lam:g} D（管、087）", standing(w.drawn(r, slice(at1 * r.k1, r.frozen * r.k1 + 1)), photo.width))]
        out.append(f"比較図: {compare_picture(items)}")
    out.append("all checks passed" if failed == 0 else f"{failed} checks failed")
    return out


# ------------------------------------------------------------------------------------- bends

def bend_radii(x: np.ndarray, centre: np.ndarray, reach: float) -> np.ndarray:
    """(P,): at every plane, the radius (d_f) of the circle through the centre line's points `reach` before and after
    it along the line (the bend at that length's scale); nan where that runs off the line."""
    p = np.concatenate([x[:, None], centre], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    out = np.full(len(p), np.nan)
    ok = (s - reach >= 0.0) & (s + reach <= s[-1])
    sa, sb = s[ok] - reach, s[ok] + reach
    pa = np.stack([np.interp(sa, s, p[:, c]) for c in range(3)], axis=1)
    pb = np.stack([np.interp(sb, s, p[:, c]) for c in range(3)], axis=1)
    q = p[ok]
    u, v = pa - q, pb - q
    area2 = np.linalg.norm(np.cross(u, v), axis=1)
    out[ok] = (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) * np.linalg.norm(pb - pa, axis=1)
               / np.maximum(2.0 * area2, 1e-300))
    return out


def radii_of(x: np.ndarray, centres: np.ndarray, reach: float) -> np.ndarray:
    return np.stack([bend_radii(x, c, reach) for c in centres])


def describe_radii(rad: np.ndarray, unit: float, half: float) -> str:
    v = rad[np.isfinite(rad)] / unit
    per = " ".join(f"{np.nanmin(row) / unit:.2f}" for row in rad)
    return (f"最小 {v.min():.3f} D（糸ごと {per}）、5% {np.percentile(v, 5):.2f}・25% {np.percentile(v, 25):.2f}・"
            f"中央値 {np.median(v):.2f} D、D/2 を下回る面 {100 * np.mean(v < half / unit):.1f}%")


def bends() -> list[str]:
    out = ["## 2. 曲がりの半径（解かない）"]
    for lam in (2.0, 4.0):
        r = stage_one(lam)
        at = w.settled_at(w.cycle_rows(r))
        sl = slice(at * r.k1, r.frozen * r.k1 + 1)
        x = np.arange(r.nodes.shape[1]) * r.h
        half = r.unit / 2.0
        for name, reach in (("束の半径の長さで（前後 D/2）", half), ("管の半径の長さで（前後 管/2）", r.tube / 2.0)):
            rad = radii_of(x[sl], r.nodes[:, sl], reach)
            out.append(f"- {lam:g} D 一段目（087）の落ち着いた区間（サイクル {at}〜{r.frozen - 1}）、{name}: "
                       f"{describe_radii(rad, r.unit, half)}")
        lean = two87.lean_of(r.nodes[:, sl], x[sl])
        rad = radii_of(x[sl], r.nodes[:, sl], r.tube / 2.0)
        fin = np.isfinite(rad)
        low = fin & (rad < half)
        if low.any():
            out.append(f"  管の半径の長さで D/2 を下回る所の糸の傾き: 中央値 {np.median(lean[low]):.0f}°"
                       f"（{lean[low].min():.0f}〜{lean[low].max():.0f}°）。区間全体は中央値 {np.median(lean[fin]):.0f}°")
    # Task 088's 2 D window 0: where it jammed
    one, b, ys, _ = sw.stage_one_window(2.0)
    r2 = stage_one(2.0)
    half = r2.unit / 2.0
    if not os.path.exists(STOPPED_088_2D):
        out.append(f"- 088 の 2 D の窓 0 の止まった形が無い（{STOPPED_088_2D}）")
        return out
    with np.load(STOPPED_088_2D) as f:
        x, nodes, yarn_of, size = f["x"], f["nodes"], f["yarn_of"], float(f["size"])
    if len(x) != len(ys.stations):
        raise ValueError("088's silks and stage one's window 0 do not have the same planes")
    # the same planes; stage one's x runs from -L/2, the silks' from 0: looked up by the plane's number
    lean = two87.lean_of(ys.solved, ys.stations)
    rads = {name: radii_of(ys.stations, ys.solved, reach) for name, reach in
            (("束の半径の長さ", half), ("管の半径の長さ", r2.tube / 2.0))}
    for name, rad in rads.items():
        out.append(f"- 2 D 一段目の窓 0（088 が絹糸を置いた道筋。端の並びから 2 サイクル）、{name}で: "
                   f"{describe_radii(rad, r2.unit, half)}")
    prob = br._Problem(x, nodes)
    prob.dia = size
    ij, dist = prob.overlaps(sw.p3_of(x, nodes))
    pen = size - dist
    k = prob.k
    fil, plane = ij[:, 0] // k, ij[:, 0] % k
    same = yarn_of[fil] == yarn_of[ij[:, 1] // k]
    deep = 0.5 * float(pen[same].max())
    out.append(f"  088 の止まった形（絹糸 {size:.3f} d_f）の重なり。深いのは、088 と同じく最も深いものの半分（{deep:.3f} d_f）より深いもの。"
               "所は、組の一方の絹糸のその面")
    for what, pick in ((f"同じ糸どうしの深い重なり", same & (pen > deep)),
                       ("同じ糸どうしの重なりすべて", same & (pen > 1e-9)),
                       ("別の糸どうしの重なり", ~same & (pen > 1e-9))):
        if not pick.any():
            out.append(f"  {what}: 無い")
            continue
        y, j = yarn_of[fil[pick]], plane[pick]
        parts = []
        for name, rad in rads.items():
            at_r = rad[y, j]
            fin = np.isfinite(at_r)
            whole = rad[np.isfinite(rad)]
            parts.append(f"{name}の半径 中央値 {np.median(at_r[fin]) / r2.unit:.2f} D・D/2 を下回る所 "
                         f"{100 * np.mean(at_r[fin] < half):.0f}%（道筋全体 {100 * np.mean(whole < half):.0f}%）")
        out.append(f"  {what} {int(pick.sum())} 組: 糸の傾き 中央値 {np.median(lean[y, j]):.0f}°"
                   f"（{lean[y, j].min():.0f}〜{lean[y, j].max():.0f}°）。" + "。".join(parts))
    rad = rads["管の半径の長さ"]
    low = np.isfinite(rad) & (rad < half)
    out.append(f"  道筋で管の半径の長さの半径が D/2 を下回る所: 糸の傾き 中央値 {np.median(lean[low]):.0f}°"
               f"（{lean[low].min():.0f}〜{lean[low].max():.0f}°）。道筋全体は中央値 {np.median(lean):.0f}°")
    return out


# ------------------------------------------------------------------------------------- main

def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "table", "bends"))
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--no-wt", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "solve":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), solve(a.lam, a.threads), time.strftime("%H:%M:%S"))
    elif a.what == "table":
        print("\n".join(report(a.lam, not a.no_pictures, not a.no_wt)))
    else:
        print("\n".join(bends()))


if __name__ == "__main__":
    main(sys.argv[1:])
