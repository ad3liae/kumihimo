"""Task 112, stage two: ten silks a yarn, one round of 八つ金剛返し組, from stage one's cores.

    .build/task075/venv/bin/python Scripts/task112/two.py lay least|own [--turn zero|free] [--lam 2.67] [--cores 4.005] [--threads 4]        # laid round the cores, grown, solved
    .build/task075/venv/bin/python Scripts/task112/two.py back loose|tight [--by 1.25|0.9] [--threads 4]      # the shortest so far to that share of its lambda and back (Task 111)
    .build/task075/venv/bin/python Scripts/task112/two.py respace --frm NAME --step 0.5      # the same shape with its nodes so far apart, solved again
    .build/task075/venv/bin/python Scripts/task112/two.py free --frm NAME      # gone on with the turn free
    .build/task075/venv/bin/python Scripts/task112/two.py table
    .build/task075/venv/bin/python Scripts/task112/two.py apart      # how far the solves are from the taken one

Task 095's problem, every silk pulled with 1, Task 105's contacts and winding (`wide.py`). `own`: the bundle's section faces out from the braid's axis all the way; `least`: it is carried along
the core without turning about it (Task 096, 101). The rule is the shorter. **Here the two are one**: what a bundle turns in S it turns back in Z, and the whole turns between the two ways come
to 0 for every yarn (`lay` prints both), as for 丸源氏. The second beginning is therefore another core: `--cores 4.005` takes stage one's tubes of that lambda, pressed along the axis to `--lam`
(the round tubes of 2.67 D stand round a hollow, which ten silks do not; those of 4 D are nearer the app's 八つ金剛 in width and turn). A solve may take 60 minutes, all of them 4 hours (the instructions): `--limit` is the first, and the
second is added up from the files before each solve.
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
LIMIT, ALL = 3600.0, 4 * 3600.0
STARTS = os.path.join(one.BUILD, "starts")
bu.RUNS095 = STARTS                     # `bundles.cores` reads its solves from here
bu.SHARES = 1200                        # stations a section: three times the app's 八つ金剛, whose section is a third of this one's
YARNS = np.repeat(np.arange(8), N)


def path_of(tag: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"silks_{tag}_lam{lam:g}.npz")


def spent() -> float:
    return sum(float(g.get("seconds", 0.0)) for _, _, g in one.solves("silks_"))


def start(lam: float, turn: str) -> str:
    """Stage one's cores with ten silks round each, the section facing out from the braid's axis: only the cores and the bundles' turning are read from it."""
    name, sh, _ = one.best("gaeshi", lam, turn)
    middle = np.concatenate([sh.chain(f)[:-1] for f in range(8)]).mean(axis=0) * np.array([0.0, 1.0, 1.0]) if sh.psi == 0.0 else np.zeros(3)
    unit, share = bu.outer(N), np.linspace(0.0, 1.0, 1801)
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
    nm = f"gaeshi_{turn}_lam{lam:g}"
    fr.save(os.path.join(STARTS, nm + ".npz"), s, name=nm, lam=lam, unit=unit, yarn_of=YARNS, source=name)
    print(f"start: {s.silks} silks facing out round {name}, their ends {gap:.1e} d_f from where the next round has them")
    return nm


def wound(sh: fr.Shape, first: fr.Shape, lam: float) -> str:
    """Pairs of silks wound otherwise than laid: over the section, and in each of its halves."""
    whole = so.twist(sh, first)[1]
    parts = hd.halves(sh, first, hd.HALVES)
    return f"{whole}・{'・'.join(str(v) for v in parts)}"


def solve(tag: str, lam: float, turn: str, sh: fr.Shape, first: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float) -> fr.Shape | None:
    path = path_of(tag, lam)
    meta = dict(meta, tag=tag, turn=turn, lam=lam, n=N, unit=bu.outer(N), yarn_of=YARNS, s_max=fr.S_MAX, spring=fr.SPRING, smooth=bu.SMOOTH, first_p=first.p, first_off=first.off,
                first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, torque=one.Held.last.torque if turn == "zero" else 0.0)
    log(f"  {tag} {lam:g} D, turn {turn}: {d.why}: sum / (silks x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.3f} deg, wound otherwise "
        f"{wound(d.shape, first, lam)}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def lay(way: str, lam: float, turn: str, limit: float, threads: int, cores: float = 0.0) -> None:
    tag = f"{way}_{turn}" + (f"_cores{cores:g}" if cores else "")
    log = one.logger(f"silks_{tag}")
    clock = time.perf_counter()
    one.use(8 * N, turn)
    nm = start(cores or lam, turn)
    co = bu.cores(nm, lam=lam)
    near = bu.apart(co)[0]
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks, {way}, {lam:g} D, turn {turn}: cores {near / co.unit:.3f} D apart at least; the smoothing moves them "
        f"{np.linalg.norm(co.path - co.raw, axis=2).max() / co.unit:.3f} D at most")
    fm = bu.frames(co, way == "least")
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, N, shrink)
    log(f"  laid at {shrink:.3f}, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + " deg in a round (the sections facing out turn by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own)
        + f"), {len(la.shape.p)} nodes, pid {os.getpid()}, {threads} threads")
    if so.twist(la.shape, bu.lay(co, fm, N, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    sh, grown, _ = fa.grow(la.shape, shrink, log, limit, threads, first=la.shape)
    solve(tag, lam, turn, sh, la.shape, dict(way=way, grown=json.dumps(grown), shrink=shrink, above=0.0, began=nm), log, limit, threads, clock)


def spacing(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (len(sh.p) - sh.silks))


def shortest(lam: float = one.APP_LAM) -> tuple[str, fr.Shape, dict]:
    """Among the settled ones with the turn 0 whose nodes stand as far apart as in the app's solves (0.5 d_f; `respaced` says why that matters)."""
    got = [t for t in one.solves("silks_") if abs(float(t[2]["lam"]) - lam) < 1e-9 and str(t[2]["done"]) == "settled" and t[1].psi == 0.0 and spacing(t[1]) > 0.97 * fr.S_MAX]
    return min(got, key=lambda t: one.ratio(t[1]))


def back(word: str, by: float, lam: float, limit: float, threads: int, frm: str | None) -> None:
    """Opened (or pressed) along the axis to `by` of its lambda, solved, and brought back and solved: each a solve of its own."""
    name, sh, g = shortest(lam) if frm is None else next(t for t in one.solves("silks_") if t[0] == frm)
    turn, way = str(g["turn"]), str(g["way"])
    log = one.logger(f"silks_{word}")
    one.use(8 * N, turn)
    at = lam
    for tag, to in ((f"{word}{by:g}", round(lam * by, 4)), (word, lam)):
        left = ALL - spent()
        if left < 60.0:
            log(f"  no time is left of the {ALL / 3600:g} hours")
            return
        clock = time.perf_counter()
        first = one.squeezed(sh, to / at)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {to:g} D, turn {turn}, pid {os.getpid()}, {threads} threads")
        sh = solve(tag, to, turn, fr.resampled(first).shape, first, dict(way=way, grown="[]", shrink=1.0, above=at, began=name), log, min(limit, left), threads, clock)
        if sh is None:
            return
        at, name = to, os.path.basename(path_of(tag, to))[:-4]


def freed(name: str, limit: float, threads: int) -> None:
    """The same solve gone on with the section's turn free."""
    _, sh, g = next(t for t in one.solves("silks_") if t[0] == name)
    tag, lam = f"{g['tag']}_free", float(g["lam"])
    log = one.logger(f"silks_{tag}")
    one.use(8 * N, "free")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, the turn free, pid {os.getpid()}")
    solve(tag, lam, "free", sh, sh, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=lam, began=name), log, limit, threads, time.perf_counter())


def respaced(name: str, step: float, limit: float, threads: int) -> None:
    """The same shape with its nodes `step` d_f apart, solved again at the same lambda. A shape that has been opened keeps the nodes it got there (Task 095 takes nodes away only under 0.8 of the
    greatest spacing), and a finer chain bends closer round what it touches: part of "shorter" may be that and no other shape."""
    _, sh, g = next(t for t in one.solves("silks_") if t[0] == name)
    turn, lam = str(g["turn"]), float(g["lam"])
    tag = f"{g['tag']}_step{step:g}"
    log = one.logger(f"silks_{tag}")
    one.use(8 * N, turn)
    clock = time.perf_counter()
    now = spacing(sh)
    if now < step:
        sh = fr.resampled(sh, 1.3 * now).shape                          # first to fewer nodes than wanted: `resampled` changes a count only where it is far off
    first = fr.resampled(sh, step).shape
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {len(sh.p)} -> {len(first.p)} nodes ({now:.3f} -> {spacing(first):.3f} d_f apart), pid {os.getpid()}")
    solve(tag, lam, turn, first, first, dict(way=str(g["way"]), grown="[]", shrink=1.0, above=lam, began=name), log, limit, threads, clock)


def table() -> None:
    print("| λ / D | 解 | 束の敷き方・始めた所 | ねじの角 | Σℓ ÷（80 L） | 区間のねじ | 回ろうとする力（d_f / rad） | めり込み（d_f） | 敷いた形と巻き方の違う絹糸の組: 1 工程・[4] を含む半分・[8] を含む半分 | 余裕の最小 | 節点・間隔（d_f） | 回・時間 |\n|" + "---|" * 12)
    for _, sh, g in sorted(one.solves("silks_"), key=lambda t: (-float(t[2]["lam"]), one.ratio(t[1]))):
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        print(f"| {float(g['lam']):g} | {g['tag']} | {dict(own='ねじる', least='ねじらない')[str(g['way'])]}・{g['began']} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {one.ratio(sh):.5f} | {math.degrees(sh.psi):+.2f}° | "
              + (f"{float(g.get('torque', math.nan)):+.2f}" if g["turn"] == "zero" else "—") + f" | {r[-1]['overlap']:.1e} | {wound(sh, first, float(g['lam']))} | {float(g.get('margin', math.nan)):.2f} | {len(sh.p)}・{spacing(sh):.3f} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)
    print(f"\n時間の和 {spent() / 60.0:.0f} 分")


def apart(lam: float = one.APP_LAM) -> None:
    """How far every solve's yarns' middles are from the taken one's, yarn by yarn, the one turned about the axis and slid to lie the nearest."""
    import along as al
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    nm, sh, g = shortest(lam)
    here = al.middles(al.cord(nm, sh, g))
    L = sh.L / float(g["unit"])
    trees = [cKDTree(m) for m in here]
    print("| 解 | 採った解との Σℓ の差 | 節点の間隔（d_f） | 糸の芯の離れ: 二乗平均・95%・最大（D） |\n|---|---|---|---|")
    for other, s2, g2 in sorted((t for t in one.solves("silks_") if abs(float(t[2]["lam"]) - lam) < 1e-9 and str(t[2]["done"]) == "settled"), key=lambda t: one.ratio(t[1])):
        ms = [m[(m[:, 0] > 0.0) & (m[:, 0] < L)] for m in al.middles(al.cord(other, s2, g2))]

        def far(v, every=1):
            return np.concatenate([t.query(fr.rotated(m[::every], v[0]) + v[1:])[0] for t, m in zip(trees, ms)])
        v = minimize(lambda v: float((far(v, 5) ** 2).mean()), np.zeros(4), method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-9, maxiter=2000, initial_simplex=0.1 * np.eye(5, 4, -1))).x
        e = far(v)
        print(f"| {other} | {100.0 * (one.ratio(s2) / one.ratio(sh) - 1.0):+.2f}% | {spacing(s2):.3f} | {math.sqrt((e ** 2).mean()):.3f}・{np.percentile(e, 95):.3f}・{e.max():.3f} |", flush=True)


def along_of(name: str, lam: float) -> None:
    """`along.py silks`: the solve by its file's name, or the shortest."""
    import along as al
    nm, sh, g = shortest(lam) if name in ("", "least", "best") else next(t for t in one.solves("silks_") if t[0] == name)
    s, z = fr.load(al.APP_S), fr.load(al.APP_Z)
    al.report(al.cord(nm, sh, g), al.cord("S", *s), al.cord("Z", *z), f"{nm}", f"絹糸 10 本、{nm}、λ {lam:g} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("lay", "back", "respace", "free", "table", "apart"))
    ap.add_argument("way", nargs="?", default="least")
    ap.add_argument("--lam", type=float, default=one.APP_LAM)
    ap.add_argument("--turn", choices=("free", "zero"), default="zero")
    ap.add_argument("--cores", type=float, default=0.0)
    ap.add_argument("--by", type=float)
    ap.add_argument("--step", type=float, default=fr.S_MAX)
    ap.add_argument("--frm")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--limit", type=float, default=LIMIT)
    a = ap.parse_args()
    if a.what == "lay":
        lay(a.way, a.lam, a.turn, a.limit, a.threads, a.cores)
    elif a.what == "back":
        back(a.way, a.by or dict(loose=1.25, tight=0.9)[a.way], a.lam, a.limit, a.threads, a.frm)
    elif a.what == "respace":
        respaced(a.frm, a.step, a.limit, a.threads)
    elif a.what == "free":
        freed(a.frm, a.limit, a.threads)
    elif a.what == "apart":
        apart()
    else:
        table()
