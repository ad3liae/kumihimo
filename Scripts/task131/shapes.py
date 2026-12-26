"""Task 131: the cross-section of the solves of 内記組: round or flat, the hollow down the middle, how long round the outside is; and how far two solves lie apart.

    .build/task075/venv/bin/python Scripts/task131/shapes.py [SHAPE/NAME ...]      # every settled silk solve (or those), and the exported 金剛組 S by the same rule
    .build/task075/venv/bin/python Scripts/task131/shapes.py tubes                 # every tube solve
    .build/task075/venv/bin/python Scripts/task131/shapes.py cuts OUT NAME ...     # cut square to the axis at four places of a dan, one row a solve, .build/task131/peek/cuts-OUT.png
    .build/task075/venv/bin/python Scripts/task131/shapes.py apart NAME ...        # how far the bundles' middles are from the first one's, laid on it

**Cut by cut** (`PLANES` of them over a section): the silks where they cross the plane.
- **width / thickness**: the widest over the narrowest of the 36 widths 5 deg apart, and the ratio of the axes of the points' spread.
- **round the outside**: the length of a string pulled round the cut (its convex outline). The photos are of a tube pressed flat, so it is this they are held against.
- **the hollow**: the largest circle that finds room anywhere inside the ring of threads (`room`), its diameter in D; and **the free channel** (`through`): the largest circle that can be pushed
  straight through the whole section parallel to the axis, touching nothing.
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

one, two, fr, hd, fa, lk = base.one, base.two, base.fr, base.hd, base.fa, pk.lk
PLANES = 24
EXPORTS = {"八つ金剛組 S": ("yatsu-kongo-s-8", "task097"), "十二金剛組 S": ("juni-kongo-s-12", "task130"), "十六金剛組 S": ("juroku-kongo-s-16", "task129"), "平源氏組": ("hira-genji-16", "task097"),
           "丸源氏組": ("maru-genji-16", "task097")}


def cut(lines: list[np.ndarray], x: float) -> tuple[np.ndarray, np.ndarray]:
    """(where the lines cross the plane, (n, 2); which line each)."""
    at, who = [], []
    for f, p in enumerate(lines):
        d = p[:, 0] - x
        k = np.flatnonzero((d[:-1] < 0.0) != (d[1:] < 0.0))
        s = (d[k] / (d[k] - d[k + 1]))[:, None]
        at.append(p[k, 1:] + s * (p[k + 1, 1:] - p[k, 1:]))
        who += [f] * len(k)
    return np.concatenate(at), np.array(who)


def extents(q: np.ndarray) -> np.ndarray:
    a = np.radians(np.arange(0, 180, 5))
    v = q @ np.stack([np.cos(a), np.sin(a)])
    return v.max(axis=0) - v.min(axis=0) + 1.0


def largest(q: np.ndarray, unit: float) -> float:
    """The diameter in D of the largest circle that touches none of the silks at q and has its middle inside their outline."""
    hull = Delaunay(q[ConvexHull(q).vertices])
    lo, hi = q.min(axis=0), q.max(axis=0)
    grid = np.stack(np.meshgrid(*(np.arange(lo[k], hi[k], 0.06 * unit) for k in (0, 1))), axis=-1).reshape(-1, 2)
    grid = grid[hull.find_simplex(grid) >= 0]
    return 2.0 * (cKDTree(q).query(grid)[0].max() - 0.5) / unit


def measured(sh: fr.Shape, unit: float) -> dict:
    lines = lk.lines_of(sh, 3)
    turn = sh.psi / sh.L
    ratio, axes, room, wide, thick, round_, every = [], [], [], [], [], [], []
    for k in range(PLANES):
        x = sh.L * (1.0 + (k + 0.5) / PLANES)
        q, _ = cut(lines, x)
        e = extents(q)
        ratio.append(e.max() / e.min())
        wide.append(e.max() / unit)
        thick.append(e.min() / unit)
        ev = np.linalg.eigvalsh(np.cov(q.T))
        axes.append(math.sqrt(ev[1] / ev[0]))
        round_.append((ConvexHull(q).area + math.pi) / unit)            # in the plane `area` is the length round; silks as thick as 1
        room.append(largest(q, unit))
        c, s = math.cos(-turn * x), math.sin(-turn * x)
        every.append(q @ np.array([[c, s], [-s, c]]))
    ws = np.array([lk.width_of(sh, d) / unit for d in range(0, 180, 5)])
    return dict(ratio=np.array(ratio), axes=np.array(axes), room=np.array(room), through=largest(np.concatenate(every), unit), wide=np.array(wide), thick=np.array(thick), round=np.array(round_), ws=ws)


HEAD = ("| 解 | λ / D | Σℓ ÷ L | ねじ | 外形の幅 1番広い・狭い（D） | 切り口の 幅 ÷ 厚さ 中央値・最大 | 広がりの軸の比 中央値 | 外周（D）中央値・最小〜最大 | 1段 ÷ 外周 | 中に入る円の直径（D）中央値・最小〜最大 | まっすぐ通る円の直径（D） |\n|"
        + "---|" * 11)


def row(title: str, lam: float, sh: fr.Shape, unit: float) -> str:
    m = measured(sh, unit)
    span = lambda v: f"{np.median(v):.2f}・{v.min():.2f}〜{v.max():.2f}"  # noqa: E731
    return (f"| {title} | {lam:g} | {one.ratio(sh):.5f} | {math.degrees(sh.psi):+.2f}° | {m['ws'].max():.3f}・{m['ws'].min():.3f} | {np.median(m['ratio']):.3f}・{m['ratio'].max():.3f} | {np.median(m['axes']):.3f} | "
            f"{span(m['round'])} | {lam / np.median(m['round']):.4f} | {span(m['room'])} | {m['through']:.2f} |")


def exported(name: str, folder: str) -> tuple[fr.Shape, float, np.ndarray, dict]:
    s = base.by_path("rd097", "task097", "read.py").load(name, os.path.join(fa._SCRIPTS, folder, "export"))
    thick = float(s.head["silkDiameter"])
    return fr.from_chains([np.asarray(p, float) / thick for p in s.lines], np.asarray(s.next), float(s.turn), s.length / thick), 1.0 / thick, np.asarray(s.yarn) - 1, s.head


def _row(name: str) -> str:
    np.seterr(all="ignore")
    if name in EXPORTS:
        sh, unit, _, head = exported(*EXPORTS[name])
        return row(name + "（書き出し）", float(head["pitch"]), sh, unit)
    sh, unit, _, g = pk.load(name)
    return row(name, float(g["lam"]), sh, unit)


def table(names: list[str], prefix: str = "silks_") -> None:
    names = names or [n for n, _, g in base.every(prefix) if str(g["done"]) == "settled"] + (list(EXPORTS)[:3] if prefix == "silks_" else [])
    print(HEAD)
    with ProcessPoolExecutor(4) as pool:
        for said in pool.map(_row, names):
            print(said, flush=True)


def middles(name: str, n: int = 48) -> tuple[np.ndarray, float, str]:
    """(sections, threads, 2): where every thread's middle crosses `n` planes over one dan, about the cord's axis, D; the run's length ratio with it."""
    sh, unit, yn, g = pk.load(name)
    lines = lk.lines_of(sh, 4)
    out = np.zeros((n, hd.YARNS, 2))
    for k in range(n):
        q, who = cut(lines, sh.L * (1.0 + (k + 0.5) / n))
        for y in range(hd.YARNS):
            out[k, y] = q[yn[who] == y].mean(axis=0)
    return (out - out.mean(axis=(0, 1))) / unit, one.ratio(sh), f"{float(g['lam']):g}"


def apart(names: list[str]) -> None:
    """Every solve laid on the first one: turned about the axis, and begun at any of the eight cells round the ring (the braid is the same from each). The least root mean square distance of the threads' middles, D."""
    first, was, lam = middles(names[0])
    print(f"{names[0]}（1段 {lam} D、長さ {was:.5f}）に重ねて\n\n| 解 | 1段 / D | 長さの差 | 糸の芯のずれ（D、二乗平均） |\n|---|---|---|---|")
    for nm in names[1:]:
        q, long, l2 = middles(nm)
        least = np.inf
        for move in range(8):                                           # clockwise threads (even here) one way, the others the other: the same braid begun a cell farther round
            ren = [(y + 2 * move) % 16 for y in range(16)]
            a, b = first.reshape(-1, 2), q[:, ren].reshape(-1, 2)
            za, zb = a[:, 0] + 1j * a[:, 1], b[:, 0] + 1j * b[:, 1]
            c = np.vdot(zb, za)
            least = min(least, math.sqrt(max((np.abs(za) ** 2).mean() + (np.abs(zb) ** 2).mean() - 2.0 * abs(c) / len(za), 0.0)))
        print(f"| {nm} | {l2} | {100.0 * (long / was - 1.0):+.2f}% | {least:.3f} |")


def cuts(out: str, names: list[str], n: int = 4, px: int = 34) -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    ims = []
    for nm in names:
        sh, unit, yn, g = exported(*EXPORTS[nm]) if nm in EXPORTS else pk.load(nm)
        col = pk.COLOURINGS["each"]
        lines = lk.lines_of(sh, 3)
        w = h = 9 * px
        im = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = sh.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                near = np.abs(p[:, 0] - x0) < 1.0
                for a, b in zip(p[:-1][near[:-1]], p[1:][near[:-1]]):
                    for t in np.linspace(0.0, 1.0, 5)[:-1]:
                        q = a + t * (b - a)
                        rad = math.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                        cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(255 * v) for v in col[yn[f] % 16]))
        lam = float(g["lam"]) if "lam" in g else float(g["pitch"])
        d.text((6, 2), f"{nm}　1段 {lam:g} D　長さ {one.ratio(sh):.5f}", fill=(0, 0, 0), font=font)
        ims.append(im)
    sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 6 for i in ims)), "white")
    y = 0
    for i in ims:
        sheet.paste(i, (0, y))
        y += i.height + 6
    path = os.path.join(lk.PEEK, f"cuts-{out}.png")
    os.makedirs(lk.PEEK, exist_ok=True)
    sheet.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(sys.argv[2], sys.argv[3:]))
    elif sys.argv[1:2] == ["apart"]:
        apart(sys.argv[2:])
    elif sys.argv[1:2] == ["tubes"]:
        table([], "tubes_")
    else:
        table(sys.argv[1:])
