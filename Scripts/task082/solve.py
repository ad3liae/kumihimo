"""Task 082: Task 078's two-stage solve of the yatsu-kongo braid (8S, and 8Z for the mirror check).

    .build/task075/venv/bin/python Scripts/task082/solve.py ladder --lam 2                # stage one, every rung down to 2 D
    .build/task075/venv/bin/python Scripts/task082/solve.py one --n 3 --lam 3            # one solve (kept)
    .build/task075/venv/bin/python Scripts/task082/solve.py one --n 3 --lam 3 --method 8Z
    .build/task075/venv/bin/python Scripts/task082/solve.py rows --rows 10:2,10:3,10:4 --jobs 3

**The solve is Task 078's, from this task's first shape** (kongo.py: the disk's moves on the ring).
Stage one: every yarn one round tube (diameter `tube_of`: D, but at most lambda / 5.75), the
least sum of lengths with no two tubes overlapping, from the first shape (`br._Problem.solve`, Task
076's rounds). Stage two: the yarns' sections swept along the tubes' paths (`br.lay_on_paths`), the
silks grown from the tube's size by 1.1 a step (`br.growth_of`), Task 076's rounds, stopped as jammed
(`br.Jammed`) as Task 078 stops. The objective with its pieces and threads and the clock are Task 081's
(`Problem`).

**Stage one does not depend on N.** In units of the tube the first shape and the node planes depend on
lambda / D only (the ring, R_in and R_out are in D; the tube is D x min(1, lambda / 5.75 D)), so stage
one is solved once for each method, lambda and c and kept apart (`.yarns.npz`). **It is solved down a
ladder of lambda** (`stage_one`: from 16 D, where the first shape's tubes do not overlap, x shrunk a rung
at a time); a solve's time is both stages' as kept, stage one's the whole ladder's down to its lambda.

**The time limit** (the instructions: 45 minutes a solve) holds for stage one's ladder and for each
stage two on its own. Past it the solve stops (`OutOfTime`) and the row reads 時間切れ.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import kongo as kg  # noqa: E402

sk, br, st = kg.sk, kg.br, kg.st
hd = sk.hd
cr = br.cr


def _load_081_solve():
    """Task 081's solve.py, by path (this folder's solve.py has the same name)."""
    spec = importlib.util.spec_from_file_location("solve081", os.path.join(_HERE, "..", "task081", "solve.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["solve081"] = mod            # its dataclasses look themselves up there
    spec.loader.exec_module(mod)
    return mod


sv = _load_081_solve()
OutOfTime = sv.OutOfTime
REPO = br.REPO
CACHE = os.path.join(REPO, ".build", "task082", "cache")
LOGS = os.path.join(REPO, ".build", "task082", "logs")
TIME_LIMIT = 45 * 60                       # seconds, both stages (the instructions)


# ------------------------------------------------------------------- stage one

# **Stage one is solved down a ladder of lambda, not from the first shape at lambda itself.** At lambda =
# 3 D a move is 0.375 D of the braid: the mover sweeps 110 deg at R_out in that, and the next mover sweeps
# the same side at R_out 0.2-0.3 D further on, so the first shape's tubes cut 0.75 into each other (and
# at every lambda tubes leaning the opposite ways are closer than their in-plane gap: two parallel tubes
# at 45 deg on a ring of 1.37 D are 1.05 cos(lean) apart). Eight tubes on one ring turning 157.5 deg a
# cycle need 2 r sin 22.5 deg cos(lean) >= D: below lambda = 3.6 D at no radius, below 4.75 D at none up
# to 2 D. Solved from there, stage one
# left an overlap of 0.74 after 4000 iterations and slowed past 4 min a round (the multipliers widened the
# near pairs). So: the first shape at START (16 D, MARGIN 0.25: no two tubes overlap), solved; then x
# shrunk to the next rung's lambda (the yarns' (y, z) at every plane kept), solved again from there, down
# to the lambda asked for. The procedure's crossings are carried down: a tube passes through another only
# if two centres meet in a plane, which describe's windings would show.
# **Every rung is solved to the end** (Task 076's stopping: overlap 1e-3 of the tube and the sum settled).
# Left at an overlap of 0.02 after two rounds (4000 iterations each, never converged), the rungs carried
# the first shape's fast sweeps down unrelaxed: at 4.75 D, shrunk from 5.75 D, tubes running almost round
# the braid 1 D apart in x were pushed 0.17 into each other and stayed 0.145 for four rounds (jammed).
LADDER = (16.0, 13.0, 10.5, 8.5, 7.0, 5.75, 4.75, 4.0, 3.5, 3.0, 2.5, 2.0)   # D; a rung at most 0.84 x the last
START_MARGIN = 0.25

# **Below 5.75 D the tube is thinner than the yarn** (Task 078's rule, `br.tube_of`, takes the tube down to
# 0.9 x lambda / 2 where round tubes cannot be braided at all; here they cannot below lambda = 5.75 tubes).
# With tubes of D the ladder solved every rung down to 5.75 D and jammed at 4.75 D (8S and 8Z alike: the
# overlap stayed at 0.04 of the tube with the stiffness at its cap while the sum of lengths rose 15-30 %).
# The overlaps were all along the braid, each between two yarns that cross each other, about 0.9 D apart
# along x at the same angle. Each pair crosses twice a cycle, one over the other and back, the same way round
# (a full twist a cycle), and the procedure puts the two crossings only a quarter cycle apart (two moves of
# eight; the solve at 16 D drew them to 0.17 of a cycle): shrunk, that half twist got too short for tubes
# of D. (Why 5.75 solved and 4.75 did not was not worked out: 5.75 is the last rung that solved.) So the tube is at most
# lambda / TUBE_LAMBDA: at and below 5.75 D every rung is the same problem in units of the tube but for the
# ends' ring (wider in tube units: the ends hold yarns of D), shrunk from the last by x and the tube together,
# so it starts with no overlap and only pulls in. Stage two starts the silks shrunk to the tube and grows them
# by 1.1 a step (`br.growth_of`, Task 078's), from 0.70 at 4 D, 0.52 at 3 D, 0.35 at 2 D.
TUBE_LAMBDA = 5.75


def tube_of(braid: st.Braid) -> float:
    """Stage one's tube: the yarn's circle, but at most lambda / TUBE_LAMBDA (above)."""
    return min(max(y.diameter for y in braid.yarns), braid.cycle / TUBE_LAMBDA)


def assemble_yarns(braid: st.Braid, pl: br.Plan, x: np.ndarray, done: dict) -> br.YarnStage:
    """Task 078's `solve_yarns` with x and done given (only assembles), with this task's tube."""
    tube = tube_of(braid)
    prob = br._Problem(pl.stations / tube, br.plan_centres(pl) / tube)
    return br.YarnStage(stations=pl.stations, first=br.plan_centres(pl), solved=prob.positions(x)[:, :, 1:] * tube,
                        tube=tube, report=br._report(prob, x, done, tube), free=x)


def yarns_name(method: str, lam: float, cycles: int, ka: int) -> str:
    return f"yatsu-kongo-{method}_lam{lam:g}_c{cycles}_ka{ka}.yarns.npz"


def _read_rung(path: str) -> tuple[np.ndarray, dict]:
    with np.load(path) as f:
        return f["a_free"], {k: f["a_" + k] for k in br._COUNTS}


def stage_one(braid: st.Braid, log=None, deadline: float = math.inf, threads: int = 1,
              solve_missing: bool = True) -> br.YarnStage:
    """Stage one for this method, lambda and c, solved down the LADDER (kept, every rung). Its seconds
    are the whole ladder's down to this rung."""
    lam = round(braid.cycle / braid.unit, 9)
    m, n, c = braid.method, braid.yarns[0].filaments, braid.cycles
    ka = len(kg.yarn_stations(braid)) - 1

    def path(q: float) -> str:
        return os.path.join(CACHE, yarns_name(m.key, q, c, ka))

    if os.path.exists(path(lam)):
        x, done = _read_rung(path(lam))
        return assemble_yarns(braid, kg.plan(braid), x, done)
    if not solve_missing:
        raise FileNotFoundError(f"stage one not solved yet: {path(lam)}")
    if lam not in LADDER:
        raise ValueError(f"lambda = {lam:g} D is not a rung of the ladder {LADDER}")
    ladder = LADDER[:LADDER.index(lam) + 1]
    prev, spent = None, 0.0
    for q in ladder:                 # the lowest rung kept
        if os.path.exists(path(q)):
            rb = kg.make_braid(n, q, m, braid.silk.spacing, c)
            x, done = _read_rung(path(q))
            prev, spent = assemble_yarns(rb, kg.plan(rb), x, done), float(done["seconds"])
    os.makedirs(CACHE, exist_ok=True)
    for q in ladder:
        if os.path.exists(path(q)):
            continue
        rb = kg.make_braid(n, q, m, braid.silk.spacing, c)
        tube = tube_of(rb)
        t = kg.yarn_stations(rb)
        if prev is None:
            first = br.plan_centres(kg.plan(rb, t, margin=START_MARGIN))
            how = f"the first shape (margin {START_MARGIN:g})"
        else:
            first = prev.solved
            how = f"lambda = {prev.stations[-1] * 2 / c / rb.unit:g} D's solve, x shrunk"
        prob = sv.Problem(t / tube, first / tube, deadline, threads)
        if log is not None:
            log(f"  stage one, lambda = {q:g} D: {len(t) - 1} planes, tubes of {tube / rb.unit:.3f} D, from {how}")
        clock = time.perf_counter()
        x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
        spent += time.perf_counter() - clock
        done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations, seconds=spent,
                    history=history, penetrations=pens)
        keep = {"a_free": x}
        for k in br._COUNTS:
            v = done[k]
            keep["a_" + k] = np.array(v) if k in ("history", "penetrations") else v
        np.savez(path(q), **keep)    # history and overlaps in tube units, like the free coordinates
        prev = assemble_yarns(rb, kg.plan(rb), x, done)
        if log is not None:
            log(f"    rung lambda = {q:g} D: overlap {prev.report.max_penetration / tube:.1e} of the tube, "
                f"{time.perf_counter() - clock:.0f} s (the ladder so far {spent:.0f} s)")
    return prev


# ------------------------------------------------------------------- stage two

def silk_problem(braid: st.Braid, ys: br.YarnStage, deadline: float = math.inf, threads: int = 1):
    t = kg.silk_stations(braid)
    first, yarn_of, ply_of = br.lay_on_paths(braid, ys, t)
    return sv.Problem(t, first, deadline, threads), first, yarn_of, ply_of


def solve(braid: st.Braid, log=None, limit: float = TIME_LIMIT, threads: int = 1) -> br.Solved:
    clock = time.perf_counter()
    ys = stage_one(braid, log, deadline=clock + limit, threads=threads)
    if log is not None:
        log(f"  stage one: overlap {ys.report.max_penetration:.2e} d_f, {ys.report.rounds} rounds, "
            f"{ys.report.seconds:.0f} s (kept)")
    start = time.perf_counter()
    prob, first, yarn_of, ply_of = silk_problem(braid, ys, deadline=start + limit, threads=threads)
    if log is not None:
        log(f"  stage two: {len(prob.t) - 1} planes, {prob.f} silks, {prob.f * prob.k} capsules, {threads} threads")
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
        e.partial = sv.Partial(x=prob.last_x.copy() if prob.last_x is not None else x, rounds=rounds,
                               history=history, penetrations=pens,
                               seconds=time.perf_counter() - start, size=prob.dia)
        raise
    done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations,
                seconds=time.perf_counter() - start, history=history, penetrations=pens)
    return br.Solved(braid=braid, plan=kg.plan(braid, ys.stations), yarns=ys, stations=prob.t,
                     first=br._positions(prob.t, first), nodes=prob.positions(x), yarn_of=yarn_of,
                     ply_of=ply_of, report=br._report(prob, x, done, 1.0), free=x)


# ----------------------------------------------------------------------- cache

def cache_name(braid: st.Braid) -> str:
    ka = len(kg.yarn_stations(braid)) - 1
    kc = len(kg.silk_stations(braid)) - 1
    return (f"yatsu-kongo-{braid.method.key}_untwisted{braid.yarns[0].filaments}_lam{braid.cycle / braid.unit:g}"
            f"_c{braid.cycles}_s{braid.silk.spacing:g}_ka{ka}_kc{kc}.npz")


def _assemble(braid: st.Braid, xc: np.ndarray, dc: dict) -> br.Solved:
    ys = stage_one(braid, solve_missing=False)
    prob, first, yarn_of, ply_of = silk_problem(braid, ys)
    return br.Solved(braid=braid, plan=kg.plan(braid, ys.stations), yarns=ys, stations=prob.t,
                     first=br._positions(prob.t, first), nodes=prob.positions(xc), yarn_of=yarn_of,
                     ply_of=ply_of, report=br._report(prob, xc, dc, 1.0), free=xc)


def load(n: int, lam: float, method: str = "8S", solve_missing: bool = False, log=None, refresh: bool = False,
         threads: int = 1, limit: float = TIME_LIMIT, spacing: float = 1.0) -> br.Solved:
    """The solve, from .build/task082/cache; solved and kept when missing and solve_missing. Raises
    br.Jammed or OutOfTime as kept."""
    braid = kg.make_braid(n, lam, kg.METHODS[method], spacing)
    path = os.path.join(CACHE, cache_name(braid))
    jammed = path.replace(".npz", ".jammed.txt")
    timeout = path.replace(".npz", ".timeout.npz")
    if not refresh and os.path.exists(jammed):
        with open(jammed) as f:
            raise br.Jammed(f.read().strip())
    if not refresh and os.path.exists(timeout):
        with np.load(timeout) as f:
            e = OutOfTime(f"時間切れ: {float(f['seconds']):.0f} 秒で止めた（{int(f['rounds'])} 回まで、"
                          f"絹糸 {float(f['size']):.2f} d_f）")
        e.partial = None
        raise e
    if not refresh and os.path.exists(path):
        with np.load(path) as f:
            dc = {k: f["c_" + k] for k in br._COUNTS}
            xc = f["c_free"]
        return _assemble(braid, xc, dc)
    if not solve_missing:
        raise FileNotFoundError(f"not solved yet: {path}")
    os.makedirs(CACHE, exist_ok=True)
    try:
        s = solve(braid, log, limit=limit, threads=threads)
    except br.Jammed as e:
        with open(jammed, "w") as f:
            f.write(str(e) + "\n")
        raise
    except OutOfTime as e:
        p = getattr(e, "partial", None)
        if p is not None:
            np.savez(timeout, x=p.x, rounds=p.rounds, history=np.array(p.history),
                     penetrations=np.array(p.penetrations), seconds=p.seconds, size=p.size)
        else:
            np.savez(timeout, x=np.zeros(0), rounds=0, history=np.zeros(0), penetrations=np.zeros(0),
                     seconds=limit, size=0.0)
        raise
    keep = {"c_free": s.free}
    for k in br._COUNTS:
        v = getattr(s.report, k)
        keep["c_" + k] = np.array(v) if k in ("history", "penetrations") else v
    np.savez(path, **keep)
    return s


# ------------------------------------------------------------------------ rows

def log_path(braid: st.Braid) -> str:
    return os.path.join(LOGS, cache_name(braid).replace(".npz", ".log"))


def _job(job: tuple) -> str:
    n, lam, method, refresh, threads = job
    braid = kg.make_braid(n, lam, kg.METHODS[method])
    os.makedirs(LOGS, exist_ok=True)
    clock = time.perf_counter()
    with open(log_path(braid), "a") as f:
        def log(line: str) -> None:
            f.write(line + "\n")
            f.flush()
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} N = {n}, lambda = {lam:g} D, c = {braid.cycles} "
            f"(pid {os.getpid()})")
        try:
            s = load(n, lam, method, solve_missing=True, log=log, refresh=refresh, threads=threads)
            msg = (f"solved: overlap {s.report.max_penetration:.2e} d_f, stage one {s.yarns.report.seconds:.0f} s, "
                   f"stage two {s.report.seconds:.0f} s")
        except (br.Jammed, OutOfTime) as e:
            msg = f"{type(e).__name__}: {e}"
        log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    return f"{method} N = {n}, lambda = {lam:g}: {msg}"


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


def ladder(lam: float, method: str = "8S", n: int = 10, threads: int = 1) -> None:
    """Stage one down the ladder to lambda (once; every rung kept), logged beside the solves."""
    braid = kg.make_braid(n, lam, kg.METHODS[method])
    os.makedirs(LOGS, exist_ok=True)
    name = os.path.join(LOGS, f"yatsu-kongo-{method}_c{braid.cycles}_ladder.log")
    with open(name, "a") as f:
        def log(line: str) -> None:
            f.write(line + "\n")
            f.flush()
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} stage one down to lambda = {lam:g} D (pid {os.getpid()})")
        clock = time.perf_counter()
        try:
            ys = stage_one(braid, log, deadline=clock + TIME_LIMIT, threads=threads)
            msg = (f"done: overlap {ys.report.max_penetration / ys.tube:.1e} of the tube, the ladder "
                   f"{ys.report.seconds:.0f} s")
        except OutOfTime:
            msg = f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）"
        log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    print(f"{method} ladder to {lam:g} D: {msg}", flush=True)


def set_per_hand(k: int) -> None:
    """Stage two's planes a move, here and in the processes started from here (the cache and log names say it)."""
    os.environ["KONGO_PER_HAND"] = str(k)
    kg.PER_HAND = k


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("one", "rows", "ladder"))
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--lam", type=float, default=3.0)
    ap.add_argument("--method", default="8S", choices=tuple(kg.METHODS))
    ap.add_argument("--rows", default="", help="rows: N:lambda[:method],...")
    ap.add_argument("--jobs", type=int, default=1, help="solves at once (processes)")
    ap.add_argument("--threads", type=int, default=1, help="threads in each solve (the numbers do not change)")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--per-hand", type=int, default=None, help="stage two's planes a move (kongo.PER_HAND, 3)")
    a = ap.parse_args(argv)
    if a.per_hand:
        set_per_hand(a.per_hand)
    if a.what == "one":
        run([(a.n, a.lam, a.method)], 1, a.refresh, a.threads)
        return
    if a.what == "ladder":
        ladder(a.lam, a.method, a.n, a.threads)
        return
    rows = []
    for r in a.rows.split(","):
        q = r.split(":")
        rows.append((int(q[0]), float(q[1]), q[2] if len(q) > 2 else a.method))
    run(rows, a.jobs, a.refresh, a.threads)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
