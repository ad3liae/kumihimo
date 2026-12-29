"""Task 137, stage one: a yarn as one tube of D, half a round (S and its hand-over) as the section, ending in the mirror.

    .build/task075/venv/bin/python Scripts/task137/tubes.py ladder textbook6 5 4 3.5 3 [--turned -24] [--threads 2]     # the first from the hands, each next pressed from the one before
    .build/task075/venv/bin/python Scripts/task137/tubes.py table

lambda (D) is a dan. `--turned`: the first shape given the cord's own turn, deg a dan of S and as much the other way in Z.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import base

one, fr, fa, gl, hd = base.one, base.fr, base.fa, base.gl, base.hd


def path_of(tag: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"tubes_{tag}_lam{lam:g}.npz")


def solve(tag: str, lam: float, sh: fr.Shape, first: fr.Shape, log, limit: float, threads: int, clock: float, **more) -> fr.Shape | None:
    path = path_of(tag, lam)
    meta = dict(tag=tag, turn="glide", lam=lam, unit=1.0, yarn_of=np.arange(sh.silks), n=1, s_max=one.S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off, first_psi=first.psi, **more)

    def keep(shape, rounds, done="running", **extra):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **extra)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, one.S_MAX, first=first, keep=keep)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, margin=d.margin)
    log(f"  {tag} {lam:g} D: {d.why}: sum / (tubes x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, wound otherwise {fr.twist(d.shape, first)}, {len(d.rounds)} rounds, {secs:.0f} s, "
        f"least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" or one.steady(d) else None


def ladder(tag: str, lams: list[float], turned: float, limit: float, threads: int) -> None:
    book, dans = base.parted(tag)
    log = one.logger(f"tubes_{tag}")
    clock = time.perf_counter()
    first = fr.resampled(gl.first_half(lams[0], dans, book, turned), one.S_MAX, cubic=False).shape
    one.use(first.silks, "glide")
    prob = gl.Glide(first, one.S_MAX)
    prob.dia = one.THIN
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes {tag}, {lams[0]:g} D a dan, turned {turned:g}: {len(first.p)} nodes, sum {first.lengths().sum():.2f} D, laid at {one.THIN} D with an overlap of "
        f"{prob.overlap(prob.start()):.3f}, pid {os.getpid()}")
    sh, grown, _ = fa.grow(first, one.THIN, log, limit, threads, one.S_MAX, first=first)
    sh = solve(tag, lams[0], sh, first, log, limit, threads, clock, grown=json.dumps(grown), turned=turned, above=0.0)
    for above, lam in zip(lams[:-1], lams[1:]):
        if sh is None:
            return
        clock = time.perf_counter()
        first = one.squeezed(sh, lam / above)
        one.use(first.silks, "glide")
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes {tag}, {above:g} -> {lam:g} D, pid {os.getpid()}")
        sh = solve(tag, lam, fr.resampled(first, one.S_MAX).shape, first, log, limit, threads, clock, grown="[]", turned=turned, above=above)


def table() -> None:
    print("| 解 | λ / D | Σℓ ÷（16 L） | めり込み（D） | 始めた形と巻き方の違う組 | 余裕の最小 | 回・時間 |\n|" + "---|" * 7)
    for _, sh, g in sorted(one.solves("tubes_"), key=lambda t: (str(t[2]["tag"]), -float(t[2]["lam"]))):
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        print(f"| {g['tag']} | {float(g['lam']):g} | {one.ratio(sh):.5f} | {r[-1]['overlap']:.1e} | {fr.twist(sh, first)[1]} | {float(g.get('margin', np.nan)):.2f} | {g['done']}、{len(r)} 回・"
              f"{float(g.get('seconds', np.nan)):.0f} 秒 |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("ladder", "table"))
    ap.add_argument("tag", nargs="?")
    ap.add_argument("lams", nargs="*", type=float)
    ap.add_argument("--turned", type=float, default=-24.0)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=2700.0)
    a = ap.parse_args()
    table() if a.what == "table" else ladder(a.tag, a.lams, a.turned, a.limit, a.threads)
