"""Task 125: how flat and how oblong the solves of 唐八つ組 are, beside 八つ瀬組's and 江戸八つ組's at the same lambda and the other braids as exported.

    .build/task075/venv/bin/python Scripts/task125/shapes.py                 # the tables (KARA_ORDER=swap: of the dan with figure 4 before figure 3)
    .build/task075/venv/bin/python Scripts/task125/shapes.py of NAME ...     # these solves, as the last table
    .build/task075/venv/bin/python Scripts/task125/shapes.py waves NAME ...  # Task 123's measures: the outline's waves, the two helices
    .build/task075/venv/bin/python Scripts/task125/shapes.py cuts LAM        # the three braids cut square to the axis and drawn, .build/task125/peek/three-LAM.png

Width and thickness are Task 124's (`across`), the same for every braid here.

**Oblong or oval** (`corners`), on the outline r(theta) of Task 101's cuts, two ways: **how much of its box the section fills**, the outline wrapped (its convex hull, the grooves between
the silks covered) over the least box round it, whichever way that box lies: a rectangle or a square 1, an ellipse or a circle 0.785, a rectangle twice as long as wide with half-round ends
0.893; and **the four-fold wave along the width**, less an ellipse's of the same width and thickness (below 0 is more to the corners than an ellipse). The four-fold wave alone does not
say it here: a flat ellipse has one too, highest at the ends of its axes, where a rectangle's is lowest.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull

import base
import peek as pk
import read_photos as pc

s124 = base.hd._by_path("shapes124", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task124", "shapes.py"))      # reads this folder's `base`, `peek`, `read_photos`
one, fr, lk, sq, s123, across, exported = base.one, base.fr, pk.lk, s124.sq, s124.s123, s124.across, s124.exported
EXPORTS = {"八つ瀬組（124）": ("yatsuse-8", "task124"), **s124.EXPORTS}
HEAD = "| 書き出してある組み | λ / D | 幅・厚さ（D） | 幅 ÷ 厚さ | 箱を埋める割合 | 4倍の波 − 楕円の波 | 4倍の波: 平均の外形 / 切り口ごと |\n|---|---|---|---|---|---|---|"
BRAIDS = (("唐八つ", one.RUNS), ("八つ瀬", base.YATSUSE_RUNS), ("江戸八つ", base.EDO_RUNS))


def filled(p: np.ndarray) -> float:
    """The area of the hull of points (n, 2) over that of the least box round it (one side of which lies along a side of the hull)."""
    hull = ConvexHull(p)
    q = p[hull.vertices]
    e = np.roll(q, -1, axis=0) - q
    u = e / np.linalg.norm(e, axis=1)[:, None]
    box = np.ptp(q @ u.T, axis=0) * np.ptp(q @ np.stack([-u[:, 1], u[:, 0]]), axis=0)
    return float(hull.volume / box.min())


def corners(sh: fr.Shape, unit: float, yarn_of: np.ndarray, cuts: int = 24) -> tuple[float, float, float, float]:
    """(width, thickness, D; the share of its box the wrapped outline fills, the median of the cuts; the four-fold wave along the width less the ellipse's)."""
    w, t, deg = across(sh, unit, yarn_of, cuts)
    s = sq.Section(sh, unit, yarn_of, cuts=cuts)
    a = np.radians(deg)
    fill, extra = [], []
    for r in s.r:
        x, y = r * np.cos(sq.THETA - a), r * np.sin(sq.THETA - a)
        fill.append(filled(np.stack([x, y], axis=1)))
        bx, by, th = np.ptp(x), np.ptp(y), sq.THETA
        ell = 1.0 / np.sqrt((np.cos(th) / bx) ** 2 + (np.sin(th) / by) ** 2)
        extra.append((sq.wave(r, 4) * np.exp(4j * a)).real - sq.wave(ell, 4).real)
    return w, t, float(np.median(fill)), float(np.median(extra))


def said(sh: fr.Shape, unit: float, yarn_of: np.ndarray) -> str:
    w, t, fill, extra = corners(sh, unit, yarn_of)
    s = sq.Section(sh, unit, yarn_of, cuts=24)
    return f"{w:.2f}・{t:.2f} | {w / t:.2f} | {fill:.3f} | {extra:+.4f} | {abs(sq.wave(s.mean, 4)):.4f} / {float(np.median(np.abs(sq.wave(s.r, 4)))):.4f}"


def solved(names: list[str]) -> None:
    print(HEAD.replace("書き出してある組み", "解"))
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        print(f"| {nm} | {float(g['lam']):g} | " + said(sh, float(g["unit"]), np.asarray(g["yarn_of"])) + " |", flush=True)


def table() -> None:
    print("| λ / D | " + " | ".join(f"{t} Σℓ ÷（80 L） | 幅・厚さ（D） | 幅 ÷ 厚さ | 箱を埋める割合" for t, _ in BRAIDS) + " |\n|" + "---|" * (1 + 4 * len(BRAIDS)))
    for nm, lam, way in pc.ladders():
        if way != "least":
            continue
        cells = [f"{lam:g}"]
        for _, runs in BRAIDS:
            path = os.path.join(runs, nm + ".npz")
            if not os.path.exists(path):
                cells += ["—"] * 4
                continue
            sh, g = fr.load(path)
            w, t, fill, _ = corners(sh, float(g["unit"]), np.asarray(g["yarn_of"]))
            cells += [f"{one.ratio(sh):.5f}", f"{w:.2f}・{t:.2f}", f"{w / t:.2f}", f"{fill:.3f}"]
        print("| " + " | ".join(cells) + " |", flush=True)
    print("\n長方形 1、楕円 0.785。4倍の波は、同じ幅と厚さの楕円の波を引いた残り（負なら楕円より角が出ている）。\n")
    print(HEAD)
    for title, (name, folder) in EXPORTS.items():
        sh, unit, yn, head = exported(name, folder)
        print(f"| {title} | {head['pitch']:g} | " + said(sh, unit, yn) + " |", flush=True)


def cuts(lam: float, n: int = 4, px: int = 56) -> str:
    col = [tuple(int(255 * v) for v in c) for c in pk.COLOURINGS["figure"]]
    font = ImageFont.truetype(lk.d97.FONT, 20)
    rows = []
    for title, runs in BRAIDS:
        path = next((p for p in (os.path.join(runs, f"silks_least_zero_lam{v:g}.npz") for v in (lam, round(lam * 4) / 4)) if os.path.exists(p)), None)
        if path is None:
            continue
        sh, g = fr.load(path)
        unit, yn, deg = float(g["unit"]), np.asarray(g["yarn_of"]), pk.broad(sh)
        lines = [lk.d97.seen(p, deg) for p in lk.lines_of(sh, 3)]      # the broad face up
        w, h = 6 * px, 4 * px
        row = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(row)
        for k in range(n):
            x0 = sh.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                for q in p[np.abs(p[:, 0] - x0) < 0.5]:
                    rad = np.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col[yn[f]])
        d.text((6, 2), f"{title}、{float(g['lam']):g} D の切り口（1/{n} 段ごと）", fill=(0, 0, 0), font=font)
        wide = 200.0 * lk.width_of(sh, deg) / unit / 5.0
        im = Image.fromarray(lk.drawn(sh, yn, "figure", deg, unit, wide, 10).astype(np.uint8))
        rows += [row, im.crop((0, 0, min(im.width, row.width), im.height))]
    out = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 6 for r in rows)), "white")
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 6
    path = os.path.join(pc.PEEK, f"three-{lam:g}.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(float(sys.argv[2])))
    elif sys.argv[1:2] == ["of"]:
        solved(sys.argv[2:])
    elif sys.argv[1:2] == ["waves"]:
        s123.ours(sys.argv[2:])
    else:
        table()
