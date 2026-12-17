"""Task 114: the textbook's photos of ねじり三角組 read (p.106's heading, p.107's two), and the same reading for pictures of the solves (`picture.py`).

    .build/task075/venv/bin/python Scripts/task114/photo.py            # the photos, whole and by halves
    .build/task075/venv/bin/python Scripts/task114/photo.py known      # drawn cords whose turn, lean and width are known

The photos (outside git; `pdfimages -j -f 106 -l 107` of the textbook, 600 dpi): p.106's heading has the braid lying, about 140 px wide, 臙脂 threes and 薄桃 pairs, the
tassel at the right. p.107's two lie in loops; only their straight stretches are read (`SHOTS`, two of each, cut out along a line turned to lie). p.107's left: 薄桃・藤・臙脂 threes,
salmon pairs (the pale signal); its right: 山吹 threes, 黄緑 and 青 pairs (`groove`: (G + B) / 2 - R, the blue and the green against the 山吹).

**Read** (a cord lying, its length along the columns):
1. `outline`: the cord's two edges at every column, by how coloured or how dark it is against the white page (Task 103's textbook step: max - min > 50 or mean < 170),
   each fitted with a parabola (its slow bend); the rows between them resampled to ROWS across the width. **The width** is the median of the edges' distance.
2. **The grooves' stripes**: the signal (`signal`: how pale the 薄桃 is against the 臙脂, G / R, whatever the light) in the middle band (0.44 of the width: Task 031's, where the
   cylinder is not foreshortened much). The plane wave that is strongest in it (`stripes`): its period along the cord and its lean. **The lean** is from the line across the
   cord, the cord stood up, + for ＼ (`docs/measurement-procedures.md`); lying, a ＼ there is a ／. **A whole turn** of the triangle is three periods (the three grooves are of one
   colour) for p.106; for the others, as many periods as `turns` says.
3. **The width's wave** (`girth`): a triangle seen from the side is widest and narrowest by turns, six times a turn (a sixth of a turn is its period). The widths at the
   wave's tops and bottoms: their medians, greatest over least.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one  # noqa: E402

PHOTOS = os.path.join(one.BUILD, "photo")
ROWS = 61
BAND = 0.22                             # half the middle band, widths


@dataclass(frozen=True)
class Shot:
    """A straight stretch: the line along its middle from `start` to `end` (the page's pixels), `height` px across; cut out turned to lie along the line."""
    title: str
    file: str
    start: tuple[int, int]
    end: tuple[int, int]
    height: int
    turns: int                          # periods of the signal a whole turn of the triangle
    kind: str                           # the signal: "pale" (G / R) or "groove" (blue and green against 山吹)


SHOTS = {
    "p106": Shot("教科書 p.106 見出し", "t-000.jpg", (380, 835), (2820, 835), 302, 3, "pale"),
    "p107L1": Shot("教科書 p.107 左・上の区間", "t-001.jpg", (521, 4145), (814, 4377), 170, 3, "pale"),
    "p107L2": Shot("教科書 p.107 左・右の区間", "t-001.jpg", (980, 4541), (1220, 4729), 170, 3, "pale"),
    "p107R1": Shot("教科書 p.107 右・左の区間", "t-001.jpg", (2244, 4836), (2600, 4724), 150, 3, "groove"),
    "p107R2": Shot("教科書 p.107 右・右の区間", "t-001.jpg", (2821, 4677), (3140, 4650), 150, 3, "groove"),
}


def mask(rgb: np.ndarray, edge: float = 50.0, dark: float = 170.0) -> np.ndarray:
    q = np.stack([nd.gaussian_filter(rgb[..., k], 1.0) for k in range(3)], axis=-1)
    on = nd.binary_opening(nd.binary_closing((q.max(axis=-1) - q.min(axis=-1) > edge) | (q.mean(axis=-1) < dark), iterations=3), iterations=2)
    lab, n = nd.label(on)
    return nd.binary_fill_holes(lab == 1 + int(np.argmax(nd.sum(on, lab, range(1, n + 1)))))


@dataclass
class Lying:
    rgb: np.ndarray                     # (ROWS, X, 3): the band between the edges, the top row first
    width: np.ndarray                   # (X,) px, each column's own
    top: np.ndarray                     # (X,) the fitted edges, px
    bottom: np.ndarray

    @property
    def wide(self) -> float:
        return float(np.median(self.width))


def outline(rgb: np.ndarray, on: np.ndarray, margin: float = 0.0) -> Lying:
    """rgb (rows, columns, 3), the cord lying along the columns."""
    xs = np.arange(rgb.shape[1])
    have = on.any(axis=0)
    t = np.where(have, on.argmax(axis=0), np.nan).astype(float)
    b = np.where(have, on.shape[0] - on[::-1].argmax(axis=0), np.nan).astype(float)
    ok = have & np.isfinite(t)
    fits = []
    for e in (t, b):
        keep = ok.copy()
        for _ in range(8):
            r = e - np.polyval(np.polyfit(xs[keep], e[keep], 2), xs)
            keep = ok & (np.abs(r - np.nanmedian(r[keep])) < max(2.0, 3.0 * 1.4826 * np.nanmedian(np.abs(r[keep] - np.nanmedian(r[keep])))))
        fits.append(np.polyval(np.polyfit(xs[keep], e[keep], 2), xs))
    ft, fb = fits
    v = -margin + (np.arange(ROWS) + 0.5) / ROWS * (1.0 + 2.0 * margin)
    rows = ft[None] + v[:, None] * (fb - ft)[None]
    band = np.stack([nd.map_coordinates(rgb[..., c], [rows, np.repeat(xs[None], ROWS, axis=0)], order=1, mode="nearest") for c in range(3)], axis=-1)
    width = np.where(ok, b - t, np.nan)
    width = np.interp(xs, xs[ok], nd.median_filter(width[ok], 5))
    return Lying(band, width, ft, fb)


def signal(rgb: np.ndarray, kind: str) -> np.ndarray:
    if kind == "pale":
        return rgb[..., 1] / np.maximum(rgb[..., 0], 8.0)
    return ((rgb[..., 1] + rgb[..., 2]) / 2 - rgb[..., 0]) / np.maximum(rgb.mean(axis=-1), 8.0)


@dataclass
class Read:
    wide: float                         # px
    period: float                       # px along the cord, the stripes' (one groove to the next of its colour)
    lean: float                         # deg from the line across, the cord stood up, + for ＼
    strength: float                     # the wave's power over the signal's (0 .. 1)
    turns: int
    girth: tuple[float, float, float]   # the width's wave: its period px, the medians of its tops and of its bottoms px

    @property
    def turn(self) -> float:
        """A whole turn of the triangle over the width."""
        return self.turns * self.period / self.wide

    @property
    def flat(self) -> float:
        return self.girth[1] / self.girth[2]


def stripes(s: np.ndarray, wide: float, lo: float, hi: float) -> tuple[float, float, float]:
    """(the period along the cord px, the lean (deg, + for ＼ stood up), the power share): the plane wave strongest in s (rows across the band, columns along it)."""
    v = ((np.arange(s.shape[0]) + 0.5) / s.shape[0] - 0.5) * 2 * BAND * wide      # px across, down the picture
    s = s - nd.uniform_filter1d(s, int(hi) | 1, axis=1, mode="nearest")
    total = float((s ** 2).sum())
    u = np.arange(s.shape[1])
    win = np.hanning(len(u))[None]

    def power(p: float, slope: float) -> float:
        """slope: px along the cord a px down: the stripes are u - slope v = const."""
        ph = np.exp(-2j * math.pi * (u[None] - slope * v[:, None]) / p)
        return float(abs((s * win * ph).sum()) ** 2)
    grid = [(power(p, m), p, m) for p in np.linspace(lo, hi, 50) for m in np.tan(np.radians(np.arange(-85.0, 86.0, 5.0)))]
    _, p, m = max(grid)
    p, m = minimize(lambda q: -power(q[0], q[1]), [p, m], method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-3)).x
    ph = np.exp(-2j * math.pi * (u[None] - m * v[:, None]) / p)
    share = float(2 * abs((s * ph).mean()) ** 2 / max(total / s.size, 1e-12))
    return float(p), -math.degrees(math.atan(m)), share


def girth(width: np.ndarray, period: float) -> tuple[float, float, float]:
    """(the period of the width's wave px, the median of its tops, of its bottoms): the cosine (and its second wave) fitted near `period`."""
    s = np.arange(len(width))

    def left(p: float) -> tuple[float, np.ndarray]:
        m = np.column_stack([np.ones(len(s))] + [f(2 * math.pi * k * s / p) for k in (1, 2) for f in (np.cos, np.sin)])
        c, *_ = np.linalg.lstsq(m, width, rcond=None)
        return float(((m @ c - width) ** 2).sum()), c
    ps = np.linspace(0.7 * period, 1.3 * period, 61)
    p = float(ps[int(np.argmin([left(q)[0] for q in ps]))])
    p = float(minimize(lambda q: left(float(q[0]))[0], [p], method="Nelder-Mead", options=dict(xatol=1e-2)).x[0])
    c = left(p)[1]
    at = (math.atan2(c[2], c[1]) / (2 * math.pi) * p) % p
    tops, lows = [], []
    for k in range(int(len(s) / p) + 2):
        for centre, out, f in ((at + k * p, tops, np.max), (at + (k + 0.5) * p, lows, np.min)):
            near = np.abs(s - centre) < 0.2 * p
            if centre - 0.1 * p >= 0 and centre + 0.1 * p <= s[-1] and near.any():
                out.append(float(f(width[near])))
    return p, float(np.median(tops)), float(np.median(lows))


def read(ly: Lying, kind: str, turns: int, lo: float = 0.3, hi: float = 4.0) -> Read:
    """lo, hi: the stripes' period looked for, in widths."""
    w = ly.wide
    mid = slice(int(round((0.5 - BAND) * ROWS)), int(round((0.5 + BAND) * ROWS)))
    p, lean, share = stripes(signal(ly.rgb[mid], kind), w, lo * w, hi * w)
    g = girth(ly.width, turns * p / 6.0)
    return Read(w, p, lean, share, turns, g)


def shot(which: str) -> Lying:
    rgb = np.asarray(cutout(which)).astype(float)
    return outline(rgb, mask(rgb))


def cutout(which: str) -> Image.Image:
    """The stretch cut out along its line, turned to lie."""
    s = SHOTS[which]
    (x0, y0), (x1, y1) = s.start, s.end
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    length = int(round(math.hypot(x1 - x0, y1 - y0)))
    turn = math.degrees(math.atan2(y1 - y0, x1 - x0))
    r = int(math.hypot(length, s.height) / 2) + 4
    im = Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop((cx - r, cy - r, cx + r, cy + r))
    if turn:
        im = im.rotate(turn, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    return im.crop((r - length // 2, r - s.height // 2, r - length // 2 + length, r - s.height // 2 + s.height))


HEADER = "紐の幅（px） | 縞の周期（px） | 溝の傾き（立てて、＼ が正） | 縞の強さ | 1 回転 ÷ 幅 | 幅の波の周期 ÷ 1 回転 | 見かけの幅 最大 ÷ 最小"


def row(r: Read) -> str:
    return (f"{r.wide:.1f} | {r.period:.1f} | {r.lean:+.1f}° | {r.strength:.2f} | {r.turn:.2f} | {r.girth[0] / (r.turns * r.period):.3f} | {r.flat:.3f}（{r.girth[1]:.1f}・{r.girth[2]:.1f}） |")


def known() -> None:
    """Cords drawn from the numbers: lying, a triangle turning along them (its width seen from the side waving six times a turn), its three grooves pale stripes."""
    print("| 描いた紐（答え） | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
    for lead, lean_r, flat, right in ((3.0, 1.0, 1.10, True), (5.5, 1.0, 1.05, True), (2.2, 0.8, 1.15, False)):
        wide, n = 140.0, 2600
        rows = int(wide * 1.6)
        img = np.full((rows, n, 3), 250.0)
        u = np.arange(n)[None] + 0.0
        y = np.arange(rows)[:, None] - rows / 2 + 0.5
        turn = 2 * math.pi * u / (lead * wide) * (1 if right else -1)
        half = 0.5 * wide * (1 + (flat - 1) / 2 * np.cos(6 * turn))        # width seen from the side, its wave six a turn
        inside = np.abs(y) < half
        r = lean_r * 0.5 * wide
        theta = np.arcsin(np.clip(y / r, -1, 1))                          # the face seen: angle round the cylinder of the grooves
        phase = 3 * (turn - theta) / (2 * math.pi)                       # on a groove where the face's angle is the groove's
        pale = (phase % 1.0) < 0.3
        col = np.where(pale[..., None], np.array([205.0, 165.0, 155.0]), np.array([190.0, 60.0, 95.0]))
        img = np.where(inside[..., None], col, img)
        ly = outline(img, inside)
        got = read(ly, "pale", 3)
        want = 90.0 - math.degrees(math.atan(2 * math.pi * r / (lead * wide)))
        print(f"| 1 回転 {lead:g} 幅・溝の半径 {lean_r:g} × 半幅・幅の波 {flat:g}・{'右' if right else '左'}巻き（溝の傾き {'-' if right else '+'}{want:.1f}°） | {row(got)}")


def main() -> None:
    print("| 写真 | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
    for which, s in SHOTS.items():
        ly = shot(which)
        r = read(ly, s.kind, s.turns)
        print(f"| {s.title} | {row(r)}")
        n = ly.rgb.shape[1]
        if n < 10 * ly.wide:            # p.107's stretches are about four widths: a half is too short for its stripes
            print(f"| （区間は幅の {n / ly.wide:.1f} 倍。半分には分けない） | | | | | | | |")
            continue
        for what, sl in (("左半分", slice(0, n // 2)), ("右半分", slice(n // 2, n))):
            part = Lying(ly.rgb[:, sl], ly.width[sl], ly.top[sl], ly.bottom[sl])
            print(f"| {what} | {row(read(part, s.kind, s.turns))}")


def lying_pictures() -> None:
    os.makedirs(one.PEEK, exist_ok=True)
    for which in SHOTS:
        ly = shot(which)
        Image.fromarray(ly.rgb.clip(0, 255).astype(np.uint8)).resize((ly.rgb.shape[1], int(ly.wide))).save(os.path.join(one.PEEK, f"_lying-{which}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:] == ["known"]:
        known()
    else:
        main()
        lying_pictures()
