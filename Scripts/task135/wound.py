"""Task 135: which braid a solve is (Task 129's `wound.py`: the word of crossings and Burau's matrices): 丸唐組 and 平唐組 against each other, their other readings and their mirrors.

    .build/task075/venv/bin/python Scripts/task135/wound.py                             # the hands' first shapes against each other
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/wound.py NAME ...       # solves, tubes or silks (one silk of every bundle at a time)

丸唐組 in the mirror is 丸唐組: it has no S and Z. 平唐組 in the mirror is another braid, the one with the other hand's threads on top in figures 1 and 2 (as 十二平唐組, Task 127).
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
ME = base.ORDER                         # Task 125's module puts its own word on `hands.ORDER`


def kinds(dans: int = 1, order: str = ME) -> dict[str, tuple]:
    of, t = w129.of_hands, hd.TITLE[order]
    out = {f"{t}の手（上は内側）": of(order, dans=dans), f"{t}の手、上を外側に通した読み": of(order, "outside", dans=dans), f"{t}を鏡に映したもの": of(order, flip=MIRROR, dans=dans)}
    if order == "hira":
        out |= {f"{t}の【4】を【3】より先に": of("hira-swap", dans=dans), f"{t}の【1】【2】の交差の上下を逆に": of("hira-other", dans=dans)}
    return out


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
        ks = kinds(order="maru") | kinds(order="hira")
        print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
        for i, (t, s) in enumerate(ks.items()):
            print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    else:
        with ProcessPoolExecutor(3) as pool:
            for out in pool.map(of_run, sys.argv[1:]):
                print(out, flush=True)
