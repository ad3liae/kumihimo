"""Task 096: one solve with N silks a yarn: laid thin on the N = 10 solve's cores, grown, then Task 095's free solve.

    .build/task075/venv/bin/python Scripts/task096/solve.py maru2.4|yatsu2.75|hira2.5 N [--threads 2] [--s-max 0.5]
        [--limit 3600] [--smooth 0.1] [--from RUN.npz] [--lam L] [--least | --no-least] [--tag T]

Saved after every size and every round to .build/task096/runs/{name}_n{N}[_tag].npz (`done`: grow / running while it runs, then
settled / time / rounds / passed / jammed). A run of bundles laid with the least turn has `_least` in its name, also where that is
the standard (`bundles.LEAST`: 八つ金剛); `--no-least` lays them as the N = 10 solve has them. `--from`: go on from a run of this task at full size.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundles as bu  # noqa: E402

fa, fr = bu.fa, bu.fr
RUNS = os.path.join(fa.BUILD, "runs")


def run_path(name: str, n: int, tag: str = "") -> str:
    return os.path.join(RUNS, f"{name}_n{n}{'_' + tag if tag else ''}.npz")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("n", type=int)
    ap.add_argument("--s-max", type=float, default=fr.S_MAX)
    ap.add_argument("--spring", type=float, default=fr.SPRING)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=3600.0)
    ap.add_argument("--iterations", type=int, default=2000)
    ap.add_argument("--smooth", type=float, default=bu.SMOOTH)
    ap.add_argument("--mu", type=float, default=fr.MU_START)
    ap.add_argument("--from", dest="start", default="")
    ap.add_argument("--lam", type=float, default=None, help="another lambda: the cores stretched along the axis to it")
    ap.add_argument("--least", action=argparse.BooleanOptionalAction, default=None, help="the bundles laid with the least turn that closes; unsaid: the weave's standard (`bundles.LEAST`)")
    ap.add_argument("--tag", default="")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    clock = time.perf_counter()
    if a.least is None:
        a.least = bu.laid_least(a.name)
    path = run_path(a.name, a.n, "_".join(q for q in ((f"lam{a.lam:g}" if a.lam else ""), "least" if a.least else "", a.tag) if q))
    stem = os.path.basename(path)[:-4]
    for d in ("runs", "logs", "peek"):
        os.makedirs(os.path.join(fa.BUILD, d), exist_ok=True)
    log_file = open(os.path.join(fa.BUILD, "logs", f"{stem}.log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        log_file.write(line + "\n")
        log_file.flush()
    co = bu.cores(a.name, a.smooth, a.lam)
    fm = bu.frames(co, a.least)
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, a.n, shrink, a.s_max)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {stem}: N = {a.n} ({len(la.yarn_of)} silks, D = {la.unit:.3f} d_f), lambda {co.lam:g} D, on the cores of 095's "
        f"{a.name}, shrink {shrink:.3f}, s_max {a.s_max:g}, spring {a.spring:g}, pid {os.getpid()}, {a.threads} threads, {a.limit:.0f} s")
    thin = fr.twist(la.shape, bu.lay(co, fm, a.n, 0.05, a.s_max).shape)
    log(f"  laid: {len(la.shape.p)} nodes, sum {la.shape.lengths().sum():.2f}, wound otherwise than laid thin {thin[1]}"
        + (", than the N = 10 solve {} of two yarns, {} of one yarn, {} not cut".format(*bu.wound(la.shape, co.source, la.yarn_of)) if a.n == 10 else ""))
    if thin[1]:
        raise SystemExit("the laid silks go through one another")
    meta = dict(name=a.name, n=a.n, lam=co.lam, unit=la.unit, yarn_of=la.yarn_of, s_max=a.s_max, spring=a.spring, shrink=shrink, smooth=a.smooth,
                first_p=la.shape.p, first_off=la.shape.off, first_psi=la.shape.psi)
    grown = []

    def keep_size(shape, rows):
        grown[:] = rows
        fr.save(path, shape, done="grow", rounds="[]", grown=json.dumps(rows), **meta)
    if a.start:
        sh, g = fr.load(a.start)
        grown = json.loads(g["grown"])
        sh = fr.resampled(sh, a.s_max).shape
        log(f"  from {a.start}")
    else:
        try:
            sh, grown, _ = fa.grow(la.shape, shrink, log, a.limit, a.threads, a.s_max, a.spring, la.shape, keep_size)
        except fa.Stopped as e:
            fr.save(path, e.shape, done=e.why, size=e.size, rounds="[]", grown=json.dumps(grown), seconds=time.perf_counter() - clock, **meta)
            log(f"  {e.why} at {e.size:.3f} d_f ({time.perf_counter() - clock:.0f} s)")
            return
    before = time.perf_counter() - clock

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), grown=json.dumps(grown), **meta, **more)
    d = fr.solve(sh, log, a.limit - before, a.threads, a.s_max, a.spring, a.mu, a.iterations, 80, first=la.shape, keep=keep)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, grow_seconds=before, evaluations=d.evaluations, margin=d.margin)
    log(f"  {d.why}: sum / (silks x L) {d.shape.lengths().sum() / (d.shape.silks * d.shape.L):.4f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(co.psi):+.3f} -> "
        f"{math.degrees(d.shape.psi):+.3f} deg, {len(d.rounds)} rounds, {secs:.0f} s ({before:.0f} s growing), least margin {d.margin:.2f}")
    log_file.close()


if __name__ == "__main__":
    main(sys.argv[1:])
