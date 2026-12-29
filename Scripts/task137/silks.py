"""Task 137, stage two: ten silks a yarn round the tubes' middles, half a round as the section, and Task 123's way on from there.

    .build/task075/venv/bin/python Scripts/task137/silks.py laid textbook6 3                 # what the laying turns the bundles by; no solve
    .build/task075/venv/bin/python Scripts/task137/silks.py solve textbook6 3 [--threads 3]  # laid round the tubes of 3 D, grown, solved
    .build/task075/venv/bin/python Scripts/task137/silks.py rung NAME LAM                    # one more, pressed (or drawn out) from a solve
    .build/task075/venv/bin/python Scripts/task137/silks.py back loose|tight NAME            # Task 111's
    .build/task075/venv/bin/python Scripts/task137/silks.py round zero|free NAME             # the whole round, no mirror: does it stay, and what does its own turn save?
    .build/task075/venv/bin/python Scripts/task137/silks.py table

**Laying** (`lay`). As Task 096's `least`: a bundle's section is carried along its core without turning about it, and what it is off by when the yarn is home is spread over the way. Here the
section ends in the mirror, and the mirror of a packing of ten is the packing itself only about its one axis: silk k goes on as silk `flip[k]`. A yarn that goes on as itself (its own mirror
half a round on) can be begun at the angle that closes with no turning at all; two yarns that go on as each other share what is left.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

import numpy as np
from scipy.ndimage import gaussian_filter1d

import base

one, two, fr, fa, so, bu, gl, hd = base.one, base.two, base.fr, base.fa, base.so, base.bu, base.gl, base.hd
tb = base.by_path("tubes137", "task137", "tubes.py")       # another task's module of this name is there already
N, D = base.N, base.D
SHARE = 400                             # stations a dan


def packing() -> tuple[np.ndarray, np.ndarray]:
    """(ten circles with their mirror axis along the first direction, d_f; flip: circle k's mirror is circle flip[k])."""
    c = bu.packed(N)
    def turned(a: float) -> tuple[float, np.ndarray, np.ndarray]:
        q = c @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        d = np.linalg.norm(q[:, None] * np.array([1.0, -1.0]) - q[None], axis=-1)
        return float(d.min(axis=1).max()), q, d.argmin(axis=1)
    a = min(np.linspace(0.0, math.pi, 3601), key=lambda v: turned(v)[0])
    a = min(np.linspace(a - 1e-3, a + 1e-3, 2001), key=lambda v: turned(v)[0])
    off, q, flip = turned(a)
    if off > 2e-3 or sorted(flip) != list(range(N)):
        raise RuntimeError("the packing has no mirror")
    return 0.5 * (q + (q * np.array([1.0, -1.0]))[flip]), flip


def cores(sh: fr.Shape) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """(the middle, its tangent, a frame carried along it) of every tube over its section, D; smoothed as Task 096's."""
    back, out = np.argsort(sh.src), []
    m = SHARE * max(1, round(sh.L / 3.0))
    for y in range(sh.silks):
        parts = [sh.image(sh.chain(int(back[y])), -1), sh.chain(y), sh.image(sh.chain(int(sh.src[y])), 1)]
        q = []
        for p in parts:
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            q.append(np.stack([np.interp(np.linspace(0.0, u[-1], m + 1), u, p[:, k]) for k in range(3)], axis=1))
        step = float(np.linalg.norm(np.diff(q[1], axis=0), axis=1).mean())
        c = gaussian_filter1d(np.concatenate([q[0][:-1], q[1][:-1], q[2]]), bu.SMOOTH / step, axis=0)
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        c, t = c[m:2 * m + 1], t[m:2 * m + 1]
        out.append((c, t, bu.carried(c, t)))
    return out


def lay(sh: fr.Shape, co: list, shrink: float) -> tuple[fr.Shape, np.ndarray]:
    """(the silks' shape in d_f, what each bundle is turned by over its section, rad)."""
    sec, flip = packing()
    Y, src = sh.silks, sh.src
    delta = np.empty(Y)                                                 # the image of the next one's frame, seen from the end of this one's
    for y in range(Y):
        c, t, n = co[y]
        m = fr.rotated(co[src[y]][2][0], sh.psi)
        delta[y] = math.atan2(float(m @ np.cross(t[-1], n[-1])), float(m @ n[-1]))
    begin, turn = np.full(Y, np.nan), np.zeros(Y)
    for y in range(Y):
        z = int(src[y])
        if z == y:
            begin[y] = 0.5 * delta[y]
        elif np.isnan(begin[y]):
            if src[z] != y:
                raise RuntimeError("a yarn's way home is longer than a round")
            d = math.remainder(delta[y] - delta[z], 2.0 * math.pi)
            turn[y], turn[z] = 0.5 * d, -0.5 * d
            begin[y] = 0.5 * (delta[y] - turn[y])
            begin[z] = delta[y] - turn[y] - begin[y]
    chains = []
    for y in range(Y):
        c, t, n = co[y]
        w = np.cross(t, n)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        a = begin[y] + turn[y] * u / u[-1]
        for p, q in shrink * sec:
            line = D * c + (p * np.cos(a) - q * np.sin(a))[:, None] * n + (p * np.sin(a) + q * np.cos(a))[:, None] * w
            v = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            k = int(math.ceil(v[-1] / fr.S_MAX))
            chains.append(np.stack([np.interp(np.linspace(0.0, v[-1], k + 1), v, line[:, j]) for j in range(3)], axis=1))
    s = fr.from_chains(chains, np.concatenate([N * int(src[y]) + flip for y in range(Y)]), sh.psi, sh.L * D)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    if gap > 0.05:                                                      # d_f: the smoothing counts stations, which lie a little closer on one side of the cut; `from_chains` takes the next one's first point
        raise RuntimeError(f"the laid silks do not close ({gap:.1e} d_f)")
    return s, turn


def room(sh: fr.Shape, co: list) -> float:
    """The largest scale at which round bundles along the cores neither meet nor are bent tighter than they are thick (Task 096's `shrink_for`)."""
    mids = fr.from_chains([c for c, _, _ in co], sh.src, sh.psi, sh.L)
    near = min(so.apart(fr.resampled(mids, 0.1).shape, 1))
    bend = []
    for c, t, _ in co:
        ds = np.linalg.norm(np.diff(c, axis=0), axis=1)
        bend.append(ds / np.maximum(np.linalg.norm(np.diff(t, axis=0), axis=1), 1e-12))
    return max(bu.THINNEST, min(1.0, near, 2.0 * float(np.percentile(np.concatenate(bend), 0.5))))


def path_of(tag: str, how: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"silks_{tag}_{how}_lam{lam:g}.npz")


def solve(tag: str, how: str, lam: float, sh: fr.Shape, first: fr.Shape, meta: dict, log, limit: float, threads: int, clock: float, turn: str = "glide") -> fr.Shape | None:
    path = path_of(tag, how, lam)
    one.use(len(base.YARN_OF), turn)
    meta = dict(meta, tag=tag, how=how, turn=turn, way="least", lam=lam, n=N, unit=D, yarn_of=base.YARN_OF, s_max=fr.S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off, first_psi=first.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin)
    log(f"  {tag} {how} {lam:g} D: {d.why}: sum / (silks x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, wound otherwise {fr.twist(d.shape, first)}, {len(d.rounds)} rounds, "
        f"{secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" or one.steady(d) else None


def from_tubes(tag: str, lam: float, limit: float, threads: int, only: bool = False) -> None:
    clock = time.perf_counter()
    sh, g = fr.load(tb.path_of(tag, lam))
    log = print if only else one.logger(f"silks_{tag}_laid_lam{lam:g}")
    co = cores(sh)
    shrink = room(sh, co)
    first, turn = lay(sh, co, shrink)
    thin = lay(sh, co, 0.05)[0]
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {tag}, laid round the tubes of {lam:g} D ({g['done']}): from {shrink:.3f} of full size, turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in turn)
        + f" deg in half a round, {len(first.p)} nodes, wound otherwise than laid thin {fr.twist(first, thin)}, pid {os.getpid()}, {threads} threads")
    if only:
        return
    one.use(first.silks, "glide")
    sh, grown, _ = fa.grow(first, shrink, log, limit, threads, first=first)
    solve(tag, "laid", lam, sh, first, dict(grown=json.dumps(grown), shrink=shrink, above=0.0, began=f"tubes_{tag}_lam{lam:g}"), log, limit, threads, clock)


def on(name: str, how: str, lam: float, log, limit: float, threads: int, unfinished: bool = False) -> str | None:
    clock = time.perf_counter()
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    if str(g["done"]) == "running" and not unfinished:
        raise SystemExit(f"{name} is not solved")
    tag, was = str(g["tag"]), float(g["lam"])
    first = one.squeezed(sh, lam / was)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {tag} {how}: {name}, {was:g} -> {lam:g} D, pid {os.getpid()}, {threads} threads")
    got = solve(tag, how, lam, fr.resampled(first).shape, first, dict(grown="[]", shrink=1.0, above=was, began=name), log, limit, threads, clock)
    return os.path.basename(path_of(tag, how, lam))[:-4] if got is not None else None


def back(word: str, name: str, limit: float, threads: int, unfinished: bool = False) -> None:
    lam = float(fr.load(os.path.join(one.RUNS, name + ".npz"))[1]["lam"])
    by = dict(loose=1.25, tight=0.9)[word]
    log = one.logger(f"silks_{word}_{name}")
    nm = on(name, f"{word}{by:g}", round(lam * by, 4), log, limit, threads, unfinished)
    if nm:
        on(nm, word, lam, log, limit, threads)


def round_(name: str, turn: str, limit: float, threads: int) -> None:
    """The whole round solved on from a solve of half of one, with no mirror to hold it: `turn` "zero" or "free"."""
    clock = time.perf_counter()
    half, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    first, tag, lam = gl.whole(half), str(g["tag"]), float(g["lam"])
    log = one.logger(f"silks_round-{turn}_{name}")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {tag}, the whole round of {name}, its turn {turn}, pid {os.getpid()}, {threads} threads")
    got = solve(tag, f"round-{turn}", lam, first, first, dict(grown="[]", shrink=1.0, above=lam, began=name), log, limit, threads, clock, turn)
    if got is not None:
        log(f"  the round's turn {math.degrees(got.psi):+.3f} deg, sum {100 * (one.ratio(got) / one.ratio(half) - 1):+.4f}% of the half's")


def table() -> None:
    print("| 解 | λ / D | 始めた所 | Σℓ ÷（160 L） | めり込み（d_f） | 始めた形と巻き方の違う組 | 余裕の最小 | 節点 | 回・時間 |\n|" + "---|" * 9)
    for nm, sh, g in sorted(one.solves("silks_"), key=lambda t: (str(t[2]["tag"]), -float(t[2]["lam"]), str(t[2]["how"]))):
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        print(f"| {g['tag']} {g['how']} | {float(g['lam']):g} | {g['began']} | {one.ratio(sh):.5f} | {r[-1]['overlap']:.1e} | {fr.twist(sh, first)[1]} | {float(g.get('margin', math.nan)):.2f} | {len(sh.p)} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("laid", "solve", "rung", "back", "round", "table"))
    ap.add_argument("a", nargs="?")
    ap.add_argument("b", nargs="?")
    ap.add_argument("--how", default="laid")
    ap.add_argument("--unfinished", action="store_true")                # begun from a solve stopped on its way; the new one is solved to its end like any other
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--limit", type=float, default=5400.0)             # s: 90 minutes a solve
    a = ap.parse_args()
    if a.what in ("laid", "solve"):
        from_tubes(a.a, float(a.b), a.limit, a.threads, a.what == "laid")
    elif a.what == "rung":
        on(a.a, a.how, float(a.b), one.logger(f"silks_{a.a}_to{a.b}"), a.limit, a.threads, a.unfinished)
    elif a.what == "back":
        back(a.a, a.b, a.limit, a.threads, a.unfinished)
    elif a.what == "round":
        round_(a.b, a.a, a.limit, a.threads)
    else:
        table()
