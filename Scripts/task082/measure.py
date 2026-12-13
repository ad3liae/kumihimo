"""Task 082: the table's measures, and the colour band read on a picture of the solve the photo's way.

    .build/task075/venv/bin/python Scripts/task082/measure.py            # every solve kept (nothing is solved here)

**The band is read the way the photo is** (docs/measurement-procedures.md 6, Task 071's
`measure_spiral_angle.py`, which uses Task 031's `body`, `strip`, `colour_angle` unchanged): the braid lying
(地 left, 天 right, north up) is stood up by a quarter turn as the photo is (`ROTATE_270`), cut from the
white background (`on_paper`), the centre strip (+-22 % of the width) straightened, and the colour field
(R - B) / (R + B) turned until its rows agree best, unblurred and blurred by 0.13, 0.26 and 0.39 of the
width. **The reading is the median of the three blurred ones** (as Task 071 takes it). Standing, down to
the right is positive; lying, that is **up to the right (/)**.

**The picture of the solve.** Drawn with Task 078's drawing (through Task 079's colouring), parallel, from
-y, on white, in the textbook p.37 photo's two colours (picked from the photo's strip, `_two_colours`: the yarns
that start north and south yellow, east and west pink, as the 組みはじめ figure has them), at the
photo's width (its outline from the side, Task 078's: the silks' z extent + d_f, median over the middle
two cycles, = the photo's width in px). Two cycles are too short for the reading (`colour_angle` drops
tan 75 deg x the strip's width of rows at each end), so **the middle two cycles are repeated along the
braid by the braid's own screw**: shifted 2 lambda and turned by what every yarn turns in two cycles (8S:
2 x 157.5 deg counter-clockwise seen from above). How far a copy's first plane falls from the last plane
of the one before it is written beside the reading (`seam`).

The other columns are Task 078's (`br.measure`): the outer diameter (2 x the furthest silk + d_f), one
cycle (from the yarns' turning) over the outline from the side, a yarn's W/T square to its path, Sigma l /
(F L) with F = 8 N; the largest overlap, the time (both stages; stage one's is the whole ladder's down to
its lambda).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import solve as sv  # noqa: E402  (this folder's)

kg, br, st, hd, sk = sv.kg, sv.br, sv.st, sv.hd, sv.sk
REPO = br.REPO


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module          # dataclasses look themselves up there
    spec.loader.exec_module(module)
    return module


sa = _load(os.path.join(_HERE, "..", "task071", "measure_spiral_angle.py"), "task082_task071_spiral")
lm = _load(os.path.join(_HERE, "..", "task080", "lambdas.py"), "task082_task080_lambdas")
PHOTO_PNG = os.path.join(REPO, ".build", "task071", "source", "band600-037.png")
PHOTO_COLUMNS = (1100, 2900)            # Task 071's stretch of p.37's braid (600 dpi)
PHOTO_LENGTH_IN_WIDTHS = 17.0           # the solve's picture as long as the photo's stretch, in widths


# ---------------------------------------------------------------------- reading a band

@dataclass(frozen=True)
class Band:
    width: float                        # px: the braid's width (Task 031's `body`)
    readings: tuple[tuple[int, float, float], ...]   # (blur px, angle deg, coherence): unblurred, then 3 blurs
    colours: tuple[tuple[float, float, float], ...] = ()

    @property
    def angle(self) -> float:
        """The median of the blurred readings (Task 071)."""
        return float(np.median([a for _, a, _ in self.readings[1:]]))

    def said(self) -> str:
        return " / ".join(f"{a:+.1f}°" for _, a, _ in self.readings)


def read_band(standing: Image.Image, width_px: float | None = None) -> tuple[Band, np.ndarray]:
    """Task 071's reading of a standing braid on white: (the band, the centre strip's pixels).

    With width_px (a solve's picture: the braid stands on the picture's middle column, cut inside the braid
    at both ends, its outline from the side width_px wide) every row is the braid and the strip is taken
    about that column. Task 031's `body` (the longest run of rows whose width is within 12 % of the median)
    found 211 rows of 1819 in the solve N = 3, lambda = 4 D: the yarns that move stand out of the outline
    every half cycle, so the run breaks, and colour_angle had no rows left to turn. The strip
    (CENTRE_FRACTION of the width either side) and colour_angle are Task 031's, unchanged."""
    pixels = np.asarray(standing).astype(float)
    if width_px is not None:
        middle, half = standing.width // 2, int(round(width_px / 2))
        rows = list(range(standing.height))
        edges = {r: (middle - half, middle + half) for r in rows}
        width = 2 * half
    else:
        score = sa.on_paper(standing)
        rows, edges, width = sa.body(score, 0, standing.width)
    patch = sa.strip(pixels, rows, edges, width)
    blurs = [max(1, int(round(f * width)) | 1) for f in sa.BLUR_FRACTIONS]
    readings = [(1,) + sa.colour_angle(patch, 1)] + [(b,) + sa.colour_angle(patch, b) for b in blurs]
    return Band(width=float(width), readings=tuple((int(b), float(a), float(c)) for b, a, c in readings)), patch


def _two_colours(patch: np.ndarray) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """The strip's two colours, for drawing: the median of the quarter of its pixels highest in the colour
    field (R - B) / (R + B) (Task 031's; the yellow) and of the quarter lowest (the pink), 0-1. The middle
    half is left out: the gaps between stitches and the sheen mix the two."""
    flat = patch.reshape(-1, 3)
    field = (flat[:, 0] - flat[:, 2]) / np.maximum(flat[:, 0] + flat[:, 2], 1.0)
    lo, hi = np.quantile(field, [0.25, 0.75])
    yellow = np.median(flat[field >= hi], axis=0) / 255.0
    pink = np.median(flat[field <= lo], axis=0) / 255.0
    return tuple(float(v) for v in yellow), tuple(float(v) for v in pink)


_PHOTO: Band | None = None


def photo() -> Band:
    """The textbook p.37 headline photograph (8S), read as Task 071 reads it, with its two colours."""
    global _PHOTO
    if _PHOTO is None:
        band = Image.open(PHOTO_PNG).convert("RGB")
        x0, x1 = PHOTO_COLUMNS
        standing = band.crop((x0, sa.TITLE_CLEARANCE, x1, band.height)).transpose(Image.Transpose.ROTATE_270)
        reading, patch = read_band(standing)
        _PHOTO = Band(width=reading.width, readings=reading.readings, colours=_two_colours(patch))
    return _PHOTO


def palette() -> hd.Palette:
    """The photo's colours on the yarns: north and south (yarns 0, 1, 4, 5) yellow, east and west pink."""
    yellow, pink = photo().colours
    names = ("黄", "黄", "桃", "桃", "黄", "黄", "桃", "桃")
    return hd.Palette("p.37", ("—",) * 8, names, tuple(yellow if n == "黄" else pink for n in names))


# ------------------------------------------------------------------ the picture of a solve

def turn_of(s: br.Solved) -> float:
    """What every yarn turns in a cycle by the procedure, radians (counter-clockwise seen from above +)."""
    return float(np.mean(kg.turn_per_cycle(s.braid.method)))


def _rotate(p: np.ndarray, a: float) -> np.ndarray:
    c, d = math.cos(a), math.sin(a)
    out = p.copy()
    out[..., 1] = c * p[..., 1] - d * p[..., 2]
    out[..., 2] = d * p[..., 1] + c * p[..., 2]
    return out


@dataclass(frozen=True)
class Tiled:
    nodes: np.ndarray                   # (F, K', 3)
    seam_max: float                     # d_f: the furthest a copy's first plane is from the last plane before it
    seam_median: float


def tiled(s: br.Solved, copies: int) -> Tiled:
    """The middle two cycles repeated `copies` times along x by the braid's screw (module docstring),
    centred on x = 0."""
    mid = np.nonzero(br.middle(s))[0]
    unit = s.nodes[:, mid[0]:mid[-1] + 1].copy()
    span = float(s.stations[mid[-1]] - s.stations[mid[0]])
    turn = 2.0 * turn_of(s) * span / (2.0 * s.braid.cycle)
    gap = np.linalg.norm(_rotate(unit[:, :1], turn) + np.array([span, 0, 0]) - unit[:, -1:], axis=-1)
    parts = []
    for m in range(copies):
        part = _rotate(unit, turn * m)
        part[..., 0] += span * m - span * copies / 2.0
        parts.append(part if m == 0 else part[:, 1:])
    return Tiled(nodes=np.concatenate(parts, axis=1), seam_max=float(gap.max()), seam_median=float(np.median(gap)))


def side_width(s: br.Solved) -> float:
    return lm.side_width(s)


def picture(s: br.Solved, width_px: float, length_in_widths: float = PHOTO_LENGTH_IN_WIDTHS,
            colours: hd.Palette | None = None) -> tuple[Image.Image, Tiled]:
    """The solve lying (地 left, 天 right, north up), parallel from -y, on white, its outline from the
    side at width_px, the middle two cycles repeated to length_in_widths widths and the picture cut
    inside them (no end shows)."""
    import pyvista as pv
    sh = lm.sheets079()
    w = side_width(s)
    px_per_df = width_px / w
    length = length_in_widths * w
    copies = int(math.ceil(length / (2.0 * s.braid.cycle))) + 2
    t = tiled(s, copies)
    sh.v.paint(colours or palette())
    image_w = int(round(length * px_per_df))
    image_h = int(round(2.5 * width_px)) // 2 * 2
    pl = pv.Plotter(off_screen=True, window_size=(image_w, image_h))
    pl.set_background((1.0, 1.0, 1.0))
    sh.v078.add_braid(pl, SimpleNamespace(nodes=t.nodes, yarn_of=s.yarn_of, ply_of=s.ply_of))
    sh.v075.light_the_silk(pl)
    view, up = sh.v075.view_direction("side")
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(view * length * 3.0)
    pl.camera.up = up
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = image_h / 2.0 / px_per_df
    out = Image.fromarray(pl.screenshot(None, return_img=True)).convert("RGB")
    pl.close()
    return out, t


def band_of(s: br.Solved, width_px: float | None = None) -> tuple[Band, Tiled]:
    """The band on the solve's picture at the photo's width, read as the photo is."""
    w = width_px or photo().width
    lying, t = picture(s, w)
    reading, _ = read_band(lying.transpose(Image.Transpose.ROTATE_270), w)
    return reading, t


# ---------------------------------------------------------------------------- a row

@dataclass(frozen=True)
class Row:
    method: str
    n: int
    lam: float
    outer: float                        # D
    cycle: float                        # D, from the yarns' turning
    side: float                         # d_f, the outline from the side
    band: Band
    seam_max: float
    seam_median: float
    wt: float
    total_over_fl: float
    pen: float                          # d_f
    seconds: float
    seconds_one: float                  # stage one (the ladder down to lambda)
    turns: tuple[float, ...]            # each yarn over the middle two cycles
    crossings: tuple[int, int]          # with the right yarn outside, of all
    passed: int                         # pairs of silks that passed through each other in stage two
    yarn_windings: float                # stage one: the yarns' windings against the procedure's, largest change
    hole: float                         # d_f: the empty core's radius (min over the middle planes; < 0: silks on the axis)
    ends_moved: float                   # d_f
    ratio: float                        # one cycle over the outline from the side
    inner: tuple[float, float, float]   # D: the innermost yarn's centroid from the axis, plane by plane over the
                                        # middle two cycles: least, median, most (the ends' ring: 1.307 D)


def row(n: int, lam: float, method: str = "8S", band: bool = True) -> Row:
    s = sv.load(n, lam, method)
    m = br.measure(s)
    unit = s.braid.unit
    checks = br.crossing_checks(s)
    wy = np.abs(br.windings(s.yarns.solved) - br.windings(s.yarns.first)).max()
    mid = br.middle(s)
    hole = float(np.linalg.norm(s.nodes[:, mid, 1:], axis=2).min()) - 0.5
    inner_r = np.linalg.norm(br.centroids(s)[:, mid], axis=-1).min(axis=0) / unit
    ends = float(max(np.abs(s.nodes[:, 0] - s.first[:, 0]).max(), np.abs(s.nodes[:, -1] - s.first[:, -1]).max()))
    if band:
        b, t = band_of(s)
        seam_max, seam_median = t.seam_max, t.seam_median
    else:
        b, seam_max, seam_median = Band(width=math.nan, readings=((0, math.nan, math.nan),) * 4), math.nan, math.nan
    return Row(method=method, n=n, lam=lam, outer=m.outer / unit, cycle=m.cycle / unit, side=side_width(s),
               band=b, seam_max=seam_max, seam_median=seam_median, wt=m.ratio, total_over_fl=m.total_over_fl,
               pen=s.report.max_penetration, seconds=s.seconds, seconds_one=s.yarns.report.seconds,
               turns=tuple(float(v) for v in m.turns), crossings=(sum(c.ok for c in checks), len(checks)),
               passed=br.passed_through(s), yarn_windings=float(wy), hole=hole, ends_moved=ends,
               ratio=m.cycle / side_width(s),
               inner=(float(inner_r.min()), float(np.median(inner_r)), float(inner_r.max())))


TABLE_HEADER = ("| λ / D | 組みの外径 / D | 1サイクル ÷ 横から見た輪郭の幅 | 色の帯の傾き（°） | 糸の W/T "
                "| Σℓ / (8NL) | 最大めり込み / d_f | 時間 |\n| --- | --- | --- | --- | --- | --- | --- | --- |")


def table_row(r: Row) -> str:
    return (f"| {r.lam:g} | {r.outer:.3f} | {r.ratio:.3f} | {r.band.angle:+.1f}"
            f"（{r.band.said()}） | {r.wt:.3f} | {r.total_over_fl:.5f} | {r.pen:.1e} "
            f"| {r.seconds / 60:.0f} 分（一段目 {r.seconds_one / 60:.0f} 分） |")


def describe(r: Row) -> str:
    return (f"{r.method} N = {r.n} lambda = {r.lam:g} D: turns over the middle two cycles "
            + " ".join(f"{v:+.3f}" for v in r.turns)
            + f"; crossings {r.crossings[0]} / {r.crossings[1]}; silks passed through {r.passed}; "
              f"yarn windings changed {r.yarn_windings:.1e}; core {r.hole:+.2f} d_f; innermost yarn "
              f"{r.inner[0]:.2f} / {r.inner[1]:.2f} / {r.inner[2]:.2f} D from the axis; ends moved {r.ends_moved:.1e} d_f; "
              f"seam {r.seam_median:.2f} (max {r.seam_max:.2f}) d_f; side {r.side:.2f} d_f")


def solved_rows() -> list[tuple[int, float, str]]:
    """Every row tried: solved, jammed or out of time (`row` raises for the last two)."""
    out = []
    for method in kg.METHODS:
        for n in (3, 10, 19):
            for lam in sv.LADDER:
                braid = kg.make_braid(n, lam, kg.METHODS[method])
                path = os.path.join(sv.CACHE, sv.cache_name(braid))
                kept = (path, path.replace(".npz", ".jammed.txt"), path.replace(".npz", ".timeout.npz"))
                if any(os.path.exists(q) for q in kept):          # solved, jammed or out of time
                    out.append((n, lam, method))
    return out


def main(argv: list[str]) -> None:
    np.seterr(all="ignore")
    if "--per-hand" in argv:                         # stage two's planes a move (kongo.PER_HAND, 3)
        sv.set_per_hand(int(argv[argv.index("--per-hand") + 1]))
    p = photo()
    print(f"photo p.37: width {p.width:.0f} px, band {p.angle:+.1f} deg ({p.said()}); colours "
          + ", ".join("(" + ", ".join(f"{v:.2f}" for v in c) + ")" for c in p.colours))
    print(TABLE_HEADER)
    rows = []
    for n, lam, method in solved_rows():
        try:
            r = row(n, lam, method)
        except (br.Jammed, sv.OutOfTime) as e:
            print(f"| {method} N = {n} λ = {lam:g}: {type(e).__name__} {e} |")
            continue
        rows.append(r)
        print(f"{method} N = {n} " + table_row(r), flush=True)
    for r in rows:
        print(describe(r))


if __name__ == "__main__":
    main(sys.argv[1:])
