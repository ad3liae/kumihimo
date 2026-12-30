"""Task 140, stage one: 十二金剛返し組, ten silks a yarn, at the dan of Task 138's 十二金剛組 S (1.85 D), the angle left free.

    .build/task075/venv/bin/python Scripts/task140/silks.py laid [--at 3] [--threads 3]       # laid round the tubes of 3 D, grown, solved (Task 137's way)
    .build/task075/venv/bin/python Scripts/task140/silks.py press [LAM ...]                    # from there pressed step by step, to 1.85 D at last: `step`
    .build/task075/venv/bin/python Scripts/task140/silks.py loose|tight                       # `step` opened by 1.25 (pressed by 0.9) and brought back (Task 111's three)
    .build/task075/venv/bin/python Scripts/task140/silks.py on NAME                            # a solve stopped on its way, taken up where it was
    .build/task075/venv/bin/python Scripts/task140/silks.py again NAME                         # a settled one solved once more from where it is: had it settled?
    .build/task075/venv/bin/python Scripts/task140/silks.py held                               # the best of them untwisted to 29.2 deg a dan and held there (Task 139's `turned.py`)
    .build/task075/venv/bin/python Scripts/task140/silks.py table

The solves run by Task 139's `silks.py` (its files, its reading of the turn), with nothing held but in `held`. 60 minutes a solve, four hours in all, added up from the files: .build/task140/runs/
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

import numpy as np

import base

s9 = base.by_path("silks139", "task139", "silks.py")
one, fr = base.one, base.fr
s9.LIMIT, s9.ALL = 60 * 60.0, 4 * 3600.0
PRESS = (2.6, 2.2, base.LAM)


def laid(at: float, threads: int) -> None:
    b = base.by_path("silks137", "task137", "silks.py")
    b.from_tubes("textbook6", at, s9.LIMIT, threads)


def press(lams: list[float], threads: int) -> None:
    began = os.path.join(one.RUNS, "silks_textbook6_laid_lam3.npz")
    for lam in lams:
        got = s9.solve("step", lam, began, None, threads, limit=s9.LIMIT)
        if not got:
            return
        began = got


def back(way: str, threads: int) -> None:
    lam, by = base.LAM, dict(loose=1.25, tight=0.9)[way]
    away, got = round(lam * by, 4), None
    path = s9.path_of(f"{way}{by:g}", away)
    if os.path.exists(path) and str(fr.load(path)[1]["done"]) == "settled":
        got = path
    got = got or s9.solve(f"{way}{by:g}", away, s9.path_of("step", lam), None, threads, limit=s9.LIMIT)
    if got:
        s9.solve(way, lam, got, None, threads, limit=s9.LIMIT)


def table() -> None:
    print("| 解 | 始めた所 | λ / D | 中ほど 2 段の 1 段の角 | Σℓ ÷（120 L） | 弧に直した長さ | めり込み（d_f） | 始めた形と巻き方の違う組 | 回・時間 |\n|" + "---|" * 9)
    for nm in sorted(os.listdir(one.RUNS), key=lambda n: os.path.getmtime(os.path.join(one.RUNS, n))):
        if not nm.startswith("silks_"):
            continue
        sh, g = fr.load(os.path.join(one.RUNS, nm))
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        now = math.degrees(base.turned.reading(sh, np.asarray(g["yarn_of"]).astype(int)))
        held = "goal" in g and not math.isnan(float(g["goal"]))
        print(f"| {g['how']} | {g['began']} | {float(g['lam']):g} | {now:+.2f}°{'（保つ）' if held else ''} | {one.ratio(sh):.5f} | {s9.arcs(sh):.5f} | {r[-1]['overlap']:.1e} | {fr.twist(sh, first)[1]} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', r[-1]['seconds'])):.0f} 秒 |", flush=True)
    print(f"\n合わせて {s9.spent() / 60:.0f} 分（管も入れて）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("laid", "press", "loose", "tight", "on", "again", "held", "table"))
    ap.add_argument("args", nargs="*")
    ap.add_argument("--at", type=float, default=3.0)
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args()
    if a.what == "laid":
        laid(a.at, a.threads)
    elif a.what == "press":
        press([float(v) for v in a.args] or list(PRESS), a.threads)
    elif a.what == "on":
        s9.on(a.args[0], a.threads)
    elif a.what == "again":
        s9.solve("again", base.LAM, os.path.join(one.RUNS, a.args[0] + ".npz"), None, a.threads, limit=s9.LIMIT)
    elif a.what == "held":
        s9.solve("held", base.LAM, os.path.join(one.RUNS, a.args[0] + ".npz"), base.TURN, a.threads, limit=s9.LIMIT)
    elif a.what == "table":
        table()
    else:
        back(a.what, a.threads)
