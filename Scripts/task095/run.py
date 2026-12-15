"""Task 095: one solve with the nodes free, from a plane solve.

    .build/task075/venv/bin/python Scripts/task095/run.py yatsu4|yatsu3|yatsu3k64|yatsu2.75|yatsu2.75k64|maru2.4|hira2.5 [--s-max 0.5] [--spring 200] [--threads 4]
        [--limit 3600] [--iterations 2000] [--tag T] [--from RUN.npz]

Saved after every round to .build/task095/runs/{name}[_tag].npz (`done`: why it stopped; "running" while it runs).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free as fr  # noqa: E402
import sources as so  # noqa: E402

OUT = os.path.join(so.BUILD, "task095")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", choices=sorted(so.FILES))
    ap.add_argument("--s-max", type=float, default=fr.S_MAX)
    ap.add_argument("--spring", type=float, default=fr.SPRING)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--limit", type=float, default=3600.0)
    ap.add_argument("--iterations", type=int, default=2000)
    ap.add_argument("--rounds", type=int, default=60)
    ap.add_argument("--mu", type=float, default=fr.MU_START)
    ap.add_argument("--linear", action="store_true", help="put the nodes back on the straight pieces, not on the cubic")
    ap.add_argument("--hold-cut", action="store_true", help="keep the cut nodes on the plane x = 0")
    ap.add_argument("--tag", default="")
    ap.add_argument("--from", dest="start", default="", help="a run of this task to go on from (its nodes put back at s_max)")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    stem = a.name + (f"_{a.tag}" if a.tag else "")
    for d in ("runs", "logs", "peek"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    log_file = open(os.path.join(OUT, "logs", f"{stem}.log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        log_file.write(line + "\n")
        log_file.flush()
    pl = so.load(a.name)
    poly = fr.from_chains([np.column_stack([pl.t, q]) for q in pl.yz], pl.src, pl.psi, float(pl.t[-1]))
    if a.start:
        sh, _ = fr.load(a.start)
        sh = fr.resampled(sh, a.s_max).shape
    else:
        sh = fr.from_planes(pl.t, pl.yz, pl.psi, pl.src, a.s_max)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {stem}: from {a.start or pl.path}, lambda {pl.lam:g} D, s_max {a.s_max:g}, spring {a.spring:g}, "
        f"{a.iterations} iterations a round{', the cut held' if a.hold_cut else ''}, pid {os.getpid()}, {a.threads} threads, {a.limit:.0f} s")
    prob = fr.Free(sh, a.s_max, threads=a.threads)
    pen0 = prob.overlap(prob.start())
    tw = fr.twist(sh, poly)
    total0, plain = float(sh.lengths().sum()), float(poly.lengths().sum())
    log(f"  first shape: nodes {len(poly.p)} on planes -> {len(sh.p)} ({sh.count.min()}-{sh.count.max()} a silk), sum {plain:.3f} -> {total0:.3f}, "
        f"overlap {pen0:.3f}, wound otherwise than the plane solve {tw[1]}")
    path = os.path.join(OUT, "runs", f"{stem}.npz")
    meta = dict(name=a.name, lam=pl.lam, unit=pl.unit, yarn_of=pl.yarn_of, s_max=a.s_max, spring=a.spring, first_p=sh.p, first_off=sh.off,
                first_psi=sh.psi, first_overlap=pen0, first_sum=total0, plane_sum=plain)

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, a.limit, a.threads, a.s_max, a.spring, a.mu, a.iterations, a.rounds, first=poly, keep=keep, cubic=not a.linear, hold_cut=a.hold_cut)
    keep(d.shape, d.rounds, d.why, seconds=d.seconds, evaluations=d.evaluations, margin=d.margin)
    log(f"  {d.why}: sum {d.shape.lengths().sum():.3f} (plane solve {plain:.3f}), overlap {d.rounds[-1]['overlap']:.1e}, psi "
        f"{np.degrees(pl.psi):+.3f} -> {np.degrees(d.shape.psi):+.3f} deg, {len(d.rounds)} rounds, {d.evaluations} evaluations, {d.seconds:.0f} s, "
        f"least margin {d.margin:.2f}")
    log_file.close()


if __name__ == "__main__":
    main(sys.argv[1:])
