"""Task 086, 2.: one stage-two solve (silks), N = 10, with a limit of 120 minutes.

    .build/task075/venv/bin/python Scripts/task086/long_silks.py run [--lam 2] [--n 10] [--threads 4]
    .build/task075/venv/bin/python Scripts/task086/long_silks.py report [--lam 2] [--n 10]

**The solve is Task 085's** (Task 083's `load`: Task 082's stage two, eight planes a move, silks grown x1.1 from the
tube's size, the right end free to turn), inside, psi = 0, on Task 085's stage one, and **only the limit is
changed** (Task 083's `load(limit=...)`: 2700 s -> 7200 s, on the clock that does not run while the Mac sleeps,
`time.perf_counter`). The number of threads is not part of the solve.

**The cache is this task's** (`.build/task086/cache/inside`): Task 085's rungs of 8S (16 D down to lambda) are copied
in first (`seed`), so stage one is kept and not solved again, and Task 085's timed-out stage two (45 minutes, at
other lambdas) is not read back.

`report` says where the solve stands: solved (its measures, by `photo_period.py`'s reading too) or timed out (the
size the silks reached, the overlap left, and **the silks thrown out**: those that go further than 2 D from the axis
anywhere).
"""
from __future__ import annotations

import argparse
import math
import os
import shutil
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task085"))
import tight as tt  # noqa: E402  (Task 085's: Task 084's overin, pointed at Task 085's cache)

oi, ft, br, sv1 = tt.oi, tt.ft, tt.br, tt.sv1

METHOD = "8S"
LIMIT = 120 * 60                         # s
THROWN = 2.0                             # D from the axis: a silk further out than this anywhere is thrown out
SEED_FROM = ft.CACHE                     # Task 085's, read before oi.BUILD is pointed here
BUILD = os.path.join(ft.REPO, ".build", "task086")
oi.BUILD = BUILD
oi.use(tt.READING)


def seed(lam: float) -> list[str]:
    """Task 085's 8S rungs (16 D ... lambda) copied into this task's cache, where missing."""
    os.makedirs(ft.CACHE, exist_ok=True)
    copied = []
    for q in tt.rungs(lam):
        name = os.path.basename(tt.rung_path(METHOD, q))
        if not os.path.exists(os.path.join(ft.CACHE, name)):
            shutil.copy2(os.path.join(SEED_FROM, name), os.path.join(ft.CACHE, name))
            copied.append(name)
    return copied


def run(n: int, lam: float, threads: int) -> str:
    braid = tt.make(METHOD, lam, n)
    log, f = ft._logger(os.path.basename(ft.cache_path(braid, math.radians(tt.PSI_DEG), tt.TOP)).replace(".npz", ".log"))
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {METHOD} N = {n}, lambda = {lam:g} D, over = {tt.READING}, "
        f"psi = {tt.PSI_DEG:g} deg (pid {os.getpid()}, {threads} threads, limit {LIMIT} s)")
    try:
        fr = ft.load(n, lam, METHOD, tt.PSI_DEG, solve_missing=True, log=log, threads=threads, limit=LIMIT,
                     ladder_from=tt.TOP)
        s = fr.solved
        msg = (f"solved: overlap {s.report.max_penetration:.2e} d_f, phi {math.degrees(fr.phi_one):.2f} -> "
               f"{math.degrees(fr.phi):.2f} deg, stage two {s.report.seconds:.0f} s")
    except br.Jammed as e:
        msg = f"Jammed: {e}"
    except sv1.OutOfTime as e:
        msg = f"OutOfTime: {e}"
    log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    f.close()
    return f"{METHOD} N = {n}, lambda = {lam:g} D: {msg}"


# -------------------------------------------------------------------------- report

def timed_out(n: int, lam: float) -> dict | None:
    """Where a timed-out solve stopped: None when it did not time out."""
    braid = tt.make(METHOD, lam, n)
    path = ft.cache_path(braid, math.radians(tt.PSI_DEG), tt.TOP).replace(".npz", ".timeout.npz")
    if not os.path.exists(path):
        return None
    with np.load(path) as f:
        x, size, seconds, rounds = f["x"], float(f["size"]), float(f["seconds"]), int(f["rounds"])
        pens = np.array(f["penetrations"])
    ys, _ = ft.stage_one(braid, math.radians(tt.PSI_DEG), solve_missing=False, ladder_from=tt.TOP)
    t = ft.silk_stations(braid)
    first, yarn_of, _ = br.lay_on_paths(braid, ys, t)
    prob = ft.FreeTurn(t, first)
    prob.dia = size
    p = prob.positions(x)
    d = braid.unit
    r = np.linalg.norm(p[..., 1:], axis=-1) / d
    ij, dist = prob.overlaps(p)
    pen = size - dist
    deep = pen > 0.02 * size
    return dict(size=size, seconds=seconds, rounds=rounds, last_overlap=float(pens[-1]) if len(pens) else math.nan,
                deepest=float(pen.max()) if len(pen) else 0.0, deep_pairs=int(deep.sum()),
                thrown=int(np.sum(r.max(1) > THROWN)), furthest=float(r.max()), silks=len(r),
                laid_furthest=float((np.linalg.norm(prob.positions(prob.initial())[..., 1:], axis=-1) / d).max()))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "report"))
    ap.add_argument("--lam", type=float, default=2.0)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "run":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), "seeded:", ", ".join(seed(a.lam)) or "nothing")
        print(run(a.n, a.lam, a.threads))
        print(time.strftime("%Y-%m-%d %H:%M:%S"))
        return
    t = timed_out(a.n, a.lam)
    if t is None:
        print("not timed out (solved, jammed or not run)")
        return
    print(f"N = {a.n}, lambda = {a.lam:g} D: timed out after {t['seconds']:.0f} s, {t['rounds']} rounds; silks "
          f"{t['size']:.3f} d_f, last overlap {t['last_overlap']:.3f} d_f; deepest now {t['deepest']:.3f} d_f "
          f"({t['deep_pairs']} capsule pairs deeper than 2 % of the silk); silks further than {THROWN:g} D from the "
          f"axis: {t['thrown']} of {t['silks']} (furthest {t['furthest']:.2f} D; laid furthest {t['laid_furthest']:.2f} D)")


if __name__ == "__main__":
    main(sys.argv[1:])
