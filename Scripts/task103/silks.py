"""Task 103, stage two: ten silks a yarn, and down the ladder of lambda, the yellow threads' silks pulled by w.

    .build/task075/venv/bin/python Scripts/task103/silks.py laid W                                        # what each way of laying turns the bundles by; no solve
    .build/task075/venv/bin/python Scripts/task103/silks.py ladder W own|least [--to 1.25] [--step 0.25] [--threads 2] [--limit 2700]
    .build/task075/venv/bin/python Scripts/task103/silks.py rung W own|least FROM TO                      # one more solve beside the ladder
    .build/task075/venv/bin/python Scripts/task103/silks.py pull W own|least LAM --at V                   # the solve of tension W at LAM solved on with tension V: what w alone does
    .build/task075/venv/bin/python Scripts/task103/silks.py table

Task 101's stage two for this braid: the cores are stage one's at 5 D and the same w; the silks are laid by Task 096's `bundles` both ways (`own`: the section facing
out from the braid's axis, as it turns in whole turns; `least`: the least turn that closes after four cycles), thin, and grown; each rung is the one above with x
squeezed. Two things are different: every silk has its yarn's tension (`pulled.py`), and **the section's turn is free**.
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
import tubes as tu  # noqa: E402

nj, fa, fr, pu, rb = tu.nj, tu.fa, tu.fr, tu.pu, tu.rb
bu = nj.rv.bu
N, TOP = 10, 5.0
WAYS = ("own", "least")
STARTS = os.path.join(tu.BUILD, "starts")
bu.RUNS095 = STARTS                     # `bundles.cores` reads its solves from here
YARN_OF = np.repeat(np.arange(nj.YARNS), N)


def path_of(w: float, way: str, lam: float) -> str:
    return os.path.join(tu.RUNS, f"silks_w{w:g}_{way}_lam{lam:g}.npz")


def start(w: float) -> str:
    """Stage one's cores with ten silks round each, the section facing out from the braid's axis: only the cores and the bundles' turning are read from it, so it need not
    be free of overlaps. The name `bundles.cores` is to be given."""
    sh, g = fr.load(tu.path_of(w, TOP))
    if g["done"] != "settled":
        raise RuntimeError("stage one is not solved")
    unit, share = bu.outer(N), np.linspace(0.0, 1.0, 601)
    sec = bu.packed(N) / unit
    back, chains = np.argsort(sh.src), []
    for y in range(nj.YARNS):
        three = np.concatenate([sh.image(sh.chain(int(back[y])), -1)[:-1], sh.chain(y)[:-1], sh.image(sh.chain(int(sh.src[y])), 1)])
        n0, n1 = sh.count[back[y]], sh.count[y]
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(three, axis=0), axis=1))])
        at = u[n0] + share * (u[n0 + n1] - u[n0])
        read = lambda v: np.stack([np.interp(v, u, three[:, k]) for k in range(3)], axis=1)  # noqa: E731,B023
        c, t = read(at), read(at + 0.1) - read(at - 0.1)
        t /= np.linalg.norm(t, axis=1)[:, None]
        out = c * np.array([0.0, 1.0, 1.0])
        out -= (out * t).sum(axis=1)[:, None] * t
        out /= np.linalg.norm(out, axis=1)[:, None]
        side = np.cross(t, out)
        chains += [(c + a * out + b * side) * unit for a, b in sec]
    src = np.concatenate([np.arange(N) + N * int(v) for v in sh.src])
    s = fr.from_chains(chains, src, sh.psi, sh.L * unit)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    if gap > 1e-3:
        raise RuntimeError(f"the laid sections do not meet ({gap:.1e} d_f)")
    os.makedirs(STARTS, exist_ok=True)
    name = f"neji5_w{w:g}"
    fr.save(os.path.join(STARTS, name + ".npz"), s, name=name, lam=TOP, unit=unit, yarn_of=YARN_OF, source=os.path.basename(tu.path_of(w, TOP)))
    return name


def laid(w: float) -> None:
    co = bu.cores(start(w))
    near, own = bu.apart(co)
    print(f"w {w:g}: cores {near / co.unit:.3f} D apart at least, home after {co.per} cycles; the smoothing moves them {np.linalg.norm(co.path - co.raw, axis=2).max() / co.unit:.3f} D at most")
    for way in WAYS:
        fm = bu.frames(co, way == "least")
        shrink = bu.shrink_for(co, fm)
        la = bu.lay(co, fm, N, shrink)
        thin = fr.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]
        print(f"  {way}: turned by " + " ".join(f"{nj.PLACES[y].replace(' ', '')} {math.degrees(v):+.0f}" for y, v in zip(fm.yarn, fm.off)) + " deg in four cycles; the sections facing out turn by "
              + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own) + f"; from {shrink:.2f} of full size; wound otherwise than laid thin {thin}")


def _solve(w: float, way: str, lam: float, first: fr.Shape, sh: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float) -> bool:
    weight = tu.tension(w, YARN_OF)
    pu.use(weight)
    meta = dict(meta, name="neji", w=w, way=way, turn="free", lam=lam, n=N, unit=bu.outer(N), yarn_of=YARN_OF, s_max=fr.S_MAX, spring=fr.SPRING, smooth=bu.SMOOTH,
                first_p=first.p, first_off=first.off, first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path_of(w, way, lam), shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    e = pu.energy(d.shape, weight)
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, energy=e)
    r = rb.measured(d.shape, bu.outer(N), YARN_OF)
    log(f"  w {w:g} {way} {lam:g} D: {d.why}: E / (sum of w x L) {e / (weight.sum() * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.2f} deg, {r.wide:.2f} x "
        f"{r.thin:.2f} D, across / others {rb.others(r):.3f}, wound otherwise {d.rounds[-1]['twist']}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.why == "settled"


def top(w: float, way: str, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    pu.use(tu.tension(w, YARN_OF))
    name = f"neji5_w{w:g}"
    if not os.path.exists(os.path.join(STARTS, name + ".npz")):
        start(w)
    co = bu.cores(name)
    fm = bu.frames(co, way == "least")
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, N, shrink)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, w {w:g}, {way}, {TOP:g} D: laid at {shrink:.3f}, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + f" deg in four cycles, pid {os.getpid()}")
    if fr.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    sh, grown, _ = fa.grow(la.shape, shrink, log, limit, threads, first=la.shape)
    return _solve(w, way, TOP, la.shape, sh, dict(grown=json.dumps(grown), shrink=shrink, above=0.0), log, limit, threads, clock)


def rung(w: float, way: str, above: float, lam: float, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    was, g = fr.load(path_of(w, way, above))
    if g["done"] != "settled":
        raise SystemExit(f"{above:g} D is not settled")
    k = lam / above
    first = fr.Shape(was.p * np.array([k, 1.0, 1.0]), was.off, was.src, was.psi, was.L * k)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, w {w:g}, {way}, {above:g} -> {lam:g} D, pid {os.getpid()}")
    return _solve(w, way, lam, first, fr.resampled(first).shape, dict(grown="[]", shrink=1.0, above=above), log, limit, threads, clock)


def pull(w: float, way: str, lam: float, to: float, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    was, g = fr.load(path_of(w, way, lam))
    if g["done"] != "settled" or settled(to, way, lam):
        raise SystemExit("not settled, or there already")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {lam:g} D, w {w:g} -> {to:g}, pid {os.getpid()}")
    return _solve(to, way, lam, was, was, dict(grown="[]", shrink=1.0, above=lam, from_w=w), log, limit, threads, clock)


def settled(w: float, way: str, lam: float) -> bool:
    return os.path.exists(path_of(w, way, lam)) and fr.load(path_of(w, way, lam))[1]["done"] == "settled"


def ladder(w: float, way: str, to: float, step: float, limit: float, threads: int) -> None:
    log = tu.logger(f"silks_w{w:g}_{way}")
    if not settled(w, way, TOP) and not top(w, way, log, limit, threads):
        return
    lam = TOP
    while True:
        nxt = round(lam - (0.5 if lam > 3.0 + 1e-9 else step), 4)
        if nxt < to - 1e-9:
            return
        if not settled(w, way, nxt) and not rung(w, way, lam, nxt, log, limit, threads):
            log(f"  the ladder stops at {nxt:g} D")
            return
        lam = nxt


def solves() -> list[tuple[str, fr.Shape, dict]]:
    out = []
    for nm in os.listdir(tu.RUNS):
        if nm.startswith("silks_"):
            sh, g = fr.load(os.path.join(tu.RUNS, nm))
            out.append((nm[:-4], sh, g))
    return sorted(out, key=lambda t: (t[2]["w"], -t[2]["lam"], t[2]["way"]))


def table() -> None:
    print("| w | λ / D | 敷き方 | Σwℓ ÷（Σw・λ） | めり込み（d_f）・違う組 | " + rb.HEADER + " | 回・時間 |\n|" + "---|" * (7 + rb.HEADER.count("|")))
    for _, sh, g in solves():
        weight, r = tu.tension(g["w"], g["yarn_of"]), json.loads(g["rounds"])
        print(f"| {g['w']:g} | {g['lam']:g} | {dict(own='ねじる', least='ねじらない')[g['way']]} | {pu.energy(sh, weight) / (weight.sum() * sh.L):.5f} | {r[-1]['overlap']:.1e}・{r[-1]['twist']} | "
              + rb.row(rb.measured(sh, float(g["unit"]), g["yarn_of"])) + f" | {g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("laid", "ladder", "rung", "pull", "table"))
    ap.add_argument("w", nargs="?", type=float, default=1.0)
    ap.add_argument("way", nargs="?", choices=WAYS, default="least")
    ap.add_argument("above", nargs="?", type=float)
    ap.add_argument("lam", nargs="?", type=float)
    ap.add_argument("--at", type=float, default=2.0)
    ap.add_argument("--to", type=float, default=1.25)
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=2700.0)
    a = ap.parse_args()
    if a.what == "laid":
        laid(a.w)
    elif a.what == "table":
        table()
    elif a.what == "ladder":
        ladder(a.w, a.way, a.to, a.step, a.limit, a.threads)
    elif a.what == "pull":
        pull(a.w, a.way, a.above, a.at, tu.logger(f"silks_pull{a.at:g}_{a.way}"), a.limit, a.threads)
    else:
        rung(a.w, a.way, a.above, a.lam, tu.logger(f"silks_w{a.w:g}_{a.way}"), a.limit, a.threads)
