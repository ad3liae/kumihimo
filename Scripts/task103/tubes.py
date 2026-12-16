"""Task 103, stage one: 十六金剛ねじり組 with a yarn as one tube of D, one cycle as the repeat, the yellow threads pulled by w and the rest by 1.

    .build/task075/venv/bin/python Scripts/task103/tubes.py ladder W [--to 1.25] [--step 0.25] [--threads 2]    # 5 D from the hands, then down
    .build/task075/venv/bin/python Scripts/task103/tubes.py across [--lams 5,3.5,2.5,2.25] [--threads 4]        # each w begun from the other w's solves: the same end?
    .build/task075/venv/bin/python Scripts/task103/tubes.py table [--lams 5,3,2]

Task 101's stage one (sixteen "silks" of thickness 1 = D, nodes 0.2 D apart, laid at 0.35 D and grown; each rung the one above with x squeezed) with `pulled.Pulled`.
**The section's turn is free**: that this braid turns is the question.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nejiri as nj  # noqa: E402
import pulled as pu  # noqa: E402
import ribbon as rb  # noqa: E402

fa, fr = nj.fa, nj.fr
BUILD = os.path.join(fa.REPO, ".build", "task103")
RUNS = os.path.join(BUILD, "runs")
PULLS = (1.0, 1.5, 2.0, 3.0)
TOP, S_MAX, THIN = 5.0, 0.2, 0.35


def path_of(w: float, lam: float) -> str:
    return os.path.join(RUNS, f"tubes_w{w:g}_lam{lam:g}.npz")


def tension(w: float, yarn_of: np.ndarray) -> np.ndarray:
    return np.where(nj.ACROSS[np.asarray(yarn_of)], w, 1.0)


def logger(stem: str):
    os.makedirs(os.path.join(BUILD, "logs"), exist_ok=True)
    os.makedirs(RUNS, exist_ok=True)
    f = open(os.path.join(BUILD, "logs", stem + ".log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()
    return log


def rung(w: float, lam: float, above: float | None, log, threads: int, limit: float) -> bool:
    clock = time.perf_counter()
    yarn_of = np.arange(nj.YARNS)
    weight = tension(w, yarn_of)
    pu.use(weight)
    grown = []
    if above is None:
        first = fr.resampled(nj.first_shape(lam), S_MAX, cubic=False).shape
        sh, grown, _ = fa.grow(first, THIN, lambda s: None, limit, threads, S_MAX, first=first)
    else:
        was, _ = fr.load(path_of(w, above))
        k = lam / above
        first = fr.Shape(was.p * np.array([k, 1.0, 1.0]), was.off, was.src, was.psi, was.L * k)
        sh = fr.resampled(first, S_MAX).shape
    d = fr.solve(sh, lambda s: None, limit, threads, S_MAX, first=first)
    secs = time.perf_counter() - clock
    fr.save(path_of(w, lam), d.shape, done=d.why, w=w, lam=lam, above=above or 0.0, unit=1.0, yarn_of=yarn_of, rounds=json.dumps(d.rounds), grown=json.dumps(grown), seconds=secs, margin=d.margin,
            energy=pu.energy(d.shape, weight))
    r = rb.measured(d.shape, 1.0, yarn_of)
    log(f"w {w:g}, {lam:g} D: {d.why}, {len(d.rounds)} rounds, {secs:.0f} s; overlap {d.rounds[-1]['overlap']:.1e}, wound otherwise {d.rounds[-1]['twist']}, psi {math.degrees(d.shape.psi):+.2f}, "
        f"{r.wide:.2f} x {r.thin:.2f} D, across / others {rb.others(r):.3f}, E {pu.energy(d.shape, weight):.3f}")
    return d.why == "settled"


def ladder(w: float, to: float, step: float, threads: int, limit: float) -> None:
    log = logger(f"tubes_w{w:g}")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, w {w:g}, pid {os.getpid()}")
    lam, above = TOP, None
    while lam >= to - 1e-9:
        if not (os.path.exists(path_of(w, lam)) and fr.load(path_of(w, lam))[1]["done"] == "settled") and not rung(w, lam, above, log, threads, limit):
            log(f"  the ladder stops at {lam:g} D")
            return
        lam, above = round(lam - (0.5 if lam > 3.0 + 1e-9 else step), 4), lam


def across(lams: list[float], threads: int) -> None:
    """The ladder's solve of (w, lambda) beside the ones begun from the other tensions' solves of the same lambda: the least E is the answer, the rest are how far the
    end hangs on the beginning."""
    print("| λ / D | w | 梯子の解: E ÷（Σw・λ）・幅 ÷ 厚さ・黄が縁 | " + " | ".join(f"w {v:g} の解から" for v in PULLS) + " |\n|" + "---|" * (3 + len(PULLS)))
    yarn_of = np.arange(nj.YARNS)
    for lam in lams:
        for w in PULLS:
            weight, cells = tension(w, yarn_of), []
            say = lambda sh, done: (f"{pu.energy(sh, weight) / (weight.sum() * sh.L):.5f}・{(r := rb.measured(sh, 1.0, yarn_of)).flat:.2f}・{r.edge['横（黄）']:.0%}" + ("" if done == "settled" else f"（{done}）"))  # noqa: E731,B023
            for v in (w, *PULLS):
                if not os.path.exists(path_of(v, lam)) or (cells and v == w):
                    cells.append("—")
                    continue
                sh, g = fr.load(path_of(v, lam))
                if cells:
                    pu.use(weight)
                    d = fr.solve(sh, lambda s: None, 300.0, threads, S_MAX, first=sh)
                    sh, g = d.shape, dict(done=d.why)
                    fr.save(os.path.join(RUNS, f"across_w{w:g}_from{v:g}_lam{lam:g}.npz"), sh, done=d.why, w=w, lam=lam, unit=1.0, yarn_of=yarn_of)
                cells.append(say(sh, g["done"]))
            print(f"| {lam:g} | {w:g} | " + " | ".join(cells) + " |", flush=True)


def solves() -> list[tuple[fr.Shape, dict]]:
    out = [fr.load(os.path.join(RUNS, nm)) for nm in os.listdir(RUNS) if nm.startswith("tubes_")]
    return sorted(out, key=lambda t: (-t[1]["lam"], t[1]["w"]))


def table(lams: list[float] | None) -> None:
    print("| λ / D | w | Σwℓ ÷（Σw・λ） | Σℓ ÷（16 λ） | めり込み（D）・違う組 | " + rb.HEADER + " | 回・時間 |\n|" + "---|" * (7 + rb.HEADER.count("|")))
    for sh, g in solves():
        if lams and g["lam"] not in lams:
            continue
        weight, r = tension(g["w"], g["yarn_of"]), json.loads(g["rounds"])
        print(f"| {g['lam']:g} | {g['w']:g} | {pu.energy(sh, weight) / (weight.sum() * sh.L):.5f} | {sh.lengths().sum() / (16 * sh.L):.5f} | {r[-1]['overlap']:.1e}・{r[-1]['twist']} | "
              + rb.row(rb.measured(sh, 1.0, g["yarn_of"])) + f" | {g['done']}、{len(r)} 回・{g['seconds']:.0f} 秒 |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("ladder", "across", "table"))
    ap.add_argument("w", nargs="?", type=float, default=1.0)
    ap.add_argument("--to", type=float, default=1.25)
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=900.0)
    ap.add_argument("--lams", default="")
    a = ap.parse_args()
    if a.what == "ladder":
        ladder(a.w, a.to, a.step, a.threads, a.limit)
    elif a.what == "across":
        across([float(v) for v in (a.lams or "5,3.5,2.5,2.25").split(",")], a.threads)
    else:
        table([float(v) for v in a.lams.split(",")] if a.lams else None)
