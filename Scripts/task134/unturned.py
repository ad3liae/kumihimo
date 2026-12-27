"""Task 134: a solve left free to turn, its turn taken out and solved again with none: is it shorter for turning, or for the silks having settled anew while it could?

    .build/task075/venv/bin/python Scripts/task134/unturned.py NAME TAG [--threads 2]     # -> silks_TAG_lam<the same>.npz

`silks.py rung ... --turn zero` holds a solve at the turn it comes with (0 all down the ladders), so a free one has to be unwound first: every point is turned back about the axis by its share of the dan's turn.
"""
import argparse
import math
import os
import time

import numpy as np

import base

one, two, fr = base.one, base.two, base.fr


def turned(sh: fr.Shape, a: np.ndarray) -> tuple[fr.Shape, float]:
    """The shape with every point turned by `a` about the axis and no turn a dan; the longest gap from a silk's last point to where the next dan has it go on."""
    y, z = sh.p[:, 1], sh.p[:, 2]
    s = fr.Shape(np.column_stack([sh.p[:, 0], y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)]), sh.off, sh.src, 0.0, sh.L)
    return s, float(np.linalg.norm(s.ends() - s.p[s.off[1:] - 1], axis=1).max())


def unwound(sh: fr.Shape) -> fr.Shape:
    """Turned back by its share of the dan's turn. The gap is then about what it was (a step along the silk, which the unwinding changes a little); the other way about it is several times that."""
    was = np.linalg.norm(sh.ends() - sh.p[sh.off[1:] - 1], axis=1).max()
    share = sh.psi * sh.p[:, 0] / sh.L
    (s, now), (_, wrong) = turned(sh, -share), turned(sh, share)
    print(f"the ends from where the next dan has them: {was:.3f} before, {now:.3f} unwound, {wrong:.3f} the other way about")
    if now > 1.2 * was or wrong < 2.0 * now:
        raise RuntimeError("unwound the wrong way")
    return s


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("tag")
    ap.add_argument("--threads", type=int, default=2)
    o = ap.parse_args()
    _, sh, g = two.named(o.name)
    lam, clock, log = float(g["lam"]), time.perf_counter(), one.logger(f"silks_{o.tag}")
    first = unwound(sh)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {o.tag}: {o.name}, unwound from {math.degrees(sh.psi):+.3f} deg, {lam:g} D, turn zero, pid {os.getpid()}")
    if two.solve(o.tag, lam, "zero", fr.resampled(first).shape, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=lam, began=o.name), log, two.LIMIT, o.threads, clock) is None:
        raise SystemExit("not settled")
