"""Task 126, stage two: the silks, 4 a thin yarn and 18 a thick one (GENJI_SILKS=6:27: 6 and 27): Task 123's `two.py` (its words and options) on this braid's hands and cores.

    .build/task075/venv/bin/python Scripts/task126/silks.py laid
    .build/task075/venv/bin/python Scripts/task126/silks.py ladder least|own [--to 1.25] [--step 0.25]
    .build/task075/venv/bin/python Scripts/task126/silks.py rung|back|respace ...
    .build/task075/venv/bin/python Scripts/task126/silks.py double NAME [--noise 0.05]     # Task 125's: two dans as the repeat
    .build/task075/venv/bin/python Scripts/task126/silks.py table

GENJI_PULL=book: the same with the recipe book's tensions (`base.py`).
"""
import argparse
import json
import math
import sys
import time

import numpy as np

import base

one, two, fr, so = base.one, base.two, base.fr, base.so


def double(name: str, noise: float, limit: float, threads: int) -> None:
    _, sh, g = two.named(name)
    log = one.logger(f"silks_double_{name}")
    clock = time.perf_counter()
    first = fr.from_chains([sh.followed(f, 2) for f in range(sh.silks)], sh.src[sh.src], 2.0 * sh.psi, 2.0 * sh.L)
    rng = np.random.default_rng(126)
    shaken = fr.Shape(first.p + rng.uniform(-noise, noise, first.p.shape), first.off, first.src, first.psi, first.L)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} over two dans, shaken by {noise:g} d_f, {len(first.p)} nodes, {threads} threads")
    two.solve(f"double_{g['tag']}", float(g["lam"]), str(g["turn"]), shaken, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=float(g["lam"]), began=name, dans=2), log, limit,
              threads, clock)


def table() -> None:
    print("| λ / D | 解 | 束の敷き方・始めた所 | ねじの角 | Σwℓ ÷（Σw・L） | Σℓ ÷（絹糸・L） | 太い糸・細い糸の ℓ ÷ L | 1 段のねじ | めり込み（d_f） | 敷いた形と巻き方の違う組 | 余裕の最小 | 節点・間隔（d_f） | 回・時間 |\n|"
          + "---|" * 13)
    thick = np.isin(base.YARN_OF, base.hd.THICK)
    for _, sh, g in sorted(one.solves("silks_"), key=lambda t: (-float(t[2]["lam"]), str(t[2]["tag"]))):
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        ell = sh.lengths() / sh.L
        print(f"| {float(g['lam']):g} | {g['tag']} | {dict(own='ねじる', least='ねじらない')[str(g['way'])]}・{g['began']} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {base.energy(sh):.5f} | "
              f"{one.ratio(sh):.5f} | {ell[thick].mean():.3f}・{ell[~thick].mean():.3f} | {math.degrees(sh.psi):+.3f}° | {r[-1]['overlap']:.1e} | {so.twist(sh, first)[1]} | "
              f"{float(g.get('margin', math.nan)):.2f} | {len(sh.p)}・{two.spacing(sh):.3f} | {g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)
    print(f"\n時間の和 {two.spent() / 60.0:.0f} 分")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["double"]:
        ap = argparse.ArgumentParser()
        ap.add_argument("what")
        ap.add_argument("name")
        ap.add_argument("--noise", type=float, default=0.05)
        ap.add_argument("--threads", type=int, default=3)
        ap.add_argument("--limit", type=float, default=two.LIMIT)
        a = ap.parse_args()
        double(a.name, a.noise, a.limit, a.threads)
    elif sys.argv[1:2] == ["table"]:
        table()
    else:
        two.main()
