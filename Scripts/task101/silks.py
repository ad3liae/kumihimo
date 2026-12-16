"""Task 101, stage two: ten silks a yarn, and down the ladder of lambda.

    .build/task075/venv/bin/python Scripts/task101/silks.py laid                                   # what each way of laying turns the bundles by; no solve
    .build/task075/venv/bin/python Scripts/task101/silks.py ladder own|least [--to 1.5] [--step 0.25] [--threads 3] [--limit 2700]
    .build/task075/venv/bin/python Scripts/task101/silks.py rung own|least FROM TO [--turn zero|free]         # one more solve beside the ladder
    .build/task075/venv/bin/python Scripts/task101/silks.py table                                  # the lengths of every solve

- **The cores** are stage one's tubes (5 D, inside, the turn 0). The silks are laid by Task 096's `bundles`, thin, and grown.
- **Two ways of laying** (the rule since Task 096: the shorter sum of lengths is taken). `least`: the section carried along the core without turning about it, but for the least
  turn that closes after four dans. `own`: the section faces out from the braid's axis all the way, as Task 078 and 081 laid theirs (`start`), counted in whole
  turns and then spread evenly over the way.
- **The ladder**: the silks of the rung above with x squeezed (no silk goes through another by that), solved again by Task 095's solver to Task 095's rule.
- **The turn is held at 0** (Task 099's `Held`): stage one's free solves are no shorter. `--turn free` looks again at one rung.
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

kk, fa, fr, sv = tu.kk, tu.fa, tu.fr, tu.sv
bu = kk.rv.bu
N, TOP = 10, 5.0
WAYS = ("own", "least")
STARTS = os.path.join(tu.BUILD, "starts")
bu.RUNS095 = STARTS                     # `bundles.cores` reads its solves from here


def path_of(way: str, lam: float, turn: str = "zero") -> str:
    return os.path.join(tu.RUNS, f"silks_{way}_{turn}_lam{lam:g}.npz")


def start() -> str:
    """Stage one's cores with ten silks round each, the section facing out from the braid's axis (as Task 097's `yotsu3in`): only the cores and the bundles' turning are
    read from it, so it need not be free of overlaps."""
    sh, g = fr.load(tu.path_of(TOP, "inside", "zero"))
    if g["done"] != "settled" or sh.psi != 0.0:
        raise RuntimeError("stage one is not solved")
    mid = np.concatenate([sh.followed(f, 1)[:-1] for f in range(8)]).mean(axis=0) * np.array([0.0, 1.0, 1.0])
    unit, share = bu.outer(N), np.linspace(0.0, 1.0, 601)
    sec = bu.packed(N) / unit
    back, chains = np.argsort(sh.src), []
    for y in range(8):
        three = np.concatenate([sh.image(sh.chain(int(back[y])), -1)[:-1], sh.chain(y)[:-1], sh.image(sh.chain(int(sh.src[y])), 1)]) - mid
        n0, n1 = sh.count[back[y]], sh.count[y]
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(three, axis=0), axis=1))])
        at = u[n0] + share * (u[n0 + n1] - u[n0])
        read = lambda v: np.stack([np.interp(v, u, three[:, k]) for k in range(3)], axis=1)  # noqa: E731,B023
        c, t = read(at), read(at + 0.1) - read(at - 0.1)
        t /= np.linalg.norm(t, axis=1)[:, None]
        out = c * np.array([0.0, 1.0, 1.0])
        out -= (out * t).sum(axis=1)[:, None] * t
        out /= np.linalg.norm(out, axis=1)[:, None]
        w = np.cross(t, out)
        chains += [(c + a * out + b * w) * unit for a, b in sec]
    src = np.concatenate([np.arange(N) + N * int(v) for v in sh.src])
    s = fr.from_chains(chains, src, 0.0, sh.L * unit)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    os.makedirs(STARTS, exist_ok=True)
    path = os.path.join(STARTS, "kaku5.npz")
    fr.save(path, s, name="kaku5", lam=TOP, unit=unit, yarn_of=np.repeat(np.arange(8), N), source=os.path.basename(tu.path_of(TOP, "inside", "zero")))
    print(f"start: {s.silks} silks facing out round stage one's cores, their ends {gap:.1e} d_f from where the next dan has them")
    return path


def laid() -> None:
    start()
    co = bu.cores("kaku5")
    near, own = bu.apart(co)
    print(f"cores {near / co.unit:.3f} D apart at least, home after {co.per} dans; the smoothing moves them {np.linalg.norm(co.path - co.raw, axis=2).max() / co.unit:.3f} D at most")
    for way in WAYS:
        fm = bu.frames(co, way == "least")
        shrink = bu.shrink_for(co, fm)
        la = bu.lay(co, fm, N, shrink)
        thin = fr.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]
        print(f"  {way}: turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + " deg in four dans; the sections facing out turn by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own)
              + f"; from {shrink:.2f} of full size; wound otherwise than laid thin {thin}")


def _solve(way: str, lam: float, turn: str, first: fr.Shape, sh: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float) -> bool:
    fr.Free = fa.Fast = sv.Held if turn == "zero" else tu.PLAIN
    meta = dict(meta, name="kaku", way=way, turn=turn, lam=lam, n=N, unit=bu.outer(N), yarn_of=np.repeat(np.arange(8), N), s_max=fr.S_MAX, spring=fr.SPRING, smooth=bu.SMOOTH,
                first_p=first.p, first_off=first.off, first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path_of(way, lam, turn), shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, torque=sv.Held.last.torque if turn == "zero" else 0.0)
    log(f"  {way} {lam:g} D, turn {turn}: {d.why}: sum / (silks x L) {d.shape.lengths().sum() / (d.shape.silks * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi "
        f"{math.degrees(d.shape.psi):+.3f} deg, wound otherwise {d.rounds[-1]['twist']}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.why == "settled"


def top(way: str, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    fr.Free = fa.Fast = sv.Held
    if not os.path.exists(os.path.join(STARTS, "kaku5.npz")):
        start()
    co = bu.cores("kaku5")
    fm = bu.frames(co, way == "least")
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, N, shrink)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {TOP:g} D: laid at {shrink:.3f}, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + f" deg in four dans, pid {os.getpid()}")
    if fr.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    sh, grown, _ = fa.grow(la.shape, shrink, log, limit, threads, first=la.shape)
    return _solve(way, TOP, "zero", la.shape, sh, dict(grown=json.dumps(grown), shrink=shrink, above=0.0), log, limit, threads, clock)


def rung(way: str, above: float, lam: float, turn: str, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    was, g = fr.load(path_of(way, above))
    if g["done"] != "settled":
        raise SystemExit(f"{above:g} D is not settled")
    k = lam / above
    first = fr.Shape(was.p * np.array([k, 1.0, 1.0]), was.off, was.src, was.psi, was.L * k)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {above:g} -> {lam:g} D, turn {turn}, pid {os.getpid()}")
    return _solve(way, lam, turn, first, fr.resampled(first).shape, dict(grown="[]", shrink=1.0, above=above), log, limit, threads, clock)


def ladder(way: str, to: float, step: float, limit: float, threads: int) -> None:
    log = tu.logger(f"silks_{way}")
    done = lambda lam: os.path.exists(path_of(way, lam)) and fr.load(path_of(way, lam))[1]["done"] == "settled"  # noqa: E731
    if not done(TOP) and not top(way, log, limit, threads):
        return
    lam = TOP
    while lam - step >= to - 1e-9:
        nxt = round(lam - step, 4)
        if not done(nxt) and not rung(way, lam, nxt, "zero", log, limit, threads):
            log(f"  the ladder stops at {nxt:g} D")
            return
        lam = nxt


def solves(turn: str | None = "zero") -> list[tuple[str, fr.Shape, dict]]:
    out = []
    for nm in os.listdir(tu.RUNS):
        if nm.startswith("silks_"):
            sh, g = fr.load(os.path.join(tu.RUNS, nm))
            if turn is None or g["turn"] == turn:
                out.append((nm[:-4], sh, g))
    return sorted(out, key=lambda t: (-t[2]["lam"], t[2]["way"], t[2]["turn"]))


def table() -> None:
    by = {(g["way"], g["turn"], g["lam"]): (sh, g) for _, sh, g in solves(None)}
    ratio = lambda sh: sh.lengths().sum() / (sh.silks * sh.L)  # noqa: E731
    print("| λ / D | ねじの角 | ねじる敷き方: Σℓ ÷（80 λ） | めり込み（d_f）・違う組 | 回・時間 | ねじらない敷き方: Σℓ ÷（80 λ） | めり込み・違う組 | 回・時間 | 短い方 |\n|" + "---|" * 9)
    for lam, turn in sorted({(k[2], k[1]) for k in by}, key=lambda t: (-t[0], t[1] != "zero")):
        cells, got = [], {}
        for way in WAYS:
            if (way, turn, lam) not in by:
                cells += ["—"] * 3
                continue
            sh, g = by[way, turn, lam]
            r = json.loads(g["rounds"])
            if g["done"] == "settled":
                got[way] = ratio(sh)
            cells += [f"{ratio(sh):.5f}" + ("" if turn == "zero" else f"（回り {math.degrees(sh.psi):+.3f}°）"), f"{r[-1]['overlap']:.1e}・{r[-1]['twist']}",
                      f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒"]
        best = min(got, key=got.get) if got else None
        print(f"| {lam:g} | {'0 に固定' if turn == 'zero' else '自由'} | " + " | ".join(cells) + f" | {dict(own='ねじる', least='ねじらない').get(best, '—')}"
              + (f"（差 {100 * (max(got.values()) / min(got.values()) - 1):.2f}%）" if len(got) == 2 else "") + " |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("laid", "ladder", "rung", "table"))
    ap.add_argument("way", nargs="?", choices=WAYS, default="least")
    ap.add_argument("above", nargs="?", type=float)
    ap.add_argument("lam", nargs="?", type=float)
    ap.add_argument("--turn", choices=sv.HOWS, default="zero")
    ap.add_argument("--to", type=float, default=1.5)
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=float, default=2700.0)
    a = ap.parse_args()
    if a.what == "laid":
        laid()
    elif a.what == "table":
        table()
    elif a.what == "ladder":
        ladder(a.way, a.to, a.step, a.limit, a.threads)
    else:
        rung(a.way, a.above, a.lam, a.turn, tu.logger(f"silks_{a.way}"), a.limit, a.threads)
