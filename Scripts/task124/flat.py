"""Task 124: how flat 八つ瀬組 is in the books' photos.

    .build/task075/venv/bin/python Scripts/task124/flat.py       # the tables; the edges laid over the photo in .build/task124/peek/flat-edges.png

**The textbook p.67's two small photos** (「配色を変えてみると」, 600 dpi) show the same cord lying on its broad face and standing on its edge: where it is widest and where it is
narrowest in one photo. A piece of the cord (`PIECES`) is a box of the photo in which the cord runs from left to right (turned a quarter where it runs up): in every column the first and
the last pixel that is yarn; each edge a parabola through the columns, twice as many times the median distance as `straight` of Task 123 throws away; the distance square to the middle
line. The yarn is told from the ground by its colour (max - min) at three limits, since the edge is where the answer turns; the pale yarn has hardly any, so the edges are read where the
coloured yarn makes them (the outermost quarter of the pixels of each window of `WINDOW` columns). That is done for the magenta cord alone: half the edge of the green one is of the pale
yarn, which this cannot tell from the ground, so its edges are **points taken by eye** from the photo four and five times enlarged (`BY_HAND`; good to 2 or 3 px).

**The recipe book's p.5** shows the broad face only, but beside 角八つ組 of the same yarn (1/8, 8 玉) at the same scale: its width in 角八つ組's, times 角八つ組's as solved (Task 101),
is the width in D; `read_photos.py` puts the solves' widths beside it.
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

import base

PHOTOS = os.path.join(base.one.BUILD, "photo")
PEEK = os.path.join(base.one.BUILD, "peek")
PAGE = "t-001.jpg"                      # p.67, 4239 x 5436
CORNERS = {"左（緑と生成り）": (300, 4250), "右（マゼンタ、20 と 21 が生成り）": (2280, 4250)}      # the cut-outs' upper left
SIZE = 830
LIMITS = (40, 55, 70)                   # max - min of a pixel that is yarn (the ground's is under 25, its shadow's under 35)
WINDOW = 24
# (photo, name, broad or edge, the box x0 y0 x1 y1 in the cut-out, turned a quarter)
RIGHT, LEFT = "右（マゼンタ、20 と 21 が生成り）", "左（緑と生成り）"
PIECES = (("左下の裾", "広い面", (40, 480, 280, 760), False), ("右の裾", "縁", (440, 480, 750, 700), False), ("輪の左", "縁", (190, 230, 320, 440), True))      # of RIGHT
# of LEFT: two points on the one edge, two on the other, the cord's direction between them (px of the cut-out)
BY_HAND = (("真ん中", "広い面", ((390, 443), (480, 393)), ((380, 525), (520, 465))),
           ("左の輪の左", "縁", ((142, 410), (150, 460)), ((172, 410), (180, 445))), ("左の輪の右", "縁", ((342, 400), (344, 430)), ((376, 400), (378, 430))),
           ("右の輪の上", "縁", ((470, 143), (490, 136)), ((470, 176), (490, 169))), ("右の輪の左", "縁", ((414, 235), (420, 265)), ((446, 235), (450, 260))))


def edges(on: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(the columns, the top edge's and the bottom edge's parabola there, px)."""
    xs = np.arange(on.shape[1])
    has = on.any(axis=0)
    top = np.where(has, on.argmax(axis=0), on.shape[0]).astype(float)
    bot = np.where(has, on.shape[0] - on[::-1].argmax(axis=0), 0).astype(float)
    k = max(1, len(xs) // WINDOW)
    parts = np.array_split(xs, k)
    x = np.array([p.mean() for p in parts])
    t = np.array([np.percentile(top[p], 25) for p in parts])
    b = np.array([np.percentile(bot[p], 75) for p in parts])
    return xs, np.polyval(np.polyfit(x, t, min(2, k - 1)), xs), np.polyval(np.polyfit(x, b, min(2, k - 1)), xs)


def width(rgb: np.ndarray, limit: float) -> tuple[float, tuple]:
    s = np.stack([nd.gaussian_filter(rgb[..., c], 1.5) for c in range(3)], axis=-1)
    on = nd.binary_opening(s.max(axis=-1) - s.min(axis=-1) > limit, iterations=2)
    lab, n = nd.label(nd.binary_closing(on, iterations=4))
    on = lab == 1 + int(np.argmax(nd.sum(on, lab, range(1, n + 1))))
    xs, t, b = edges(on)
    slope = np.gradient(0.5 * (t + b))
    return float(np.median((b - t) / np.sqrt(1 + slope ** 2))), (xs, t, b)


def between(one_edge: tuple, other: tuple) -> float:
    """The distance of two edges, a point pair each: from the middle of the one to the line of the other, both ways, the mean."""
    e, f = np.array(one_edge, float), np.array(other, float)

    def far(p: np.ndarray, q: np.ndarray) -> float:
        d = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
        v = p.mean(axis=0) - q[0]
        return abs(float(v[0] * d[1] - v[1] * d[0]))
    return 0.5 * (far(e, f) + far(f, e))


def main() -> None:
    page = Image.open(os.path.join(PHOTOS, PAGE)).convert("RGB")
    cuts = {k: page.crop((x, y, x + SIZE, y + SIZE)) for k, (x, y) in CORNERS.items()}
    a = np.asarray(cuts[RIGHT]).astype(float)
    pen = ImageDraw.Draw(cuts[RIGHT])
    print("| 写真（教科書 p.67） | 所 | 見えている面 | 幅（px） |\n|---|---|---|---|")
    wide, thin = {RIGHT: [], LEFT: []}, {RIGHT: [], LEFT: []}
    for name, side, (x0, y0, x1, y1), quarter in PIECES:
        part = a[y0:y1, x0:x1]
        part = part.transpose(1, 0, 2) if quarter else part
        ws = []
        for limit in LIMITS:
            w, (xs, t, b) = width(part, limit)
            ws.append(w)
            if limit == LIMITS[1]:
                for e in (t, b):
                    pen.line([(x0 + float(v), y0 + float(u)) if quarter else (x0 + float(u), y0 + float(v)) for u, v in zip(xs, e)], fill=(0, 0, 255), width=3)
        (wide if side == "広い面" else thin)[RIGHT].append(np.array(ws))
        print(f"| {RIGHT} | {name} | {side} | " + "・".join(f"{w:.0f}" for w in ws) + f"（境 {'・'.join(map(str, LIMITS))}） |")
    pen = ImageDraw.Draw(cuts[LEFT])
    for name, side, e, f in BY_HAND:
        w = between(e, f)
        (wide if side == "広い面" else thin)[LEFT].append(np.array([w]))
        for q in (e, f):
            pen.line([tuple(map(float, p)) for p in q], fill=(0, 0, 255), width=3)
        print(f"| {LEFT} | {name} | {side} | {w:.0f}（目で拾った点） |")
    print()
    for k in (LEFT, RIGHT):
        w = np.mean(wide[k], axis=0)
        print(f"{k}: 広い面 ÷ 縁 = " + " / ".join("・".join(f"{v:.2f}" for v in w / t) for t in thin[k]) + f"、縁の平均で {float((w / np.mean(thin[k], axis=0)).mean()):.2f}")
    out = Image.new("RGB", (2 * SIZE, SIZE))
    for k, c in enumerate((LEFT, RIGHT)):
        out.paste(cuts[c], (SIZE * k, 0))
    os.makedirs(PEEK, exist_ok=True)
    out.save(os.path.join(PEEK, "flat-edges.png"))


if __name__ == "__main__":
    main()
