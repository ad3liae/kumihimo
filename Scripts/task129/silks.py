"""Task 129, stage two: ten silks a yarn: Task 123's `two.py` (its words and options) on this braid's hands and cores. The turn is free: give `--turn free`.

    .build/task075/venv/bin/python Scripts/task129/silks.py laid
    .build/task075/venv/bin/python Scripts/task129/silks.py ladder least|own --turn free [--to 1.25] [--step 0.5]
    .build/task075/venv/bin/python Scripts/task129/silks.py rung|back|respace|table ...      # the table's 「÷（80 L）」 is over the 160 here
    .build/task075/venv/bin/python Scripts/task129/silks.py dans NAME [--noise 0.05] [--repeats 2]     # more dans as the section

`dans` (Task 128's `dan`): a settled solve of one dan followed over so many, every node moved at random by up to `noise` d_f a coordinate, solved again with the dans free to be unlike:
whether a dan is section enough (a cord whose hollow falls in may need more). `--repeats 1` shakes the one dan alike and solves it again: what the shaking does by itself.
"""
import argparse
import sys
import time

import numpy as np

import base

one, two, fr, hd = base.one, base.two, base.fr, base.hd


def dans(name: str, noise: float, repeats: int, limit: float, threads: int) -> None:
    _, sh, g = two.named(name)
    tag = f"dans{repeats}" if repeats > 1 else "shaken"
    log = one.logger(f"silks_{tag}_{name}")
    clock = time.perf_counter()
    src = sh.src
    for _ in range(repeats - 1):
        src = sh.src[src]
    first = fr.from_chains([sh.followed(f, repeats) for f in range(sh.silks)], src, repeats * sh.psi, repeats * sh.L)
    shaken = fr.Shape(first.p + np.random.default_rng(129).uniform(-noise, noise, first.p.shape), first.off, first.src, first.psi, first.L)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} over {repeats} dans, shaken by {noise:g} d_f, {len(first.p)} nodes, {threads} threads")
    two.solve(f"{tag}_{g['tag']}", float(g["lam"]), str(g["turn"]), shaken, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=float(g["lam"]), began=name, dans=repeats), log, limit,
              threads, clock)


if __name__ == "__main__":
    if sys.argv[1:2] == ["dans"]:
        ap = argparse.ArgumentParser()
        ap.add_argument("what")
        ap.add_argument("name")
        ap.add_argument("--noise", type=float, default=0.05)
        ap.add_argument("--repeats", type=int, default=2)
        ap.add_argument("--threads", type=int, default=3)
        ap.add_argument("--limit", type=float, default=two.LIMIT)
        a = ap.parse_args()
        dans(a.name, a.noise, a.repeats, a.limit, a.threads)
    else:
        two.main()
