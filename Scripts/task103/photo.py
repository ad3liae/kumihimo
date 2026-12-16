"""Task 103: the recipe book's photo of 十六金剛ねじり組 read (p.20, the right-hand cord, 「18」), and pictures of the solves by the same steps.

    .build/task075/venv/bin/python Scripts/task103/photo.py            # the photo, whole and by halves; the textbook's two of the same braid
    .build/task075/venv/bin/python Scripts/task103/photo.py known      # drawn strips whose turn, width, stitches and lean are known

The photo (outside git; `pdfimages -j -f 22 -l 22`): 1920 x 1836, the braid upright and about 100 px at its widest, five and a half half turns of it.

A flat braid that goes round shows its width and its thickness by turns. **Read**:
1. `outline`: the braid's two edges at every row by how coloured it is (the ground and the shadow are grey), its middle fitted with a parabola, the braid made upright.
2. **The half turn**: the period of the width along the braid (its first wave fitted: period and phase together), in widths. The widest and the narrowest: the medians
   of the tops and of the bottoms, one a half turn.
3. **The stitches** (目): the face turned towards us at the angle phi of the strip is an ellipse as wide and as thick as those two, so the place t (-1 .. 1) across the face
   is seen at a t cos(phi) + b sqrt(1 - t^2) sin(phi). `opened` reads the picture there: the strip pulled flat, its columns nearly upright (the face is not quite an ellipse).
   Each column's middle is followed by its colour (`column`), since a column that drifts across while its stitches lean changes their period. The stitches' distance
   along the braid is the period they repeat with along it, summed over the faces; a half turn over it is **the stitches a half turn**, one stitch of a column a cycle.
   **This comes out too few on a real braid** (the solves: 9.1 for 10.2): as the face turns, the light moves over each leaning stitch, and the window's one end is seen from
   another side than its other. So the count a half turn is mended by VIEW / (share of the half turn read x stitch / width x tan(lean)), VIEW from the solves, where the
   answer is known; that is good to half a stitch. The rest is read without any such fault: **the same face a whole turn on is seen from the same side in the
   same light**, so the stitches' phase there less their phase here is the stitches a whole turn but for a whole number (`turn_phase`), which the mended count gives.
4. **Their lean**: how far along the stitches' wave is moved from one line down the opened column to the next, as an angle from the braid's axis; **+ for ＼ with the braid standing**,
   the repository's one convention (`docs/measurement-procedures.md`「角の符号の取り決め」; upside down it is the same, laid on its side a ＼ becomes a ／).
The sense of the helix is which way the gold goes over the narrow places, the braid standing: ／ is a right-handed screw.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, replace

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nejiri as nj  # noqa: E402

BUILD = os.path.join(nj.fa.REPO, ".build", "task103")
FILE, BOX = os.path.join(BUILD, "photo", "r22-000.jpg"), (1270, 1450, 4, 1040)        # x0, x1, y0, y1: above the tassel's tie
COLOURED = 24.0                         # the least max - min of a pixel of the braid (18 takes in the ground's yellow specks, 30 loses the blue in the shadow)
T = (np.arange(81) - 40) / 41.0         # places across the opened face
BANDS = {"桃": ((-0.5, 0.5),), "水色": ((0.15, 0.9), (-0.9, -0.15))}      # where the columns of each colour are looked for, t
HALF = 0.14                             # half the width of a column that is read, t
OPEN = math.radians(55.0)               # so far round a face is read
VIEW = 0.117                            # widths the light moves across a stitch while a face is read (`picture.py solves` prints what each solve gives)


def coloured(rgb: np.ndarray) -> np.ndarray:
    s = np.stack([nd.gaussian_filter(rgb[..., k], 1.0) for k in range(3)], axis=-1)
    on = nd.binary_opening(nd.binary_closing(s.max(axis=-1) - s.min(axis=-1) > COLOURED, iterations=3), iterations=2)
    lab, n = nd.label(on)
    return nd.binary_fill_holes(lab == 1 + int(np.argmax(nd.sum(on, lab, range(1, n + 1)))))


@dataclass
class Upright:
    rgb: np.ndarray                     # (S, X, 3), the braid's middle at the middle column, going up with the first index
    width: np.ndarray                   # (S,) px


def outline(rgb: np.ndarray, on: np.ndarray | None = None) -> Upright:
    """rgb: (rows, columns, 3), the braid upright, its upper end in the first row."""
    on = coloured(rgb) if on is None else on
    rows = np.arange(len(rgb))
    a, b = on.argmax(axis=1).astype(float), (on.shape[1] - on[:, ::-1].argmax(axis=1)).astype(float)
    have = on.any(axis=1)                                               # a row with nothing (a picture's end): its neighbours'
    a, b = np.interp(rows, rows[have], a[have]), np.interp(rows, rows[have], b[have])
    mid = np.polyval(np.polyfit(rows, 0.5 * (a + b), 2), rows)
    slope = float(np.median(np.gradient(mid)))                          # the braid's lean in the picture: widths and lengths along it, a degree or two
    k = math.cos(math.atan(slope))
    half = 70
    x = mid[:, None] + np.arange(-half, half + 1)[None]
    out = np.stack([nd.map_coordinates(rgb[..., c], [np.repeat(rows[:, None], x.shape[1], axis=1), x], order=1, mode="nearest") for c in range(3)], axis=-1)
    return Upright(out[::-1], (nd.median_filter(b - a, 5) * k)[::-1])


@dataclass
class Read:
    half_turn: float                    # px
    wide: float                         # px: the median of the tops
    thin: float
    stitch: dict                        # column -> px along the braid from one stitch to the next
    lean: dict                          # column -> deg from the axis, the braid standing, + for ＼
    right: bool                         # a right-handed helix (／ over the narrow places)
    phase: float                        # the stitches a whole turn but for a whole number, 0 .. 1
    sure: float                         # how well the faces a turn apart agree in it (1: all the same)
    view: float = VIEW                  # 0 for a drawn strip, whose stitches are lines that no light moves over

    @property
    def helix(self) -> float:
        return 2 * self.half_turn / self.wide

    @property
    def flat(self) -> float:
        return self.wide / self.thin

    def count(self, band: str) -> float:
        return self.half_turn / self.stitch[band]

    @property
    def raw(self) -> float:
        """Stitches a half turn as they are counted in the faces."""
        return float(np.mean([self.count(b) for b in self.stitch]))

    @property
    def mended(self) -> float:
        lean = math.radians(float(np.mean([abs(v) for v in self.lean.values()])))
        return self.raw + self.view / (2 * OPEN / math.pi * float(np.mean(list(self.stitch.values()))) / self.wide * math.tan(lean))

    @property
    def turn(self) -> float:
        """Stitches (cycles) a whole turn."""
        return self.phase + round(2 * self.mended - self.phase)


def waves(width: np.ndarray, guess: tuple[float, float]) -> tuple[float, float]:
    """(the half turn, px; where a face is seen flat on, px): the cosine, with its second and third waves, that fits the widths best. guess: least and most half turn."""
    s = np.arange(len(width))

    def left(p: float) -> tuple[float, np.ndarray]:
        m = np.column_stack([np.ones(len(s))] + [f(2 * math.pi * k * s / p) for k in (1, 2, 3) for f in (np.cos, np.sin)])
        c, *_ = np.linalg.lstsq(m, width, rcond=None)
        return float(((m @ c - width) ** 2).sum()), c
    ps = np.arange(*guess, 0.5)
    p = float(ps[int(np.argmin([left(q)[0] for q in ps]))])
    p = float(minimize(lambda v: left(float(v[0]))[0], [p], method="Nelder-Mead", options=dict(xatol=1e-3)).x[0])
    c = left(p)[1]
    return p, (math.atan2(c[2], c[1]) / (2 * math.pi) * p) % p


def opened(u: Upright, p: float, at: float, a: float, b: float, right: bool) -> tuple[np.ndarray, np.ndarray]:
    """(the faces pulled flat, (S, T, 3); phi at every row, -90 .. 90 deg, rad)."""
    s = np.arange(len(u.width))
    phi = math.pi * ((s - at) / p - np.round((s - at) / p))
    x = a * T[None] * np.cos(phi)[:, None] + (1.0 if right else -1.0) * b * np.sqrt(1 - T[None] ** 2) * np.sin(phi)[:, None]
    mid = u.rgb.shape[1] // 2
    return np.stack([nd.map_coordinates(u.rgb[..., c], [np.repeat(s[:, None], len(T), axis=1), mid + x], order=1, mode="nearest") for c in range(3)], axis=-1), phi


def column(flat: np.ndarray, phi: np.ndarray, band: str, lo: float, hi: float) -> np.ndarray:
    """(S, K): the light along the column of this colour between t = lo and hi, K lines across it, HALF to either side of its middle; the middle a cubic in phi, one for
    all the faces."""
    chroma = flat / np.maximum(flat.sum(axis=-1, keepdims=True), 1.0)
    score = chroma[..., 0] - chroma[..., 1] if band == "桃" else chroma[..., 2] - chroma[..., 0]
    k = np.nonzero((T >= lo) & (T <= hi))[0]
    s = np.clip(score[:, k] - 0.04, 0.0, None)
    on = (np.abs(phi) < OPEN) & (s.sum(axis=1) > 0.1)
    c = (s[on] * T[k]).sum(axis=1) / s[on].sum(axis=1)
    fit = np.polynomial.Polynomial.fit(phi[on], c, 3)
    good = np.abs(fit(phi[on]) - c) < 0.15                              # a row where a neighbour's stitch or the ground is taken in
    fit = np.polynomial.Polynomial.fit(phi[on][good], c[good], 3)
    t = np.clip(fit(np.clip(phi, -OPEN, OPEN)), -0.8, 0.8)[:, None] + np.linspace(-HALF, HALF, 13)[None]
    at = (t - T[0]) / (T[1] - T[0])
    return nd.map_coordinates(flat.mean(axis=-1), [np.repeat(np.arange(len(phi))[:, None], at.shape[1], axis=1), at], order=1, mode="nearest")


def stitches(grey: np.ndarray, phi: np.ndarray, a: float, most: float) -> tuple[float, float, dict]:
    """(px from one stitch to the next along a column, their lean, deg from the axis, + for ／ (`read` turns it over), the stitches' wave in each face at its middle: face -> complex)."""
    cols = np.arange(grey.shape[1])
    grey = grey / np.maximum(nd.gaussian_filter1d(grey, 0.45 * most, axis=0), 1.0) - 1.0           # the light on the strip, slower than the stitches, off
    face = np.cumsum(np.concatenate([[0], (np.diff(phi) < 0).astype(int)]))
    runs = [np.nonzero((face == f) & (np.abs(phi) < OPEN))[0] for f in range(face.max() + 1)]
    runs = [r for r in runs if len(r) > 2.5 * most]
    step = a * 2 * HALF / (len(cols) - 1)

    def power(period: float, lean: float) -> float:
        """The stitches' wave of this period whose fronts lean so, how strong it is in the faces: whole columns at once, each moved by its share."""
        move = (np.arange(len(cols)) - (len(cols) - 1) / 2) * step / math.tan(lean)
        out = 0.0
        for r in runs:
            w = np.hanning(len(r))[:, None]
            turn = np.exp(-2j * math.pi * (r[:, None] - move[None]) / period)
            out += abs((grey[r] * w * turn).sum()) ** 2 / len(r)
        return out
    grid = [(power(q, t), q, t) for q in np.linspace(0.5 * most, most, 41)[:-1] for t in np.radians(np.concatenate([np.arange(15, 90, 5), np.arange(95, 170, 5)]))]
    _, q, t = max(grid)
    q, t = minimize(lambda v: -power(float(v[0]), float(v[1])), [q, t], method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-6)).x
    deg = math.degrees(float(t))
    move = (cols - (len(cols) - 1) / 2) * step / math.tan(t)
    at = {}
    for r in runs:
        mid = float(np.interp(0.0, phi[r] * np.sign(phi[r][-1] - phi[r][0]), r))
        if abs(phi[r[0]]) > 0.9 * OPEN and abs(phi[r[-1]]) > 0.9 * OPEN:            # whole faces only: a cut one is seen from other sides on the average
            at[int(face[r[0]])] = complex((grey[r] * np.hanning(len(r))[:, None] * np.exp(-2j * math.pi * (r[:, None] - mid - move[None]) / q)).sum())
    return float(q), deg if deg < 90 else deg - 180.0, at


def girth(u: Upright, turns: tuple[float, float] = (1.4, 3.2)) -> tuple[float, float, float, float]:
    """(the half turn, where a face is seen flat on, half the widest, half the narrowest: the medians of the tops and of the bottoms), px."""
    top = float(np.percentile(u.width, 97))
    p, at = waves(u.width, (turns[0] * top, turns[1] * top))
    s = np.arange(len(u.width))
    tops, lows = [], []
    for k in range(int((s[-1] - at) / p) + 2):
        for c, out, f in ((at + (k - 1) * p + p, tops, np.max), (at + (k - 0.5) * p, lows, np.min)):
            near = np.abs(s - c) < 0.2 * p
            if c - 0.1 * p >= 0 and c + 0.1 * p <= s[-1]:
                out.append(float(f(u.width[near])))
    a, b = 0.5 * float(np.median(tops)), 0.5 * float(np.median(lows))
    return p, at, a, b


def read(u: Upright, turns: tuple[float, float] = (1.4, 3.2), most: float = 0.30) -> Read:
    """turns: the half turn looked for, in widest widths; most: the farthest apart two stitches may be, the same."""
    p, at, a, b = girth(u, turns)
    # which way round: the faces opened the right way have upright columns, so each column is the same colour all along
    even = {}
    for right in (True, False):
        flat, phi = opened(u, p, at, a, b, right)
        on = np.abs(phi) < OPEN
        chroma = flat / np.maximum(flat.sum(axis=-1, keepdims=True), 1.0)
        even[right] = float(chroma[on].std(axis=0).mean())
    right = even[True] < even[False]
    flat, phi = opened(u, p, at, a, b, right)
    q, lean, over, size = {}, {}, 0.0 + 0.0j, 0.0
    for band, sides in BANDS.items():
        got = [stitches(column(flat, phi, band, lo, hi), phi, a, most * 2 * a) for lo, hi in sides]
        q[band], lean[band] = float(np.mean([g[0] for g in got])), -float(np.mean([g[1] for g in got]))
        for _, _, at_ in got:
            for k in at_:
                if k + 2 in at_:
                    over += at_[k + 2] * at_[k].conjugate()
                    size += abs(at_[k + 2] * at_[k])
    return Read(p, 2 * a, 2 * b, q, lean, right, (math.atan2(over.imag, over.real) / (2 * math.pi)) % 1.0 if size else math.nan, abs(over) / size if size else math.nan)


def textbook(page: int, edge: float = 50.0, dark: float = 170.0) -> Upright:
    """The textbook's p.88 (Z) or p.89 (S), the same braid in other colours on a white page: what is coloured or dark half as much as its threads
    against the page (a nearer edge takes in the fluff and the shadow and makes the narrow places wide); the white column lies inside.
    Brought to p.20's scale, about 100 px wide."""
    file, (x0, x1, y0, y1) = {88: ("t88-000.jpg", (0, 2790, 730, 1010)), 89: ("t88-001.jpg", (0, 2740, 740, 1030))}[page]
    im = Image.open(os.path.join(BUILD, "photo", file)).convert("RGB").crop((x0, y0, x1, y1))
    rgb = np.asarray(im.resize((int(0.62 * im.width), int(0.62 * im.height)), Image.Resampling.LANCZOS).rotate(90, expand=True)).astype(float)
    q = np.stack([nd.gaussian_filter(rgb[..., k], 1.0) for k in range(3)], axis=-1)
    on = nd.binary_opening(nd.binary_closing((q.max(axis=-1) - q.min(axis=-1) > edge) | (q.mean(axis=-1) < dark), iterations=3), iterations=2)
    lab, n = nd.label(on)
    on = nd.binary_fill_holes(lab == 1 + int(np.argmax(nd.sum(on, lab, range(1, n + 1)))))
    return outline(rgb, on)


def photo() -> Upright:
    x0, x1, y0, y1 = BOX
    return outline(np.asarray(Image.open(FILE).convert("RGB")).astype(float)[y0:y1, x0:x1])


HEADER = "半回転（px） | 幅の最大・最小（px） | 最大 ÷ 最小 | 1 回転 ÷ 最大の幅 | 半回転の目の数（数えたまま）: 桃・水色 | 1 回転の目の数: 補正・端数（確かさ）→ 採る値 | 1 目で回る角 | 目の間隔 ÷ 最大の幅 | 目の傾き（縦に置いて軸から、＼ が正）: 桃・水色 | らせん（縦に置いて）"


def row(r: Read) -> str:
    n = [r.count(b) for b in BANDS]
    return (f"{r.half_turn:.1f} | {r.wide:.1f}・{r.thin:.1f} | {r.flat:.2f} | {r.helix:.2f} | " + "・".join(f"{v:.2f}" for v in n) + f" | {2 * r.mended:.1f}・{r.phase:.2f}（{r.sure:.2f}）→ {r.turn:.2f} | {360 / r.turn:.1f}° | {r.helix / r.turn:.3f} | "
            + "・".join(f"{v:+.0f}°" for v in r.lean.values()) + f" | {'右（／）' if r.right else '左（＼）'}")


def known() -> None:
    """Strips of an ellipse's section drawn from the numbers: the columns as in the photo, dark lines between the stitches."""
    print("| 人工の帯（答え） | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
    for half, wide, thin, n, lean, right in ((195.0, 100.0, 47.0, 10.0, 35.0, True), (190.0, 100.0, 60.0, 8.7, 60.0, True), (230.0, 96.0, 40.0, 11.3, -40.0, False)):
        a, b, pitch = wide / 2, thin / 2, half / n
        S, X = np.arange(1030)[:, None] + 0.5, np.arange(-90, 91)[None] + 0.0
        phi = math.pi * (S - 60.0) / half * (1.0 if right else -1.0)
        rgb = np.full((1030, 181, 3), 135.0)
        best = np.full((1030, 181), -np.inf)
        for q in np.linspace(0, 2 * math.pi, 1500, endpoint=False):      # the section's outline walked round
            t, v = math.cos(q), math.sin(q)
            x, z = a * t * np.cos(phi) + b * v * np.sin(phi), b * v * np.cos(phi) - a * t * np.sin(phi)
            side = t * (1 if v > 0 else -1)
            col = (200.0, 170.0, 90.0) if abs(t) > 0.72 else (240.0, 170.0, 200.0) if abs(t) < 0.24 else (120.0, 190.0, 205.0)
            wave = (S + a * side / math.tan(math.radians(lean))) / pitch
            dark = 1.0 - 0.45 * np.exp(-((wave - np.round(wave)) / 0.12) ** 2)
            i = np.round(x + 90).astype(int)[:, 0]
            r = np.arange(1030)
            on = z[:, 0] > best[r, i]
            best[r[on], i[on]] = z[on, 0]
            rgb[r[on], i[on]] = np.array(col)[None] * dark[on]
        got = replace(read(outline(rgb[::-1])), view=0.0)
        print(f"| 半回転 {half:g}・幅 {wide:g} と {thin:g}・目 {n:g}（{180 / n:.1f}°）・傾き {lean:+g}°・{'右' if right else '左'} | {row(got)} |", flush=True)


def main() -> None:
    u = photo()
    print("| 写真 | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
    r = read(u)
    print(f"| p.20 の 18、全体 | {row(r)} |")
    m = len(u.width)
    for what, sl in (("房に近い 6 割", slice(0, int(0.6 * m))), ("遠い 6 割", slice(int(0.4 * m), m))):
        print(f"| {what} | {row(read(Upright(u.rgb[sl], u.width[sl])))} |")
    print("\n| 教科書（同じ組み） | 半回転（px） | 幅の最大・最小（px） | 最大 ÷ 最小 | 1 回転 ÷ 最大の幅 | 境を動かすと: 最大 ÷ 最小、1 回転 ÷ 最大の幅 |\n|---|---|---|---|---|---|")
    for page, nm in ((88, "p.88 Z"), (89, "p.89 S（鏡）")):
        got = [girth(textbook(page, e, d)) for e, d in ((50.0, 170.0), (40.0, 190.0), (70.0, 150.0))]
        q, _, a, b = got[0]
        print(f"| {nm} | {q:.1f} | {2 * a:.1f}・{2 * b:.1f} | {a / b:.2f} | {q / a:.2f} | " + "・".join(f"{g[2] / g[3]:.2f}" for g in got[1:]) + "、" + "・".join(f"{g[0] / g[2]:.2f}" for g in got[1:]) + " |")
    p, at = waves(u.width, (1.4 * r.wide, 3.2 * r.wide))
    flat, phi = opened(u, p, at, r.wide / 2, r.thin / 2, r.right)
    flat[np.abs(phi) > OPEN] *= 0.4
    os.makedirs(os.path.join(BUILD, "peek"), exist_ok=True)
    side = np.concatenate([u.rgb, flat], axis=1)[::-1].clip(0, 255).astype(np.uint8)
    Image.fromarray(side).resize((side.shape[1] * 3, side.shape[0] * 3), 3).save(os.path.join(BUILD, "peek", "_opened.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    known() if sys.argv[1:] == ["known"] else main()
