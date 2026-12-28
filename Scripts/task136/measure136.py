"""Task 136: what the instructions ask to be measured of the solves of 丸唐組 in a round tube.

    .build/task075/venv/bin/python Scripts/task136/measure136.py                     # every settled silk solve in a tube (a look's too), and Task 135's two shapes
    .build/task075/venv/bin/python Scripts/task136/measure136.py of NAME ...         # these (maru/..., full/...: Task 135's)
    .build/task075/venv/bin/python Scripts/task136/measure136.py columns NAME ...    # the eight columns of 目 outside: does each show, does any sink
    .build/task075/venv/bin/python Scripts/task136/measure136.py apart NAME ...      # how far the bundles' middles are from the first one's, laid on it by turning, sliding, and beginning at another place
    .build/task075/venv/bin/python Scripts/task136/measure136.py same NAME ...       # every two of them, whichever way the braid lies on itself (a quarter turn, the mirror, the other end) brings them closest
    .build/task075/venv/bin/python Scripts/task136/measure136.py photos NAME ...     # a dan / width, by its own numbers and read on a picture as the photos are (Task 135's), and where the borders of a's columns lie

**Width / thickness** is Task 135's measure (`shapes.py`: the axes of the silks' spread over the section). **a dan / width**: the width is the mean of the outline's from every side.
**The columns** (`columns`): what is outermost, seen from the axis, all round and all along a dan; the patches of one thread there are the 目. A round cord of eight like columns has eight a dan,
each 12.5% of the outside less what shows between them, 45 deg apart. How far a 目's top is under the cord's farthest says whether it has sunk.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.ndimage import label

import base136 as b6
import shapes as ss
import peek as pk
import read_photos as pc
import columns as cl

one, fr, hd, lk = b6.one, b6.fr, b6.hd, pk.lk
SHORTEST = 1.48803                                     # Task 135's shortest at 1.8 D: the flat shape
WAS = ("maru/silks_tight_least_lam1.8", "full/silks_tight_least_lam1.8")


def across(sh: fr.Shape, unit: float) -> float:
    from tube136 import around
    return around(sh) / unit


def row(name: str) -> str:
    np.seterr(all="ignore")
    sh, g = b6.load(name)
    unit, lam, yn = float(g["unit"]), float(g["lam"]), pk.yarns(sh, g)
    w, t, fill, _ = ss.s125.corners(sh, unit, yn)
    ws = np.array([lk.width_of(sh, d) for d in range(0, 180, 5)]) / unit
    lines = lk.lines_of(sh, 3)
    room = np.median([ss.hollow(lines, sh.L * (1.0 + (k + 0.5) / 12), unit) for k in range(12)])
    ratio, high = one.ratio(sh), float(g["high"]) if "high" in g else math.inf
    out = 2.0 * float(np.hypot(sh.p[:, 1], sh.p[:, 2]).max()) / unit + 1.0 / unit - high
    mark = "" if str(g["done"]) == "settled" else "（途中）"
    return (f"| {name}{mark} | {lam:g} | " + (f"{high:g} | {out * unit:+.1e}" if high < math.inf else "— | —") + f" | {ratio:.5f} | {100 * (ratio / SHORTEST - 1):+.2f}% | {w:.2f}・{t:.2f} | **{w / t:.3f}** | "
            f"{ws.max() / ws.min():.3f} | {ws.mean():.2f} | {lam / ws.mean():.3f} | {fill:.3f} | {room:.2f} |")


def table(names: list[str]) -> None:
    print("| 解 | λ / D | 筒 H / D | 筒の外へ（d_f） | Σℓ ÷（160 L） | 135 の最短との差 | 幅・厚さ（D） | 幅 ÷ 厚さ | 外形の広い ÷ 狭い | 幅（全方向の平均） | 1段 ÷ 幅 | 箱を埋める割合 | 真ん中の空きの直径（D） |\n" + "|---" * 13 + "|")
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(row, names):
            print(said, flush=True)


def outside(sh: fr.Shape, unit: float, yarn: np.ndarray, lam: float, nx: int = 120, na: int = 720) -> tuple[np.ndarray, np.ndarray, float]:
    """((nx, na): the thread outermost there, and how far out its surface is, D; the length of a dan, d_f), over one dan and all round."""
    dan = lam * unit
    rmax, high, who = 0.0, np.zeros(nx * na), np.full(nx * na, -1)
    s = np.linspace(-0.5, 0.5, 13)
    dx, ds = (v.ravel() for v in np.meshgrid(s, s, indexing="ij"))
    on = dx ** 2 + ds ** 2 < 0.2499
    dx, ds, up = dx[on], ds[on], np.sqrt(0.25 - dx[on] ** 2 - ds[on] ** 2)
    at, hs, ys = [], [], []
    for f in range(sh.silks):
        p = np.asarray(sh.chain(f), float)
        nxt = sh.chain(int(sh.src[f]))[0] + np.array([sh.L, 0.0, 0.0]) if p.shape[1] == 3 else None
        p = np.concatenate([p, nxt[None]]) if nxt is not None else p
        t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        q = np.stack([np.interp(np.arange(0.0, t[-1], 0.08), t, p[:, c]) for c in range(3)], axis=1)
        r, a = np.hypot(q[:, 1], q[:, 2]), np.arctan2(q[:, 2], q[:, 1])
        x = ((q[:, 0, None] + dx) % dan / dan * nx).astype(int) % nx
        j = np.floor((a[:, None] + ds / np.maximum(r, 1.0)[:, None]) / (2 * np.pi) * na).astype(int) % na
        at.append((x * na + j).ravel()), hs.append((r[:, None] + up).ravel()), ys.append(np.full(x.size, yarn[f]))
    at, hs, ys = np.concatenate(at), np.concatenate(hs), np.concatenate(ys)
    order = np.argsort(hs)
    high[at[order]] = hs[order]
    who[at[order]] = ys[order]
    return who.reshape(nx, na), high.reshape(nx, na) / unit, dan


def patches(who: np.ndarray, high: np.ndarray, goes: np.ndarray) -> list[tuple[float, float, float, float, int]]:
    """Every 目 whose middle is in the dan: (its share of the outside, where its middle is round the cord, deg, how wide round the cord where it is widest, deg, how far out its top is, D, the thread
    by its place as the dan begins), the largest first. `goes`: the place every thread has a dan on."""
    nx, na = who.shape
    back = np.argsort(goes)
    three = np.concatenate([goes[who], who, back[who]])                                # by the thread, a dan before and a dan after too
    out = []
    for y in range(len(goes)):
        lab, n = label(np.tile(three == y, (1, 2)))                                    # twice round
        seen = []
        for k in range(1, n + 1):
            i, j = np.nonzero(lab == k)
            if len(i) < 0.004 * nx * na or not nx <= i.mean() < 2 * nx:
                continue
            m = j.mean() % na
            if any(abs(i.mean() - s[0]) < 3 and abs((m - s[1] + na / 2) % na - na / 2) < 3 for s in seen) or (j.min() == 0 or j.max() == 2 * na - 1):
                continue                                                               # the same one again, or cut where the map ends (whole a turn on)
            seen.append((i.mean(), m))
            out.append((len(i) / (nx * na), m / na * 360.0, max(np.ptp(j[i == v]) for v in np.unique(i)) / na * 360.0, float(high[i % nx, j % na].max()), int(y)))
    return sorted(out, reverse=True)


def columns(name: str) -> str:
    np.seterr(all="ignore")
    sh, g = b6.load(name)
    unit, lam = float(g["unit"]), float(g["lam"])
    who, high, _ = outside(sh, unit, pk.yarns(sh, g), lam)
    top = float(high.max())
    # by columns: the thread that is outermost most of the dan at every angle changes at the columns' borders; a column's own top and share, over 45 deg windows at the best offset
    mean, best = high.max(axis=0), high.mean(axis=0)
    n = len(best)
    wave = np.fft.rfft(best - best.mean())
    said = [f"{name}: いちばん外 {2 * top:.2f} D"]
    at0 = float(-np.angle(wave[8]) / 8.0) % (np.pi / 4)                              # the eight-fold wave's own crests
    cells = []
    for k in range(8):
        j = (np.arange(int(round((at0 + (k - 0.5) * np.pi / 4) / (2 * np.pi) * n)), int(round((at0 + (k + 0.5) * np.pi / 4) / (2 * np.pi) * n)))) % n
        crest = int(j[np.argmax(best[j])])
        cells.append((crest / n * 360.0, float(top - mean[j].max()), float(top - best[j].max())))
    said.append("  8列: 山の向き " + "・".join(f"{c[0]:.0f}" for c in cells) + "°、列のいちばん外が筒から " + "・".join(f"{c[1]:.2f}" for c in cells) + " D 沈む、段の平均で " + "・".join(f"{c[2]:.2f}" for c in cells) + " D")
    goes = np.empty(hd.YARNS, int)
    yn = pk.yarns(sh, g)
    goes[yn] = yn[sh.src]
    ps = patches(who, high, goes)
    said.append("  外に見える目（大きい順に、外の面の割合・向き・いちばん広い所の幅・頂の沈み）: " + "、".join(f"{100 * a:.1f}%・{m:.0f}°・{w:.0f}°・{top - h:.2f}" for a, m, w, h, _ in ps[:12]) + f"。残り {len(ps) - 8 if len(ps) > 8 else 0} つの和 {100 * sum(p[0] for p in ps[8:]):.1f}%")
    return "\n".join(said)


def apart(names: list[str]) -> None:
    ss.apart([b6.path(nm) for nm in names])


def ways() -> list[tuple[str, np.ndarray]]:
    """Every way 丸唐組 may be laid on itself: the stand turned a quarter, in the mirror, read from its other end."""
    out = []
    for back in (False, True):
        for flip in (False, True):
            for k in range(4):
                c, s = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2)
                m = np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]]) @ np.diag([-1.0 if back else 1.0, -1.0 if flip else 1.0, 1.0])
                out.append((("天地を逆に、" if back else "") + ("鏡に映して、" if flip else "") + f"{90 * k}° 回して", m))
    return out


def laid_on(names: tuple[str, str]) -> str:
    """The second solve on the first, whichever way brings the bundles' middles closest: which thread is which is found for every way (each thread to the one it runs along)."""
    from scipy.optimize import linear_sum_assignment, minimize
    from scipy.spatial import cKDTree

    np.seterr(all="ignore")
    (ref, lam, _), (it, l2, _) = (ss.middles(b6.path(nm), 24) for nm in names)
    long = hd.home("maru") * lam
    trees = [cKDTree(np.concatenate([c[:-1] + [k * long, 0, 0] for k in (-1, 0, 1, 2)])) for c in ref]
    fine = []
    for c in ref:
        q = np.stack([np.interp(np.linspace(0, len(c) - 1, 6 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1)
        fine.append(cKDTree(np.concatenate([q + [k * long, 0, 0] for k in (-1, 0, 1, 2)])))
    it = it * [lam / l2, 1.0, 1.0]
    rough = []
    for said, m in ways():
        q = it @ m.T
        q[..., 0] -= long * np.floor(q[..., 0].mean() / long)                       # near the first's own stretch
        for x in np.arange(4) / 4 * lam:
            for a in np.radians((-15.0, 0.0, 15.0)):
                r = np.array([[1.0, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
                w = (q[:, ::3] @ r.T + [x, 0, 0])
                w[..., 0] = w[..., 0] % long
                cost = np.array([[np.minimum(t.query(c)[0], 2.0).__pow__(2).mean() for t in trees] for c in w])
                i, j = linear_sum_assignment(cost)
                rough.append((float(cost[i, j].mean()), said, m, x, a, j))
    rough.sort(key=lambda v: v[0])
    best = None
    for _, said, m, x, a, j in rough[:6]:
        q = it @ m.T

        def off(v: np.ndarray) -> np.ndarray:
            c, s = np.cos(v[1]), np.sin(v[1])
            w = q @ np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]]).T + [v[0], v[2], v[3]]
            w[..., 0] = w[..., 0] % long
            return np.concatenate([fine[j[y]].query(w[y])[0] for y in range(len(w))])
        x -= long * np.floor(q[..., 0].mean() / long)
        got = minimize(lambda v: float(np.mean(off(v) ** 2)), np.array([x, a, 0.0, 0.0]), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-6, maxiter=200))
        if best is None or got.fun < best[0]:
            best = (got.fun, said, off(got.x), math.degrees(got.x[1]), got.x[0] % lam)
    _, said, d, turn, slide = best
    return f"| {names[1]} を {names[0]} に | {math.sqrt(np.mean(d ** 2)):.3f} | {np.quantile(d, 0.95):.3f} | {d.max():.3f} | {said}（あと {turn:+.0f}°、{slide / lam:.2f} 段） |"


def same(names: list[str]) -> None:
    """Every pair, whichever way they lie on each other."""
    print("| 組 | 束の芯のずれ / D 二乗平均 | 95% | 最大 | 重ね方 |\n|---|---|---|---|---|")
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(laid_on, [(a, b) for k, a in enumerate(names) for b in names[k + 1:]]):
            print(said, flush=True)


def photos(names: list[str]) -> None:
    pc.solves([b6.path(nm) for nm in names])
    print()
    pc.drawn([b6.path(nm) for nm in names])


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if what == "columns":
        with ProcessPoolExecutor(3) as pool:
            for said in pool.map(columns, rest):
                print(said, flush=True)
    elif what in ("of", "apart", "same", "photos"):
        dict(of=table, apart=apart, same=same, photos=photos)[what](rest)
    else:
        table([*WAS, *(nm for nm, _, g in one.solves("silks_") if "high" in g or "freed" in nm)])
