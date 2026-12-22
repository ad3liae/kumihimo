"""Task 123, stage two: ten silks a yarn, one dan of 江戸八つ組, from stage one's cores, and down the ladder of lambda.

    .build/task075/venv/bin/python Scripts/task123/two.py laid                                   # what each way of laying turns the bundles by; no solve
    .build/task075/venv/bin/python Scripts/task123/two.py ladder own|least [--to 1.25] [--step 0.25] [--turn zero|free] [--threads 3]
    .build/task075/venv/bin/python Scripts/task123/two.py rung own|least FROM TO [--turn zero|free] [--frm NAME]      # one more solve beside the ladder (from the ladder's FROM, or a solve by name)
    .build/task075/venv/bin/python Scripts/task123/two.py back loose|tight --frm NAME [--by 1.25|0.9]      # opened (pressed) along the axis and back (Task 111)
    .build/task075/venv/bin/python Scripts/task123/two.py respace --frm NAME --step 0.5      # the same shape with its nodes so far apart, solved again (Task 112)
    .build/task075/venv/bin/python Scripts/task123/two.py table

Task 095's problem, every silk pulled with 1, Task 105's contacts and winding (`wide.py`); Task 101's ladder and Task 112's way back. `own`: the bundle's section faces out from the
braid's axis all the way; `least`: it is carried along the core without turning about it (Task 096, 101). The rule is the shorter. **The cores** are stage one's tubes of 5 D, one dan,
the turn 0. A solve may take 45 minutes, all of them 3 hours (the instructions): `--limit` is the first, the second is added up from the files before each solve.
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
import one  # noqa: E402

hd, wd, so, fr, fa = one.hd, one.wd, one.so, one.fr, one.fa
bu = wd.wk.bu
N, TOP, WAYS = 10, 5.0, ("own", "least")
LIMIT, ALL = 2700.0, 3 * 3600.0
STARTS = os.path.join(one.BUILD, "starts")
bu.RUNS095 = STARTS                     # `bundles.cores` reads its solves from here
YARNS = np.repeat(np.arange(8), N)
BRAID = "edo"                           # begins the names of the starts (Task 124 puts its own)


def path_of(tag: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"silks_{tag}_lam{lam:g}.npz")


def spent() -> float:
    return sum(float(g.get("seconds", 0.0)) for _, _, g in one.solves("silks_"))


def start(turn: str = "zero") -> str:
    """Stage one's cores (5 D, one dan) with ten silks round each, the section facing out from the braid's axis: only the cores and the bundles' turning are read from it."""
    name, sh, _ = one.best(TOP, turn)
    middle = np.concatenate([sh.chain(f)[:-1] for f in range(8)]).mean(axis=0) * np.array([0.0, 1.0, 1.0]) if sh.psi == 0.0 else np.zeros(3)
    unit, share = bu.outer(N), np.linspace(0.0, 1.0, 601)
    sec = bu.packed(N) / unit
    back, chains = np.argsort(sh.src), []
    for y in range(8):
        three = np.concatenate([sh.image(sh.chain(int(back[y])), -1)[:-1], sh.chain(y)[:-1], sh.image(sh.chain(int(sh.src[y])), 1)]) - middle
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
    s = fr.from_chains(chains, src, sh.psi, sh.L * unit)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    os.makedirs(STARTS, exist_ok=True)
    nm = f"{BRAID}_{turn}_lam{TOP:g}"
    fr.save(os.path.join(STARTS, nm + ".npz"), s, name=nm, lam=TOP, unit=unit, yarn_of=YARNS, source=name)
    print(f"start: {s.silks} silks facing out round {name}, their ends {gap:.1e} d_f from where the next dan has them")
    return nm


def laid() -> None:
    nm = start()
    co = bu.cores(nm)
    near, _ = bu.apart(co)
    print(f"cores {near / co.unit:.3f} D apart at least, home after {co.per} dans; the smoothing moves them {np.linalg.norm(co.path - co.raw, axis=2).max() / co.unit:.3f} D at most")
    for way in WAYS:
        fm = bu.frames(co, way == "least")
        shrink = bu.shrink_for(co, fm)
        la = bu.lay(co, fm, N, shrink)
        thin = so.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]
        print(f"  {way}: turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + f" deg in {co.per} dans; the sections facing out turn by "
              + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own) + f"; from {shrink:.2f} of full size; wound otherwise than laid thin {thin}")


def solve(tag: str, lam: float, turn: str, sh: fr.Shape, first: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float) -> fr.Shape | None:
    path = path_of(tag, lam)
    one.use(8 * N, turn)
    meta = dict(meta, tag=tag, turn=turn, lam=lam, n=N, unit=bu.outer(N), yarn_of=YARNS, s_max=fr.S_MAX, spring=fr.SPRING, smooth=bu.SMOOTH, first_p=first.p, first_off=first.off,
                first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, torque=one.Held.last.torque if turn == "zero" else 0.0)
    log(f"  {tag} {lam:g} D, turn {turn}: {d.why}: sum / (silks x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.3f} deg, wound otherwise "
        f"{so.twist(d.shape, first)[1]}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def top(way: str, turn: str, log, limit: float, threads: int) -> bool:
    clock = time.perf_counter()
    one.use(8 * N, turn)
    nm = start()
    co = bu.cores(nm)
    fm = bu.frames(co, way == "least")
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, N, shrink)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {TOP:g} D, turn {turn}: laid at {shrink:.3f}, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off)
        + f" deg in {co.per} dans, {len(la.shape.p)} nodes, pid {os.getpid()}, {threads} threads")
    if so.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    sh, grown, _ = fa.grow(la.shape, shrink, log, limit, threads, first=la.shape)
    return solve(f"{way}_{turn}", TOP, turn, sh, la.shape, dict(way=way, grown=json.dumps(grown), shrink=shrink, above=0.0, began=nm), log, limit, threads, clock) is not None


def squeezed(sh: fr.Shape, k: float) -> fr.Shape:
    return fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)


def named(name: str) -> tuple[str, fr.Shape, dict]:
    return next(t for t in one.solves("silks_") if t[0] == name)


def rung(way: str, above: float, lam: float, turn: str, log, limit: float, threads: int, frm: str | None = None, tag: str | None = None) -> bool:
    clock = time.perf_counter()
    nm, was, g = named(frm) if frm else named(os.path.basename(path_of(f"{way}_zero", above))[:-4])
    if str(g["done"]) != "settled":
        raise SystemExit(f"{nm} is not settled")
    above = float(g["lam"])
    left = ALL - spent()
    if left < 60.0:
        log(f"  no time is left of the {ALL / 3600:g} hours")
        return False
    first = squeezed(was, lam / above)
    tag = tag or f"{way}_{turn}"
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {tag}, {nm}: {above:g} -> {lam:g} D, turn {turn}, pid {os.getpid()}")
    return solve(tag, lam, turn, fr.resampled(first).shape, first, dict(way=way, grown="[]", shrink=1.0, above=above, began=nm), log, min(limit, left), threads, clock) is not None


def ladder(way: str, to: float, step: float, turn: str, limit: float, threads: int) -> None:
    log = one.logger(f"silks_{way}_{turn}")
    done = lambda lam: os.path.exists(path_of(f"{way}_{turn}", lam)) and str(fr.load(path_of(f"{way}_{turn}", lam))[1]["done"]) == "settled"  # noqa: E731
    if not done(TOP) and not top(way, turn, log, limit, threads):
        return
    lam = TOP
    while lam - step >= to - 1e-9:
        nxt = round(lam - step, 4)
        if not done(nxt) and not rung(way, lam, nxt, turn, log, limit, threads, frm=os.path.basename(path_of(f"{way}_{turn}", lam))[:-4]):
            log(f"  the ladder stops at {nxt:g} D")
            return
        lam = nxt


def back(word: str, by: float, frm: str, limit: float, threads: int) -> None:
    """Opened (or pressed) along the axis to `by` of its lambda, solved, and brought back and solved: each a solve of its own (Task 111's standard way)."""
    name, sh, g = named(frm)
    turn, way, lam = str(g["turn"]), str(g["way"]), float(g["lam"])
    log = one.logger(f"silks_{word}")
    at = lam
    for tag, to in ((f"{word}{by:g}_{way}", round(lam * by, 4)), (f"{word}_{way}", lam)):
        left = ALL - spent()
        if left < 60.0:
            log(f"  no time is left of the {ALL / 3600:g} hours")
            return
        clock = time.perf_counter()
        first = squeezed(sh, to / at)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {to:g} D, turn {turn}, pid {os.getpid()}, {threads} threads")
        sh = solve(tag, to, turn, fr.resampled(first).shape, first, dict(way=way, grown="[]", shrink=1.0, above=at, began=name), log, min(limit, left), threads, clock)
        if sh is None:
            return
        at, name = to, os.path.basename(path_of(tag, to))[:-4]


def spacing(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (len(sh.p) - sh.silks))


def respaced(name: str, step: float, limit: float, threads: int) -> None:
    """Task 112's: the same shape with its nodes `step` d_f apart, solved again at the same lambda."""
    _, sh, g = named(name)
    turn, lam = str(g["turn"]), float(g["lam"])
    tag = f"{g['tag']}_step{step:g}"
    log = one.logger(f"silks_{tag}")
    clock = time.perf_counter()
    now = spacing(sh)
    if now < step:
        sh = fr.resampled(sh, 1.3 * now).shape
    first = fr.resampled(sh, step).shape
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {len(sh.p)} -> {len(first.p)} nodes ({now:.3f} -> {spacing(first):.3f} d_f apart), pid {os.getpid()}")
    solve(tag, lam, turn, first, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=lam, began=name), log, limit, threads, clock)


def table() -> None:
    print("| λ / D | 解 | 束の敷き方・始めた所 | ねじの角 | Σℓ ÷（80 L） | 1 段のねじ | 回ろうとする力（d_f / rad） | めり込み（d_f） | 敷いた形と巻き方の違う組 | 余裕の最小 | 節点・間隔（d_f） | 回・時間 |\n|"
          + "---|" * 12)
    for _, sh, g in sorted(one.solves("silks_"), key=lambda t: (-float(t[2]["lam"]), str(t[2]["tag"]))):
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        print(f"| {float(g['lam']):g} | {g['tag']} | {dict(own='ねじる', least='ねじらない')[str(g['way'])]}・{g['began']} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {one.ratio(sh):.5f} | "
              f"{math.degrees(sh.psi):+.3f}° | " + (f"{float(g.get('torque', math.nan)):+.3f}" if g["turn"] == "zero" else "—") + f" | {r[-1]['overlap']:.1e} | {so.twist(sh, first)[1]} | "
              f"{float(g.get('margin', math.nan)):.2f} | {len(sh.p)}・{spacing(sh):.3f} | {g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)
    print(f"\n時間の和 {spent() / 60.0:.0f} 分")


def main() -> None:
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("laid", "ladder", "rung", "back", "respace", "table"))
    ap.add_argument("way", nargs="?", default="least")
    ap.add_argument("above", nargs="?", type=float)
    ap.add_argument("lam", nargs="?", type=float)
    ap.add_argument("--turn", choices=("free", "zero"), default="zero")
    ap.add_argument("--to", type=float, default=1.25)
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--by", type=float)
    ap.add_argument("--frm")
    ap.add_argument("--tag")
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=float, default=LIMIT)
    a = ap.parse_args()
    if a.what == "laid":
        laid()
    elif a.what == "ladder":
        ladder(a.way, a.to, a.step, a.turn, a.limit, a.threads)
    elif a.what == "rung":
        rung(a.way, a.above, a.lam, a.turn, one.logger(f"silks_{a.way}_{a.turn}"), a.limit, a.threads, a.frm, a.tag)
    elif a.what == "back":
        back(a.way, a.by or dict(loose=1.25, tight=0.9)[a.way], a.frm, a.limit, a.threads)
    elif a.what == "respace":
        respaced(a.frm, a.step, a.limit, a.threads)
    else:
        table()


if __name__ == "__main__":
    main()
