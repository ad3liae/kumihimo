"""Task 130: which braid a solve is (Task 129's `wound.py`: the word of crossings, the section's turn taken out), for the twelve threads of 十二金剛組; S against Z.

    .build/task075/venv/bin/python Scripts/task130/wound.py             # the hands' first shapes against each other: S, over read as outside, Z, S and Z in the mirror
    .build/task075/venv/bin/python Scripts/task130/wound.py NAME ...    # solves, tubes or silks (one silk of every bundle at a time)
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base

one, fr, hd = base.one, base.fr, base.hd
w129 = base.by_path("wound129", "task129", "wound.py")                  # reads this folder's `base`
MIRROR = w129.MIRROR


def kinds(dans: int = 1) -> dict[str, tuple]:
    of = w129.of_hands
    return {"S の手（p.41、上は内側）": of("S", dans=dans), "S の手、上を外側に通した読み": of("S", "outside", dans=dans), "Z の手（p.40、上は内側）": of("Z", dans=dans),
            "S を鏡に映したもの": of("S", flip=MIRROR, dans=dans), "Z を鏡に映したもの": of("Z", flip=MIRROR, dans=dans)}


w129.kinds = kinds
said = w129.said


def of_run(name: str) -> str:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    dans = max(1, round(sh.L / float(g["unit"]) / float(g["lam"])))
    return f"{name}: {said(sh, np.asarray(g['yarn_of']) if float(g['unit']) != 1.0 else np.arange(sh.silks) % hd.YARNS, dans)}"


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        ks = kinds()
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    else:
        with ProcessPoolExecutor(3) as pool:
            for out in pool.map(of_run, sys.argv[1:]):
                print(out, flush=True)
