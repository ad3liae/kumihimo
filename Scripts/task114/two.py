"""Task 114, stage two: ten silks a yarn, one dan of ねじり三角組, from stage one's cores, and down the ladder of lambda.

    .build/task075/venv/bin/python Scripts/task114/two.py lay least|own [--cores 5] [--lam 5] [--threads 3]      # laid round stage one's cores of that lambda, grown, solved
    .build/task075/venv/bin/python Scripts/task114/two.py ladder least|own --frm NAME 4.5 4 ...               # each rung from the one above, x squeezed
    .build/task075/venv/bin/python Scripts/task114/two.py back loose|tight --frm NAME [--by 1.25|0.9]          # to that share of its lambda and back (Task 111)
    .build/task075/venv/bin/python Scripts/task114/two.py respace --frm NAME --step 0.5                       # the same shape with its nodes so far apart, solved again
    .build/task075/venv/bin/python Scripts/task114/two.py table

Task 095's problem, every silk pulled with 1, Task 105's contacts and winding (`wide.py`), the section's turn free. `own`: the bundle's section faces out from the braid's axis all
the way; `least`: it is carried along the core without turning about it, but for the least turn that closes when the yarn is home (Task 096, 101). The rule is the shorter.
The ladder: the silks of the rung above with x squeezed (no silk goes through another by that), solved again. A solve may take 45 minutes, all of them 4 hours (the
instructions): `--limit` is the first, and the second is added up from the files before each solve.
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
N, WAYS = 10, ("own", "least")
LIMIT, ALL = 2700.0, 4 * 3600.0
STARTS = os.path.join(one.BUILD, "starts")
bu.RUNS095 = STARTS                     # `bundles.cores` reads its solves from here
YARNS = np.repeat(np.arange(hd.YARNS), N)


def path_of(tag: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"silks_{tag}_lam{lam:g}.npz")


def spent() -> float:
    return sum(float(g.get("seconds", 0.0)) for _, _, g in one.solves("silks_"))


def start(cores: float) -> str:
    """Stage one's cores (the shortest settled tubes of that lambda, the turn free) with ten silks round each, the section facing out from the braid's axis: only the cores and the
    bundles' turning are read from it."""
    name, sh, _ = one.best(cores)
    unit, share = bu.outer(N), np.linspace(0.0, 1.0, 601)
    sec = bu.packed(N) / unit
    back, chains = np.argsort(sh.src), []
    for y in range(hd.YARNS):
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
        w = np.cross(t, out)
        chains += [(c + a * out + b * w) * unit for a, b in sec]
    src = np.concatenate([np.arange(N) + N * int(v) for v in sh.src])
    s = fr.from_chains(chains, src, sh.psi, sh.L * unit)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    os.makedirs(STARTS, exist_ok=True)
    nm = f"cores{cores:g}"
    fr.save(os.path.join(STARTS, nm + ".npz"), s, name=nm, lam=cores, unit=unit, yarn_of=YARNS, source=name)
    print(f"start: {s.silks} silks facing out round {name}, their ends {gap:.1e} d_f from where the next dan has them")
    return nm


def solve(tag: str, lam: float, sh: fr.Shape, first: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float) -> fr.Shape | None:
    path = path_of(tag, lam)
    meta = dict(meta, tag=tag, turn="free", lam=lam, n=N, unit=bu.outer(N), yarn_of=YARNS, s_max=fr.S_MAX, spring=fr.SPRING, smooth=bu.SMOOTH, first_p=first.p, first_off=first.off,
                first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin)
    log(f"  {tag} {lam:g} D: {d.why}: sum / (silks x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.3f} deg, wound otherwise "
        f"{so.twist(d.shape, first)[1]}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def left(log) -> float:
    out = ALL - spent()
    if out < 60.0:
        log(f"  no time is left of the {ALL / 3600:g} hours")
    return out


def lay(way: str, cores: float, lam: float, limit: float, threads: int) -> str | None:
    tag = f"{way}_c{cores:g}"
    log = one.logger(f"silks_{tag}")
    if left(log) < 60.0:
        return None
    clock = time.perf_counter()
    one.use(hd.YARNS * N, "free")
    nm = start(cores)
    co = bu.cores(nm, lam=lam)
    near = bu.apart(co)[0]
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, cores of {cores:g} D at {lam:g} D: {near / co.unit:.3f} D apart at least, home after {co.per} dans; the smoothing moves them "
        f"{np.linalg.norm(co.path - co.raw, axis=2).max() / co.unit:.3f} D at most")
    fm = bu.frames(co, way == "least")
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, N, shrink)
    log(f"  laid at {shrink:.3f}, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + " deg on the way home (the sections facing out turn by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own)
        + f"), {len(la.shape.p)} nodes, pid {os.getpid()}, {threads} threads")
    if so.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    sh, grown, _ = fa.grow(la.shape, shrink, log, limit, threads, first=la.shape)
    out = solve(tag, lam, sh, la.shape, dict(way=way, grown=json.dumps(grown), shrink=shrink, above=0.0, began=nm), log, limit, threads, clock)
    return os.path.basename(path_of(tag, lam))[:-4] if out is not None else None


def named(name: str) -> tuple[str, fr.Shape, dict]:
    return next(t for t in one.solves("silks_") if t[0] == name)


def ladder(name: str, lams: list[float], limit: float, threads: int) -> None:
    _, sh, g = named(name)
    tag, way, at = str(g["tag"]), str(g["way"]), float(g["lam"])
    log = one.logger(f"silks_{tag}")
    one.use(hd.YARNS * N, "free")
    for lam in lams:
        t = left(log)
        if t < 60.0:
            return
        clock = time.perf_counter()
        first = one.squeezed(sh, lam / at)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {lam:g} D, pid {os.getpid()}, {threads} threads")
        sh = solve(tag, lam, fr.resampled(first).shape, first, dict(way=way, grown="[]", shrink=1.0, above=at, began=name), log, min(limit, t), threads, clock)
        if sh is None:
            log(f"  the ladder stops at {lam:g} D")
            return
        at, name = lam, os.path.basename(path_of(tag, lam))[:-4]


def back(word: str, by: float, frm: str, limit: float, threads: int) -> None:
    """Opened (or pressed) along the axis to `by` of its lambda, solved, and brought back and solved: each a solve of its own (Task 111)."""
    name, sh, g = named(frm)
    way, lam = str(g["way"]), float(g["lam"])
    tag0 = f"{word}{by:g}_{g['tag']}"
    log = one.logger(f"silks_{tag0}")
    one.use(hd.YARNS * N, "free")
    at = lam
    for tag, to in ((f"{tag0}_out", round(lam * by, 4)), (tag0, lam)):
        t = left(log)
        if t < 60.0:
            return
        clock = time.perf_counter()
        first = one.squeezed(sh, to / at)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {to:g} D, pid {os.getpid()}, {threads} threads")
        sh = solve(tag, to, fr.resampled(first).shape, first, dict(way=way, grown="[]", shrink=1.0, above=at, began=name), log, min(limit, t), threads, clock)
        if sh is None:
            return
        at, name = to, os.path.basename(path_of(tag, to))[:-4]


def spacing(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (len(sh.p) - sh.silks))


def respaced(name: str, step: float, limit: float, threads: int) -> None:
    """The same shape with its nodes `step` d_f apart, solved again at the same lambda (Task 112: a finer chain comes out shorter by itself)."""
    _, sh, g = named(name)
    lam = float(g["lam"])
    tag = f"{g['tag']}_step{step:g}"
    log = one.logger(f"silks_{tag}")
    one.use(hd.YARNS * N, "free")
    clock = time.perf_counter()
    now = spacing(sh)
    if now < step:
        sh = fr.resampled(sh, 1.3 * now).shape
    first = fr.resampled(sh, step).shape
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {len(sh.p)} -> {len(first.p)} nodes ({now:.3f} -> {spacing(first):.3f} d_f apart), pid {os.getpid()}")
    solve(tag, lam, first, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=lam, began=name), log, min(limit, left(log)), threads, clock)


def settled(lam: float | None = None, even: bool = True) -> list[tuple[str, fr.Shape, dict]]:
    """The settled solves (of this lambda); `even`: only those whose nodes stand 0.5 d_f apart, as the app's (within 3%)."""
    return [t for t in one.solves("silks_") if str(t[2]["done"]) == "settled" and (lam is None or abs(float(t[2]["lam"]) - lam) < 1e-9)
            and (not even or spacing(t[1]) > 0.97 * fr.S_MAX)]


def shortest(lam: float) -> tuple[str, fr.Shape, dict]:
    return min(settled(lam), key=lambda t: one.ratio(t[1]))


def table() -> None:
    print("| λ / D | 解 | 敷き方・始めた所 | Σℓ ÷（150 L） | 1 段のねじ | めり込み（d_f） | 敷いた形と巻き方の違う絹糸の組 | 余裕の最小 | 節点・間隔（d_f） | 回・時間 |\n|" + "---|" * 10)
    for _, sh, g in sorted(one.solves("silks_"), key=lambda t: (-float(t[2]["lam"]), one.ratio(t[1]))):
        r = json.loads(str(g["rounds"]))
        print(f"| {float(g['lam']):g} | {g['tag']} | {dict(own='ねじる', least='ねじらない')[str(g['way'])]}・{g['began']} | {one.ratio(sh):.5f} | {math.degrees(sh.psi):+.2f}° | "
              f"{r[-1]['overlap']:.1e} | {r[-1]['twist']} | {float(g.get('margin', math.nan)):.2f} | {len(sh.p)}・{spacing(sh):.3f} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)
    print(f"\n時間の和 {spent() / 60.0:.0f} 分")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("lay", "ladder", "back", "respace", "table"))
    ap.add_argument("way", nargs="?", default="least")
    ap.add_argument("lams", nargs="*", type=float)
    ap.add_argument("--lam", type=float, default=5.0)
    ap.add_argument("--cores", type=float, default=5.0)
    ap.add_argument("--by", type=float)
    ap.add_argument("--step", type=float, default=fr.S_MAX)
    ap.add_argument("--frm")
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=float, default=LIMIT)
    a = ap.parse_args()
    if a.what == "lay":
        lay(a.way, a.cores, a.lam, a.limit, a.threads)
    elif a.what == "ladder":
        ladder(a.frm, a.lams, a.limit, a.threads)
    elif a.what == "back":
        back(a.way, a.by or dict(loose=1.25, tight=0.9)[a.way], a.frm, a.limit, a.threads)
    elif a.what == "respace":
        respaced(a.frm, a.step, a.limit, a.threads)
    else:
        table()
