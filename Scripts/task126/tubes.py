"""Task 126, stage one: 江戸源氏組 with a yarn as one tube, the thick ones D, the thin ones 0.50 D: Task 123's `one.py` (its words and options) on this braid's hands and `mixed.py`.

    .build/task075/venv/bin/python Scripts/task126/tubes.py ladder 5 4 3.5 3 2.5 2 1.75 1.5 [--turn free|zero] [--dans 1|2]
    .build/task075/venv/bin/python Scripts/task126/tubes.py table
    .build/task075/venv/bin/python Scripts/task126/tubes.py outside|even ladder ...|table|where NAME ...     # beside it: over read as outside; all twelve as thick as the thick ones

The last two go to .build/task126/tubes-outside/, tubes-even/ and are no part of stage two.
"""
import functools
import json
import math
import os
import sys

import numpy as np

import base

one, hd = base.one, base.hd


def table() -> None:
    print("| 区間 | λ / D | ねじの角 | Σwℓ ÷（Σw・L） | 太い糸・細い糸の ℓ ÷ L | 1 段のねじ | めり込み（太さに対して） | 手順と巻き方の違う組 | 余裕の最小 | 回・時間 |\n|" + "---|" * 10)
    for _, sh, g in sorted(one.solves(), key=lambda t: (int(t[2]["dans"]), str(t[2]["turn"]), -float(t[2]["lam"]))):
        r, dans, ell = json.loads(str(g["rounds"])), int(g["dans"]), sh.lengths() / sh.L
        print(f"| {dans} 段 | {float(g['lam']):g} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {base.energy(sh):.5f} | {ell[list(hd.THICK)].mean():.3f}・{ell[list(hd.THIN)].mean():.3f} | "
              f"{math.degrees(sh.psi) / dans:+.3f}° | {r[-1]['overlap']:.1e} | {one.otherwise(sh, dans, float(g['lam']))} | {float(g.get('margin', math.nan)):.2f} | {g['done']}、{len(r)} 回・"
              f"{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


def beside(what: str) -> None:
    one.BUILD = os.path.join(base.HOME, "tubes-" + what)
    one.RUNS = os.path.join(one.BUILD, "runs")
    if what == "outside":
        hd.first_shape = functools.partial(hd.first_shape, reading="outside")
    else:
        base.THICKNESS = np.ones(hd.YARNS)
        base.MANY = np.full(hd.YARNS, base.THICK_N)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] in ("outside", "even"):
        beside(sys.argv.pop(1))
    if sys.argv[1] == "where":
        import where
        where.main(sys.argv[2:])
        sys.exit()
    table() if sys.argv[1:] == ["table"] else one.main()
