"""Task 092: 十六平源氏組's stage two (the silks), one dan solved as the repeat of the braid's settled middle, then
tightened down a ladder of lambda.

    .build/task075/venv/bin/python Scripts/task092/dan_silks.py periodic --lam L --source RUN.npz [--factor 1] [--threads 3]
    .build/task075/venv/bin/python Scripts/task092/dan_silks.py tighten --start L --ladder 4.75,4,3.5 [--factor 1]
    .build/task075/venv/bin/python Scripts/task092/dan_silks.py table [--pictures]
    .build/task075/venv/bin/python Scripts/task092/dan_silks.py compare --run RUN.npz [--one L]

**The silks**: the vertical yarns N_V = 10, the horizontal N_H = 7 (the instructions: 10 for 45 strands, about 7 for
30), each an untwisted bundle (Task 078's `Untwisted`, its section the best packing of N circles). d_f = 1. D (stage
one's unit) is the vertical yarn's circle, 3.813 d_f; the horizontal yarn's circle is 3.000 d_f (0.787 D, stage one's
tube 0.816 D: the square root of the strands).

**The section** is one dan of stage one: the middle copy of stage one's repeat (`tube_repeat.py`, a source named
repeat_*), or else the dan of a window run that is its own dan before most closely (`dans.py`'s settled, relabelled). One dan does not take a yarn back to its own place (four do): it takes
the yarn at place p to place p' (genji's permutation). **The repeat with relabelling**: the section's last plane is
its first turned by psi, **each silk of the yarn that ends the dan at place p the same silk of the yarn that began
it at place p** (`Relabelled`: Task 089's Periodic with the copy planes taken from those silks). Every yarn of a kind
has the same silks, and the permutation takes vertical yarns to vertical ones, so the silks match.

**The first shape**: Task 078's `lay_on_paths` on the whole of stage one's run, each kind laid by itself (its own
tube's shrink), at twice stage one's planes (96 a dan); the section cut out; the misfit of its last plane shared out
along it (Task 089's), and checked to take no silk through another (089's twist). The silks are grown from the
smaller shrink by 1.1 a step to d_f (Task 088's `grow`). 45 minutes. `--factor 1` lays them at stage one's planes
(48 a dan; the run's files tagged p48): a round takes about half the time.

**The ladder** (Task 090's): each rung the rung before's solve with x squeezed, the silks d_f from the start.
45 minutes a rung; a rung that jams is tried with half the step (down to MIN_STEP).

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
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genji as gj  # noqa: E402
import tubes as tb  # noqa: E402
import dans as dn  # noqa: E402

pd = tb._load("periodic", os.path.join(tb._SCRIPTS, "task089", "periodic.py"))
sw, two87, ft, br, sv1 = pd.sw, pd.two87, pd.ft, pd.br, pd.sv1
st = br.st
cr = br.cr

N_V, N_H = 10, 7
FACTOR = 2                               # stage two's planes per stage one's (--factor 1: 48 planes a dan, tag p48)
LIMIT = 45 * 60                          # s: a solve (the instructions)
MU_RUNG = 640.0                          # Task 090's
MIN_STEP = 0.125                         # D
TOLERANCE = 1e-3                         # d_f
RUNS = tb.RUNS
PEEK = dn.PEEK
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"


def silk_yarns():
    g = st.b075.gauge_for(N_V)
    silk = st.Silk(diameter_mm=g.diameter, spacing=1.0, gauge_name=g.name)
    v = st.make_yarn(st.UNTWISTED, N_V, silk)
    h = st.make_yarn(st.UNTWISTED, N_H, silk)
    return [v if y in gj.VERTICAL else h for y in range(gj.YARNS)]


UNIT = st.b075.round_ratio(N_V)          # D in d_f


def filaments() -> tuple[np.ndarray, np.ndarray]:
    """((F,) yarn of each silk, (16,) the first silk of each yarn)."""
    counts = [N_V if y in gj.VERTICAL else N_H for y in range(gj.YARNS)]
    yarn_of = np.repeat(np.arange(gj.YARNS), counts)
    first = np.concatenate([[0], np.cumsum(counts)[:-1]])
    return yarn_of, first


def silk_source(d: int) -> np.ndarray:
    """(F,): for the section dan d, the silk whose first plane (turned by psi) is each silk's last plane."""
    yarn_of, first = filaments()
    a, b = tb.at_place_after(d), tb.at_place_after(d + 1)
    src = np.empty(len(yarn_of), dtype=int)
    for p in range(gj.YARNS):
        n = int(np.sum(yarn_of == b[p]))
        if n != int(np.sum(yarn_of == a[p])):
            raise RuntimeError("the permutation takes a yarn to one of the other kind")
        src[first[b[p]]:first[b[p]] + n] = first[a[p]] + np.arange(n)
    return src


# ----------------------------------------------------------------------------- the problem

class Relabelled(pd.Periodic):
    """Task 089's Periodic with the next section's planes taken from the silks `src` names: plane n + i of silk g is
    plane i of silk src[g] turned by psi."""

    def __init__(self, stations, first, psi0, src, deadline=math.inf, threads=1, copy=8):
        n = len(stations) - 1
        h = float(stations[1] - stations[0])
        ext_t = np.concatenate([stations, stations[-1] + h * np.arange(1, copy + 1)])
        ext = np.concatenate([first[:, :n], ft.turned(first[src, :copy + 1], psi0)], axis=1)
        sv1.Problem.__init__(self, ext_t, ext, deadline, threads)
        self.src = np.asarray(src)
        self.home, self.copy, self.psi0 = n, copy, psi0
        self.scale = float(np.sqrt((first[:, 0] ** 2).sum()))
        self.root_f = np.zeros(0, dtype=int)
        self.root_node = np.zeros(0, dtype=int)
        self.root_dir = np.zeros((0, 2))
        self.root_at = np.zeros((0, 2))
        self.root_lam = np.zeros(0)
        self.in_home = (np.arange(self.f * self.k) % self.k) < n

    def coords(self, x):
        body = x[:-1].reshape(self.f, self.home, 2)
        yz = np.concatenate([body, ft.turned(body[self.src, :self.copy + 1], self.psi_of(x))], axis=1)
        return yz[..., 0], yz[..., 1]

    def fun(self, x):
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
        back = np.zeros_like(body[:, :self.copy + 1])
        back[self.src] = ft.turned(moved, -psi)
        body[:, :self.copy + 1] += back
        d_psi = float((-moved[..., 0] * z_[:, n:] + moved[..., 1] * a_[:, n:]).sum())
        return val, np.append(body.ravel(), d_psi / self.scale)


def copy_planes(h: float) -> int:
    return int(math.ceil(1.0 / h)) + 3        # Task 090's


def problem_at(t, yz, psi, src, size=1.0, deadline=math.inf, threads=1):
    prob = Relabelled(t, yz, psi, src, deadline=deadline, threads=threads, copy=copy_planes(float(t[1] - t[0])))
    prob.dia = size
    return prob, prob.positions(prob.initial())


def copied(nodes: np.ndarray, psi: float, src: np.ndarray, sections: int) -> np.ndarray:
    """(F, sections n + 1, 2): the section followed along each silk through `sections` copies (copy j of silk g is
    the section's silk src^j[g] turned by j psi)."""
    n = nodes.shape[1] - 1
    parts = []
    idx = np.arange(len(nodes))
    for j in range(sections):
        parts.append(ft.turned(nodes[idx, :n], j * psi))
        last = (idx, j)
        idx = src[idx]
    parts.append(ft.turned(nodes[last[0], n:], (sections - 1) * psi))
    return np.concatenate(parts, axis=1)


# ---------------------------------------------------------------------- the first shape

def stage_one(path: str) -> tb.Run:
    return tb.load_run(path)


def section_dan(r: tb.Run) -> tuple[int, list]:
    """(the dan of the section, [(dan, settled D)]): of the frozen dans with a dan before (of a run not yet windowed,
    the dans with one on either side), the one closest to the dan before it."""
    frozen = (r.frozen - 1 - tb.LEAD) // tb.K1 if r.frozen else r.dans - 1
    rows = [dn.dan_row(r, d, True) for d in range(1, frozen)]
    tried = [(q.dan, q.settled) for q in rows if q.settled is not None]
    return min(tried, key=lambda q: q[1])[0], tried


def laid(r: tb.Run) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """The silks laid on the whole run at FACTOR times its planes: ((F, P, 2) d_f, x d_f, yarn_of, the smaller shrink)."""
    planes = r.nodes.shape[1]
    t1 = np.arange(planes) * r.h * UNIT
    t2 = np.arange((planes - 1) * FACTOR + 1) * r.h * UNIT / FACTOR
    yarns = silk_yarns()
    tubes = tb.diameters(r.lam) * UNIT
    out = [None] * gj.YARNS
    shrinks = []
    for kind in (gj.VERTICAL, gj.HORIZONTAL):
        kind = list(kind)
        b = SimpleNamespace(yarns=[yarns[y] for y in kind], cycle=r.lam * UNIT, method=SimpleNamespace(hands=[0] * tb.HANDS))
        ys = SimpleNamespace(stations=t1, solved=r.nodes[kind] * UNIT, tube=float(tubes[kind[0]]))
        yz, yo, _ = br.lay_on_paths(b, ys, t2)
        shrinks.append(min(1.0, float(tubes[kind[0]]) / yarns[kind[0]].diameter))
        for q, y in enumerate(kind):
            out[y] = yz[yo == q]
    nodes = np.concatenate(out)
    yarn_of, _ = filaments()
    return nodes, t2, yarn_of, min(shrinks)


def periodic_first(sec: np.ndarray, psi: float, src: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    e = sec[:, -1] - ft.turned(sec[src, 0], psi)
    n = sec.shape[1] - 1
    return sec - (np.arange(n + 1) / n)[None, :, None] * e[:, None, :], e


def run_path(lam: float, tag: str = "") -> str:
    return os.path.join(RUNS, f"silks_lam{lam:g}{'_' + tag if tag else ''}.npz")


def logger(name: str):
    return tb.logger(name)


def plane_tag() -> str:
    return "" if FACTOR == 2 else f"p{tb.K1 * FACTOR}"


def periodic(lam: float, threads: int, source: str) -> str:
    tag = plane_tag()
    log, f = logger(f"silks_lam{lam:g}{'_' + tag if tag else ''}.log")
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks N = {N_V} / {N_H}, lambda {lam:g} D, one dan relabelled "
        f"(pid {os.getpid()}, {threads} threads, {LIMIT} s)")
    if os.path.basename(source).startswith("repeat_"):
        import tube_repeat as tr
        r = tr.as_run(tr.load_path(source), 3)          # the repeat copied: dan 1 is its middle copy
        d, tried = 1, []
    else:
        r = stage_one(source)
        d, tried = section_dan(r)
    log(f"  stage one: {source}")
    log("  dans tried (dan: largest distance from the dan before, relabelled, D): "
        + "; ".join(f"{a}: {b:.3f}" for a, b in tried))
    nodes, t2, yarn_of, shrink = laid(r)
    a = (tb.LEAD + tb.K1 * d) * FACTOR
    b = (tb.LEAD + tb.K1 * (d + 1)) * FACTOR
    sec = nodes[:, a:b + 1].copy()
    t = t2[a:b + 1] - t2[a]
    src = silk_source(d)
    psi0, _ = ft.end_turn(sec[src, 0], sec[:, -1])
    first, e = periodic_first(sec, psi0, src)
    tw = pd.twist(first, sec)
    log(f"  section: dan {d} (planes {a}-{b} at {FACTOR}x), psi {math.degrees(psi0):+.3f} deg; the laid last plane off its "
        f"first (relabelled, turned) by {np.linalg.norm(e, axis=1).max():.3f} d_f at most (median "
        f"{np.median(np.linalg.norm(e, axis=1)):.3f}); shared out: silks through silks {tw[1]} pairs ({tw[0]:.2f})")
    meta = dict(lam=lam, dan=d, source=source, psi0=psi0, t=t, first=first, laid=sec, yarn_of=yarn_of, src=src, shrink=shrink,
                factor=FACTOR,
                misfit=float(np.linalg.norm(e, axis=1).max()), twist_first=tw[1])
    if tw[1]:
        f.close()
        return f"periodic {lam:g} D: the first shape took a silk through another ({tw[1]} pairs)"
    prob, p3 = problem_at(t, first, psi0, src, deadline=clock + LIMIT, threads=threads)
    at = two87.placed(prob, p3, yarn_of, shrink, lam * UNIT, UNIT)
    at_full = two87.placed(prob, p3, yarn_of, 1.0, lam * UNIT, UNIT)
    log(f"  laid: {two87.said(at)}")
    log(f"    at full size: {two87.said(at_full)}")
    sizes = sw.sizes_from(shrink)
    log(f"  sizes {' '.join(f'{v:.3f}' for v in sizes)}")
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), sizes, log)
    except (sv1.OutOfTime, br.Jammed) as e_:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        np.savez(run_path(lam, "_".join(q for q in (tag, "stopped") if q)), nodes=prob.section(xl), psi=prob.psi_of(xl), size=e_.size,
                 seconds=time.perf_counter() - clock, jammed=isinstance(e_, br.Jammed),
                 last_pen=e_.pens[-1] if e_.pens else math.nan, **meta)
        msg = f"{type(e_).__name__}: stopped at silks {e_.size:.3f} d_f ({time.perf_counter() - clock:.0f} s)"
        log(f"  {msg}")
        f.close()
        return f"periodic {lam:g} D: {msg}"
    yz = prob.section(xs)
    psi = prob.psi_of(xs)
    passed = pd.twist(yz, first)
    secs = time.perf_counter() - clock
    np.savez(run_path(lam, tag), nodes=yz, psi=psi, seconds=secs, rounds=rounds, history=np.array(history),
             pens=np.array(pens), overlap=pens[-1], passed=passed[1], from_lam=lam, **meta)
    msg = (f"solved: overlap {pens[-1]:.1e} d_f, psi {math.degrees(psi):+.3f} deg, silks through silks {passed[1]} pairs, "
           f"{rounds} rounds, {secs:.0f} s")
    log(f"  {msg}")
    f.close()
    return f"periodic {lam:g} D: {msg}"


# ------------------------------------------------------------------------------------ the ladder

def load(path: str) -> dict:
    with np.load(path) as f:
        return {k: (f[k].item() if f[k].ndim == 0 else f[k]) for k in f.files}


def solved_lams() -> list[float]:
    """The lambdas solved directly (periodic), largest first."""
    out = []
    for name in os.listdir(RUNS):
        if name.startswith("silks_lam") and name.endswith(".npz") and "_" not in name[len("silks_lam"):-4]:
            out.append(float(name[len("silks_lam"):-4]))
    return sorted(out, reverse=True)


def solved_runs() -> list[str]:
    """Every solved run, directly (silks_lam{L}.npz) or tightened (silks_lam{L}_from{M}.npz), lambda largest first."""
    out = []
    for name in os.listdir(RUNS):
        if name.startswith("silks_lam") and name.endswith(".npz") and "stopped" not in name:
            lam = float(name[len("silks_lam"):-4].split("_")[0])
            out.append((lam, name))
    return [os.path.join(RUNS, n) for _, n in sorted(out, key=lambda q: (-q[0], q[1]))]


def tighten_rung(prev: dict, lam: float, log, threads: int):
    clock = time.perf_counter()
    t = prev["t"] * (lam / prev["lam"])
    first = prev["nodes"].copy()
    src = prev["src"]
    prob, p3 = problem_at(t, first, prev["psi"], src, deadline=clock + LIMIT, threads=threads)
    prob.mu = MU_RUNG
    at = two87.placed(prob, p3, prev["yarn_of"], 1.0, lam * UNIT, UNIT)
    log(f"  rung {lam:g} D from {prev['lam']:g} D: h {t[1] - t[0]:.4f} d_f, {prob.copy} planes beside; squeezed: {two87.said(at)}")
    meta = dict(lam=lam, from_lam=prev["lam"], dan=prev["dan"], source=prev["source"], t=t, first=first, laid=prev["laid"],
                yarn_of=prev["yarn_of"], src=src, shrink=1.0, misfit=0.0, twist_first=0, psi0=prev["psi"],
                factor=(first.shape[1] - 1) // tb.K1)
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), [1.0], log)
    except (sv1.OutOfTime, br.Jammed) as e:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        kind = "jammed" if isinstance(e, br.Jammed) else "time"
        np.savez(run_path(lam, f"from{prev['lam']:g}_stopped"), nodes=prob.section(xl), psi=prob.psi_of(xl), kind=kind,
                 seconds=time.perf_counter() - clock, last_pen=e.pens[-1] if e.pens else math.nan, **meta)
        return None, kind
    yz = prob.section(xs)
    passed = pd.twist(yz, first)
    out = dict(nodes=yz, psi=prob.psi_of(xs), seconds=time.perf_counter() - clock, rounds=rounds,
               history=np.array(history), pens=np.array(pens), overlap=pens[-1], passed=passed[1], **meta)
    if passed[1]:
        np.savez(run_path(lam, f"from{prev['lam']:g}_stopped"), kind="passed", **out)
        return None, "passed"
    return out, None


def tighten(ladder: list[float], threads: int, start: float = 0.0, tag: str = "", start_run: str = "") -> None:
    """Task 090's ladder from the direct solve at `start` (default: the smallest solved), or from a rung of an earlier
    ladder (`start_run`, a silks_lam{L}_from{M}... file: the ladder goes on under its name); each rung saved as
    silks_lam{L}_from{start}[_tag].npz."""
    log, f = logger("silks_tighten.log")
    if start_run:
        prev = load(start_run)
        name = os.path.basename(start_run)[:-4]
        start = float(name.split("_from")[1].split("_")[0])
    else:
        start = start or min(solved_lams())
        prev = load(run_path(start, tag))
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tighten {ladder} from {float(prev['lam']):g} D "
        f"({start_run or run_path(start, tag)}; pid {os.getpid()}, {threads} threads)")
    for lam in ladder:
        if lam >= prev["lam"]:
            continue
        target = lam
        while True:
            out, why = tighten_rung(prev, target, log, threads)
            if out is not None:
                np.savez(run_path(target, f"from{start:g}" + (f"_{tag}" if tag else "")), **out)
                log(f"  rung {target:g} D: overlap {out['overlap']:.1e} d_f, psi {math.degrees(out['psi']):+.3f} deg, "
                    f"{out['rounds']} rounds, {out['seconds']:.0f} s")
                prev = out
                if target == lam:
                    break
                target = lam
                continue
            log(f"  rung {target:g} D: {why}")
            if why != "jammed" or prev["lam"] - target <= MIN_STEP + 1e-9:
                f.close()
                return
            target = prev["lam"] - (prev["lam"] - target) / 2.0
    f.close()


# ---------------------------------------------------------------------------------- measures

@dataclass
class Row:
    lam: float
    width: float                 # D: the silks' outline across the broad face (centres + 1/2 d_f), mean over planes
    thickness: float             # D
    angle: float                 # deg
    length: float                # sum of the silks' lengths over the dan, d_f, per silk per lambda
    loops: int                   # the yarns' centre lines' turn-backs over the dan (Task 084's)
    wt_v: float                  # the vertical yarns' bundle width / thickness (Task 078's yarn_section), median
    wt_h: float
    v_faces: float
    v_edges: float
    overlap: float               # d_f, the solve's
    passed: int                  # pairs of silks wound otherwise than the first shape
    yarn_sense: tuple            # (largest running winding difference of the yarns against stage one, pairs > 0.75)
    seconds: float
    psi: float


def centroids(nodes: np.ndarray, yarn_of: np.ndarray) -> np.ndarray:
    return np.stack([nodes[yarn_of == i].mean(axis=0) for i in range(gj.YARNS)])


def measure(s: dict, wt: bool = True) -> Row:
    nodes, t, yarn_of, src = s["nodes"], s["t"], s["yarn_of"], s["src"]
    lam = float(s["lam"])
    a = dn.axes(nodes)
    q = dn.in_axes(nodes, a, nodes.reshape(-1, 2).mean(axis=0))
    w_ = (q[..., 0].max(axis=0) - q[..., 0].min(axis=0)).mean() + 1.0
    th = (q[..., 1].max(axis=0) - q[..., 1].min(axis=0)).mean() + 1.0
    p = np.concatenate([np.broadcast_to(t[None, :, None], nodes.shape[:2] + (1,)), nodes], axis=2)
    length = float(np.linalg.norm(np.diff(p, axis=1), axis=2).sum()) / (len(nodes) * lam * UNIT)
    cen = centroids(nodes, yarn_of)
    loops = sum(dn.tbo.turn_backs(cen[y] / UNIT, t / UNIT, 1.0)[0] for y in range(gj.YARNS))
    vert = np.isin(np.arange(gj.YARNS), gj.VERTICAL)
    qc = dn.in_axes(cen, a, nodes.reshape(-1, 2).mean(axis=0))
    faces = yarn_of[np.concatenate([np.argmax(q[..., 1], axis=0), np.argmin(q[..., 1], axis=0)])]
    edges = yarn_of[np.concatenate([np.argmax(q[..., 0], axis=0), np.argmin(q[..., 0], axis=0)])]
    wt_v = wt_h = math.nan
    if wt:
        three = copied(nodes, float(s["psi"]), src, 3)
        n = nodes.shape[1] - 1
        h = float(t[1] - t[0])
        x3 = np.arange(three.shape[1]) * h
        solved3 = SimpleNamespace(stations=x3, nodes=np.concatenate(
            [np.broadcast_to(x3[None, :, None], three.shape[:2] + (1,)), three], axis=2), yarn_of=yarn_of,
            ply_of=np.zeros(len(yarn_of), dtype=int), braid=SimpleNamespace(yarns=range(gj.YARNS)))
        xs = x3[n:2 * n:4]
        ratios = {y: [br.yarn_section(solved3, y, xx).ratio for xx in xs] for y in range(gj.YARNS)}
        wt_v = float(np.median([v for y in gj.VERTICAL for v in ratios[y]]))
        wt_h = float(np.median([v for y in gj.HORIZONTAL for v in ratios[y]]))
    return Row(lam=lam, width=w_ / UNIT, thickness=th / UNIT, angle=math.degrees(a), length=length, loops=int(loops),
               wt_v=wt_v, wt_h=wt_h, v_faces=float(vert[faces].mean()), v_edges=float(vert[edges].mean()),
               overlap=float(s["overlap"]), passed=int(s["passed"]), yarn_sense=yarn_sense(s),
               seconds=float(s["seconds"]), psi=math.degrees(float(s["psi"])))


def yarn_sense(s: dict) -> tuple[float, int]:
    """The yarns' centre lines over the section against stage one's dan it was laid on (for a rung of the ladder,
    the first rung's: x squeezed does not change the windings): dans.pass_senses."""
    if os.path.basename(str(s["source"])).startswith("repeat_"):
        import tube_repeat as tr
        r = tr.as_run(tr.load_path(str(s["source"])), 3)
    else:
        r = stage_one(str(s["source"]))
    d = int(s["dan"])
    one = r.nodes[:, tb.LEAD + tb.K1 * d:tb.LEAD + tb.K1 * (d + 1) + 1]
    factor = (s["nodes"].shape[1] - 1) // tb.K1              # the planes a dan over stage one's
    cen = centroids(s["nodes"], s["yarn_of"])[:, ::factor] / UNIT
    return dn.pass_senses(cen, one)


# ---------------------------------------------------------------------------------- pictures

def stage_two_pictures(s: dict, tag: str, sections: int = 4, px_per_df: float = 12.0) -> list[str]:
    nodes, t, yarn_of, src = s["nodes"], s["t"], s["yarn_of"], s["src"]
    psi = float(s["psi"])
    n = nodes.shape[1] - 1
    h = float(t[1] - t[0])
    three = copied(nodes, psi, src, sections)
    dn.check_colours(yarn_of, three)
    x = np.arange(three.shape[1]) * h
    a = dn.axes(nodes)
    centre = nodes.reshape(-1, 2).mean(axis=0)
    lines = dn.braid_lines(three, x, a, centre)
    cols = [dn.NAVY if yarn_of[g] in gj.VERTICAL else dn.WHITE for g in range(len(yarn_of))]
    out = []
    for view in ("top", "side"):
        img = dn.render(lines, np.full(len(lines), 0.5), cols, view, px_per_df, pad=1.0)
        draw = ImageDraw.Draw(img)
        for j in range(sections + 1):
            xp = j * n * h * px_per_df
            draw.line([(xp, img.height - 10), (xp, img.height - 1)], fill=(255, 255, 0), width=2)
        img = dn.labelled(img, f"stage two {tag}, lambda {float(s['lam']):g} D, {view}, {sections} dans, left: the earlier dans")
        path = os.path.join(PEEK, f"stage-two-{tag}-{view}.png")
        os.makedirs(PEEK, exist_ok=True)
        img.save(path)
        out.append(path)
    return out


def pattern(s: dict, sections: int = 12, px_per_df: float = 6.0) -> dict:
    """The photo's reading of the pattern on the silks drawn from the broad face (dans.top_period), in D."""
    nodes, t, yarn_of, src = s["nodes"], s["t"], s["yarn_of"], s["src"]
    many = copied(nodes, float(s["psi"]), src, sections)
    x = np.arange(many.shape[1]) * float(t[1] - t[0])
    a = dn.axes(nodes)
    lines = dn.braid_lines(many, x, a, nodes.reshape(-1, 2).mean(axis=0))
    cols = [dn.NAVY if yarn_of[g] in gj.VERTICAL else dn.WHITE for g in range(len(yarn_of))]
    p = dn.top_period(lines, np.full(len(lines), 0.5), cols, px_per_df)
    return dict(width=p["width"] / UNIT, period=p["period"] / UNIT, bands=[v / UNIT for v in p["bands"]],
                over_width=p["over_width"])


def top_picture(lines: np.ndarray, radii: np.ndarray, cols: list, px: float) -> tuple[Image.Image, float]:
    """The braid from the broad face, centred, with a quarter width above and below; (picture, braid width in px)."""
    lo = float((lines[..., 1] - radii[:, None]).min())
    hi = float((lines[..., 1] + radii[:, None]).max())
    img = dn.render(lines, radii, cols, "top", px, pad=0.3 * (hi - lo))
    return img, (hi - lo) * px


def compare_picture(s2: dict, s1: dict, width_px: float = 140.0, widths: float = 6.0) -> str:
    """compare-photo.png: the recipe photo, stage two and stage one from the broad face at the same width in px and
    the same length in widths, and the textbook's photo for reference."""
    import p23_photo as ph
    import tube_repeat as tr
    items = [("レシピ本 p.23 の写真（縦 青 155・45 本、横 白 169・30 本と読んだ。房は右）", ph.photo_strip(width_px, widths))]
    nodes, t, yarn_of, src = s2["nodes"], s2["t"], s2["yarn_of"], s2["src"]
    r2 = measure(s2, wt=False)
    n2 = int(math.ceil(widths * r2.width / r2.lam)) + 1
    many = copied(nodes, float(s2["psi"]), src, n2)
    a = dn.axes(nodes)
    lines = dn.braid_lines(many, np.arange(many.shape[1]) * float(t[1] - t[0]), a, nodes.reshape(-1, 2).mean(axis=0))
    cols = [dn.NAVY if yarn_of[g] in gj.VERTICAL else dn.WHITE for g in range(len(yarn_of))]
    img, wpx = top_picture(lines, np.full(len(lines), 0.5), cols, 8.0)
    items.append((f"二段目 λ = {r2.lam:g} D（絹糸 縦 10・横 7 本、広い面から。左が先の段）", ph.model_strip(img, wpx, width_px, widths)))
    if s1 is not None:
        d1 = tr.row(s1)
        n1 = int(math.ceil(widths * d1.width / float(s1["lam"]))) + 1
        c1 = tr.copied(s1, n1)
        x1 = np.arange(c1.shape[1]) * float(s1["t"][1] - s1["t"][0])
        lines1 = dn.braid_lines(c1, x1, dn.axes(c1), c1.reshape(-1, 2).mean(axis=0))
        img1, wpx1 = top_picture(lines1, tb.diameters(float(s1["lam"])) / 2.0, dn.colours_of(), 60.0)
        items.append((f"一段目 λ = {float(s1['lam']):g} D（管、広い面から）", ph.model_strip(img1, wpx1, width_px, widths)))
    items.append(("教科書 p.96 の写真（参考: 16 本同じ太さ、サーモン・藤・朱・黒）", ph.textbook_strip(width_px, widths)))
    return ph.compare(items, os.path.join(PEEK, "compare-photo.png"))


def faces(s: dict) -> dict:
    """The dan seen from both broad faces (dans.visible on the silks, each silk 1/2 d_f): colour runs across the width in
    the recipe's colours and the textbook's, and the share of the seen places that are vertical yarns (青)."""
    nodes, yarn_of = s["nodes"], s["yarn_of"]
    a = dn.axes(nodes)
    centre = nodes.reshape(-1, 2).mean(axis=0)
    out = {}
    for side, nm in ((+1, "north"), (-1, "south")):
        who, _ = dn.visible(nodes, np.full(len(nodes), 0.5), a, centre, side)
        yarn = np.where(who >= 0, yarn_of[np.maximum(who, 0)], -1)
        out[nm] = dict(recipe=dn.colour_runs(yarn, lambda y: "青" if y in gj.VERTICAL else "白"),
                       textbook=dn.colour_runs(yarn, gj.textbook_colour),
                       navy=float(np.isin(yarn[yarn >= 0], gj.VERTICAL).mean()))
    return out


HEADER = ("| λ / D | 幅 / D | 厚さ / D | 幅 ÷ 厚さ | λ ÷ 幅 | Σℓ / 段（絹糸 1 本・λ あたり） | 輪っか | 束の幅 ÷ 厚さ 縦 / 横 | "
          "広い面の一番外が縦糸 | 縁の一番外が縦糸 | めり込み（d_f） | 通り抜け | 渡りの向き（最大の差、回） | "
          "柄の周期 ÷ 幅 | ψ（°/段） | 時間（秒） | 解き |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(r: Row, pat: dict) -> str:
    return (f"| {r.lam:g} | {r.width:.2f} | {r.thickness:.2f} | {r.width / r.thickness:.2f} | {r.lam / r.width:.3f} | "
            f"{r.length:.3f} | {r.loops} | {r.wt_v:.2f} / {r.wt_h:.2f} | {r.v_faces:.2f} | {r.v_edges:.2f} | "
            f"{r.overlap:.1e} | {r.passed} | {r.yarn_sense[0]:.2f}（{r.yarn_sense[1]} 組） | {pat['period'] / r.width:.3f} | "
            f"{r.psi:+.2f} | {r.seconds:.0f} |")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("periodic", "tighten", "table", "compare"))
    ap.add_argument("--one", type=float, default=0.0, help="compare: stage one's repeat at this lambda too")
    ap.add_argument("--start", type=float, default=0.0, help="tighten: from the direct solve at this lambda")
    ap.add_argument("--factor", type=int, default=2, help="stage two's planes per stage one's (1: 48 a dan)")
    ap.add_argument("--start-run", type=str, default="", help="tighten: go on from this rung of an earlier ladder")
    ap.add_argument("--run", type=str, default="", help="compare: the stage-two run (.npz); default: --lam's direct")
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--ladder", type=str, default="3.5,3,2.5")
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--source", type=str, default="", help="stage one's run (.npz); the default: windows at --lam")
    a = ap.parse_args(argv)
    global FACTOR
    FACTOR = a.factor
    if a.what == "periodic":
        print(periodic(a.lam, a.threads, a.source or tb.windows_path(a.lam)))
    elif a.what == "tighten":
        tighten([float(v) for v in a.ladder.split(",")], a.threads, a.start, plane_tag(), a.start_run)
    elif a.what == "compare":
        import tube_repeat as tr
        print(compare_picture(load(a.run or run_path(a.lam)), tr.load(a.one) if a.one else None))
    else:
        print(HEADER)
        for path in solved_runs():
            s = load(path)
            r = measure(s)
            print(line(r, pattern(s)) + f" {os.path.basename(path)[len('silks_'):-4]} |")
            for side, v in faces(s).items():
                print(f"  {side}: 青 {v['navy']:.2f}; " + "｜".join(f"{c} {w:.2f}" for c, w in v["recipe"]) + "; "
                      + "｜".join(f"{c} {w:.2f}" for c, w in v["textbook"]))
            if a.pictures:
                for p in stage_two_pictures(s, os.path.basename(path)[len("silks_"):-4]):
                    print("  picture:", p)


if __name__ == "__main__":
    main(sys.argv[1:])
