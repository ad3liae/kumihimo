"""Task 135: how flat and how square the solves of 丸唐組 and 平唐組 are beside 唐八つ組 and 十二平唐組 as exported (Task 125's measures: `across`, `filled`, `corners`), the hollow down the middle
(Task 131's), and how far two solves lie apart (Task 134's `apart`, over the eight dans a thread takes to come home).

    TASK135=maru .build/task075/venv/bin/python Scripts/task135/shapes.py                 # every settled silk solve of the ladders, and the exported braids
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/shapes.py of NAME ...     # these solves, silks or tubes
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/shapes.py cuts NAME ...   # cut square to the axis at four places of a dan, the broad face up, .build/task135/<braid>/peek/cuts-NAME.png
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/shapes.py apart NAME ...  # how far the bundles' middles are from the first one's, laid on it

**Width / thickness** is of the axes of the silks' spread over the whole section (`across`): the judgement line's measure (1.15 for 丸唐組, 1.4 for 平唐組). Beside it the widest over the narrowest of
the outlines 5 deg apart. **The share of its box** the wrapped outline fills: a rectangle or a square 1, an ellipse or a circle 0.785.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import minimize
from scipy.spatial import ConvexHull, Delaunay, cKDTree

import base
import peek as pk
import read_photos as pc

sys.modules.setdefault("read_photos", pc)
one, fr, hd, lk = base.one, base.fr, base.hd, pk.lk
s125 = base.by_path("shapes125", "task125", "shapes.py")                # reads this folder's `base`, `peek`, `read_photos`
exported = s125.exported
EXPORTS = {"唐八つ組": ("kara-yatsu-8", "task125"), "十二平唐組": ("juni-hirakara-12", "task127"), "丸源氏組": ("maru-genji-16", "task097"), "平源氏組": ("hira-genji-16", "task097")}
HEAD = "| 解 | λ / D | 幅・厚さ（D） | 幅 ÷ 厚さ | 外形の一番広い ÷ 狭い | 箱を埋める割合 | 中に入る円の直径（D） |\n|---|---|---|---|---|---|---|"


def load(name: str) -> tuple:
    """(shape, unit, thread of each silk, lambda) of a solve, or of an exported braid by its title."""
    if name in EXPORTS:
        sh, unit, yn, head = exported(*EXPORTS[name])
        return sh, unit, yn, float(head["pitch"])
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    return sh, float(g["unit"]), pk.yarns(sh, g), float(g["lam"])


def hollow(lines: list[np.ndarray], x: float, unit: float) -> float:
    """The diameter, D, of the largest circle that touches none of the silks crossing the plane x and has its middle inside their outline."""
    at = []
    for p in lines:
        d = p[:, 0] - x
        k = np.flatnonzero((d[:-1] < 0.0) != (d[1:] < 0.0))
        at.append(p[k, 1:] + (d[k] / (d[k] - d[k + 1]))[:, None] * (p[k + 1, 1:] - p[k, 1:]))
    q = np.concatenate(at)
    hull = Delaunay(q[ConvexHull(q).vertices])
    lo, hi = q.min(axis=0), q.max(axis=0)
    grid = np.stack(np.meshgrid(*(np.arange(lo[k], hi[k], 0.06 * unit) for k in (0, 1))), axis=-1).reshape(-1, 2)
    grid = grid[hull.find_simplex(grid) >= 0]
    return 2.0 * (cKDTree(q).query(grid)[0].max() - 0.5) / unit


def row(name: str) -> str:
    np.seterr(all="ignore")
    sh, unit, yn, lam = load(name)
    w, t, fill, _ = s125.corners(sh, unit, yn)
    ws = np.array([lk.width_of(sh, d) for d in range(0, 180, 5)])
    lines = lk.lines_of(sh, 3)
    room = [hollow(lines, sh.L * (1.0 + (k + 0.5) / 12), unit) for k in range(12)]
    return f"| {name}{'（書き出し）' if name in EXPORTS else ''} | {lam:g} | {w:.2f}・{t:.2f} | {w / t:.3f} | {ws.max() / ws.min():.3f} | {fill:.3f} | {np.median(room):.2f}（{min(room):.2f}〜{max(room):.2f}） |"


def table(names: list[str]) -> None:
    print(HEAD)
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(row, names):
            print(said, flush=True)


def cuts(names: list[str], n: int = 4, px: int = 46, name: str = "") -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    ims = []
    for nm in names:
        s, unit, yn, lam = load(nm)
        lines = [lk.d97.seen(p, pk.broad(s)) for p in lk.lines_of(s, 3)]        # the broad face up
        col = pk.COLOURINGS["each"]
        w, h = 9 * px, 7 * px
        im = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = s.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                p = p[np.abs(p[:, 0] - x0) < 1.0]
                if len(p) < 2:
                    continue
                p = np.stack([np.interp(np.linspace(0, len(p) - 1, 12 * len(p)), np.arange(len(p)), p[:, c]) for c in range(3)], axis=1)
                for q in p[np.abs(p[:, 0] - x0) < 0.5]:
                    rad = np.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(255 * v) for v in col[yn[f]]))
        d.text((6, 2), f"{nm}　{lam:g} D　長さ {one.ratio(s):.5f}　（1/{n} 段ごと）", fill=(0, 0, 0), font=font)
        ims.append(im)
    out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 6 for i in ims)), "white")
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height + 6
    os.makedirs(lk.PEEK, exist_ok=True)
    path = os.path.join(lk.PEEK, f"cuts-{name or names[0]}.png")
    out.save(path)
    return path


def middles(name: str, a: int = 60, dans: int = hd.home(base.ORDER)) -> tuple[np.ndarray, float, float]:
    """((16, n, 3): every bundle's middle over `dans` dans, D, the turn taken out, the cord's middle on the axis; lambda; the turn of a dan, deg)."""
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yarn, lam = float(g["unit"]), pk.yarns(sh, g), float(g["lam"])
    many = max(1, round(sh.L / unit / lam))
    if abs(sh.psi) < 1e-9:
        sh = fr.Shape(sh.p - sh.p.mean(axis=0) * np.array([0.0, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L)
    out = []
    for y in range(hd.YARNS):
        silks = []
        for f in np.flatnonzero(yarn == y):
            q = np.asarray(sh.followed(int(f), max(1, dans // many))) / unit
            t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            silks.append(np.stack([np.interp(np.linspace(0.0, t[-1], dans * a + 1), t, q[:, c]) for c in range(3)], axis=1))
        m = np.mean(silks, axis=0)
        turn = -sh.psi / (sh.L / unit) * m[:, 0]
        out.append(np.stack([m[:, 0], np.cos(turn) * m[:, 1] - np.sin(turn) * m[:, 2], np.sin(turn) * m[:, 1] + np.cos(turn) * m[:, 2]], axis=1))
    return np.array(out), lam, math.degrees(sh.psi) / many


def onto(ref: np.ndarray, it: np.ndarray, lam: float) -> tuple[np.ndarray, float, float]:
    """(how far every point of `it`'s middles is from the same thread's in `ref`, D; the turn, deg, and the slide, D, that lay them closest)."""
    trees = []
    for c in ref:
        q = np.stack([np.interp(np.linspace(0, len(c) - 1, 8 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1)
        trees.append(cKDTree(np.concatenate([q + [k * hd.home(base.ORDER) * lam, 0, 0] for k in (-1, 0, 1)])))

    def off(v: np.ndarray) -> np.ndarray:
        c, s = np.cos(v[1]), np.sin(v[1])
        rot = np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]])
        return np.concatenate([t.query(m @ rot + [v[0], v[2], v[3]])[0] for t, m in zip(trees, it)])
    best = min((minimize(lambda v: float(np.mean(off(v) ** 2)), np.array([x, 0.0, 0.0, 0.0]), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-7, maxiter=400)) for x in (0.0, 0.2, -0.2)), key=lambda r: r.fun)
    return off(best.x), math.degrees(best.x[1]), float(best.x[0])


def apart(names: list[str]) -> None:
    """A NAME may be a whole path without its .npz: a solve of the other start's folder."""
    ref, lam, _ = middles(names[0])
    print(f"{names[0]} に重ねた束の芯のずれ（D）\n\n| 解 | 1段のねじ | 二乗平均 | 95% | 最大 | 重ねるのに回した角・ずらした長さ |\n|---|---|---|---|---|---|")
    for nm in names[1:]:
        it, l2, turned = middles(nm)
        d, turn, slide = onto(ref, it * [lam / l2, 1.0, 1.0], lam)
        print(f"| {os.path.basename(nm)} | {turned:+.2f}° | {math.sqrt(np.mean(d ** 2)):.3f} | {np.quantile(d, 0.95):.3f} | {d.max():.3f} | {turn:+.2f}°・{slide:+.3f} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if what == "of":
        table(rest)
    elif what == "cuts":
        print(cuts(rest))
    elif what == "apart":
        apart(rest)
    else:
        table([nm for nm, _, _ in pc.ladders()] + list(EXPORTS))
