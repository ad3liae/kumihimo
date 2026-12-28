"""Task 136: which side of the solved cord the card should show: the eight columns of 目 outside, each thread's loop, and the middle of every column.

    .build/task075/venv/bin/python Scripts/task136/front136.py NAME ...
    .build/task075/venv/bin/python Scripts/task136/front136.py photos NAME DEG ...   # how alike the colours are to the two photographs', seen from each of these

p.21's two photographs of 丸唐組 have one column down the middle, of the threads that go clockwise (a's yellow 105) and as wide columns on both sides of it, with the edges of two more. The outside is
read as `measure136.py columns` reads it: the outermost thread at every angle and height. A column is a run of angles where one loop is outermost over most of a dan; its middle is the run's.
"""
from __future__ import annotations

import sys

import numpy as np

import base136 as b6
import measure136 as ms
import peek as pk

LOOPS = b6.hd.loops("maru")


def runs(name: str) -> list[tuple[bool, float, float, float]]:
    """(goes clockwise, the middle deg, the width deg, how far under the farthest silk its top is, D) of every column, from 0 deg on."""
    sh, g = b6.load(name)
    who, high, _ = ms.outside(sh, float(g["unit"]), pk.yarns(sh, g), float(g["lam"]))
    yellow = [y for y in range(b6.hd.YARNS) if b6.hd.COLOURS["maru"]["a"][y] == "105"]
    share = np.isin(who, yellow).mean(axis=0)
    n, lead = len(share), share > 0.5
    turns = [j for j in range(n) if lead[j] != lead[j - 1]]
    out = []
    for a, b in zip(turns, turns[1:] + [turns[0] + n]):
        js = np.arange(a, b) % n
        out.append((bool(lead[a % n]), (a + b) / 2 / n * 360 % 360, (b - a) / n * 360, float(high.max() - high[:, js].max())))
    return sorted(out, key=lambda c: c[1])


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["photos"]:
        from concurrent.futures import ProcessPoolExecutor

        import look136 as lk
        jobs = [(sys.argv[2], w, float(d)) for w in lk.pc.SHOTS for d in sys.argv[3:]]
        with ProcessPoolExecutor(4) as pool:
            for (_, w, d), (like, _) in zip(jobs, pool.map(lk._over, jobs)):
                print(f"写真 {w}、{d:.0f}° から: 色の重なり {like:+.3f}")
        sys.exit()
    for nm in sys.argv[1:]:
        print(f"{nm}: " + "、".join(f"{'時計' if c else '反時計'} {m:.0f}°（幅 {w:.0f}°、沈み {d:.2f} D）" for c, m, w, d in runs(nm)))
