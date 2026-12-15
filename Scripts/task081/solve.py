"""Task 081: Task 078's two-stage solve of the maru-yotsu braid, with more silks and finer nodes.

    .build/task075/venv/bin/python Scripts/task081/solve.py one --n 19 --lam 3            # one row (kept)
    .build/task075/venv/bin/python Scripts/task081/solve.py one --n 10 --lam 3 --s 0.5
    .build/task075/venv/bin/python Scripts/task081/solve.py rows --jobs 3                 # every row of the table

**Nothing about the solve is new.** Stage one is Task 078's (the yarns as round tubes, from the
procedure); in units of the tube it does not depend on N, so Task 078's own stage one for N = 10 is
read from Task 078's cache (`a_free`, kept in units of the tube) and used for every N (silks.py).
Stage two is Task 078's `solve` after its stage one, line for line: the yarns' sections swept along
the tubes' paths (`lay_on_paths`), the silks placed shrunk to the tube and grown by 1.1 a step
(`growth_of`), Task 076's rounds (`_Problem.solve`), stopped as jammed (`Jammed`) as Task 078 stops.
Task 078's near pairs (each pair reached by its own two segments' lengths) are used.

Two things are added, neither of which changes where a solve goes:

- **A time limit** (the instructions: a solve that would take more than 45 minutes is stopped and
  written down as out of time). Stage two's clock is checked at every evaluation of the objective;
  past TIME_LIMIT seconds it stops (`OutOfTime`), keeps the free coordinates it had and the rounds it
  finished in the cache as `.timeout.npz`, and the row reads 時間切れ.
- **The objective's gradient is gathered with one bincount per component** instead of twelve (Task
  076's `fun` adds four contributions, each with three bincounts). The terms are the same; their
  order of summation differs, so the values agree to rounding (check.py compares the two).

Rows whose stage two Task 078 solved (N = 10, s = d_f) are not solved again: they are read from Task
078's cache (`load`).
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
sys.path.insert(0, _HERE)
import silks as sk  # noqa: E402

br, st, hd = sk.br, sk.st, sk.hd
cr = br.cr
REPO = br.REPO
CACHE = os.path.join(REPO, ".build", "task081", "cache")
LOGS = os.path.join(REPO, ".build", "task081", "logs")
CACHE_078 = br.CACHE                       # read only
TIME_LIMIT = 45 * 60                       # seconds of stage two (the instructions)


class OutOfTime(RuntimeError):
    """Stage two ran past TIME_LIMIT."""


# ------------------------------------------------------------------ stage one, kept

def braid_078(lam: float) -> st.Braid:
    """The Task 078 braid whose stage one is used: N = 10, untwisted, s = d_f."""
    return st.make_braid(br.TABLE_N, st.UNTWISTED, lam)


def stage_one(braid: st.Braid) -> br.YarnStage:
    """Task 078's stage one for this lambda (N = 10, from Task 078's cache), put on this braid: the
    free coordinates are in units of the tube, and the problem in those units does not depend on N
    (silks.py; check.py compares the first shapes)."""
    b10 = braid_078(braid.cycle / braid.unit)
    path = os.path.join(CACHE_078, br.cache_name(b10))
    if not os.path.exists(path):
        raise FileNotFoundError(f"Task 078's stage one for lambda = {braid.cycle / braid.unit:g} D is not kept: {path}")
    with np.load(path) as f:
        done = {k: f["a_" + k] for k in br._COUNTS}
        x = f["a_free"]
    pl = br.plan(braid, sk.yarn_stations(braid))
    return br.solve_yarns(braid, pl, x=x, done=done)


# ------------------------------------------------------------------- the problem

CHUNKS = 4                      # the near pairs are cut into this many pieces, whatever the threads
_POOL = None


def _pool(threads: int):
    global _POOL
    if _POOL is None or _POOL._max_workers != threads:
        from concurrent.futures import ThreadPoolExecutor
        _POOL = ThreadPoolExecutor(threads)
    return _POOL


class Problem(br._Problem):
    """Task 078's problem (076's objective with each pair's own reach and the contact distance
    self.dia) with a clock. The near pairs (Task 078's Verlet list, the same pairs) are cut into
    CHUNKS pieces in order; each piece is filtered, measured and pushed apart on its own, and the
    pieces' sums are added in order. With threads > 1 the pieces run at once (numpy lets go of the
    interpreter in its loops); the pieces and the order of the sums are the same for any number of
    threads, so the numbers are too."""

    def __init__(self, stations: np.ndarray, first: np.ndarray, deadline: float = math.inf,
                 threads: int = 1) -> None:
        super().__init__(stations, first)
        self.deadline = deadline
        self.threads = threads
        self.last_x: np.ndarray | None = None

    def _verlet_list(self, p: np.ndarray, extra: float):
        """Task 078's near_pairs up to its last filter: the Verlet list, the segments' lengths and midpoints."""
        length = np.linalg.norm(np.diff(p, axis=1), axis=2).ravel()
        mid = (p[:, :-1] + p[:, 1:]).reshape(-1, 3) / 2.0
        c = self._verlet
        if (c is None or extra > c["extra"]
                or np.abs(p - c["p"]).max() > cr.VERLET_MARGIN / 4.0
                or (length - c["length"]).max() > cr.VERLET_MARGIN / 2.0):
            ij = self.pairs(p, extra, cr.VERLET_MARGIN)
            c = self._verlet = dict(p=p.copy(), ij=ij, extra=extra, length=length)
        return c["ij"], length, mid

    def _piece(self, p: np.ndarray, ij: np.ndarray, length: np.ndarray, mid: np.ndarray, extra: float):
        """One piece of the near pairs: Task 078's last filter, then 076's push apart. Returns the
        value and the gradient on the nodes, (F (K + 1), 3), or None when nothing pushes."""
        if not len(ij):
            return 0.0, None
        i, j = ij[:, 0], ij[:, 1]
        reach = self.dia + (length[i] + length[j]) / 2.0 + extra + 1e-9
        gap = mid[i] - mid[j]
        ij = ij[np.einsum("ij,ij->i", gap, gap) < reach * reach]
        if not len(ij):
            return 0.0, None
        dist, v, s_, t_ = self.distances(p, ij)
        force = np.maximum(0.0, self.lam_of(ij) + self.mu * (self.dia - dist))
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

    def fun(self, x: np.ndarray) -> tuple[float, np.ndarray]:
        if time.perf_counter() > self.deadline:
            raise OutOfTime()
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
        cuts = np.linspace(0, len(ij), CHUNKS + 1).astype(int)
        pieces = [ij[a:b] for a, b in zip(cuts[:-1], cuts[1:])]
        if self.threads > 1 and len(ij):
            out = list(_pool(self.threads).map(lambda q: self._piece(p, q, length, mid, extra), pieces))
        else:
            out = [self._piece(p, q, length, mid, extra) for q in pieces]
        flat = g.reshape(-1, 3)
        for v_, gp in out:
            val += v_
            if gp is not None:
                flat += gp
        ga = np.einsum("fkc,fc->fk", g, self.v)
        gz = g[:, :, 2].copy()
        if len(self.root_f):
            push = np.maximum(0.0, self.root_lam - self.mu * self.root_values(a_, z_))
            if push.any():
                val += float((push ** 2).sum() / (2.0 * self.mu))
                np.add.at(ga, (self.root_f, self.root_node), -push * self.root_dir[:, 0])
                np.add.at(gz, (self.root_f, self.root_node), -push * self.root_dir[:, 1])
        return val, np.stack([ga[:, 1:-1], gz[:, 1:-1]], axis=2).ravel()


def silk_problem(braid: st.Braid, ys: br.YarnStage, deadline: float = math.inf, threads: int = 1):
    """Task 078's _silk_problem on this braid's stage-two planes."""
    t = sk.silk_stations(braid)
    first, yarn_of, ply_of = br.lay_on_paths(braid, ys, t)
    return Problem(t, first, deadline, threads), first, yarn_of, ply_of


# --------------------------------------------------------------------- stage two

@dataclass
class Partial:
    """What a solve that ran out of time had done."""
    x: np.ndarray
    rounds: int
    history: list
    penetrations: list
    seconds: float
    size: float                     # the contact distance it was at


def solve(braid: st.Braid, log=None, limit: float = TIME_LIMIT, threads: int = 1) -> br.Solved:
    """Task 078's br.solve with stage one read (stage_one) and a clock on stage two."""
    ys = stage_one(braid)
    start = time.perf_counter()
    prob, first, yarn_of, ply_of = silk_problem(braid, ys, deadline=start + limit, threads=threads)
    if log is not None:
        log(f"  stage two: {len(prob.t) - 1} planes, {prob.f} silks, {prob.f * prob.k} capsules, "
            f"{threads} threads; stage one read from Task 078 (tube {ys.tube / braid.unit:.3f} D)")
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
            if q[-1] > br.JAMMED * dia:
                raise br.Jammed(f"二段目が詰まった: 絹糸 {dia:.2f} d_f で {r} 回解いても重なり {q[-1]:.2f} d_f"
                                f"（Σℓ {h[0]:.0f} → {h[-1]:.0f} d_f、{time.perf_counter() - start:.0f} 秒）")
    except OutOfTime as e:
        e.partial = Partial(x=prob.last_x.copy() if prob.last_x is not None else x, rounds=rounds,
                            history=history, penetrations=pens, seconds=time.perf_counter() - start, size=prob.dia)
        raise
    done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations,
                seconds=time.perf_counter() - start, history=history, penetrations=pens)
    return br.Solved(braid=braid, plan=br.plan(braid, ys.stations), yarns=ys, stations=prob.t, first=br._positions(prob.t, first), nodes=prob.positions(x),
                     yarn_of=yarn_of, ply_of=ply_of, report=br._report(prob, x, done, 1.0), free=x)


# -------------------------------------------------------------------------- cache

def cache_name(braid: st.Braid) -> str:
    """The inputs: N, lambda, c, s, and both stages' planes."""
    ka = len(sk.yarn_stations(braid)) - 1
    kc = len(sk.silk_stations(braid)) - 1
    return (f"maru-yotsu_text_untwisted{braid.yarns[0].filaments}_lam{braid.cycle / braid.unit:g}_c{braid.cycles}"
            f"_s{braid.silk.spacing:g}_ka{ka}_kc{kc}.npz")


def is_078(braid: st.Braid) -> bool:
    """A row Task 078 solved (N = 10, s = d_f, c = 4): read, not solved again."""
    return braid.yarns[0].filaments == br.TABLE_N and braid.silk.spacing == 1.0 and braid.cycles == 4


def _assemble(braid: st.Braid, xc: np.ndarray, dc: dict) -> br.Solved:
    ys = stage_one(braid)
    prob, first, yarn_of, ply_of = silk_problem(braid, ys)
    return br.Solved(braid=braid, plan=br.plan(braid, ys.stations), yarns=ys, stations=prob.t,
                     first=br._positions(prob.t, first), nodes=prob.positions(xc), yarn_of=yarn_of,
                     ply_of=ply_of, report=br._report(prob, xc, dc, 1.0), free=xc)


def load(n: int, lam: float, spacing: float = 1.0, orientation: str = sk.TEXT, solve_missing: bool = False,
         log=None, refresh: bool = False, threads: int = 1, limit: float = TIME_LIMIT) -> br.Solved:
    """The row's solve: Task 078's (N = 10, s = d_f) from its cache, or this task's from
    .build/task081/cache; solved and kept when missing and solve_missing. Mirrored for `photo`.
    Raises br.Jammed or OutOfTime as kept (OutOfTime without a partial when the solve was stopped by
    hand: a .stopped.txt beside the cache, written by hand, says why)."""
    braid = sk.make_braid(n, lam, spacing)
    if is_078(braid):
        s = br.load_or_solve(braid_078(lam), cache=CACHE_078)
        s = _with_braid(s, braid)
    else:
        path = os.path.join(CACHE, cache_name(braid))
        jammed = path.replace(".npz", ".jammed.txt")
        timeout = path.replace(".npz", ".timeout.npz")
        stopped = path.replace(".npz", ".stopped.txt")   # stopped by hand before the limit (the results say why)
        if not refresh and os.path.exists(stopped):
            with open(stopped) as f:
                e = OutOfTime(f.read().strip())
            e.partial = None
            raise e
        if not refresh and os.path.exists(jammed):
            with open(jammed) as f:
                raise br.Jammed(f.read().strip())
        if not refresh and os.path.exists(timeout):
            with np.load(timeout) as f:
                e = OutOfTime(f"時間切れ: {float(f['seconds']):.0f} 秒で止めた（{int(f['rounds'])} 回まで、"
                              f"絹糸 {float(f['size']):.2f} d_f）")
                e.partial = Partial(x=f["x"], rounds=int(f["rounds"]), history=list(f["history"]),
                                    penetrations=list(f["penetrations"]), seconds=float(f["seconds"]),
                                    size=float(f["size"]))
            raise e
        if not refresh and os.path.exists(path):
            with np.load(path) as f:
                dc = {k: f["c_" + k] for k in br._COUNTS}
                xc = f["c_free"]
            s = _assemble(braid, xc, dc)
        elif solve_missing:
            os.makedirs(CACHE, exist_ok=True)
            try:
                s = solve(braid, log, limit=limit, threads=threads)
            except br.Jammed as e:
                with open(jammed, "w") as f:
                    f.write(str(e) + "\n")
                raise
            except OutOfTime as e:
                p = e.partial
                np.savez(timeout, x=p.x, rounds=p.rounds, history=np.array(p.history),
                         penetrations=np.array(p.penetrations), seconds=p.seconds, size=p.size)
                raise
            keep = {"c_free": s.free}
            for k in br._COUNTS:
                v = getattr(s.report, k)
                keep["c_" + k] = np.array(v) if k in ("history", "penetrations") else v
            np.savez(path, **keep)
        else:
            raise FileNotFoundError(f"not solved yet: {path}")
    return hd.mirror(s) if orientation == sk.PHOTO else s


def _with_braid(s: br.Solved, braid: st.Braid) -> br.Solved:
    """Task 078's solve with this task's braid (the same numbers: Bundle for N = 10 is Task 075's)."""
    import dataclasses
    return dataclasses.replace(s, braid=braid)


# ---------------------------------------------------------------------------- rows

# (N, s / d_f, lambda / D) in the order the instructions' table lists them
ROWS = tuple((10, 1.0, lam) for lam in (2.0, 3.0, 4.0)) \
    + tuple((10, 0.5, lam) for lam in (2.0, 3.0, 4.0)) \
    + tuple((19, 1.0, lam) for lam in (2.0, 3.0, 4.0)) \
    + tuple((37, 1.0, lam) for lam in (2.0, 3.0, 4.0)) \
    + ((37, 0.5, 3.0),) \
    + ((61, 1.0, 3.0),)             # "time allowing" (the instructions, 2.2): lambda = 3 D only


def log_path(braid: st.Braid) -> str:
    return os.path.join(LOGS, cache_name(braid).replace(".npz", ".log"))


def _job(job: tuple) -> str:
    n, spacing, lam, refresh, threads = job
    braid = sk.make_braid(n, lam, spacing)
    os.makedirs(LOGS, exist_ok=True)
    clock = time.perf_counter()
    with open(log_path(braid), "a") as f:
        def log(line: str) -> None:
            f.write(line + "\n")
            f.flush()
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} N = {n}, s = {spacing:g} d_f, lambda = {lam:g} D")
        try:
            s = load(n, lam, spacing, solve_missing=True, log=log, refresh=refresh, threads=threads)
            msg = f"solved: overlap {s.report.max_penetration:.2e} d_f, stage two {s.report.seconds:.0f} s"
        except (br.Jammed, OutOfTime) as e:
            msg = f"{type(e).__name__}: {e}"
        log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    return f"N = {n}, s = {spacing:g}, lambda = {lam:g}: {msg}"


def run(rows, jobs: int = 1, refresh: bool = False, threads: int = 1) -> None:
    work = [r + (refresh, threads) for r in rows]
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(jobs) as ex:
            futures = [ex.submit(_job, w) for w in work]
            for fu in as_completed(futures):
                print(fu.result(), flush=True)
    else:
        for w in work:
            print(_job(w), flush=True)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("one", "rows"))
    ap.add_argument("--n", type=int, default=19)
    ap.add_argument("--lam", type=float, default=3.0)
    ap.add_argument("--s", type=float, default=1.0, help="node spacing, d_f")
    ap.add_argument("--rows", default="", help="rows: N:s:lambda,... (default: every row of the table)")
    ap.add_argument("--jobs", type=int, default=1, help="rows solved at once (processes)")
    ap.add_argument("--threads", type=int, default=1, help="threads in each solve (the numbers do not change)")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args(argv)
    if a.what == "one":
        run([(a.n, a.s, a.lam)], 1, a.refresh, a.threads)
        return
    rows = ROWS if not a.rows else tuple(tuple(float(v) if i else int(v) for i, v in enumerate(r.split(":")))
                                         for r in a.rows.split(","))
    run(rows, a.jobs, a.refresh, a.threads)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
