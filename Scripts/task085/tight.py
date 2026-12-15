"""Task 085: yatsu-kongo read `inside` (Task 084), taken tighter and solved to the silks.

    .build/task075/venv/bin/python Scripts/task085/tight.py list --jobs 3 --threads 2 --list one:8S:1.5,one:8Z:4
    .build/task075/venv/bin/python Scripts/task085/tight.py list --jobs 3 --threads 2 --list two:8S:3:3,two:8S:10:3

**Everything is Task 084's `inside` and Task 083's solver, unchanged** (`Scripts/task084/overin.py`, which loads
`Scripts/task083/freeturn.py` by path): the first shape read `inside` (the yarn that passes over goes in), the frame
psi = 0 deg (Task 084's choice), the right end free to turn (phi), the ladder from 16 D, the tube at most
lambda / 5.75 (Task 082), stage two as Task 082's with 8 planes a move, the silks started at the tube and grown by
1.1 a step, 45 minutes a solve. What this file adds:

- **The cache is this task's** (`overin.BUILD` = `.build/task085`), and Task 084's rungs of 8S, inside, psi = 0
  (16 ... 4 D) are copied into it once (`seed`), so the ladder goes on from Task 084's lambda = 4 D.
- **The ladder goes on below 2 D** with 1.75 and 1.5 D (`TIGHT`; Task 082's ladder ends at 2 D, each rung 0.8-0.875
  of the last, and so are these two). It is set on Task 083's module for this process (`freeturn.LADDER`).
- **The ladder stops at the first rung whose overlap is left above 1e-3 of the tube** (`ladder`; Task 084's
  check), or when the solve runs out of its 45 minutes. A rung's solve is kept either way; whether it counts is
  the table's business (`table_tight.py`).

N names the braid only for stage two: stage one is in units of D (Task 083), so its rungs are shared by every N.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import shutil
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.abspath(os.path.join(_HERE, ".."))


def _load(name: str, path: str):
    """The module `name` from `path`, registered under that name; refuses one already loaded from elsewhere."""
    path = os.path.abspath(path)
    if name in sys.modules:
        have = os.path.abspath(getattr(sys.modules[name], "__file__", "") or "")
        if have != path:
            raise ImportError(f"module {name!r} is already {have}, not {path}")
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


oi = _load("overin", os.path.join(_SCRIPTS, "task084", "overin.py"))
ft, br, kg, st = oi.ft, oi.br, oi.kg, oi.st
sv1 = ft.sv1

READING = "inside"                    # Task 084: the default for yatsu-kongo from now on (the instructions)
PSI_DEG = 0.0                         # Task 084's chosen frame
TOP = 16.0                            # the ladder's top rung, D
TIGHT = (1.75, 1.5)                   # D: rungs added below Task 082's ladder (16 ... 2 D)
TOLERANCE = 1e-3                      # of the tube: a rung counts as solved below this overlap (Task 084)
TIME_LIMIT = ft.TIME_LIMIT            # 45 min a solve (Task 083's, and the instructions)
BUILD = os.path.join(ft.REPO, ".build", "task085")
SEED_FROM = os.path.join(oi.BUILD, "cache", READING)     # Task 084's, read before oi.BUILD is pointed here

oi.BUILD = BUILD
ft.LADDER = tuple(ft.LADDER) + tuple(q for q in TIGHT if q not in ft.LADDER)
oi.use(READING)


def rungs(down_to: float) -> tuple[float, ...]:
    return ft.LADDER[ft.LADDER.index(TOP):ft.LADDER.index(down_to) + 1]


def make(method: str, lam: float, n: int = oi.N) -> st.Braid:
    return ft.make(n, lam, method)


def rung_path(method: str, lam: float) -> str:
    return ft.yarns_path(make(method, lam), math.radians(PSI_DEG), lam, TOP)


def seed() -> list[str]:
    """Task 084's rungs of 8S (inside, psi = 0, 16 ... 4 D) copied into this task's cache, where missing."""
    os.makedirs(ft.CACHE, exist_ok=True)
    copied = []
    for q in rungs(oi.LAM):
        name = os.path.basename(rung_path("8S", q))
        if not os.path.exists(os.path.join(ft.CACHE, name)):
            shutil.copy2(os.path.join(SEED_FROM, name), os.path.join(ft.CACHE, name))
            copied.append(name)
    return copied


def ladder(method: str, down_to: float, log=None, deadline: float = math.inf, threads: int = 1) -> list[tuple]:
    """Stage one down the ladder to `down_to`, a rung at a time, each from the last (Task 083's `stage_one`
    solves only the rungs not kept). Stops after the first rung left above TOLERANCE. [(lambda, overlap / tube)]."""
    out = []
    for q in rungs(down_to):
        ys, _ = ft.stage_one(make(method, q), math.radians(PSI_DEG), log, deadline=deadline, threads=threads,
                             ladder_from=TOP)
        pen = ys.report.max_penetration / ys.tube
        out.append((q, pen))
        if pen > TOLERANCE:
            if log is not None:
                log(f"  stopped: lambda = {q:g} D left an overlap of {pen:.1e} of the tube (above {TOLERANCE:g})")
            break
    return out


def load_one(method: str, lam: float) -> tuple[br.YarnStage, float]:
    return ft.stage_one(make(method, lam), math.radians(PSI_DEG), solve_missing=False, ladder_from=TOP)


def _job(job: tuple) -> str:
    kind, method, a, b, threads = job
    clock = time.perf_counter()
    if kind == "one":
        down_to = a
        log, f = ft._logger(os.path.basename(rung_path(method, down_to)).replace(".yarns.npz", ".log"))
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} stage one, over = {READING}, psi = {PSI_DEG:g} deg, "
            f"down to lambda = {down_to:g} D (pid {os.getpid()}, {threads} threads, limit {TIME_LIMIT} s)")
        try:
            done = ladder(method, down_to, log, deadline=clock + TIME_LIMIT, threads=threads)
            msg = "done: " + ", ".join(f"{q:g} D {p:.1e}" for q, p in done) + " (overlap of the tube)"
        except sv1.OutOfTime:
            msg = f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）"
        log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
        f.close()
        return f"{method} stage one down to {down_to:g} D: {msg}"
    n, lam = int(a), b
    braid = make(method, lam, n)
    log, f = ft._logger(os.path.basename(ft.cache_path(braid, math.radians(PSI_DEG), TOP)).replace(".npz", ".log"))
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} N = {n}, lambda = {lam:g} D, over = {READING}, "
        f"psi = {PSI_DEG:g} deg (pid {os.getpid()}, {threads} threads, limit {TIME_LIMIT} s)")
    try:
        fr = ft.load(n, lam, method, PSI_DEG, solve_missing=True, log=log, threads=threads, ladder_from=TOP)
        s = fr.solved
        msg = (f"solved: overlap {s.report.max_penetration:.2e} d_f, phi {math.degrees(fr.phi_one):.2f} -> "
               f"{math.degrees(fr.phi):.2f} deg, stage two {s.report.seconds:.0f} s")
    except (br.Jammed, sv1.OutOfTime) as e:
        msg = f"{type(e).__name__}: {e}"
    log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    f.close()
    return f"{method} N = {n}, lambda = {lam:g} D: {msg}"


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("list", "seed"))
    ap.add_argument("--list", default="", help="one:method:down_to or two:method:N:lambda, ... in this order")
    ap.add_argument("--jobs", type=int, default=1, help="solves at once (processes; at most 3)")
    ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args(argv)
    if a.jobs > 3:
        raise SystemExit("at most 3 solves at once (the instructions)")
    copied = seed()
    print(f"seeded {len(copied)} rungs from {SEED_FROM}", flush=True)
    if a.what == "seed":
        return
    jobs = []
    for q in a.list.split(","):
        kind, method, *rest = q.split(":")
        if kind == "one":
            jobs.append(("one", method, float(rest[0]), None, a.threads))
        elif kind == "two":
            jobs.append(("two", method, int(rest[0]), float(rest[1]), a.threads))
        else:
            raise SystemExit(f"not a job: {q}")
    ft.run(_job, jobs, a.jobs)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
