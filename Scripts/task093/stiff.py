"""Task 093: a bending stiffness added to the silks, the flat braid (Task 092's 2.5 D) and the round one (Task 091's 3 D,
128 planes a cycle), the bending length ell_b raised step by step.

    .build/task075/venv/bin/python Scripts/task093/stiff.py check                       # the gradient, against differences
    .build/task075/venv/bin/python Scripts/task093/stiff.py run --braid hira --ladder 0.5,1,2,4 [--threads 3]
    .build/task075/venv/bin/python Scripts/task093/stiff.py run --braid yatsu --ladder 0.5,1,2,4 [--threads 3]
    options of run: --form harm   --start-run RUN.npz   --tag NAME   --lam 2.6 (hira: squeezed from --start-run)

**The energy** (the instructions' 0., divided by the tension): E = sum of lengths + (ell_b^2 / 2) sum over the nodes of
theta^2 / ds. theta is the angle between the two pieces meeting at a node (atan2 of their cross and dot products), ds
the mean of the two pieces' lengths (`form` "mean": the curvature is theta / ds over a stretch ds). The overlaps, the
repeat (the last plane the first turned by psi, relabelled in the flat braid), psi free, no weight, no twist and no tie
between the silks: as in Tasks 089-092, whose `fun` is called as it is and the bending added to it. Every node of the
section is counted once: nodes 1 .. n, node n being node 0 of the silk that goes on from it, turned by psi.

**The other form** ("harm"): ds the harmonic mean of the two pieces, 2 a b / (a + b). The same as the mean where the
pieces are equal, and the same curve as the planes get finer; but where a piece nearly square to the axis is long (up to
4.7 d_f in Task 091) and its neighbour short (0.09 d_f), the mean takes the corner as rounded over half the long piece,
and the harmonic mean as turned within the short one. The two bracket what these planes can say of such a corner.

**The variables**: with ell_b > 0 the highest wiggles of a silk are stiff as ell_b^2 / ds^3, far above the rest, and L-BFGS
crawls. The free coordinates are taken as x = x0-free linear map of y, x = L^-T y, A = L L^T the (banded, silk by silk)
stiffness of the tension and the bending of the first shape plus HOLD on the diagonal. The energy is the same function
of the shape; only the path of the minimiser changes. --no-precondition leaves it out.

**A rung**: the first shape is the solve at the next smaller ell_b; mu from Task 090's 640; Task 078's rounds, which settle
by the whole energy (not the lengths alone); 45 minutes. A rung that jams or takes a silk through another is kept as
*_stopped.npz and ends the ladder. **A rung out of time** whose overlaps are already within TOLERANCE and that took no
silk through another is kept as a shape that had not settled (`kind` "time", with how much the energy still moved in the
last round) and the ladder goes on from it; with deeper overlaps it ends the ladder.

Units: d_f = 1, the tension of a silk = 1.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time

import numpy as np
from scipy.linalg import cholesky_banded, solve_banded

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
REPO = os.path.dirname(_SCRIPTS)
BUILD = os.path.join(REPO, ".build", "task093")
RUNS = os.path.join(BUILD, "runs")
LOGS = os.path.join(BUILD, "logs")
PEEK = os.path.join(BUILD, "peek")

LIMIT = 45 * 60                         # s: a solve (the instructions)
MU_RUNG = 640.0                         # Task 090's
HOLD = 100.0                            # the map's diagonal (tried 100, 640 and 4000 on the flat braid: 100 went down fastest)
LADDER = (0.5, 1.0, 2.0, 4.0)
HIRA_RUN = os.path.join(REPO, ".build", "task092", "runs", "silks_lam2.5_from5.75_p48.npz")
YATSU_LAM = 3.0
TOLERANCE = 1e-3                        # d_f


# ------------------------------------------------------------------------------- the bending energy

def bending(p: np.ndarray, form: str = "mean") -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
    """p (F, m, 3): the nodes of F silks. The sum over the inner nodes of theta^2 / ds (to be multiplied by
    ell_b^2 / 2), its gradient on p, theta (F, m - 2) and ds (F, m - 2)."""
    seg = np.diff(p, axis=1)
    ell = np.linalg.norm(seg, axis=2)
    t = seg / ell[:, :, None]
    u, w = t[:, :-1], t[:, 1:]
    a, b = ell[:, :-1], ell[:, 1:]
    c = np.einsum("fkc,fkc->fk", u, w)
    s = np.linalg.norm(np.cross(u, w), axis=2)
    th = np.arctan2(s, c)
    ratio = np.where(th > 1e-4, th / np.maximum(s, 1e-300), 1.0 + th ** 2 / 6.0)        # theta / sin theta
    if form == "mean":
        inv = 2.0 / (a + b)
        da = db = -0.5 * inv ** 2
    elif form == "harm":
        inv = 0.5 * (1.0 / a + 1.0 / b)
        da, db = -0.5 / a ** 2, -0.5 / b ** 2
    else:
        raise ValueError(form)
    val = float((th ** 2 * inv).sum())
    k = -2.0 * ratio * inv                                        # d val / d c
    gu = (k / a)[:, :, None] * (w - c[:, :, None] * u) + (th ** 2 * da)[:, :, None] * u      # on the piece before
    gw = (k / b)[:, :, None] * (u - c[:, :, None] * w) + (th ** 2 * db)[:, :, None] * w      # on the piece after
    g = np.zeros_like(p)
    g[:, :-2] -= gu
    g[:, 1:-1] += gu - gw
    g[:, 2:] += gw
    return val, g, th, 1.0 / inv


def stiffness_bands(ell: np.ndarray, ell_b: float, hold: float) -> np.ndarray:
    """(3, F n): upper bands (scipy's cholesky_banded) of the stiffness square to the silks of tension and bending,
    silk by silk with free ends, for pieces ell (F, n) after each of the silks' n nodes, plus hold."""
    F, n = ell.shape
    main = np.full((F, n), hold)
    one = np.zeros((F, n))                                         # between node k and k + 1
    two = np.zeros((F, n))                                         # between node k and k + 2
    r = 1.0 / ell[:, :-1]
    main[:, :-1] += r
    main[:, 1:] += r
    one[:, :-1] -= r
    a, b = ell[:, :-2], ell[:, 1:-1]
    q = ell_b ** 2 * 2.0 / (a + b)
    ca, cm, cb = 1.0 / a, -(1.0 / a + 1.0 / b), 1.0 / b            # the turn at the middle node
    main[:, :-2] += q * ca * ca
    main[:, 1:-1] += q * cm * cm
    main[:, 2:] += q * cb * cb
    one[:, :-2] += q * ca * cm
    one[:, 1:-1] += q * cm * cb
    two[:, :-2] += q * ca * cb
    out = np.zeros((3, F * n))
    out[2] = main.ravel()
    out[1, 1:] = one.ravel()[:-1]
    out[0, 2:] = two.ravel()[:-2]
    return out


def bent(Base):
    """Task 089's Periodic or Task 092's Relabelled with the bending added and the variables mapped."""

    class Bent(Base):
        ell_b = 0.0
        form = "mean"
        bands = None

        def stiffen(self, ell_b: float, form: str = "mean", precondition: bool = True) -> "Bent":
            self.ell_b, self.form = float(ell_b), form
            if not hasattr(self, "src"):
                self.src = np.arange(self.f)
            if precondition:
                p = np.concatenate([np.broadcast_to(self.t[None, :self.home + 1, None], (self.f, self.home + 1, 1)),
                                    np.concatenate([self.first[:, :self.home + 1]], axis=1)], axis=2)
                ell = np.linalg.norm(np.diff(p, axis=1), axis=2)
                up = cholesky_banded(stiffness_bands(ell, self.ell_b, HOLD) / HOLD)       # A / HOLD = U^T U
                low = np.zeros_like(up)                                                    # U^T, lower bands
                low[0] = up[2]
                low[1, :-1] = up[1, 1:]
                low[2, :-2] = up[0, 2:]
                self.bands = (up, low)
            return self

        # x (the free coordinates, as the base class has them) = U^-1 y
        def to_x(self, y: np.ndarray) -> np.ndarray:
            if self.bands is None:
                return y
            return np.append(solve_banded((0, 2), self.bands[0], y[:-1].reshape(-1, 2), check_finite=False).ravel(), y[-1])

        def to_y(self, x: np.ndarray) -> np.ndarray:
            if self.bands is None:
                return x
            up, v = self.bands[0], x[:-1].reshape(-1, 2)
            out = up[2][:, None] * v
            out[:-1] += up[1, 1:, None] * v[1:]
            out[:-2] += up[0, 2:, None] * v[2:]
            return np.append(out.ravel(), x[-1])

        def grad_y(self, g: np.ndarray) -> np.ndarray:
            if self.bands is None:
                return g
            return np.append(solve_banded((2, 0), self.bands[1], g[:-1].reshape(-1, 2), check_finite=False).ravel(), g[-1])

        def coords(self, y):
            return super().coords(self.to_x(y))

        def initial(self):
            return self.to_y(super().initial())

        def bend(self, y: np.ndarray) -> tuple[float, np.ndarray]:
            """(ell_b^2 / 2) x the bending of nodes 1 .. n, and its gradient on the base class's x."""
            n = self.home
            a_, z_ = self.coords(y)
            p = np.stack([np.broadcast_to(self.t[None, :n + 2], (self.f, n + 2)), a_[:, :n + 2], z_[:, :n + 2]], axis=2)
            val, g, _, _ = bending(p, self.form)
            k = 0.5 * self.ell_b ** 2
            gyz = k * g[:, :, 1:]
            body = gyz[:, :n].copy()
            moved = gyz[:, n:]                                     # planes n, n + 1: planes 0, 1 of src, turned by psi
            psi = self.psi_of(y)
            back = np.zeros_like(body[:, :2])
            c, s = math.cos(psi), math.sin(psi)
            back[self.src] = np.stack([c * moved[..., 0] + s * moved[..., 1], -s * moved[..., 0] + c * moved[..., 1]], axis=2)
            body[:, :2] += back
            d_psi = float((-moved[..., 0] * z_[:, n:n + 2] + moved[..., 1] * a_[:, n:n + 2]).sum())
            return k * val, np.append(body.ravel(), d_psi / self.scale)

        def length(self, p: np.ndarray) -> float:
            return float(super().lengths(p).sum())

        def lengths(self, p):
            """Each silk's energy, lengths and bending: what Task 078's rounds sum, log ("sum") and settle by."""
            out = super().lengths(p)
            if self.ell_b > 0.0:
                n = self.home
                q = p[:, :n + 2]
                th, d = angles(q) if self.form == "mean" else (bending(q)[2], bending(q, "harm")[3])
                out = out + 0.5 * self.ell_b ** 2 * (th ** 2 / d).sum(axis=1)
            return out

        def fun(self, y):
            val, g = super().fun(y)
            if self.ell_b > 0.0:
                v, gb = self.bend(y)
                val, g = val + v, g + gb
            return val, self.grad_y(g)

    Bent.__name__ = "Bent" + Base.__name__
    return Bent


# ------------------------------------------------------------------------------------ the two braids

class Hira:
    """Task 092's flat braid: one dan, relabelled."""
    name = "hira"

    def __init__(self) -> None:
        sys.path.insert(0, os.path.join(_SCRIPTS, "task092"))
        import dan_silks as ds
        self.ds, self.sw, self.br, self.sv1, self.pd = ds, ds.sw, ds.br, ds.sv1, ds.pd
        self.Problem = bent(ds.Relabelled)

    def base(self) -> dict:
        s = self.ds.load(HIRA_RUN)
        s["ell_b"] = 0.0
        return s

    def load(self, path: str) -> dict:
        return self.ds.load(path)

    def problem(self, t, yz, psi, src, deadline=math.inf, threads=1):
        return self.Problem(t, yz, psi, src, deadline=deadline, threads=threads, copy=self.ds.copy_planes(float(t[1] - t[0])))

    def keep(self, prev: dict) -> dict:
        return {k: prev[k] for k in ("lam", "dan", "source", "laid", "yarn_of", "src")}


class Yatsu:
    """Task 091's round braid: two cycles, every silk its own again (the relabelling the identity)."""
    name = "yatsu"

    def __init__(self) -> None:
        sys.path.insert(0, os.path.join(_SCRIPTS, "task091"))
        import finer as fn
        self.fn, self.pd, self.sw, self.br, self.sv1 = fn, fn.pd, fn.sw, fn.br, fn.sv1
        self.Problem = bent(fn.pd.Periodic)

    def base(self) -> dict:
        s, g = self.fn.load(YATSU_LAM)
        return dict(lam=s.lam, nodes=s.nodes, t=s.t, psi=s.psi, yarn_of=s.yarn_of, ply_of=s.ply_of, ell_b=0.0,
                    src=np.arange(len(s.nodes)), overlap=s.overlap, seconds=s.seconds, rounds=s.rounds, passed=s.passed)

    def load(self, path: str) -> dict:
        with np.load(path) as f:
            return {k: (f[k].item() if f[k].ndim == 0 else f[k]) for k in f.files}

    def problem(self, t, yz, psi, src, deadline=math.inf, threads=1):
        return self.Problem(t, yz, psi, deadline=deadline, threads=threads, copy=self.fn.tg.copy_planes(float(t[1] - t[0])))

    def keep(self, prev: dict) -> dict:
        return {k: prev[k] for k in ("lam", "yarn_of", "ply_of", "src")}


BRAIDS = {"hira": Hira, "yatsu": Yatsu}


def run_path(braid: str, ell_b: float, tag: str = "", stopped: bool = False) -> str:
    return os.path.join(RUNS, f"{braid}_b{ell_b:g}{'_' + tag if tag else ''}{'_stopped' if stopped else ''}.npz")


def logger(name: str):
    os.makedirs(LOGS, exist_ok=True)
    f = open(os.path.join(LOGS, name), "a")

    def log(line: str) -> None:
        f.write(line + "\n")
        f.flush()
        print(line, flush=True)
    return log, f


def angles(p3: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    _, _, th, ds_ = bending(p3)
    return th, ds_


def section_angles(b, s: dict) -> np.ndarray:
    """(F, n) rad: the turn at every node of the section (nodes 1 .. n, the last across the seam)."""
    prob = b.problem(s["t"], s["nodes"], float(s["psi"]), s["src"]).stiffen(0.0, precondition=False)
    p = prob.positions(prob.initial())[:, :prob.home + 2]
    return angles(p)[0]


def rung(b, prev: dict, ell_b: float, log, threads: int, form: str, precondition: bool, lam: float | None = None,
         limit: float = LIMIT):
    """(the solve's file, None), or (what it stopped at, why)."""
    clock = time.perf_counter()
    meta = b.keep(prev)
    t = prev["t"]
    if lam is not None and abs(lam - float(prev["lam"])) > 1e-9:
        t = t * (lam / float(prev["lam"]))
        meta["lam"] = lam
    first = prev["nodes"].copy()
    prob = b.problem(t, first, float(prev["psi"]), prev["src"], deadline=clock + limit, threads=threads)
    prob.stiffen(ell_b, form, precondition)
    prob.mu = MU_RUNG
    log(f"  rung ell_b {ell_b:g} d_f ({form}{'' if precondition else ', no map'}) from ell_b {float(prev['ell_b']):g}, lambda "
        f"{float(meta['lam']):g} D: h {t[1] - t[0]:.4f} d_f, {prob.copy} planes beside; bending of the first shape "
        f"{prob.bend(prob.initial())[0]:.2f}, sum of lengths {prob.length(prob.positions(prob.initial())):.2f}")
    meta.update(ell_b=ell_b, from_b=float(prev["ell_b"]), from_lam=float(prev["lam"]), form=form, t=t, first=first,
                psi_start=float(prev["psi"]))
    energies: list[float] = []

    def told(line: str) -> None:
        if "sum " in line:
            energies.append(float(line.split("sum ")[1].split(",")[0]))
        log(line)
    try:
        xs, rounds, history, pens = b.sw.grow(prob, prob.initial(), [1.0], told)
        why = None
    except (b.sv1.OutOfTime, b.br.Jammed) as e:
        why = "jammed" if isinstance(e, b.br.Jammed) else "time"
        xs = prob.last_x if prob.last_x is not None else prob.initial()
        rounds, history, pens = len(energies), list(energies), list(e.pens)
    yz = prob.section(xs)
    p3 = prob.positions(xs)
    ij, dist = prob.overlaps(p3)
    deepest = float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0
    passed = b.pd.twist(yz, first)
    out = dict(nodes=yz, psi=prob.psi_of(xs), seconds=time.perf_counter() - clock, rounds=rounds, history=np.array(history),
               pens=np.array(pens), overlap=deepest, passed=passed[1], bend=prob.bend(xs)[0],
               length=prob.length(p3), evaluations=prob.evaluations, **meta)
    if why is None and passed[1]:
        why = "passed"
    return out, why


def ladder(b, rungs, threads: int, form: str = "mean", tag: str = "", start_run: str = "", lam: float | None = None,
           precondition: bool = True) -> None:
    log, f = logger(f"{b.name}{'_' + tag if tag else ''}.log")
    prev = b.load(start_run) if start_run else b.base()
    prev.setdefault("ell_b", 0.0)                             # a solve of an earlier task
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {b.name} ell_b {list(rungs)} from ell_b {float(prev['ell_b']):g} "
        f"({start_run or 'the solve before this task'}; pid {os.getpid()}, {threads} threads, {LIMIT} s a rung)")
    os.makedirs(RUNS, exist_ok=True)
    for q in rungs:
        out, why = rung(b, prev, q, log, threads, form, precondition, lam)
        usable = why is None or (why == "time" and out["overlap"] <= TOLERANCE and out["passed"] == 0)
        np.savez(run_path(b.name, q, tag, not usable), kind=why or "solved", **out)
        th = np.degrees(section_angles(b, out))
        log(f"  {'solved' if why is None else ('NOT SETTLED (' if usable else 'STOPPED (') + why + ')'} ell_b {q:g}: overlap {out['overlap']:.1e} d_f, psi "
            f"{math.degrees(out['psi']):+.3f} deg, sum {out['length']:.2f}, bending {out['bend']:.2f}, turns: largest "
            f"{th.max():.1f}, top 1% {np.percentile(th, 99):.1f} deg, silks through silks {out['passed']}, "
            f"{out['rounds']} rounds, {out['seconds']:.0f} s")
        if not usable:
            break
        prev = out
    log(f"  ladder ended {time.strftime('%H:%M:%S')}")
    f.close()


# ------------------------------------------------------------------------------------------- checks

def check() -> None:
    """The gradient against central differences, at the two braids' shapes (with their overlaps and the repeat) and on
    the bending alone; the energy of a circle; the base class's numbers unchanged at ell_b = 0."""
    rng = np.random.default_rng(93)
    for R, m in ((5.0, 40), (5.0, 160)):
        a = np.linspace(0.0, math.pi, m + 1)
        p = np.stack([R * np.sin(a), R * np.cos(a), 0.0 * a], axis=1)[None]
        for form in ("mean", "harm"):
            v = bending(p, form)[0]
            print(f"half a circle of radius {R:g}, {m} pieces, {form}: sum theta^2/ds {v:.5f}, of a true circle over the "
                  f"same nodes {math.pi * (m - 1) / m / R:.5f}")
    for cls in (Hira, Yatsu):
        b = cls()
        s = b.base()
        t, yz, psi, src = s["t"], s["nodes"], float(s["psi"]), s["src"]
        yz = yz + rng.normal(scale=0.01, size=yz.shape)
        plain = b.problem(t, yz, psi, src).stiffen(0.0, precondition=False)
        x0 = plain.initial()
        v0, g0 = type(plain).__mro__[1].fun(plain, x0)
        v1, g1 = plain.fun(x0)
        print(f"{b.name}: ell_b = 0 against the class before: value {v1 - v0:.1e}, gradient {np.abs(g1 - g0).max():.1e}")
        for form in ("mean", "harm"):
            for pre in (False, True):
                prob = b.problem(t, yz, psi, src).stiffen(2.0, form, pre)
                prob.mu = MU_RUNG
                y = prob.initial()
                y[-1] += 0.3
                _, g = prob.fun(y)
                _, gb = prob.bend(y)
                gb = prob.grad_y(gb)
                worst = worst_b = 0.0
                for trial in range(6):
                    d = np.zeros_like(y)
                    if trial == 0:
                        d[-1] = 1.0                                    # psi
                    elif trial == 1:
                        d[:-1].reshape(prob.f, prob.home, 2)[:, :2] = rng.normal(size=(prob.f, 2, 2))      # the seam
                    elif trial == 2:
                        d[:-1].reshape(prob.f, prob.home, 2)[:, -2:] = rng.normal(size=(prob.f, 2, 2))
                    else:
                        d = rng.normal(size=y.shape)
                    d /= np.linalg.norm(d)
                    e = 1e-5
                    num = (prob.fun(y + e * d)[0] - prob.fun(y - e * d)[0]) / (2.0 * e)
                    numb = (prob.bend(y + e * d)[0] - prob.bend(y - e * d)[0]) / (2.0 * e)
                    worst = max(worst, abs(num - g @ d) / max(1.0, abs(num)))
                    worst_b = max(worst_b, abs(numb - gb @ d) / max(1.0, abs(numb)))
                back = np.abs(prob.to_y(prob.to_x(y)) - y).max()
                print(f"{b.name}, {form}, {'mapped' if pre else 'plain '}: gradient against differences, 6 directions: "
                      f"whole {worst:.1e}, bending alone {worst_b:.1e} (relative); map and back {back:.1e}")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("check", "run"))
    ap.add_argument("--braid", choices=tuple(BRAIDS), default="hira")
    ap.add_argument("--ladder", type=str, default=",".join(f"{v:g}" for v in LADDER))
    ap.add_argument("--form", choices=("mean", "harm"), default="mean")
    ap.add_argument("--tag", type=str, default="")
    ap.add_argument("--start-run", type=str, default="")
    ap.add_argument("--lam", type=float, default=0.0)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--no-precondition", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "check":
        check()
    else:
        ladder(BRAIDS[a.braid](), [float(v) for v in a.ladder.split(",")], a.threads, a.form, a.tag, a.start_run,
               a.lam or None, not a.no_precondition)


if __name__ == "__main__":
    main(sys.argv[1:])
