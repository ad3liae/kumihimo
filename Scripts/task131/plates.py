"""Task 131, the first addition: 内記組 held flat between two plates.

    .build/task075/venv/bin/python Scripts/task131/plates.py check                                       # the gradient; a cord the plates do not reach is the one without them
    .build/task075/venv/bin/python Scripts/task131/plates.py tubes FROM LAM H H ... --into TAG           # tubes: FROM (ring-full/tubes_..., press-full/...) between plates H apart, then nearer
    .build/task075/venv/bin/python Scripts/task131/plates.py press FROM LAM H H ... --into TAG           # silks: the same from a silk solve (ring-full/silks_..., plates/silks_...)
    .build/task075/venv/bin/python Scripts/task131/plates.py laid FROM --into TAG                        # ten silks laid round the tubes of a solve between plates, and solved at its lambda and H
    .build/task075/venv/bin/python Scripts/task131/plates.py back loose|tight FROM [--by 1.25|0.9]       # opened (pressed) along the axis and back, the plates as they are
    .build/task075/venv/bin/python Scripts/task131/plates.py shake FROM [--noise 0.05] [--times 1]       # every node moved at random, solved again; so many times over, until the length stays
    .build/task075/venv/bin/python Scripts/task131/plates.py table [NAME ...]                            # what the instructions ask of every solve: length, width, hollow, stitches sunk
    .build/task075/venv/bin/python Scripts/task131/plates.py same NAME NAME ...                          # how far every solve lies from the first, over every way the braid is the same as itself
    `--rounds N` on tubes, press, laid: a look only, so many rounds a solve and on, settled or not

**The condition**: two flat plates without friction, parallel, all along the cord, H apart (D, the clear height between them): no silk may be beyond them. Nothing else is added: no push from
the sides, no pull between silks, every silk pulled with 1, no bending, the section's own turn 0 (the plates do not turn, so neither may it). The plates push only where a silk lies on them.

**How**: the overlaps' own rule (`free.Free`: the force max(0, lam + mu x how far in), the multipliers kept from round to round) at every node against z = +-(H - silk) / 2; a segment is straight, so
it is inside when its two ends are. How far a silk is into a plate counts with the overlaps toward the same target. The start is turned so that its narrowest way is z, its middle put
between the plates, and it is pressed all alike in z to where the plates let it be: that takes no silk through another.

**Closed** (fixed before anything was solved between plates; the instructions' 「上下の層が、区間のどこでも触れ合う」), both of
- *touching*: in each of 48 cuts evenly along the dan, silks of threads five or more apart round the ring (the two walls over against each other, not the threads next to each other that
  go round the edge) come within `TOUCH` of each other, surface to surface;
- *no hollow left*: the thickest straight rod that can be pushed through (`shapes.measured`, `through`) is `ROD` at most: no more than goes through the cords taken for solid (八つ金剛 0.46 D, 十二金剛 0.21 D, 十六金剛 0.18 D).
H is the largest that is closed.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base

one, two, fr, fa, hd, bu = base.one, base.two, base.fr, base.fa, base.hd, base.bu
FOLDER = "plates"
TOUCH, ROD, CUTS, FAR = 0.05, 0.5, 48, 5               # D, D, cuts a dan, threads round the ring
ALL = 4 * 3600.0                                       # the addition's own four hours


class Between(one.Held):
    """`Held` between two plates: `high` apart, in the units of the solve (silks or tubes 1 thick when grown)."""
    high = math.inf

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        self.on = np.zeros((2, self.n))                                 # the multipliers: the upper plate's, the lower one's
        if sh.psi != 0.0:
            raise ValueError("a section that turns cannot lie between plates")

    def pushed(self, q: np.ndarray) -> tuple[np.ndarray, float]:
        """((2, n): the plates' force on every node; how far the farthest is in)."""
        z, half = q[:self.n, 2], 0.5 * (self.high - self.dia)
        deep = np.stack([z - half, -z - half])
        return np.maximum(0.0, self.on + self.mu * deep), max(0.0, float(deep.max()))

    def contacts(self, q: np.ndarray):
        out = super().contacts(q)
        f, deep = self.pushed(q)
        g = np.zeros_like(q)
        g[:self.n, 2] = f[0] - f[1]
        return out + [(float((f ** 2).sum()) / (2.0 * self.mu), g, self.dia - deep, None)]

    def update(self, v: np.ndarray) -> None:
        f, _ = self.pushed(self.points(v))
        super().update(v)
        self.on = f
        Between.load = f.sum(axis=1)

    def respaced(self, v: np.ndarray, cubic: bool = True) -> fr.Resampled:
        on, old = self.on, self.sh
        r = super().respaced(v, cubic)
        new = np.zeros((2, self.n))
        for f in range(self.f):                                         # as much on a length of a silk as before
            a, b, c, d = old.off[f], old.off[f + 1], r.shape.off[f], r.shape.off[f + 1]
            m0, m1 = b - a, d - c
            if m0 == m1:
                new[:, c:d] = on[:, a:b]
            else:
                for s in (0, 1):
                    new[s, c:d] = np.interp(np.arange(m1) / m1, np.arange(m0) / m0, on[s, a:b], period=1.0) * m0 / m1
        self.on = new
        return r


_use, _solve = one.use, fr.solve
ROUNDS = None                                          # `--rounds`: a look only, so many rounds and on to the next H, settled or not


def solve_(*a, **k):
    if ROUNDS:
        k["max_rounds"] = ROUNDS
    return _solve(*a, **k)


fr.solve = solve_


def use(silks: int, turn: str) -> None:
    _use(silks, turn)
    if turn != "zero":
        raise ValueError("between plates the section does not turn")
    if math.isfinite(Between.high):
        fr.Free = fa.Fast = Between


one.use = use


def folder() -> None:
    one.RUNS = os.path.join(base.ALL_RUNS, FOLDER)
    two.STARTS = bu.RUNS095 = os.path.join(base.HOME, "starts", FOLDER)
    os.makedirs(one.RUNS, exist_ok=True)
    logger = base._logger
    one.logger = lambda stem: logger(f"{FOLDER}_{stem}")
    two.ALL, two.LIMIT = ALL, 3600.0
    two.spent = lambda: sum(float(g["seconds"]) if "seconds" in g else float(json.loads(str(g["rounds"]))[-1]["seconds"]) for _, _, g in one.solves("silks_") + one.solves("tubes_"))    # the stopped ones too


def load(name: str) -> tuple[fr.Shape, dict]:
    return fr.load(os.path.join(base.ALL_RUNS, name + ".npz"))


def flat(sh: fr.Shape) -> tuple[fr.Shape, float]:
    """Turned about the axis so that its narrowest way is z, the middle of its two sides at z = 0. (the shape; deg it was turned by)."""
    q = sh.p[:, 1:]
    best = min(np.arange(0.0, 180.0, 1.0), key=lambda d: np.ptp(q @ np.array([-math.sin(math.radians(d)), math.cos(math.radians(d))])))
    a = -math.radians(best)
    c, s = math.cos(a), math.sin(a)
    y, z = c * q[:, 0] - s * q[:, 1], s * q[:, 0] + c * q[:, 1]
    return fr.Shape(np.stack([sh.p[:, 0], y - 0.5 * (y.max() + y.min()), z - 0.5 * (z.max() + z.min())], axis=1), sh.off, sh.src, 0.0, sh.L), float(best)


def let_in(sh: fr.Shape, high: float, dia: float = 1.0) -> fr.Shape:
    """Pressed all alike in z until it is between the plates."""
    k = min(1.0, (high - dia) / float(np.ptp(sh.p[:, 2])))
    return fr.Shape(sh.p * np.array([1.0, 1.0, k]), sh.off, sh.src, sh.psi, sh.L)


def tag_of(into: str, high: float) -> str:
    return f"{into}_H{high:g}"


def rungs(frm: str, lam: float, highs: list[float], into: str, silks: bool, limit: float, threads: int) -> None:
    """The solve `frm` between plates the first H apart, then each next H from the one before (`ROUNDS`: from where it got to)."""
    sh, g = load(frm)
    if str(g["done"]) != "settled":
        print(f"{frm} is not settled: {g['done']}")
    unit = float(g["unit"])
    deg = float(g.get("faced", math.nan))
    if "high" not in g:
        sh, deg = flat(sh)
    log = one.logger(("silks_" if silks else "tubes_") + f"{into}_lam{lam:g}")
    sh = two.squeezed(sh, lam / float(g["lam"]))
    name = frm
    for high in highs:
        clock = time.perf_counter()
        left = ALL - two.spent()
        if left < 60.0:
            log("  no time is left of the four hours")
            return
        Between.high = high * unit
        first = let_in(sh, Between.high)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {'silks' if silks else 'tubes'} {into}, {name}: between plates {high:g} D apart, {lam:g} D a dan, pid {os.getpid()}, {threads} threads")
        if silks:
            got = two.solve(tag_of(into, high), lam, "zero", fr.resampled(first).shape, first, dict(way="least", grown="[]", shrink=1.0, above=float(g["lam"]), began=name, high=high, faced=deg),
                            log, min(limit, left), threads, clock)
            name = f"{FOLDER}/silks_{tag_of(into, high)}_lam{lam:g}"
        else:
            one.use(first.silks, "zero")
            got = one.finish(fr.resampled(first, one.S_MAX).shape, first, 1, lam, "zero", tag_of(into, high), log, min(limit, left), threads, clock, [], above=float(g["lam"]), high=high, faced=deg)
            name = f"{FOLDER}/{os.path.basename(one.path_of(1, lam, 'zero', tag_of(into, high)))[:-4]}"
        log(f"  the plates push with {Between.load[0]:.2f} and {Between.load[1]:.2f} a dan (a silk's pull is 1)")
        if got is None and ROUNDS and str(load(name)[1]["done"]) == "rounds":
            got = load(name)[0]
        if got is None:
            log("  the ladder stops here")
            return
        sh = got


def laid(frm: str, into: str, limit: float, threads: int) -> None:
    """Task 123's `top` between the plates: ten silks round every tube of `frm`, thin, grown, solved at its lambda and its H."""
    sh, g = load(frm)
    lam, high = float(g["lam"]), float(g["high"])
    unit = bu.outer(two.N)
    clock = time.perf_counter()
    log = one.logger(f"silks_{into}_lam{lam:g}")
    Between.high = high * unit
    two.TOP = lam
    best = one.best
    one.best = lambda *a, **k: (frm, sh, g)
    one.use(len(base.YARN_OF), "zero")
    nm = two.start("zero")
    one.best = best
    co = bu.cores(nm)
    fm = bu.frames(co, True)
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, two.N, shrink).shape
    middle = 0.5 * (la.p[:, 2].max() + la.p[:, 2].min())
    la = fr.Shape(la.p - np.array([0.0, 0.0, middle]), la.off, la.src, 0.0, la.L)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {into}: laid round {frm} at {shrink:.3f}, {lam:g} D a dan, plates {high:g} D apart, {len(la.p)} nodes, pid {os.getpid()}")
    grown_sh, grown, _ = fa.grow(la, shrink, log, limit, threads, first=la)
    two.solve(tag_of(into, high), lam, "zero", grown_sh, la, dict(way="least", grown=json.dumps(grown), shrink=shrink, above=0.0, began=frm, high=high, faced=float(g["faced"])), log, limit, threads, clock)


def again(frm: str, steps: list[tuple[str, float]], limit: float, threads: int) -> None:
    """Solved again and again between the same plates: (tag, lambda) in turn, squeezed along the axis from the one before."""
    sh, g = load(frm)
    Between.high = float(g["high"]) * float(g["unit"])
    log = one.logger(f"silks_{steps[-1][0]}_lam{steps[-1][1]:g}")
    at, name = float(g["lam"]), frm
    for tag, lam in steps:
        left = ALL - two.spent()
        if left < 60.0:
            log("  no time is left of the four hours")
            return
        clock = time.perf_counter()
        first = two.squeezed(sh, lam / at)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {lam:g} D, plates {float(g['high']):g} D apart, pid {os.getpid()}, {threads} threads")
        sh = two.solve(tag, lam, "zero", fr.resampled(first).shape, first, dict(way="least", grown="[]", shrink=1.0, above=at, began=name, high=float(g["high"]), faced=float(g["faced"])), log,
                       min(limit, left), threads, clock)
        if sh is None:
            return
        at, name = lam, f"{FOLDER}/silks_{tag}_lam{lam:g}"


def shake(frm: str, noise: float, times: int, limit: float, threads: int) -> None:
    """Every node moved at random by up to `noise` d_f a coordinate and solved again, `times` over (another chance each time): a slow shape says it has settled too soon."""
    sh, g = load(frm)
    Between.high = float(g["high"]) * float(g["unit"])
    lam = float(g["lam"])
    log = one.logger(f"silks_shaken_{g['tag']}_lam{lam:g}")
    name = frm
    for k in range(1, times + 1):
        left = ALL - two.spent()
        if left < 60.0:
            log("  no time is left of the four hours")
            return
        clock = time.perf_counter()
        shaken = fr.Shape(sh.p + np.random.default_rng(131 + k).uniform(-noise, noise, sh.p.shape), sh.off, sh.src, 0.0, sh.L)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} shaken by {noise:g} d_f, the {k}. time, pid {os.getpid()}, {threads} threads")
        tag = f"shaken{k}_{g['tag']}"
        was = one.ratio(sh)
        sh = two.solve(tag, lam, "zero", shaken, sh, dict(way="least", grown="[]", shrink=1.0, above=lam, began=name, high=float(g["high"]), faced=float(g["faced"])), log, min(limit, left), threads, clock)
        if sh is None:
            return
        log(f"  shaken {k}: {was:.5f} -> {one.ratio(sh):.5f} ({100.0 * (one.ratio(sh) / was - 1.0):+.3f}%)")
        name = f"{FOLDER}/silks_{tag}_lam{lam:g}"


# ------------------------------------------------------------------------------------------ what is read from a solve

def mine(name: str):
    """This folder's module of the name: other tasks' of the same name may stand before it on the path."""
    full = f"{name}_131"
    return sys.modules.get(full) or base.by_path(full, "task131", f"{name}.py")


def between(sh: fr.Shape, unit: float, yarn_of: np.ndarray) -> np.ndarray:
    """(CUTS,) D: in every cut, how near silks of threads FAR or more apart round the ring come, surface to surface."""
    from scipy.spatial import cKDTree

    ss = mine("shapes")
    lines = [sh.followed(f, 3) for f in range(sh.silks)]
    out = []
    for k in range(CUTS):
        x = sh.L * (1.0 + (k + 0.5) / CUTS)
        q, who = ss.cut(lines, x)
        y = yarn_of[who]
        at = np.where(y % 2 == 0, y + 2.0 * x / sh.L, y - 2.0 * x / sh.L)            # the place round the ring, in threads: clockwise ones (even here) go on a pair a dan, the others back
        near = np.inf
        for i in range(hd.YARNS):
            here = q[y == i]
            a = at[y == i][0]
            d = np.abs((at - a + 8.0) % 16.0 - 8.0)
            other = q[d >= FAR]
            if len(other):
                near = min(near, float(cKDTree(other).query(here)[0].min()))
        out.append((near - 1.0) / unit)
    return np.array(out)


def read(name: str) -> dict:
    np.seterr(all="ignore")
    pk, ss, wn = mine("peek"), mine("shapes"), mine("wound")
    sh, unit, yn, g = pk.load(name)
    m = ss.measured(sh, unit)
    deep = wn.sunk(sh, yn, unit)
    near = between(sh, unit, yn)
    r = json.loads(str(g["rounds"]))
    z = sh.p[:, 2]
    return dict(name=name, lam=float(g["lam"]), high=float(g.get("high", math.nan)), sum=one.ratio(sh), wide=float((np.ptp(sh.p[:, 1]) + 1.0) / unit if "high" in g else m["ws"].max()),
                thick=float((np.ptp(z) + 1.0) / unit if "high" in g else m["ws"].min()), rod=m["through"], room=m["room"], near=near, sunk=int((deep > 0.25).sum()), deep=deep, done=str(g["done"]),
                rounds=len(r), overlap=r[-1]["overlap"], twist=r[-1]["twist"], seconds=float(g.get("seconds", math.nan)))


def closed(m: dict) -> bool:
    return bool((m["near"] <= TOUCH).all() and m["rod"] <= ROD)


def table(names: list[str]) -> None:
    names = names or [f"{FOLDER}/{n}" for p in ("tubes_", "silks_") for n, _, _ in one.solves(p)]
    print("| 解 | λ / D | H / D | Σℓ ÷ L | 幅 / D | 1段 ÷ 幅 | 厚み / D | 触れ合う切り口（/ 48） | 層の間のいちばん広い所 / D | まっすぐ通る円 / D | 中に入る円 / D 中央値・最大 | 閉じた | 沈んだ目 | めり込み・巻き方の違い | 回・秒 |\n|"
          + "---|" * 15)
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(read, names))
    for m in sorted(got, key=lambda m: (m["name"].split("_")[0], -m["lam"], m["name"].split("_H")[0], -m["high"])):
        print(f"| {m['name']} | {m['lam']:g} | {m['high']:g} | {m['sum']:.5f} | {m['wide']:.3f} | {m['lam'] / m['wide']:.3f} | {m['thick']:.3f} | {int((m['near'] <= TOUCH).sum())} | {m['near'].max():.2f} | "
              f"{m['rod']:.2f} | {np.median(m['room']):.2f}・{m['room'].max():.2f} | {'はい' if closed(m) else '—'} | {m['sunk']} | {m['overlap']:.0e}・{m['twist']} | {m['done']}、{m['rounds']} 回・{m['seconds']:.0f} |",
              flush=True)
    print(f"\n時間の和 {two.spent() / 60.0:.0f} 分")


def middles(name: str, at: float, planes: int = 48) -> np.ndarray:
    """(planes, threads, 2) D: where every thread's middle is over one dan from `at` dans on, about the cord's own middle."""
    pk, ss = mine("peek"), mine("shapes")
    sh, unit, yn, _ = pk.load(name)
    lines = [sh.followed(f, 4) for f in range(sh.silks)]
    out = np.zeros((planes, hd.YARNS, 2))
    for k in range(planes):
        q, who = ss.cut(lines, sh.L * (at + (k + 0.5) / planes))
        for y in range(hd.YARNS):
            out[k, y] = q[yn[who] == y].mean(axis=0)
    return (out - out.mean(axis=(0, 1))) / unit


def rolled(name: str) -> float:
    """Which place round the ring lies at the flat cord's edge, in threads (0-16): the tube may roll between the plates. A whole number: a thread stands in the very edge as the dan begins."""
    pk, ss = mine("peek"), mine("shapes")
    sh, _, yn, _ = pk.load(name)
    lines, total = [sh.followed(f, 3) for f in range(sh.silks)], 0.0
    for k in range(CUTS):
        x = sh.L * (1.0 + (k + 0.5) / CUTS)
        q, who = ss.cut(lines, x)
        at = np.where(yn[who] % 2 == 0, yn[who] + 2.0 * x / sh.L, yn[who] - 2.0 * x / sh.L)
        total = total + ((q[:, 0] - 0.5 * (q[:, 0].max() + q[:, 0].min())) * np.exp(-2j * np.pi * at / 16.0)).sum()
    return float(-np.angle(total) / (2.0 * np.pi) * 16.0 % 16.0)


def same(names: list[str]) -> None:
    """The braid is the same begun at another pair, half a dan on, in a mirror, and read from its other end: the least distance of the threads' middles over all of these."""
    first = middles(names[0], 1.0)
    print(f"{names[0]}（縁に来る場所 {rolled(names[0]):.2f} 本目）に重ねて\n\n| 解 | 糸の芯のずれ / D 二乗平均・最大 | 重ね方 | 縁に来る場所（本目） |\n|---|---|---|---|")
    for nm in names[1:]:
        best = (np.inf, np.inf, "")
        for at in (1.0, 1.5):
            for back in (False, True):
                b = middles(nm, at)[::-1 if back else 1]
                for way in (1, -1):
                    for c, e in ((c, e) for c in range(16) for e in range(16) if (c - e) % 2 == 0):
                        ren = [(way * y + (c if y % 2 == 0 else e)) % 16 for y in range(16)]
                        for f in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                            d = np.linalg.norm(b[:, ren] * np.array(f) - first, axis=-1)
                            best = min(best, (float(np.sqrt((d ** 2).mean())), float(d.max()), ("天地を逆に" if back else "そのまま") + ("、半段ずらす" if at > 1.0 else "")))
        print(f"| {nm} | {best[0]:.3f}・{best[1]:.3f} | {best[2]} | {rolled(nm):.2f} |", flush=True)


def check() -> None:
    sh, g = load("ring-full/silks_shaken_least_zero_lam3")
    unit = float(g["unit"])
    sh, deg = flat(sh)
    print(f"A1 を {deg:g}° 回すと、いちばん狭い向き {(np.ptp(sh.p[:, 2]) + 1) / unit:.3f} D、幅 {(np.ptp(sh.p[:, 1]) + 1) / unit:.3f} D")
    rng = np.random.default_rng(131)
    use(sh.silks, "zero")
    plain = fr.Free(sh, threads=2)
    Between.high = 6.0 * unit
    use(sh.silks, "zero")
    far = fr.Free(sh, threads=2)
    v = plain.start()
    (a, ga), (b, gb) = plain.fun(v.copy()), far.fun(v.copy())
    print(f"届かない板（6 D）: 値の差 {b - a:g}、勾配の差 {np.abs(ga - gb).max():g}")
    Between.high = 4.5 * unit
    p = fr.Free(sh, threads=2)
    p.on = rng.uniform(0.0, 0.5, p.on.shape)
    v = p.start()
    v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
    _, gr = p.fun(v)
    worst = 0.0
    for _ in range(4):
        d = rng.standard_normal(len(v))
        d[-1] = 0.0
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - gr @ d) / abs(num))
    print(f"勾配と差分（板 4.5 D）: ずれ {worst:.1e}、めり込み {p.overlap(v):.3f} d_f（板 {p.pushed(p.points(v))[1]:.3f}）")


def main() -> None:
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("check", "tubes", "press", "laid", "back", "shake", "table", "same"))
    ap.add_argument("frm", nargs="?")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--into")
    ap.add_argument("--by", type=float)
    ap.add_argument("--noise", type=float, default=0.05)
    ap.add_argument("--times", type=int, default=1)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=3600.0)
    ap.add_argument("--rounds", type=int)
    a = ap.parse_args()
    global ROUNDS
    ROUNDS = a.rounds
    folder()
    if a.what == "check":
        check()
    elif a.what in ("tubes", "press"):
        rungs(a.frm, float(a.rest[0]), [float(h) for h in a.rest[1:]], a.into, a.what == "press", a.limit, a.threads)
    elif a.what == "laid":
        laid(a.frm, a.into, a.limit, a.threads)
    elif a.what == "back":
        _, g = load(a.rest[0])
        by, lam = a.by or dict(loose=1.25, tight=0.9)[a.frm], float(g["lam"])
        again(a.rest[0], [(f"{a.frm}{by:g}_{g['tag']}", round(lam * by, 4)), (f"{a.frm}_{g['tag']}", lam)], a.limit, a.threads)
    elif a.what == "shake":
        shake(a.frm, a.noise, a.times, a.limit, a.threads)
    elif a.what == "same":
        same([a.frm, *a.rest])
    else:
        table([n for n in [a.frm, *a.rest] if n])


if __name__ == "__main__":
    main()
