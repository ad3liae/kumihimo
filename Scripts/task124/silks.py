"""Task 124, stage two: ten silks a yarn: Task 123's `two.py` (its words and options) on this braid's hands and cores.

    .build/task075/venv/bin/python Scripts/task124/silks.py laid
    .build/task075/venv/bin/python Scripts/task124/silks.py ladder least|own [--to 1.25] [--step 0.25]
    .build/task075/venv/bin/python Scripts/task124/silks.py rung|back|respace|table ...
    .build/task075/venv/bin/python Scripts/task124/silks.py double NAME [--noise 0.05]     # ours: two dans as the repeat

`double`: a settled solve of one dan followed over two, every node moved at random by up to `noise` d_f a coordinate, solved again with two dans as the repeat: whether dans that need
not be alike make a shorter cord (stage one's tubes: from 2.5 D down they do).
"""
import argparse
import sys
import time

import base

one, two, fr = base.one, base.two, base.fr


def double(name: str, noise: float, limit: float, threads: int) -> None:
    import numpy as np
    _, sh, g = two.named(name)
    log = one.logger(f"silks_double_{name}")
    clock = time.perf_counter()
    first = fr.from_chains([sh.followed(f, 2) for f in range(sh.silks)], sh.src[sh.src], 2.0 * sh.psi, 2.0 * sh.L)
    rng = np.random.default_rng(124)
    shaken = fr.Shape(first.p + rng.uniform(-noise, noise, first.p.shape), first.off, first.src, first.psi, first.L)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} over two dans, shaken by {noise:g} d_f, {len(first.p)} nodes, {threads} threads")
    two.solve(f"double_{g['tag']}", float(g["lam"]), str(g["turn"]), shaken, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=float(g["lam"]), began=name, dans=2), log, limit,
              threads, clock)


if __name__ == "__main__":
    if sys.argv[1:2] == ["double"]:
        ap = argparse.ArgumentParser()
        ap.add_argument("what")
        ap.add_argument("name")
        ap.add_argument("--noise", type=float, default=0.05)
        ap.add_argument("--threads", type=int, default=3)
        ap.add_argument("--limit", type=float, default=two.LIMIT)
        a = ap.parse_args()
        double(a.name, a.noise, a.limit, a.threads)
    else:
        two.main()
