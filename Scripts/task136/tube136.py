"""Task 136: 丸唐組 held round inside a tube.

    .build/task075/venv/bin/python Scripts/task136/tube136.py check                                      # the gradient; a cord the tube does not reach is the one without it
    .build/task075/venv/bin/python Scripts/task136/tube136.py ring LAM H H ... --into TAG                # tubes of D laid in a wide round ring at full size, inside a tube H across, then narrower
    .build/task075/venv/bin/python Scripts/task136/tube136.py laid FROM --into TAG                       # ten silks laid round the tubes of a solve in a tube, solved at its lambda and its H
    .build/task075/venv/bin/python Scripts/task136/tube136.py press FROM LAM H H ... --into TAG          # a silk solve (maru/..., full/... are Task 135's) inside a tube H across, then narrower
    .build/task075/venv/bin/python Scripts/task136/tube136.py back loose|tight FROM [--by 1.25|0.9]      # opened (pressed) along the axis and back, the tube as it is
    .build/task075/venv/bin/python Scripts/task136/tube136.py shake FROM [--noise 0.05] [--times 1]      # every node moved at random, solved again
    .build/task075/venv/bin/python Scripts/task136/tube136.py freed FROM                                 # the tube taken away, solved again
    `--rounds N` on ring, laid, press: a look only, so many rounds a solve and on, settled or not

**The condition**: one round tube without friction, straight, all along the cord, its axis the section's own, H across inside (D): no silk may be beyond it. Nothing else is added: no push from
within, no bending, no pull between silks, every silk pulled with 1, the section's own turn 0. The tube pushes only where a silk lies on it.

**How**: Task 131's plates (`plates.py`) bent round. The overlaps' own rule (`free.Free`: the force max(0, lam + mu x how far in), the multipliers kept from round to round) at every node against
the distance from the axis, (H - silk) / 2; a segment is straight and the inside of a tube is convex, so it is inside when its two ends are. How far a silk is into the tube counts with the
overlaps toward the same target. The start is put in the middle of its smallest circle and, where it is too wide, squeezed all alike across its long way, then all round: the plane is moved as one
piece, the same at every x, so no silk goes through another.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time

import numpy as np

import base136 as b6

one, two, fr, fa, hd, bu = b6.one, b6.two, b6.fr, b6.fa, b6.hd, b6.bu
base = b6.base
ALL = 4 * 3600.0                                       # the instructions: an hour a solve, four hours for all
two.ALL, two.LIMIT = ALL, 3600.0


class Inside(one.Held):
    """`Held` inside a tube: `high` across, in the units of the solve (silks or tubes 1 thick when grown)."""
    high = math.inf
    load = 0.0

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        self.on = np.zeros(self.n)                                      # the multipliers
        if sh.psi != 0.0:
            raise ValueError("the section does not turn in the tube")

    def pushed(self, q: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
        """((n,): the tube's force on every node, inward; (n, 2): the way out from the axis; how far the farthest is in)."""
        yz = q[:self.n, 1:]
        r = np.hypot(yz[:, 0], yz[:, 1])
        deep = r - 0.5 * (self.high - self.dia)
        return np.maximum(0.0, self.on + self.mu * deep), yz / np.maximum(r, 1e-12)[:, None], max(0.0, float(deep.max()))

    def contacts(self, q: np.ndarray):
        out = super().contacts(q)
        f, way, deep = self.pushed(q)
        g = np.zeros_like(q)
        g[:self.n, 1:] = f[:, None] * way
        return out + [(float((f ** 2).sum()) / (2.0 * self.mu), g, self.dia - deep, None)]

    def update(self, v: np.ndarray) -> None:
        f, _, _ = self.pushed(self.points(v))
        super().update(v)
        self.on = f
        Inside.load = float(f.sum())

    def respaced(self, v: np.ndarray, cubic: bool = True) -> fr.Resampled:
        on, old = self.on, self.sh
        r = super().respaced(v, cubic)
        new = np.zeros(self.n)
        for f in range(self.f):                                         # as much on a length of a silk as before
            a, b, c, d = old.off[f], old.off[f + 1], r.shape.off[f], r.shape.off[f + 1]
            m0, m1 = b - a, d - c
            new[c:d] = on[a:b] if m0 == m1 else np.interp(np.arange(m1) / m1, np.arange(m0) / m0, on[a:b], period=1.0) * m0 / m1
        self.on = new
        return r


_use, _solve = one.use, fr.solve
ROUNDS = None                                          # `--rounds`


def solve_(*a, **k):
    if ROUNDS:
        k["max_rounds"] = ROUNDS
    return _solve(*a, **k)


fr.solve = solve_


def use(silks: int, turn: str) -> None:
    _use(silks, turn)
    if turn != "zero":
        raise ValueError("the section does not turn in the tube")
    if math.isfinite(Inside.high):
        fr.Free = fa.Fast = Inside


one.use = use


def spent() -> float:
    """Seconds of every solve, the stopped ones too."""
    return sum(float(g["seconds"]) if "seconds" in g else float(json.loads(str(g["rounds"]))[-1]["seconds"]) for p in ("silks_", "tubes_") for _, _, g in one.solves(p))


two.spent = spent


def centred(sh: fr.Shape) -> fr.Shape:
    """The middle of the smallest circle round every node at the axis."""
    from scipy.optimize import minimize
    from scipy.spatial import ConvexHull

    q = sh.p[:, 1:]
    h = q[ConvexHull(q).vertices]
    c = minimize(lambda v: float(np.hypot(*(h - v).T).max()), 0.5 * (h.max(axis=0) + h.min(axis=0)), method="Nelder-Mead", options=dict(xatol=1e-6, fatol=1e-8, maxiter=2000)).x
    return fr.Shape(sh.p - np.array([0.0, c[0], c[1]]), sh.off, sh.src, sh.psi, sh.L)


def around(sh: fr.Shape) -> float:
    """Across the smallest round thing the shape goes through, silks and all, in its own units."""
    return 2.0 * float(np.hypot(*centred(sh).p[:, 1:].T).max()) + 1.0


def let_in(sh: fr.Shape, high: float, dia: float = 1.0) -> fr.Shape:
    """Squeezed across its long way, no further than round, and then all round, until it is in the tube."""
    sh = centred(sh)
    half, q = 0.5 * (high - dia), sh.p[:, 1:]
    _, _, ax = np.linalg.svd(q - q.mean(axis=0), full_matrices=False)
    u = q @ ax.T
    least = min(1.0, float(np.ptp(u[:, 1]) / np.ptp(u[:, 0])))
    far = lambda k: float(np.hypot(k * u[:, 0], u[:, 1]).max())  # noqa: E731
    k = 1.0
    if far(1.0) > half:
        lo, hi = least, 1.0
        if far(lo) > half:
            k = lo
        else:
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if far(mid) <= half else (lo, mid)
            k = lo
    u = u * np.array([k, 1.0])
    u *= min(1.0, half / float(np.hypot(*u.T).max()))
    return fr.Shape(np.column_stack([sh.p[:, 0], u @ ax]), sh.off, sh.src, sh.psi, sh.L)


def tag_of(into: str, high: float) -> str:
    return f"{into}_H{high:g}"


def rungs(sh: fr.Shape, name: str, above: float, unit: float, lam: float, highs: list[float], into: str, limit: float, threads: int) -> None:
    """`sh` inside a tube the first H across, then each next H from the one before (`ROUNDS`: from where it got to). Silks where unit is not 1, else tubes."""
    silks = unit != 1.0
    log = one.logger(("silks_" if silks else "tubes_") + f"{into}_lam{lam:g}")
    sh = two.squeezed(sh, lam / above) if above else sh
    for high in highs:
        clock = time.perf_counter()
        left = ALL - spent()
        if left < 60.0:
            log("  no time is left of the four hours")
            return
        Inside.high, Inside.load = high * unit, 0.0
        wide = around(sh) / unit
        first = let_in(sh, Inside.high)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {'silks' if silks else 'tubes'} {into}, {os.path.basename(name)} ({wide:.2f} D across): in a tube {high:g} D across, {lam:g} D a dan, "
            f"pid {os.getpid()}, {threads} threads")
        if silks:
            got = two.solve(tag_of(into, high), lam, "zero", fr.resampled(first).shape, first, dict(way="least", grown="[]", shrink=1.0, above=above, began=name, high=high), log, min(limit, left),
                            threads, clock)
            name = f"silks_{tag_of(into, high)}_lam{lam:g}"
        else:
            one.use(first.silks, "zero")
            got = one.finish(fr.resampled(first, one.S_MAX).shape, first, 1, lam, "zero", tag_of(into, high), log, min(limit, left), threads, clock, [], above=above, high=high)
            name = os.path.basename(one.path_of(1, lam, "zero", tag_of(into, high)))[:-4]
        log(f"  the tube pushes with {Inside.load:.2f} a dan (a silk's pull is 1)")
        if got is None and ROUNDS and str(b6.load(name)[1]["done"]) == "rounds":
            got = b6.load(name)[0]
        if got is None:
            log("  the ladder stops here")
            return
        sh, above = got, lam


def press(frm: str, lam: float, highs: list[float], into: str, limit: float, threads: int) -> None:
    sh, g = b6.load(frm)
    if str(g["done"]) != "settled":
        print(f"{frm} is not settled: {g['done']}")
    rungs(sh, frm, float(g["lam"]), float(g["unit"]), lam, highs, into, limit, threads)


def ring(lam: float, highs: list[float], into: str, limit: float, threads: int) -> None:
    """The hands' first shape as Task 135 laid it wide (`TASK135_START=full`): a round ring of tubes at full size, clear of each other."""
    hd.OUT, hd.IN, hd.FAR = 4.4, 3.1, 5.7
    sh = fr.resampled(hd.first_shape(lam, 1), one.S_MAX, cubic=False).shape
    rungs(sh, "ring", 0.0, 1.0, lam, highs, into, limit, threads)


def laid(frm: str, into: str, limit: float, threads: int) -> None:
    """Task 123's `top` in the tube: ten silks round every tube of `frm`, thin, grown, solved at its lambda and its H (Task 131's)."""
    sh, g = b6.load(frm)
    lam, high, unit = float(g["lam"]), float(g["high"]), bu.outer(two.N)
    clock = time.perf_counter()
    log = one.logger(f"silks_{into}_lam{lam:g}")
    Inside.high = high * unit
    two.TOP = lam
    best = one.best
    one.best = lambda *a, **k: (frm, sh, g)
    one.use(len(base.YARN_OF), "zero")
    nm = two.start("zero")
    one.best = best
    co = bu.cores(nm)
    fm = bu.frames(co, True)
    shrink = bu.shrink_for(co, fm)
    la = centred(bu.lay(co, fm, two.N, shrink).shape)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks {into}: laid round {frm} at {shrink:.3f}, {lam:g} D a dan, a tube {high:g} D across, {len(la.p)} nodes, pid {os.getpid()}")
    grown_sh, grown, _ = fa.grow(la, shrink, log, limit, threads, first=la)
    two.solve(tag_of(into, high), lam, "zero", grown_sh, la, dict(way="least", grown=json.dumps(grown), shrink=shrink, above=0.0, began=frm, high=high), log, limit, threads, clock)
    log(f"  the tube pushes with {Inside.load:.2f} a dan (a silk's pull is 1)")


def again(frm: str, steps: list[tuple[str, float]], limit: float, threads: int, noise: float = 0.0, high: float | None = None) -> None:
    """Solved again and again in the same tube (`high` inf: in none): (tag, lambda) in turn, squeezed along the axis from the one before; every node moved at random first by up to `noise` d_f."""
    sh, g = b6.load(frm)
    high = float(g["high"]) if high is None else high
    Inside.high = high * float(g["unit"])
    log = one.logger(f"silks_{steps[-1][0]}_lam{steps[-1][1]:g}")
    at, name = float(g["lam"]), frm
    more = dict(high=high) if math.isfinite(high) else {}
    for k, (tag, lam) in enumerate(steps):
        left = ALL - spent()
        if left < 60.0:
            log("  no time is left of the four hours")
            return
        clock, was = time.perf_counter(), one.ratio(sh)
        first = two.squeezed(sh, lam / at)
        begin = fr.Shape(sh.p + np.random.default_rng(136 + k).uniform(-noise, noise, sh.p.shape), sh.off, sh.src, 0.0, sh.L) if noise else fr.resampled(first).shape
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {tag}: {name}, {at:g} -> {lam:g} D, " + (f"a tube {high:g} D across" if more else "no tube") + (f", shaken by {noise:g} d_f" if noise else "")
            + f", pid {os.getpid()}, {threads} threads")
        sh = two.solve(tag, lam, "zero", begin, first, dict(way="least", grown="[]", shrink=1.0, above=at, began=name, **more), log, min(limit, left), threads, clock)
        if more:
            log(f"  the tube pushes with {Inside.load:.2f} a dan (a silk's pull is 1)")
        if sh is None:
            return
        if lam == at:
            log(f"  {was:.5f} -> {one.ratio(sh):.5f} ({100.0 * (one.ratio(sh) / was - 1.0):+.3f}%)")
        at, name = lam, f"silks_{tag}_lam{lam:g}"


def check() -> None:
    sh, g = b6.load("maru/silks_tight_least_lam1.8")
    unit = float(g["unit"])
    print(f"平たい形を通せるいちばん細い筒 {around(sh) / unit:.3f} D、三つ葉の形 {around(b6.load('full/silks_tight_least_lam1.8')[0]) / unit:.3f} D")
    sh = centred(sh)
    rng = np.random.default_rng(136)
    use(sh.silks, "zero")
    plain = fr.Free(sh, threads=2)
    Inside.high = 8.0 * unit
    use(sh.silks, "zero")
    far = fr.Free(sh, threads=2)
    v = plain.start()
    (a, ga), (b, gb) = plain.fun(v.copy()), far.fun(v.copy())
    print(f"届かない筒（8 D）: 値の差 {b - a:g}、勾配の差 {np.abs(ga - gb).max():g}")
    Inside.high = 5.6 * unit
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
    print(f"勾配と差分（筒 5.6 D）: ずれ {worst:.1e}、めり込み {p.overlap(v):.3f} d_f（筒 {p.pushed(p.points(v))[2]:.3f}）")
    inn = let_in(sh, 5.6 * unit)
    print(f"筒 5.6 D へ押し込んだ平たい形: {around(inn) / unit:.4f} D")


def main() -> None:
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("check", "ring", "laid", "press", "back", "shake", "freed", "spent"))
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
    if a.what == "check":
        check()
    elif a.what == "ring":
        ring(float(a.rest[0]), [float(h) for h in a.rest[1:]], a.into, a.limit, a.threads)
    elif a.what == "laid":
        laid(a.rest[0], a.into, a.limit, a.threads)
    elif a.what == "press":
        press(a.rest[0], float(a.rest[1]), [float(h) for h in a.rest[2:]], a.into, a.limit, a.threads)
    elif a.what == "back":
        _, g = b6.load(a.rest[1])
        by, lam = a.by or dict(loose=1.25, tight=0.9)[a.rest[0]], float(g["lam"])
        again(a.rest[1], [(f"{a.rest[0]}{by:g}_{g['tag']}", round(lam * by, 4)), (f"{a.rest[0]}_{g['tag']}", lam)], a.limit, a.threads)
    elif a.what in ("shake", "freed"):
        _, g = b6.load(a.rest[0])
        lam = float(g["lam"])
        if a.what == "shake":
            again(a.rest[0], [(f"shaken{k}_{g['tag']}", lam) for k in range(1, a.times + 1)], a.limit, a.threads, noise=a.noise)
        else:
            again(a.rest[0], [(f"freed_{g['tag']}", lam)], a.limit, a.threads, high=math.inf)
    else:
        print(f"時間の和 {spent() / 60.0:.0f} 分")


if __name__ == "__main__":
    main()
