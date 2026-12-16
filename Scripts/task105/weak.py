"""Task 105: 十六金剛ねじり組 with the crossing (yellow) threads pulled **less** than the rest, w < 1: Task 103's two stages, their new solves kept apart.

    .build/task075/venv/bin/python Scripts/task105/weak.py tubes ladder 0.5 [...]        # `Scripts/task103/tubes.py`, the same words
    .build/task075/venv/bin/python Scripts/task105/weak.py tubes best LAM                # every tension at this lambda begun from every tension's ladder: the least E is kept
    .build/task075/venv/bin/python Scripts/task105/weak.py silks rung 0.5 least 1.5 1.45 # `Scripts/task103/silks.py`, the same words
    .build/task075/venv/bin/python Scripts/task105/weak.py silks lower 1.45 least 0.75 0.5 0.33      # from w = 1 at this lambda, the tension let down step by step
    .build/task075/venv/bin/python Scripts/task105/weak.py silks back 1.45 least 0.5     # and put back to 1 from there
    .build/task075/venv/bin/python Scripts/task105/weak.py silks along 1 least 1.55 1.5 1.45 --file lap_w1_least_lam1.6_c --tag c          # from any solve, along these lambdas
    .build/task075/venv/bin/python Scripts/task105/weak.py silks onward 0.75 least 0.5 1 --file back_w1_least_lam1.45_eased0.5 --tag a      # from any solve on, through these tensions

Two things are different: the solves are held apart from the section after next too and their winding is counted so that a thread may run far back (`wide.py`), and everything
written goes to `.build/task105`. Task 103's silks (w = 1 and above, `.build/task103/runs`) are only read; its tubes are solved again here, so that one way of solving stands in one table.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task103"))
import silks as sk  # noqa: E402

tu, nj, fa, fr, pu, rb, bu = sk.tu, sk.nj, sk.fa, sk.fr, sk.pu, sk.rb, sk.bu
OLD = tu.RUNS
BUILD = os.path.join(fa.REPO, ".build", "task105")
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")
WEAK = (0.75, 0.5, 0.33, 0.25)

tu.BUILD, tu.RUNS = BUILD, RUNS
tu.PULLS = (1.5, 1.0, *WEAK)
sk.STARTS = bu.RUNS095 = os.path.join(BUILD, "starts")


def tube(w: float, lam: float) -> str:
    return os.path.join(RUNS, f"tubes_w{w:g}_lam{lam:g}.npz")


def best(w: float, lam: float) -> str:
    return os.path.join(RUNS, f"best_w{w:g}_lam{lam:g}.npz")


def silk(w: float, way: str, lam: float) -> str:
    """Task 103's where it has a settled one and this task has none; else this task's."""
    nm = f"silks_w{w:g}_{way}_lam{lam:g}.npz"
    new, old = os.path.join(RUNS, nm), os.path.join(OLD, nm)
    return old if w >= 1.0 and not os.path.exists(new) and os.path.exists(old) and fr.load(old)[1]["done"] == "settled" else new


tu.path_of, sk.path_of = tube, silk


def eased(w: float, way: str, lam: float) -> str:
    return os.path.join(RUNS, f"eased_w{w:g}_{way}_lam{lam:g}.npz")


def lower(lam: float, way: str, to: list[float], threads: int, limit: float) -> None:
    """The ladder's other way there: lambda held, and each tension begun from the one before it."""
    import time
    log, was = tu.logger(f"silks_eased_{way}_lam{lam:g}"), 1.0
    sh, g = fr.load(silk(1.0, way, lam))
    sk.path_of = eased
    for w in to:
        if g["done"] != "settled":
            log(f"  stops at w {was:g}: {g['done']}")
            return
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {lam:g} D, w {was:g} -> {w:g}, pid {os.getpid()}")
        sk._solve(w, way, lam, sh, sh, dict(grown="[]", shrink=1.0, above=lam, from_w=was), log, limit, threads, time.perf_counter())
        sh, g = fr.load(eased(w, way, lam))
        was = w


def back(lam: float, way: str, frm: float, threads: int, limit: float) -> None:
    """The tension put back to 1 from the solves of a weaker one, `lower`'s and the ladder's: does the shape of w = 1 come back, or a shorter one?"""
    import time
    log = tu.logger(f"silks_back_{way}_lam{lam:g}")
    for nm, path in (("eased", eased(frm, way, lam)), ("ladder", silk(frm, way, lam))):
        if os.path.exists(path):
            sk.path_of = lambda w, way_, lam_, nm=nm: os.path.join(RUNS, f"back_w{w:g}_{way_}_lam{lam_:g}_{nm}{frm:g}.npz")
            log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {lam:g} D, w {frm:g} ({nm}) -> 1, pid {os.getpid()}")
            sh, _ = fr.load(path)
            sk._solve(1.0, way, lam, sh, sh, dict(grown="[]", shrink=1.0, above=lam, from_w=frm), log, limit, threads, time.perf_counter())


def onward(file: str, tag: str, to: list[float], threads: int, limit: float) -> None:
    """From any solve, through these tensions one after another, lambda as it is: `lap_..._TAG`. Whether a shorter shape is still to be found."""
    import time
    sh, g = fr.load(os.path.join(RUNS, file + ".npz"))
    lam, way, was = float(g["lam"]), str(g["way"]), float(g["w"])
    log = tu.logger(f"silks_lap_{tag}")
    sk.path_of = lambda w, way_, lam_: os.path.join(RUNS, f"lap_w{w:g}_{way_}_lam{lam_:g}_{tag}.npz")
    for w in to:
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {lam:g} D, w {was:g} ({file}) -> {w:g}, pid {os.getpid()}")
        if not sk._solve(w, way, lam, sh, sh, dict(grown="[]", shrink=1.0, above=lam, from_w=was), log, limit, threads, time.perf_counter()):
            return
        sh, _ = fr.load(sk.path_of(w, way, lam))
        file, was = os.path.basename(sk.path_of(w, way, lam))[:-4], w


def along(file: str, tag: str, to: list[float], threads: int, limit: float) -> None:
    """From any solve, along these lambdas one after another, w as it is: `lap_..._TAG` again."""
    _, g = fr.load(os.path.join(RUNS, file + ".npz"))
    w, way, start = float(g["w"]), str(g["way"]), float(g["lam"])
    log = tu.logger(f"silks_lap_{tag}")
    sk.path_of = lambda w_, way_, lam_: os.path.join(RUNS, file + ".npz" if lam_ == start else f"lap_w{w_:g}_{way_}_lam{lam_:g}_{tag}.npz")
    for above, lam in zip([start, *to[:-1]], to):
        if not sk.rung(w, way, above, lam, log, limit, threads):
            return


KINDS = dict(silks_="5 D から詰めて", eased_="w を下げて", back_="w を戻して", lap_="w を往復して")


def solves() -> dict[str, str]:
    """Every silk solve, Task 103's too where this task has none of that name: file name -> path."""
    at = {}
    for d in (OLD, RUNS):
        at.update({nm: os.path.join(d, nm) for nm in os.listdir(d) if nm.startswith(tuple(KINDS))})
    return at


def began(path: str) -> str:
    nm = os.path.basename(path)
    return next(v for k, v in KINDS.items() if nm.startswith(k))


def shortest() -> dict[tuple[float, str, float], list[tuple[float, str]]]:
    """(w, way, lambda) -> the settled solves from every beginning, (E over the sum of w x L, path), the shortest first."""
    out = {}
    for path in solves().values():
        sh, g = fr.load(path)
        if str(g["done"]) == "settled":
            w = tu.tension(float(g["w"]), g["yarn_of"])
            out.setdefault((float(g["w"]), str(g["way"]), round(float(g["lam"]), 4)), []).append((float(pu.energy(sh, w) / (w.sum() * sh.L)), path))
    return {k: sorted(v) for k, v in out.items()}


def bests(lam: float, threads: int) -> None:
    """A ladder keeps the shape it came with, and a thread pulled little folds over early: so every tension is begun from every tension's ladder too, and the least E is the answer."""
    log, yarn_of = tu.logger(f"best_lam{lam:g}"), np.arange(nj.YARNS)
    starts = [(v, *fr.load(tube(v, lam))) for v in tu.PULLS if os.path.exists(tube(v, lam))]
    starts = [(v, sh) for v, sh, g in starts if g["done"] == "settled"]
    for w in tu.PULLS:
        weight, got = tu.tension(w, yarn_of), []
        pu.use(weight)
        for v, sh in starts:
            d = fr.solve(sh, lambda s: None, 300.0, threads, tu.S_MAX, first=sh)
            r = rb.measured(d.shape, 1.0, yarn_of)
            got.append((d.why != "settled", pu.energy(d.shape, weight), v, d))
            log(f"w {w:g}, {lam:g} D, from {v:g}: {d.why}, E / (sum of w x L) {got[-1][1] / (weight.sum() * lam):.5f}, flat {r.flat:.2f}, psi {np.degrees(d.shape.psi):+.1f}, {d.seconds:.0f} s")
        if got:
            bad, e, v, d = min(got, key=lambda t: t[:3])
            fr.save(best(w, lam), d.shape, done=d.why, w=w, lam=lam, unit=1.0, yarn_of=yarn_of, rounds=json.dumps(d.rounds), seconds=sum(t[3].seconds for t in got), margin=d.margin, energy=e, from_w=v,
                    others=json.dumps([(t[2], t[3].why, t[1]) for t in got]))


def main() -> None:
    import argparse
    import wide  # noqa: F401   (puts itself in the solver's place)
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("tubes", "silks"))
    ap.add_argument("what", choices=("ladder", "best", "rung", "lower", "back", "onward", "along"))
    ap.add_argument("w", nargs="?", type=float, default=0.5)
    ap.add_argument("way", nargs="?", choices=sk.WAYS, default="least")
    ap.add_argument("more", nargs="*", type=float)
    ap.add_argument("--to", type=float, default=1.25)
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=2700.0)
    ap.add_argument("--file", default="")
    ap.add_argument("--tag", default="a")
    ap.add_argument("--eased", action="store_true", help="rung: from and to the solves `lower` made")
    a = ap.parse_args()
    if a.what == "best":
        bests(a.w, a.threads)
    elif a.stage == "tubes":
        tu.ladder(a.w, a.to, a.step, a.threads, min(a.limit, 900.0))
    elif a.what == "ladder":
        sk.ladder(a.w, a.way, a.to, a.step, a.limit, a.threads)
    elif a.what == "rung":
        sk.path_of = eased if a.eased else silk
        for above, lam in zip(a.more[:-1], a.more[1:]):                 # down these lambdas, one after another
            if not sk.rung(a.w, a.way, above, lam, tu.logger(f"{'eased' if a.eased else 'silks'}_w{a.w:g}_{a.way}"), a.limit, a.threads):
                return
    elif a.what == "onward":
        onward(a.file, a.tag, [a.w, *a.more], a.threads, a.limit)
    elif a.what == "along":
        along(a.file, a.tag, a.more, a.threads, a.limit)
    elif a.what == "back":
        back(a.w, a.way, a.more[0], a.threads, a.limit)
    else:
        lower(a.w, a.way, a.more, a.threads, a.limit)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
