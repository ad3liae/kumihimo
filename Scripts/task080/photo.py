"""Task 080: the maru-yotsu photographs read again, from the books' PDFs.

    .build/task075/venv/bin/python Scripts/task080/photo.py           # render the pages, measure, print

**The pages.** The recipe book (うつくしい組ひもと小物のレシピ) is a PDF of 99 pages, each one JPEG of
1920 x 1836 px at 72 ppi: book page = PDF page - 2 (docs/sources.md). Rendering it at 72 dpi gives
every pixel there is; a higher dpi only interpolates. The Kindle page Task 054 measured
(.build/task054/source/bookA-p10-maru-yotsu-photograph.png, 1575 x 1506) is this same page at
1575 / 1920 = 0.820 of the size, with no offset (`register`). The textbook (かわいい組ひもの教科書)
is the author's 600 dpi scan, PDF page = book page.

**One cycle over the width** is Task 054's reading (measurement procedure 6 as far as it goes on
this braid, docs/measurement-procedures.md "色の周期が無い配色では、組み目の周期を読む"): the
outline is the rows whose brightness varies over a block of columns by more than 20 levels, the
width the median over the blocks; the period the first peak of the autocorrelation of the centre
strip (the width's +-22 %), to a fifth of a pixel. The same code, on the page turned upright as
Task 054 turned it; on the PDF the windows and the block are Task 054's times 1920 / 1575.

**Which way the fibres run** (new here): the structure tensor of the brightness with the shading
taken out (the brightness less its Gaussian blur of HIGH_PASS px), its gradient at FIBRE_SIGMA px
and summed over FIBRE_RHO px; the fibres run square to the gradient. Averaged as doubled angles,
weighted by the coherence, over a region (the 藤 by its hue, in the centre strip, ...). Angles are
from the braid's axis on the page, **up to the right positive** (the braid lies along the page,
tassel to the right; on the textbook's page the axis's own slope is taken off). The three lengths
are for photo b in the PDF (72 px across); `scale` multiplies them for another width.
"""
from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy import ndimage as nd

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(_HERE, "..", ".."))
SOURCES = os.path.join(REPO, ".build", "sources")
RECIPE = os.path.join(SOURCES, "うつくしい組ひもと小物のレシピ.pdf")
TEXTBOOK = os.path.join(SOURCES, "かわいい組ひもの教科書.pdf")
PAGES = os.path.join(REPO, ".build", "task080", "pages")
KINDLE_P10 = os.path.join(REPO, ".build", "task054", "source", "bookA-p10-maru-yotsu-photograph.png")

RECIPE_OFFSET = 2                   # the recipe book's page = its PDF page - 2
RECIPE_DPI = 72                     # the PDF's own pixels (one 1920 x 1836 JPEG a page at 72 ppi)
KINDLE_SCALE = 1920 / 1575          # the PDF page over the Kindle page Task 054 measured

# ------------------------------------------------------------------------- pages


def page_png(book: str, page: int, dpi: int, crop: tuple[int, int, int, int] | None = None) -> str:
    """The book's page (the book's own number) as a PNG in .build/task080/pages, made with
    pdftoppm when it is not there. crop = (x, y, w, h) in pixels at that dpi."""
    pdf, pdf_page, name = ((RECIPE, page + RECIPE_OFFSET, "recipe") if book == "recipe"
                           else (TEXTBOOK, page, "textbook"))
    tag = f"{name}-p{page:03d}-r{dpi}" + (f"-{crop[0]}-{crop[1]}-{crop[2]}x{crop[3]}" if crop else "")
    out = os.path.join(PAGES, tag + ".png")
    if not os.path.exists(out):
        os.makedirs(PAGES, exist_ok=True)
        cmd = ["pdftoppm", "-f", str(pdf_page), "-l", str(pdf_page), "-r", str(dpi), "-png", "-singlefile"]
        if crop:
            cmd += ["-x", str(crop[0]), "-y", str(crop[1]), "-W", str(crop[2]), "-H", str(crop[3])]
        subprocess.run(cmd + [pdf, out[:-4]], check=True)
    return out


def rgb(path: str) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(float)


def register(kindle: str = KINDLE_P10, pdf_page: str | None = None, reach: int = 4) -> tuple[int, int, float, float]:
    """The Kindle page against the PDF page shrunk to the Kindle's size: the shift (dx, dy) with the
    least mean absolute difference, that difference, and the one at no shift (grey levels)."""
    k = np.asarray(Image.open(kindle).convert("L")).astype(float)
    p = Image.open(pdf_page or page_png("recipe", 10, RECIPE_DPI)).convert("L")
    q = np.asarray(p.resize((k.shape[1], k.shape[0]), Image.LANCZOS)).astype(float)
    m = reach + 6
    best = None
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = float(np.abs(k[m + dy:-m + dy, m + dx:-m + dx] - q[m:-m, m:-m]).mean())
            if best is None or d < best[2]:
                best = (dx, dy, d)
    return best[0], best[1], best[2], float(np.abs(k[m:-m, m:-m] - q[m:-m, m:-m]).mean())


# ------------------------------------------- one cycle over the width (Task 054's reading)

# Task 054's windows on the Kindle page turned upright (Scripts/task054/measure_photograph.py):
# (name, left, right, top, bottom); columns across the braid, rows along it, tassel at the bottom.
WINDOWS_054 = (("a", 855, 975, 20, 700), ("b", 615, 735, 20, 950), ("c", 375, 495, 20, 850))
BLOCK_054, THRESHOLD_054, SHORTEST_054 = 60, 20.0, 20
CENTRE_FRACTION = 0.22


@dataclass(frozen=True)
class Period:
    name: str
    width: float                    # px: the outline, median over the blocks
    p10: float
    p90: float
    period: float                   # px: the first peak of the centre strip's autocorrelation
    peak: float                     # its height (1 at no shift)

    @property
    def ratio(self) -> float:
        return self.period / self.width


def _outline(value: np.ndarray, block: int, threshold: float):
    widths, middles = [], []
    for start in range(0, value.shape[0] - block, block // 2):
        inside = np.flatnonzero(value[start:start + block].std(0) > threshold)
        if len(inside) < 5:
            continue
        widths.append(inside[-1] - inside[0] + 1)
        middles.append((inside[-1] + inside[0]) / 2)
    return float(np.median(widths)), float(np.median(middles)), np.percentile(widths, [10, 90])


def first_peak(signal: np.ndarray, shortest: int) -> tuple[float, float]:
    """Task 054's: the first local maximum of the autocorrelation past `shortest`, by the parabola
    through its top."""
    x = signal - signal.mean()
    full = np.correlate(x, x, "full")[len(x) - 1:]
    full = full / full[0]
    for lag in range(shortest, len(full) // 3):
        if full[lag] > 0 and full[lag] >= full[lag - 1] and full[lag] >= full[lag + 1]:
            a, b, c = full[lag - 1], full[lag], full[lag + 1]
            curve = a - 2 * b + c
            return lag + (0.5 * (a - c) / curve if curve != 0 else 0.0), float(b)
    return float("nan"), float("nan")


def periods(path: str, scale: float = 1.0, block: int | None = None, threshold: float = THRESHOLD_054,
            fraction: float = CENTRE_FRACTION) -> list[Period]:
    """Task 054's reading of the three braids, its windows and lengths times `scale` (1 on the
    Kindle page, KINDLE_SCALE on the PDF page)."""
    turned = np.asarray(Image.open(path).convert("RGB").transpose(Image.Transpose.ROTATE_270)).astype(float)
    h = turned.shape[1]
    block = block or int(round(BLOCK_054 * scale))
    out = []
    for name, left, right, top, bottom in WINDOWS_054:
        if scale != 1.0:
            # Task 054's turned columns are the Kindle page's rows 1505 - column; scale those rows
            rows = ((1505 - right) * scale, (1505 - left) * scale)
            left, right = int(round(h - 1 - rows[1])), int(round(h - 1 - rows[0]))
            top, bottom = int(round(top * scale)), int(round(bottom * scale))
        value = turned[top:bottom, left:right].mean(2)
        width, middle, spread = _outline(value, block, threshold)
        half = int(width * fraction)
        strip = value[:, int(middle) - half:int(middle) + half]
        strip = strip - strip.mean(0, keepdims=True)
        period, peak = first_peak(strip.mean(1), int(round(SHORTEST_054 * scale)))
        out.append(Period(name, width, float(spread[0]), float(spread[1]), period, peak))
    return out


# -------------------------------------------------------------- which way the fibres run

@dataclass(frozen=True)
class Lengths:
    """The structure tensor's lengths, in px for a braid PHOTO_B_WIDTH across (times `scale`)."""
    name: str
    high_pass: float                # the shading taken out: the brightness less its blur of this
    sigma: float                    # the gradient's scale
    rho: float                      # the tensor summed over this


# FINE reads the fibres themselves (photo b in the PDF: striations 2-3 px apart). COARSE reads the
# streaks a bump wide, the one the textbook's small printed photograph has (its fibres are not
# resolved); on photo b the two agree within a degree.
FINE = Lengths("細かい（繊維）", 2.0, 0.7, 2.0)
COARSE = Lengths("粗い（山の筋）", 6.0, 1.5, 5.0)
PHOTO_B_WIDTH = 72.0                # px, photo b in the PDF: the lengths are for this
COHERENT = 0.3                      # a pixel counts in the quartiles when its coherence is at least this


@dataclass(frozen=True)
class Fibres:
    """Which way the fibres run in a region: degrees from the braid's axis, up to the right positive."""
    mean: float                     # doubled-angle mean, weighted by the coherence
    q25: float                      # quartiles of the coherent pixels' angles
    median: float
    q75: float
    up: float                       # the coherent pixels' share that run up to the right
    pixels: int                     # in the region

    def line(self) -> str:
        return (f"{self.mean:+.1f}°（四分位 {self.q25:+.1f}〜{self.median:+.1f}〜{self.q75:+.1f}°、"
                f"右上がり {100 * self.up:.0f}%、{self.pixels} px）")


def fibres(px: np.ndarray, region: np.ndarray, scale: float = 1.0, axis: float = 0.0,
           lengths: Lengths = FINE) -> Fibres:
    """The structure tensor's fibre direction over `region` (bool, the shape of px[..., 0]): the
    fibres run square to the brightness's gradient. `axis` (degrees, up to the right positive) is
    the braid's own slope on the page, taken off."""
    grey = px.mean(2)
    grey = grey - nd.gaussian_filter(grey, lengths.high_pass * scale)
    gx = nd.gaussian_filter(grey, lengths.sigma * scale, order=(0, 1))
    gy = nd.gaussian_filter(grey, lengths.sigma * scale, order=(1, 0))
    rho = lengths.rho * scale
    jxx, jyy, jxy = (nd.gaussian_filter(g, rho) for g in (gx * gx, gy * gy, gx * gy))
    tr = np.maximum(jxx + jyy, 1e-12)
    coh = np.sqrt((jxx - jyy) ** 2 + 4.0 * jxy ** 2) / tr
    # the gradient's doubled angle, y up, is atan2(-2 jxy, jxx - jyy); the fibres' is that + 180
    c2, s2 = -(jxx - jyy) / tr, 2.0 * jxy / tr
    w = coh * region
    mean = 0.5 * np.degrees(np.arctan2((s2 * w).sum(), (c2 * w).sum())) - axis
    angle = (0.5 * np.degrees(np.arctan2(s2, c2)) - axis + 90.0) % 180.0 - 90.0
    a = angle[region & (coh >= COHERENT)]
    q = np.percentile(a, [25, 50, 75]) if len(a) else [np.nan] * 3
    return Fibres(mean=float((mean + 90.0) % 180.0 - 90.0), q25=float(q[0]), median=float(q[1]), q75=float(q[2]),
                  up=float((a > 0).mean()) if len(a) else np.nan, pixels=int(region.sum()))


# ------------------------------------------------------------------ regions on a horizontal braid

def _blurred(px: np.ndarray, blur: float) -> np.ndarray:
    return np.stack([nd.gaussian_filter(px[..., i], blur) for i in range(3)], -1)


def hue_mask(px: np.ndarray, blur: float = 1.5, rg: float = 6.0, bg: float = 4.0) -> np.ndarray:
    """The 藤 (or the textbook's purple): red and blue both above green, after a blur of `blur` px."""
    b = _blurred(px, blur)
    m = (b[..., 0] - b[..., 1] > rg) & (b[..., 2] - b[..., 1] > bg)
    return nd.binary_fill_holes(nd.binary_opening(m, iterations=1))


def green_mask(px: np.ndarray, blur: float = 1.5, margin: float = 4.0) -> np.ndarray:
    b = _blurred(px, blur)
    m = (b[..., 1] - b[..., 0] > margin) & (b[..., 1] - b[..., 2] > margin)
    return nd.binary_fill_holes(nd.binary_opening(m, iterations=1))


def white_mask(px: np.ndarray, blur: float = 1.5, chroma: float = 18.0, value: float = 120.0) -> np.ndarray:
    """Photo b's white (163): little colour. Inside the outline only (the concrete is as grey)."""
    b = _blurred(px, blur)
    return ((b.max(2) - b.min(2)) < chroma) & (b.mean(2) > value)


@dataclass(frozen=True)
class Outline:
    """A braid lying along the image: its top and bottom row at every column (Task 054's texture
    rule over blocks of columns, interpolated), the width (median over the blocks) and the axis's
    slope (degrees, up to the right positive, from a line through the blocks' middles)."""
    top: np.ndarray
    bottom: np.ndarray
    width: float
    axis: float

    @property
    def middle(self) -> np.ndarray:
        return 0.5 * (self.top + self.bottom)

    def band(self, shape, lo: float, hi: float) -> np.ndarray:
        """The rows from middle + lo x width to middle + hi x width (rows down positive)."""
        rows = np.arange(shape[0])[:, None]
        d = (rows - self.middle[None, :]) / self.width
        return (d >= lo) & (d <= hi)


def outline(px: np.ndarray, block: int, threshold: float = THRESHOLD_054) -> Outline:
    value = px.mean(2)
    xs, tops, bottoms = [], [], []
    for start in range(0, value.shape[1] - block + 1, block // 2):
        inside = np.flatnonzero(value[:, start:start + block].std(1) > threshold)
        if len(inside) < 5:
            continue
        xs.append(start + block / 2.0)
        tops.append(inside[0])
        bottoms.append(inside[-1])
    xs, tops, bottoms = map(np.asarray, (xs, tops, bottoms))
    cols = np.arange(value.shape[1])
    slope = np.polyfit(xs, 0.5 * (tops + bottoms), 1)[0] if len(xs) > 1 else 0.0
    return Outline(top=np.interp(cols, xs, tops).astype(float), bottom=np.interp(cols, xs, bottoms).astype(float),
                   width=float(np.median(bottoms - tops + 1)), axis=float(-np.degrees(np.arctan(slope))))


CENTRE = (-CENTRE_FRACTION, CENTRE_FRACTION)
UPPER_EDGE = (-0.5, -CENTRE_FRACTION)
LOWER_EDGE = (CENTRE_FRACTION, 0.5)


@dataclass(frozen=True)
class Region:
    label: str
    colour: str                     # "fuji", "white", "green", "purple" or "all"
    rows: tuple[float, float]       # of the width, from the middle, down positive


def mask_of(px: np.ndarray, o: Outline, r: Region) -> np.ndarray:
    colour = {"fuji": lambda: hue_mask(px), "purple": lambda: hue_mask(px, rg=20.0, bg=20.0),
              "white": lambda: white_mask(px), "green": lambda: green_mask(px),
              "all": lambda: np.ones(px.shape[:2], bool)}[r.colour]()
    return colour & o.band(px.shape, *r.rows)


@dataclass(frozen=True)
class Reading:
    name: str
    width: float                    # px, the outline
    axis: float                     # degrees, the braid's slope on the page (taken off)
    rows: tuple[tuple[Region, Lengths, Fibres], ...]

    def get(self, label: str, lengths: Lengths = FINE) -> Fibres:
        return next(f for r, l, f in self.rows if r.label == label and l == lengths)


def read_braid(px: np.ndarray, name: str, regions, block: int | None = None, threshold: float = THRESHOLD_054,
               blur: float = 0.0, readings=(FINE, COARSE)) -> Reading:
    """Every region in every reading. `blur` (px) is applied before both the outline and the
    tensor (the textbook's print screen); the colour masks blur by themselves."""
    work = _blurred(px, blur) if blur else px
    o = outline(work, block or int(round(BLOCK_054 * KINDLE_SCALE)), threshold)
    scale = o.width / PHOTO_B_WIDTH
    out = []
    for r in regions:
        region = mask_of(work, o, r)
        for lengths in readings:
            out.append((r, lengths, fibres(work, region, scale, o.axis, lengths)))
    return Reading(name, o.width, o.axis, tuple(out))


REGIONS_B = (
    Region("藤・中心の帯", "fuji", CENTRE),
    Region("藤・見えている全部", "fuji", (-0.5, 0.5)),
    Region("白・上の縁", "white", UPPER_EDGE),
    Region("白・下の縁", "white", LOWER_EDGE),
)
REGIONS_ONE_COLOUR = (
    Region("中心の帯", "all", CENTRE),
    Region("上の半分", "all", (-0.4, -0.05)),
    Region("下の半分", "all", (0.05, 0.4)),
)
REGIONS_TEXTBOOK = (
    Region("紫・中心の帯", "purple", CENTRE),
    Region("紫・見えている全部", "purple", (-0.5, 0.5)),
    Region("緑・上の縁", "green", UPPER_EDGE),
    Region("緑・下の縁", "green", LOWER_EDGE),
)

# Windows on the page as it lies (rows across the braid, columns along it), x0, y0, x1, y1.
# Recipe book p.10 in the PDF: Task 054's windows times KINDLE_SCALE (the body left of the binding).
RECIPE_P10 = {"a": (24, 647, 853, 793), "b": (24, 940, 1158, 1086), "c": (24, 1232, 1036, 1379)}
# The textbook p.52 headline photograph at 600 dpi (pdftoppm -x -y -W -H), and the body inside it
# (left of the binding, x < 2550). Its paper is plain, so the outline's texture threshold is 10.
TEXTBOOK_HEAD_CROP = (0, 700, 3000, 400)
TEXTBOOK_BODY = (300, 60, 2500, 300)
TEXTBOOK_BLUR = 1.0                 # px at 600 dpi: the print's screen
TEXTBOOK_THRESHOLD = 10.0


def recipe_p10() -> np.ndarray:
    return rgb(page_png("recipe", 10, RECIPE_DPI))


def crop(page: np.ndarray, box) -> np.ndarray:
    x0, y0, x1, y1 = box
    return page[y0:y1, x0:x1]


def read_recipe(page: np.ndarray | None = None) -> list[Reading]:
    page = recipe_p10() if page is None else page
    return [read_braid(crop(page, RECIPE_P10[key]), f"レシピ本 p.10 写真 {key}", regions)
            for key, regions in (("a", REGIONS_ONE_COLOUR), ("b", REGIONS_B), ("c", REGIONS_ONE_COLOUR))]


def read_kindle_b() -> Reading:
    """The same reading of photo b on the Kindle page (Task 054's source), at its own size."""
    box = tuple(int(round(v / KINDLE_SCALE)) for v in RECIPE_P10["b"])
    return read_braid(crop(rgb(KINDLE_P10), box), "Kindle の写し p.10 写真 b", REGIONS_B, block=BLOCK_054)


def read_textbook() -> Reading:
    """教科書 p.52's headline photograph (600 dpi)."""
    px = crop(rgb(page_png("textbook", 52, 600, TEXTBOOK_HEAD_CROP)), TEXTBOOK_BODY)
    return read_braid(px, "教科書 p.52 頁頭の写真", REGIONS_TEXTBOOK, block=73, threshold=TEXTBOOK_THRESHOLD,
                      blur=TEXTBOOK_BLUR)


def print_reading(r: Reading) -> None:
    print(f"  {r.name}: width {r.width:.0f} px, axis {r.axis:+.2f}° (taken off)")
    for region, lengths, f in r.rows:
        print(f"    {region.label}・{lengths.name}: {f.line()}")


def main() -> None:
    np.seterr(all="ignore")
    for book, page, dpi in (("recipe", 10, RECIPE_DPI), ("recipe", 56, RECIPE_DPI), ("textbook", 52, 300)):
        print("page:", os.path.relpath(page_png(book, page, dpi), REPO))
    print("page:", os.path.relpath(page_png("textbook", 52, 600, TEXTBOOK_HEAD_CROP), REPO))
    dx, dy, best, none = register()
    print(f"\nKindle p.10 against the PDF page shrunk by 1575/1920: best shift ({dx}, {dy}) px, "
          f"mean |difference| {best:.2f} (no shift {none:.2f}) grey levels")
    print("\none cycle over the width (Task 054's reading)")
    pdf = page_png("recipe", 10, RECIPE_DPI)
    for label, path, scale in (("Kindle (Task 054)", KINDLE_P10, 1.0), ("PDF", pdf, KINDLE_SCALE)):
        for p in periods(path, scale):
            print(f"  {label} {p.name}: width {p.width:.1f} px (p10-p90 {p.p10:.0f}-{p.p90:.0f}), "
                  f"period {p.period:.2f} px (peak {p.peak:.2f}), period / width {p.ratio:.3f}")
    for label, path, scale in (("Kindle", KINDLE_P10, 1.0), ("PDF", pdf, KINDLE_SCALE)):
        ratios = []
        for block in (0.8, 1.0, 1.2):
            for threshold in (20.0, 25.0, 30.0):
                for fraction in (0.15, 0.22, 0.30):
                    p = periods(path, scale, int(round(BLOCK_054 * scale * block)), threshold, fraction)[1]
                    ratios.append((p.ratio, p.width, p.period))
        r = np.array(ratios)
        print(f"  {label} b, block x0.8-1.2, threshold 20-30, strip +-0.15-0.30 (27 readings): period / width "
              f"{r[:, 0].min():.3f}-{r[:, 0].max():.3f}; width {r[:, 1].min():.1f}-{r[:, 1].max():.1f} px; "
              f"period {r[:, 2].min():.2f}-{r[:, 2].max():.2f} px")
    print("\nwhich way the fibres run (degrees from the axis, up to the right positive)")
    for r in read_recipe() + [read_kindle_b(), read_textbook()]:
        print_reading(r)


if __name__ == "__main__":
    main()
