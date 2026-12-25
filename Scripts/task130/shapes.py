"""Task 130: how round the solves of 十二金剛組 are, how large the hollow down the middle is, how far two solves lie apart, and the three 金剛組 side by side (Task 129's `shapes.py`).

    .build/task075/venv/bin/python Scripts/task130/shapes.py [NAME ...]      # every settled silk solve of the ladders (or those), and the exported 八つ金剛組 S and 十六金剛組 S by the same rule
    .build/task075/venv/bin/python Scripts/task130/shapes.py kongo NAME ...  # 八つ・十二・十六 S in one table: these solves between the two exports
    .build/task075/venv/bin/python Scripts/task130/shapes.py cuts NAME ...   # cut square to the axis at four places of a dan, .build/task130/peek/cuts-NAME.png
    .build/task075/venv/bin/python Scripts/task130/shapes.py apart NAME ...  # how far the bundles' middles are from the first one's, laid on it

**Cut by cut** (`PLANES` of them over a section), since the section turns as it goes: the silks where they cross the plane.
- **width / thickness**: the widest over the narrowest of the 36 widths 5 deg apart (the silks' middles' extent and a silk), and by the axes of the points' spread. Seen from the side the cord shows
  the widest of all its cuts, so the outline's own widest over narrowest is written too.
- **the hollow**: round the axis, up to the nearest silk's surface (`axis`), and the largest circle that finds room within half a D of the axis (`room`), as diameters in D.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import minimize
from scipy.spatial import cKDTree

import base
import peek as pk

one, two, fr, hd, fa, lk = base.one, base.two, base.fr, base.hd, base.fa, pk.lk
PLANES = 24
EXPORTS = {"八つ金剛組 S": ("yatsu-kongo-s-8", "task097"), "十六金剛組 S": ("juroku-kongo-s-16", "task129")}


def cut(lines: list[np.ndarray], x: float) -> tuple[np.ndarray, np.ndarray]:
    """(where the lines cross the plane, (n, 2); which line each)."""
    at, who = [], []
    for f, p in enumerate(lines):
        d = p[:, 0] - x
        for k in np.flatnonzero((d[:-1] < 0.0) != (d[1:] < 0.0)):
            s = d[k] / (d[k] - d[k + 1])
            at.append(p[k, 1:] + s * (p[k + 1, 1:] - p[k, 1:]))
            who.append(f)
    return np.array(at), np.array(who)


def extents(q: np.ndarray) -> np.ndarray:
    a = np.radians(np.arange(0, 180, 5))
    v = q @ np.stack([np.cos(a), np.sin(a)])
    return v.max(axis=0) - v.min(axis=0) + 1.0


def measured(sh: fr.Shape, unit: float) -> dict:
    lines = pk.lk.lines_of(sh, 3)
    ratio, axes, hole, room, wide = [], [], [], [], []
    grid = np.stack(np.meshgrid(np.linspace(-0.5, 0.5, 21), np.linspace(-0.5, 0.5, 21)), axis=-1).reshape(-1, 2) * unit
    for k in range(PLANES):
        q, _ = cut(lines, sh.L * (1.0 + (k + 0.5) / PLANES))
        e = extents(q)
        ratio.append(e.max() / e.min())
        wide.append(e.mean() / unit)
        ev = np.linalg.eigvalsh(np.cov(q.T))
        axes.append(math.sqrt(ev[1] / ev[0]))
        t = cKDTree(q)
        hole.append(2.0 * (t.query([0.0, 0.0])[0] - 0.5) / unit)
        room.append(2.0 * (t.query(grid)[0].max() - 0.5) / unit)
    ws = np.array([lk.width_of(sh, d) / unit for d in range(0, 180, 15)])
    return dict(ratio=np.array(ratio), axes=np.array(axes), hole=np.array(hole), room=np.array(room), cut=float(np.mean(wide)), ws=ws)


HEAD = ("| 解 | λ / D | 外形の幅（D、平均） | 外形 1番広い ÷ 狭い | 切り口の 幅 ÷ 厚さ 中央値・最大 | 切り口の広がりの軸の比 中央値・最大 | 軸のまわりの空き（直径、D）中央値・最小〜最大 | 芯のそばに入る円（直径、D）中央値・最小〜最大 |\n"
        "|---|---|---|---|---|---|---|---|")


def row(title: str, lam: float, sh: fr.Shape, unit: float) -> tuple[str, float]:
    m = measured(sh, unit)
    med = lambda v: f"{np.median(v):.3f}・{v.max():.3f}"  # noqa: E731
    span = lambda v: f"{np.median(v):.2f}・{v.min():.2f}〜{v.max():.2f}"  # noqa: E731
    return (f"| {title} | {lam:g} | {m['ws'].mean():.3f} | {m['ws'].max() / m['ws'].min():.3f} | {med(m['ratio'])} | {med(m['axes'])} | {span(m['hole'])} | {span(m['room'])} |", float(m["ws"].mean()))


def exported(name: str, folder: str) -> tuple[fr.Shape, float, np.ndarray, dict] | None:
    where = os.path.join(fa._SCRIPTS, folder, "export")
    if not os.path.exists(os.path.join(where, name + ".json")):
        return None
    s125 = base.by_path("rd097", "task097", "read.py").load(name, where)
    thick = float(s125.head["silkDiameter"])
    yarn = np.asarray(s125.yarn) - 1
    return fr.from_chains([np.asarray(p, float) / thick for p in s125.lines], np.asarray(s125.next), float(s125.turn), s125.length / thick), 1.0 / thick, yarn, s125.head


def load(name: str) -> tuple[fr.Shape, float, np.ndarray, dict]:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    return sh, float(g["unit"]), pk.yarns(sh, g), g


def table(names: list[str]) -> None:
    import read_photos as rp
    print(HEAD)
    got = {}
    for nm in names or [n for n, _, _ in rp.ladders()]:
        sh, unit, _, g = load(nm)
        said, got[nm] = row(nm, float(g["lam"]), sh, unit)
        print(said, flush=True)
    thin = None
    for title, (name, folder) in EXPORTS.items():
        e = exported(name, folder)
        if e is None:
            continue
        said, w = row(title + "（書き出し）", float(e[3]["pitch"]), e[0], e[1])
        print(said, flush=True)
        thin = thin or w
    print("\n八つ金剛組 S（書き出し）の何倍の太さか: " + "、".join(f"{nm} {w / thin:.3f}" for nm, w in got.items()))


def _kongo(job: tuple[str, str, int]) -> tuple[float, str]:
    """One row but for its share of the first's width: (the width, the row with a hole for that share)."""
    np.seterr(all="ignore")
    import read_photos as rp
    title, name, k = job
    if name in EXPORTS:
        sh, unit, yn, _ = exported(*EXPORTS[name])
        dan = sh.L / unit / (4 if k == 4 else 1)                        # 八つ金剛's section is two cycles of two dan
    else:
        sh, unit, yn, g = load(name)
        dan = float(g["lam"])
    m = measured(sh, unit)
    w = float(m["ws"].mean())
    span = lambda v: f"{np.median(v):.2f}（{v.min():.2f}〜{v.max():.2f}）"  # noqa: E731
    return w, (f"| {title} | {dan:g}（{k} 本） | {dan / k:.3f} | {math.degrees(sh.psi) * dan * unit / sh.L:+.2f}° | {w:.3f} | %.3f | {w / math.sqrt(2 * k):.3f} | {rp.lean_of(sh, unit, yn)} | "
               f"{np.median(m['ratio']):.3f}・{m['ratio'].max():.3f} | {span(m['hole'])} | {span(m['room'])} |")


def kongo(names: list[str]) -> None:
    """The three side by side. A dan is the book's in each: four, six, eight threads carried."""
    jobs = [("八つ金剛組 S（書き出し）", "八つ金剛組 S", 4), *((f"十二金剛組 S（{nm}）", nm, 6) for nm in names), ("十六金剛組 S（書き出し）", "十六金剛組 S", 8)]
    print("| 組み | 1段 / D（運ぶ糸） | 運ぶ糸1本あたり / D | 1段のねじ | 外形の幅 / D | 八つ金剛の何倍 | 幅 ÷ 糸の本数の平方根 | 帯の傾き（ぼかし 3 つ） | 切り口の 幅 ÷ 厚さ 中央値・最大 | 軸のまわりの空き / D | 芯のそばに入る円 / D |\n|" + "---|" * 11)
    with ProcessPoolExecutor(4) as pool:
        thin = None
        for w, said in pool.map(_kongo, jobs):
            thin = thin or w
            print(said % (w / thin), flush=True)


def cuts(names: list[str], n: int = 4, px: int = 60) -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    rows = [(f"{nm}、λ {float(g['lam']):g} D", sh, unit, yn, pk.COLOURINGS["each"]) for nm, (sh, unit, yn, g) in ((nm, load(nm)) for nm in names)]
    e = exported(*EXPORTS["八つ金剛組 S"])
    rows.append((f"八つ金剛組 S（書き出し）{e[3]['pitch']:g} D", e[0], e[1], e[2], pk.COLOURINGS["each"][:8]))
    ims = []
    for title, s, unit, yn, col in rows:
        lines = lk.lines_of(s, 3)
        w = h = 6 * px
        im = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = s.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                for q in p[np.abs(p[:, 0] - x0) < 0.5]:
                    rad = math.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(255 * v) for v in col[yn[f]]))
        d.text((6, 2), f"{title} の切り口（区間の 1/{n} ごと、天の側から見て北が右）", fill=(0, 0, 0), font=font)
        ims.append(im)
    out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 6 for i in ims)), "white")
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height + 6
    path = os.path.join(lk.PEEK, f"cuts-{names[0]}.png")
    out.save(path)
    return path


def middles(name: str, a: int = 60, home: int = 4) -> tuple[list[np.ndarray], float, float, int]:
    """Every bundle's middle followed over the four dans to where its thread is home, `a` points a dan (D), the cord's own turn taken out along the way; a dan's length; its turn (deg); the
    dans in the solve's section."""
    sh, unit, yn, g = load(name)
    dans = max(1, round(sh.L / unit / float(g["lam"])))
    turn = sh.psi / (sh.L / unit)                                       # rad a D
    out = []
    for y in range(hd.YARNS):
        silks = []
        for f in np.flatnonzero(yn == y):
            q = np.asarray(sh.followed(int(f), home // dans)) / unit
            t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            silks.append(np.stack([np.interp(np.linspace(0.0, t[-1], home * a + 1), t, q[:, c]) for c in range(3)], axis=1))
        m = np.mean(silks, axis=0)
        c, s = np.cos(-turn * m[:, 0]), np.sin(-turn * m[:, 0])
        out.append(np.stack([m[:, 0], c * m[:, 1] - s * m[:, 2], s * m[:, 1] + c * m[:, 2]], axis=1))
    return out, sh.L / unit / dans, math.degrees(sh.psi) / dans, dans


def apart(names: list[str]) -> None:
    """The middles of each solve against the first's, turned about the axis and slid along it to lie closest: point to the nearest of the same bundle's line."""
    ref, lam, turn, _ = middles(names[0])
    fine = [np.stack([np.interp(np.linspace(0, len(c) - 1, 12 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1) for c in ref]
    trees = [cKDTree(np.concatenate([c - [4 * lam, 0, 0], c, c + [4 * lam, 0, 0]])) for c in fine]
    print(f"{names[0]}（1段のねじ {turn:+.2f}°）に重ねた束の芯のずれ（D。どちらも紐のねじを戻してから）\n\n| 解 | 1段のねじ | 二乗平均 | 95% | 最大 | 重ねるのに回した角・ずらした長さ |\n|---|---|---|---|---|---|")
    for nm in names[1:]:
        cores, its, psi, _ = middles(nm)
        cores = [c * [lam / its, 1.0, 1.0] for c in cores]

        def off(v: np.ndarray) -> np.ndarray:
            c, s = np.cos(v[1]), np.sin(v[1])
            return np.concatenate([t.query(q @ np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]]) + [v[0], 0, 0])[0] for t, q in zip(trees, cores)])
        best = min((minimize(lambda v: float(np.mean(off(v) ** 2)), np.array([x, 0.0]), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-7, initial_simplex=[[x, 0], [x + 0.1, 0], [x, 0.05]]))
                    for x in (-0.3, 0.0, 0.3)), key=lambda r: r.fun)
        d = off(best.x)
        print(f"| {nm} | {psi:+.2f}° | {math.sqrt(np.mean(d ** 2)):.3f} | {np.quantile(d, 0.95):.3f} | {d.max():.3f} | {math.degrees(best.x[1]):+.2f}°・{best.x[0]:+.3f} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(sys.argv[2:]))
    elif sys.argv[1:2] == ["kongo"]:
        kongo(sys.argv[2:])
    elif sys.argv[1:2] == ["apart"]:
        apart(sys.argv[2:])
    else:
        table(sys.argv[1:])
