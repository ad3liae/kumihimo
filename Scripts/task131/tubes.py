"""Task 131, stage one: 内記組 with a yarn as one tube of D: Task 123's `one.py` (its words and options) on this braid's hands, from a round ring or a pressed one.

    .build/task075/venv/bin/python Scripts/task131/tubes.py SHAPE ladder 5 4 3.5 3 2.5 2 1.75 1.5 --turn free|zero [--turned 0]
    .build/task075/venv/bin/python Scripts/task131/tubes.py SHAPE table       # its 「÷（8 L）」 is over the sixteen here
    .build/task075/venv/bin/python Scripts/task131/tubes.py SHAPE shake LAM [--noise 0.05] [--dans 1|2] [--turn free|zero]     # the ladder's solve, every node moved at random by up to `noise` D a coordinate, solved again (`zero`: from the free one, its hair of a turn taken out)

SHAPE: round, flat, flatb, ring, press, pressb (`hands.py`), or one of them with `-full`: laid wide at full size, drawn in by the pull alone. `shake` tells a shape that stays from one that only its evenness holds up.
"""
import argparse
import sys
import time

import numpy as np

import base

one, fr = base.one, base.fr


def shake(lam: float, noise: float, dans: int, turn: str) -> None:
    was, _ = fr.load(one.path_of(1, lam, "free", "down5t0"))
    if turn == "zero":
        was = fr.Shape(was.p, was.off, was.src, 0.0, was.L)
    log = one.logger(f"tubes_shaken{dans}")
    clock = time.perf_counter()
    src = was.src
    for _ in range(dans - 1):
        src = was.src[src]
    first = fr.from_chains([was.followed(f, dans) for f in range(was.silks)], src, dans * was.psi, dans * was.L)
    sh = fr.Shape(first.p + np.random.default_rng(131).uniform(-noise, noise, first.p.shape), first.off, first.src, first.psi, first.L)
    one.use(sh.silks, turn)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {lam:g} D, {dans} dan, shaken by {noise:g} D")
    one.finish(sh, first, dans, lam, turn, f"shaken{noise:g}", log, 600.0, 2, clock, [], above=lam)


if __name__ == "__main__":
    base.use_shape(sys.argv.pop(1))
    if sys.argv[1:2] == ["shake"]:
        ap = argparse.ArgumentParser()
        ap.add_argument("what")
        ap.add_argument("lam", type=float)
        ap.add_argument("--noise", type=float, default=0.05)
        ap.add_argument("--dans", type=int, default=1)
        ap.add_argument("--turn", choices=("free", "zero"), default="free")
        a = ap.parse_args()
        np.seterr(all="ignore")
        shake(a.lam, a.noise, a.dans, a.turn)
    else:
        one.main()
