"""Task 086, 1.: the colour's period along the braid over its width, read on the solves the way Task 031 read it on
the photographs (nothing is solved here).

    .build/task075/venv/bin/python Scripts/task086/photo_period.py            # table, checks, pictures
    .build/task075/venv/bin/python Scripts/task086/photo_period.py --no-pictures

**Why.** The photo's "one cycle over the width 0.403" (Task 031) was not read off the photograph: what was read is
**the colour's period along the braid over the width, 1.614** (S), and 0.403 is that divided by 4, on the
assumption of the time that the colour comes round in four cycles. On a solve the colour comes round when the
yarns have turned far enough, so the two are compared here as the same quantity, read the same way.

**The photographs** are read with Task 031's `measure_photographs.py` itself (`photographs`), and must give its
1.614 (S) and 2.023 (Z-a) again.

**The solves** are Task 085's stage one (inside, psi = 0, the right end free), drawn as Task 085 drew them for the
band: each yarn a tube D thick along its path (Task 083's `yarns_drawn`), the middle two cycles repeated by the
solve's own screw (Task 083's `picture`), lying, then stood up by a quarter turn as the photo is (`ROTATE_270`).
Two things are set to the photograph's:

- **the colours are p.54's colouring in the p.8 photo's own two colours**: the yarns that start north and south
  (0, 1, 4, 5) yellow, east and west (2, 3, 6, 7) orange (Task 082's assignment, which is p.54's "縦の対 黄・横の対
  橙"), the yellow and the orange picked from the S photo's centre strip (`photo_colours`);
- **the width in pixels is the S photo's** (Task 031's `body`, 235 px), because Task 031's procedure is written in
  pixels (the 21-px smoothing, the 601-px trend, lags from 60 px, the surface step searched 40-200 px down).

Then Task 031's steps, unchanged: the centre strip (+-22 % of the width), the surface step from the strip's
two-dimensional autocorrelation (`band_slope`), the strip sheared by it, the colour (R - B) / (R + B) down the
braid (`colour_signal`), its period the tallest autocorrelation peak past 60 px (`turn_length`). The braid's rows
and edges are not cut by Task 031's `braidness` / `body` (a picture on white is all "thread" to `braidness`): the
braid stands on the picture's middle column, its outline from the side (Task 082's `side_width`) the S photo's
235 px wide, every row (as Task 082's `read_band` does with a solve). The band is Task 031's `colour_angle` at
blurs of 0.13, 0.26 and 0.39 of the width (31, 61, 91 px, Task 031's), the median of the three (Task 071).

**The period in cycles** is the period in px over one cycle in px (lambda x px per D). **What the yarns turn**
in a cycle is each yarn's angle about the axis over the middle two cycles, halved (Task 084's `turns`). If the
whole colouring turned as one with the yarns, p.54's colouring (the same after half a turn) would come round in
180 deg / (that turn) cycles (`turn_says`); the table puts it beside what is read.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task085"))
import table_tight as tt85  # noqa: E402  (Task 085's: points Task 084's overin at Task 085's cache)

tt, oi, ft, br = tt85.tt, tt85.oi, tt85.ft, tt85.br
to, tf, ms2 = tt85.to, tt85.tf, tt85.ms2
hd = ms2.hd


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


mp = _load("task086_task031_photos", os.path.join(_SCRIPTS, "task031", "measure_photographs.py"))

BUILD = os.path.join(ft.REPO, ".build", "task086")
PEEK = os.path.join(BUILD, "peek")
PHOTO = os.path.join(ft.REPO, mp.PHOTO)
LAMS = (4.0, 3.5, 3.0, 2.5, 2.0, 1.75, 1.5)            # D: Task 085's rungs
METHODS = ("8S", "8Z")
BLUR_FRACTIONS = (0.13, 0.26, 0.39)                     # of the width: Task 031's 31, 61, 91 px at 235 px
TASK031 = {"S": (1.614, 54.0, 54.5), "Z-a": (2.023, -61.2, -51.0)}   # period / width, surface slant, colour band
PHOTO_COLOUR_PERIOD = 1.614                              # S, Task 031
PHOTO_BAND = 54.5                                        # S, Task 031 (colour band, blur 61)


# ------------------------------------------------------------------ one reading, Task 031's

@dataclass(frozen=True)
class Reading:
    width: float                     # px
    rows: int
    turn_px: float                   # the colour's period along the braid, px
    peak: float                      # the autocorrelation at that peak
    step: tuple[int, int]            # the surface step (down, across) px
    slant: float                     # deg: the surface step's angle (Task 031's "slant")
    bands: tuple[tuple[int, float, float], ...]   # (blur px, angle, coherence): unblurred then three blurs
    peaks: tuple[tuple[float, float], ...]        # the colour signal's autocorrelation peaks (lag px, value)
    unsheared: float                 # px: the period with the strip not sheared
    band_sheared: float              # px: the period with the strip sheared by the colour band (Task 031's sense)

    @property
    def ratio(self) -> float:
        return self.turn_px / self.width

    @property
    def band(self) -> float:
        return float(np.median([a for _, a, _ in self.bands[1:]]))


def _peaks(signal: np.ndarray, count: int = 4) -> tuple[tuple[float, float], ...]:
    """Task 031's `turn_length` autocorrelation, its local maxima past 60 px (tallest first): to see whether the
    period is one clean peak or several."""
    trend = np.convolve(np.pad(signal, mp.TREND_WINDOW // 2, "edge"), np.ones(mp.TREND_WINDOW) / mp.TREND_WINDOW,
                        "valid")[: len(signal)]
    x = signal - trend
    x = x - x.mean()
    full = np.correlate(x, x, "full")[len(x) - 1:]
    full = full / full[0]
    top = min(len(full) - 2, len(signal) // 2)
    found = [(float(i), float(full[i])) for i in range(61, top) if full[i] >= full[i - 1] and full[i] >= full[i + 1]]
    return tuple(sorted(found, key=lambda p: -p[1])[:count])


def read(patch: np.ndarray, width: float, rows: int) -> Reading:
    """Task 031's steps on a centre strip already cut (`mp.strip`)."""
    slope, down, across = mp.band_slope(patch)
    signal = mp.colour_signal(mp.sheared(patch, slope))
    turn, strength = mp.turn_length(signal)
    slant = float(np.degrees(np.arctan2(down, across)))
    if slant > 90:
        slant -= 180
    blurs = [1] + [max(1, int(round(f * width)) | 1) for f in BLUR_FRACTIONS]
    bands = tuple((b,) + tuple(float(v) for v in mp.colour_angle(patch, b)) for b in blurs)
    band = float(np.median([a for _, a, _ in bands[1:]]))
    unsheared, _ = mp.turn_length(mp.colour_signal(patch))
    # Task 031 shears by the surface step's across / down (`band_slope`), i.e. cot of its slant: the same here
    # with the colour band's angle in place of the slant.
    by_band, _ = mp.turn_length(mp.colour_signal(mp.sheared(patch, 1.0 / math.tan(math.radians(band)))))
    return Reading(width=float(width), rows=rows, turn_px=float(turn), peak=float(strength), step=(int(down), int(across)),
                   slant=slant, bands=bands, peaks=_peaks(signal), unsheared=float(unsheared), band_sheared=float(by_band))


# ------------------------------------------------------------------------ the photographs

_PHOTOS: dict[str, tuple[Reading, np.ndarray]] | None = None


def photographs() -> dict[str, tuple[Reading, np.ndarray]]:
    """Task 031's three braids, read by Task 031's own steps: name -> (reading, centre strip)."""
    global _PHOTOS
    if _PHOTOS is None:
        image = Image.open(PHOTO).convert("RGB")
        pixels = np.asarray(image).astype(float)
        score = mp.braidness(image)
        _PHOTOS = {}
        for name, left, right in mp.BRAIDS:
            rows, edges, width = mp.body(score, left, right)
            patch = mp.strip(pixels, rows, edges, width)
            _PHOTOS[name] = (read(patch, width, len(rows)), patch)
    return _PHOTOS


def photo_colours() -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """(yellow, orange), 0-1: the medians of the S strip's quarter lowest and quarter highest in Task 031's colour
    field (R - B) / (R + B) (orange is the higher). The middle half is left out (Task 082's `_two_colours`)."""
    _, patch = photographs()["S"]
    flat = patch.reshape(-1, 3)
    field = (flat[:, 0] - flat[:, 2]) / np.maximum(flat[:, 0] + flat[:, 2], 1.0)
    lo, hi = np.quantile(field, [0.25, 0.75])
    orange = np.median(flat[field >= hi], axis=0) / 255.0
    yellow = np.median(flat[field <= lo], axis=0) / 255.0
    return tuple(float(v) for v in yellow), tuple(float(v) for v in orange)


def palette() -> hd.Palette:
    """p.54's colouring (north and south yellow, east and west orange) in the S photo's colours."""
    yellow, orange = photo_colours()
    names = ("黄", "黄", "橙", "橙", "黄", "黄", "橙", "橙")
    return hd.Palette("p.54", ("—",) * 8, names, tuple(yellow if n == "黄" else orange for n in names))


# --------------------------------------------------------------------------- the solves

@dataclass(frozen=True)
class SolveReading:
    method: str
    lam: float
    side_d: float                    # the outline from the side, D (Task 082's side_width)
    turns: np.ndarray                # each yarn over the middle two cycles, turns (Task 084's)
    reading: Reading
    px_per_d: float
    band_085: float                  # Task 085's band (p.37's colours), for comparison
    seam: float                      # Task 083's tiling seam, D (largest)
    loops: float                     # Task 084's loops a yarn (mean of the eight)
    contour: float                   # px: the drawing's own outline, median over rows (a check of the width)

    @property
    def per_cycle(self) -> np.ndarray:
        """deg a cycle, each yarn."""
        return self.turns * 360.0 / 2.0

    @property
    def cycles(self) -> float:
        """The colour's period in cycles."""
        return self.reading.turn_px / (self.lam * self.px_per_d)

    @property
    def turn_says(self) -> float:
        """Cycles for the colouring to come round if it turned as one at the yarns' mean turn (the reviewer's)."""
        return 180.0 / abs(float(self.per_cycle.mean()))

    @property
    def other_way_says(self) -> float:
        """The same with the turn read the other way round the half turn: 180 / (180 - turn). A cycle takes every
        yarn to where the opposite yarn (the same colour) was, turned by turn - 180 deg."""
        return 180.0 / (180.0 - abs(float(self.per_cycle.mean())))

    @property
    def split(self) -> bool:
        """The yarns turn by two amounts (Task 085, 2.5 D and below): the fastest more than 10 % faster."""
        pc = np.abs(self.per_cycle)
        return bool(pc.max() > 1.1 * pc.min())


def read_standing(standing: Image.Image, width_px: float) -> tuple[Reading, float]:
    """Task 031's steps on a solve's picture, stood up: the braid on the middle column, width_px wide, every row
    (Task 082's `read_band` with a width). Also the drawing's own outline, px (median over rows), as a check."""
    pixels = np.asarray(standing).astype(float)
    middle, half = standing.width // 2, int(round(width_px / 2))
    rows = list(range(standing.height))
    edges = {r: (middle - half, middle + half) for r in rows}
    patch = mp.strip(pixels, rows, edges, 2 * half)
    drawn_px = (pixels.min(2) < 245).sum(1)
    return read(patch, 2 * half, len(rows)), float(np.median(drawn_px[drawn_px > 0]))


def solve_picture(method: str, lam: float, width_px: float) -> tuple[Image.Image, SolveReading]:
    oi.use(tt.READING)
    oi.LAM = lam
    row = to.row(tt.READING, method, tt.PSI_DEG, band=True)
    b = oi.make(method, lam)
    ys, _ = oi.load(tt.READING, method, tt.PSI_DEG, lam)
    drawn = tf.yarns_drawn(ys, b)
    lying, tiled = tf.picture(drawn, width_px, colours=palette())
    standing = lying.transpose(Image.Transpose.ROTATE_270)
    reading, contour = read_standing(standing, width_px)
    width = reading.width
    return standing, SolveReading(method=method, lam=lam, side_d=row.side_d, turns=row.turns, reading=reading,
                                  px_per_d=width / row.side_d, band_085=row.band.angle, seam=tiled.seam_max, loops=float(row.loops.count.mean()),
                                  contour=contour)


# ------------------------------------------------------------------- stage two (Task 086, 2.)

TWO_N, TWO_LAM = 10, 2.0


@dataclass(frozen=True)
class TwoReading:
    n: int
    lam: float
    reading: Reading
    cycles: float                    # the colour's period in cycles
    wt: float                        # a yarn's W/T (Task 078's `measure`)
    ratio: float                     # one cycle over the outline from the side (Task 078's)
    row: object                      # Task 085's `two_row` (its checks are Task 085's `two_checks`)


def stage_two(width_px: float, n: int = TWO_N, lam: float = TWO_LAM) -> tuple[Image.Image | None, TwoReading | None, str]:
    """This task's stage two (`long_silks.py`, in `.build/task086`), read like the photo when it was solved."""
    saved = (oi.BUILD, ft.CACHE, ft.LOGS)
    oi.BUILD = BUILD
    oi.use(tt.READING)
    try:
        s = ft.load(n, lam, "8S", tt.PSI_DEG, ladder_from=tt.TOP).solved
        row = tt85.two_row(n, lam)
    except (FileNotFoundError, br.Jammed, tt.sv1.OutOfTime) as e:
        return None, None, f"{type(e).__name__}: {e}"
    finally:
        oi.BUILD = saved[0]
        ft.CACHE, ft.LOGS = saved[1], saved[2]
    lying, _ = tf.picture(s, width_px, colours=palette())
    standing = lying.transpose(Image.Transpose.ROTATE_270)
    reading, _ = read_standing(standing, width_px)
    px_per = reading.width / ms2.side_width(s)
    m = br.measure(s)
    return standing, TwoReading(n=n, lam=lam, reading=reading, cycles=reading.turn_px / (s.braid.cycle * px_per),
                                wt=m.ratio, ratio=s.braid.cycle / ms2.side_width(s), row=row), ""


def compare_picture(items: list[tuple[str, Image.Image]], height: int = 900) -> str:
    """The S photo and the solves standing side by side, each braid the photo's width (the solves are drawn at
    it), each cut to `height` rows about its middle. Not dressed up."""
    from PIL import ImageDraw, ImageFont
    image = Image.open(PHOTO).convert("RGB")
    _, left, right = next(b for b in mp.BRAIDS if b[0] == "S")
    rows, _, _ = mp.body(mp.braidness(image), left, right)
    top = rows[0] + max(0, (rows[-1] - rows[0] - height) // 2)
    panels = [("写真 S（p.8）", image.crop((left, top, right, top + height)))]
    cw = right - left
    for label, im in items:
        w, h = im.size
        part = im.crop((max(0, w // 2 - cw // 2), h // 2 - height // 2, min(w, w // 2 + cw // 2), h // 2 + height // 2))
        panel = Image.new("RGB", (cw, height), "white")
        panel.paste(part, ((cw - part.width) // 2, 0))
        panels.append((label, panel))
    font_path = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
    font = ImageFont.truetype(font_path, 18) if os.path.exists(font_path) else ImageFont.load_default()
    pad = 40
    out = Image.new("RGB", (sum(p.width for _, p in panels) + 10 * (len(panels) - 1), height + pad), "white")
    x = 0
    draw = ImageDraw.Draw(out)
    for label, p in panels:
        out.paste(p, (x, pad))
        draw.text((x + 4, 8), label, fill="black", font=font)
        x += p.width + 10
    path = os.path.join(PEEK, "compare-photo.png")
    out.save(path)
    return path


# ------------------------------------------------------------------------------- output

HEADER = ("| 組み | λ / D | 1サイクルに糸が回る角（°、8本の平均・幅） | 180° ÷ その角 | 180° ÷（180° − その角） "
          "| 色の縦周期（サイクル） | 色の縦周期 ÷ 幅 | 帯の傾き（°） | 自己相関の峰 | 1サイクル ÷ 幅（085） |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def line(r: SolveReading) -> str:
    pc = r.per_cycle
    return (f"| {r.method} | {r.lam:g} | {pc.mean():+.1f}（{pc.min():+.1f}〜{pc.max():+.1f}）{'、2組に分かれる' if r.split else ''} "
            f"| {r.turn_says:.2f} | {r.other_way_says:.2f} | {r.cycles:.2f} | {r.reading.ratio:.3f} | {r.reading.band:+.1f} "
            f"| {r.reading.peak:.2f} | {r.lam / r.side_d:.3f} |")


def photo_line(name: str, r: Reading) -> str:
    return (f"| 写真 {name} | — | — | — | — | — | {r.ratio:.3f} | {r.band:+.1f} | {r.peak:.2f} | — |")


def describe(name: str, r: Reading) -> str:
    step = (f"面の一歩 ({r.step[0]}, {r.step[1]:+d}) px＝{r.slant:+.1f}°、縦に幅の {r.step[0] / r.width:.3f}" if r.step[0]
            else "面の一歩は見つからない（剪断しない）")
    return (f"{name}: 幅 {r.width:.0f} px、{r.rows} 行、色の縦周期 {r.turn_px:.1f} px（峰 {r.peak:.2f}。剪断しないと "
            f"{r.unsheared / r.width:.3f}、色の帯で剪断すると {r.band_sheared / r.width:.3f}）、{step}、色の帯 "
            + " / ".join(f"{a:+.1f}°（{c:.2f}）" for _, a, c in r.bands)
            + "、自己相関の峰 " + "、".join(f"{lag:.0f} px {v:.2f}" for lag, v in r.peaks))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args(argv)

    print("写真（Task 031 の measure_photographs.py の手順そのもの）")
    failed = 0
    photos = photographs()
    for name, (r, _) in photos.items():
        print("  " + describe(name, r))
        if name in TASK031:
            ratio, slant, band = TASK031[name]
            ok = abs(r.ratio - ratio) < 0.0005 + 1e-9 and abs(r.slant - slant) < 0.05 + 1e-9 and abs(r.band - band) < 0.05 + 1e-9
            failed += not ok
            print(f"  {'OK' if ok else 'NG'}  031 の値が出直す（周期 ÷ 幅 {ratio}、面 {slant:+.1f}°、色の帯 {band:+.1f}°）")
    yellow, orange = photo_colours()
    print(f"  色（S の中心帯から）: 黄 {tuple(round(v * 255) for v in yellow)}、橙 {tuple(round(v * 255) for v in orange)}")
    width_px = photos["S"][0].width
    print()

    readings = []
    os.makedirs(PEEK, exist_ok=True)
    for method in METHODS:
        for lam in LAMS:
            standing, r = solve_picture(method, lam, width_px)
            readings.append(r)
            if not a.no_pictures:
                standing.save(os.path.join(PEEK, f"standing-{method}-{lam:g}.png"))

    print(HEADER)
    for name in ("S", "Z-a"):
        print(photo_line(name, photos[name][0]))
    for r in readings:
        print(line(r))
    print()
    for r in readings:
        print(f"{r.method}（λ = {r.lam:g} D）: 1サイクルに回る角 " + " ".join(f"{v:+.1f}" for v in r.per_cycle)
              + f"°、輪郭の幅 {r.side_d:.3f} D（{r.px_per_d:.1f} px / D、絵の輪郭の中央値 {r.contour:.0f} px）、"
              f"継ぎ目 {r.seam:.3f} D、085 の帯（p.37 の色）{r.band_085:+.1f}°")
        print("  " + describe("読み", r.reading))
    print()

    s_rows = [r for r in readings if r.method == "8S"]
    by_period = min(s_rows, key=lambda r: abs(r.reading.ratio - PHOTO_COLOUR_PERIOD))
    by_band = min(s_rows, key=lambda r: abs(r.reading.band - PHOTO_BAND))
    both = min(s_rows, key=lambda r: math.hypot((r.reading.ratio - PHOTO_COLOUR_PERIOD) / PHOTO_COLOUR_PERIOD,
                                                 (r.reading.band - PHOTO_BAND) / PHOTO_BAND))
    print(f"色の縦周期 ÷ 幅が写真 S の {PHOTO_COLOUR_PERIOD} に最も近い: λ = {by_period.lam:g} D（{by_period.reading.ratio:.3f}、"
          f"帯 {by_period.reading.band:+.1f}°）")
    print(f"帯が写真 S の +{PHOTO_BAND}° に最も近い: λ = {by_band.lam:g} D（{by_band.reading.band:+.1f}°、"
          f"色の縦周期 ÷ 幅 {by_band.reading.ratio:.3f}）")
    print(f"両方を相対差で合わせて最も近い: λ = {both.lam:g} D（{both.reading.ratio:.3f}、{both.reading.band:+.1f}°）")
    print()

    two_image, two, why = stage_two(width_px)
    if two is None:
        print(f"二段目（N = {TWO_N}、λ = {TWO_LAM:g} D）: 解けていない（{why}）。`long_silks.py report` が止まった所を書く")
    else:
        r = two.reading
        print(f"| 二段目 N = {two.n} | {two.lam:g} | — | — | — | {two.cycles:.2f} | {r.ratio:.3f} | {r.band:+.1f} | {r.peak:.2f} "
              f"| {two.ratio:.3f} |")
        print(f"二段目: W/T（束）{two.wt:.2f}、" + describe("読み", r))
        for name, ok, said in tt85.two_checks(two.row):
            failed += not ok
            print(f"  {'OK' if ok else 'NG'}  {name}: {said}")
    if not a.no_pictures:
        one = next(r for r in s_rows if r.lam == TWO_LAM)
        items = []
        if two_image is not None:
            items.append((f"二段目 N = {TWO_N}、λ = {TWO_LAM:g} D", two_image))
        items.append((f"一段目 λ = {TWO_LAM:g} D（管を D の太さで）", Image.open(os.path.join(PEEK, f"standing-8S-{TWO_LAM:g}.png"))))
        print("絵:", compare_picture(items))
    print()
    for r in readings:
        spread = max(r.reading.turn_px, r.reading.unsheared, r.reading.band_sheared) / min(
            r.reading.turn_px, r.reading.unsheared, r.reading.band_sheared) - 1.0
        ok = spread < 0.03
        failed += not ok
        print(f"  {'OK' if ok else 'NG'}  {r.method}（λ = {r.lam:g} D）の周期は剪断に依らない（3 通りの差 {100 * spread:.1f}%）")
    for s in s_rows:
        z = next(r for r in readings if r.method == "8Z" and r.lam == s.lam)
        said = (f"8Z（λ = {s.lam:g} D）は 8S の鏡: 周期 ÷ 幅 {z.reading.ratio:.3f} 対 {s.reading.ratio:.3f}、"
                f"帯 {z.reading.band:+.1f}° 対 {s.reading.band:+.1f}°")
        if z.loops != s.loops:
            print(f"  --  {said}（数えない: 輪っかが 8S {s.loops:.3f}、8Z {z.loops:.3f} で、別の形に入っている。085 の 4.）")
            continue
        ok = abs(z.reading.ratio - s.reading.ratio) < 0.05 * s.reading.ratio and np.sign(z.reading.band) == -np.sign(s.reading.band)
        failed += not ok
        print(f"  {'OK' if ok else 'NG'}  {said}")
    print("all checks passed" if failed == 0 else f"{failed} checks failed")


if __name__ == "__main__":
    main(sys.argv[1:])
