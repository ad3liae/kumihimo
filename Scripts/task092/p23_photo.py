"""Task 092: the recipe book's photo of 平源氏組 (p.23, Hira-genji p.72) read: the width, the pattern's period along
the braid, the share of the width that is navy.

    .build/task075/venv/bin/python Scripts/task092/p23_photo.py

**The photo**: a Kindle screenshot of p.23 (`.build/bookA-genji-photos/bookA-hira-genji-finished.png`, 3584 x 2058,
outside git; the PDF's page is a 1920 x 1836 JPEG at 72 ppi, coarser). The braid lies along the page, the tassel at
the right; a blue (青 155, it looks navy) ground with white (白 169) edges.

**Width**: in columns 50 px wide every 100 px along the braid (x 300 .. 2900), from the top edge (the first row brighter
than TOP_WHITE, the white edge against the grey concrete) to the shadow under the bottom edge (the first row darker
than SHADOW past the navy band; the bottom white edge is in shade, 100-200, the shadow under it 30-60). The median.
**Period**: the brightness along the braid's middle line (the midpoint of the two edges, followed column by column) in
four bands across the navy, its autocorrelation's tallest peak past 40 px, refined by a parabola. **Navy share**: the
rows where more than 15 % of the column is navy (blue - red > 40 and brightness < 110), over the width.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PHOTO = os.path.join(REPO, ".build", "bookA-genji-photos", "bookA-hira-genji-finished.png")
TOP_WHITE = 190.0
SHADOW = 70.0
COLUMNS = range(300, 3000, 100)
Y0, Y1 = 450, 1050


def load(path: str = PHOTO) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(float)


def edges(im: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    """[(x, top, bottom, navy top, navy bottom)] in the photo's px."""
    lum = im.mean(axis=2)
    navy = (im[:, :, 2] - im[:, :, 0] > 40) & (lum < 110)
    out = []
    for xc in COLUMNS:
        L = lum[Y0:Y1, xc - 25:xc + 25].mean(axis=1)
        N = navy[Y0:Y1, xc - 25:xc + 25].mean(axis=1)
        top = next(y for y in range(len(L)) if L[y] > TOP_WHITE)
        rows = np.nonzero(N > 0.15)[0]
        y = int(rows.max()) + 8
        while y < len(L) - 1 and L[y] >= SHADOW:
            y += 1
        out.append((xc, Y0 + top, Y0 + y, Y0 + int(rows.min()), Y0 + int(rows.max())))
    return out


def autocorrelation_period(profile: np.ndarray, kmin: int, kmax: int) -> float:
    """The lag (px, to a parabola's top) of the highest autocorrelation peak between kmin and kmax."""
    pr = profile - profile.mean()
    ac = np.correlate(pr, pr, "full")[len(pr) - 1:]
    ac /= ac[0]
    peaks = [k for k in range(kmin, min(kmax, len(ac) - 1)) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1]]
    if not peaks:
        return float("nan")
    k = max(peaks, key=lambda q: ac[q])
    a, b, c = ac[k - 1], ac[k], ac[k + 1]
    return k + 0.5 * (a - c) / (a - 2.0 * b + c)


BANDS = ((-90, -45), (-45, 0), (0, 45), (45, 90))     # px of the photo, about the braid's middle (its width 278 px)


def period(im: np.ndarray, e: list) -> list[tuple[tuple[int, int], float]]:
    lum = im.mean(axis=2)
    xs = np.arange(COLUMNS.start, COLUMNS.stop - 100)
    mid = np.interp(xs, [q[0] for q in e], [(q[1] + q[2]) / 2.0 for q in e])
    out = []
    for band in BANDS:
        pr = np.array([lum[int(m) + band[0]:int(m) + band[1], x].mean() for x, m in zip(xs, mid)])
        out.append((band, autocorrelation_period(pr, 40, 400)))
    return out


def model_period(img: Image.Image, mid_row: float, width_px: float) -> list[tuple[tuple[float, float], float]]:
    """The photo's reading on a picture of the model drawn from the broad face (x to the right): the same bands, as
    fractions of the width, the same lags (40-400 px of a 278 px width)."""
    lum = np.asarray(img.convert("RGB")).astype(float).mean(axis=2)
    k = width_px / 278.0
    out = []
    for band in BANDS:
        a, b = int(round(mid_row + band[0] * k)), int(round(mid_row + band[1] * k))
        pr = lum[a:b, :].mean(axis=0)
        out.append(((band[0] / 278.0, band[1] / 278.0), autocorrelation_period(pr, int(40 * k), int(400 * k))))
    return out


def read() -> dict:
    im = load()
    e = edges(im)
    widths = np.array([q[2] - q[1] for q in e])
    navy = np.array([q[4] - q[3] for q in e])
    per = period(im, e)
    p = float(np.median([v for _, v in per]))
    w = float(np.median(widths))
    return dict(size=im.shape[1::-1], width=w, width_q=(float(np.percentile(widths, 10)), float(np.percentile(widths, 90))),
                navy=float(np.median(navy)), period=p, periods=per, period_over_width=p / w,
                navy_share=float(np.median(navy / widths)), edges=e)


TEXTBOOK = os.path.join(REPO, ".build", "task092", "pages", "tb96-braid.png")   # p.96's head, 300 dpi, outside git
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"


def textbook_read(path: str = TEXTBOOK) -> dict:
    """The textbook's photo (p.96's head, 300 dpi, the braid along the page, the wrapping at the right) read the same
    way: the width where the column is coloured (saturation > 40) or dark (< 150) against the white page, the period
    in the same four bands (as fractions of the width) between x 20 and 1340 (before the wrapping)."""
    im = load(path)
    sat = im.max(axis=2) - im.min(axis=2)
    lum = im.mean(axis=2)
    tops, bots = [], []
    for xc in range(30, 1330, 20):
        col = (sat[:, xc - 5:xc + 5].mean(axis=1) > 40) | (lum[:, xc - 5:xc + 5].mean(axis=1) < 150)
        rows = np.nonzero(col[5:-5])[0] + 5
        tops.append(rows.min())
        bots.append(rows.max())
    w = float(np.median(np.array(bots) - np.array(tops)))
    mid = float(np.median((np.array(bots) + np.array(tops)) / 2.0))
    k = w / 278.0
    per = []
    for band in BANDS:
        a, b = int(round(mid + band[0] * k)), int(round(mid + band[1] * k))
        per.append(autocorrelation_period(lum[a:b, 20:1340].mean(axis=0), int(40 * k), int(400 * k)))
    p = float(np.median(per))
    return dict(width=w, periods=per, period=p, period_over_width=p / w)


def photo_strip(width_px: float, length_in_widths: float = 6.0) -> Image.Image:
    """The recipe photo's braid, a piece `length_in_widths` widths long from x = 1200, scaled so its width is
    width_px (the start of braiding unknown: the tassel is at the right, see the results)."""
    r = read()
    e = r["edges"]
    w = r["width"]
    x0 = 1200
    top = min(q[1] for q in e if x0 <= q[0] <= x0 + length_in_widths * w) - 0.25 * w
    bot = max(q[2] for q in e if x0 <= q[0] <= x0 + length_in_widths * w) + 0.25 * w
    img = Image.open(PHOTO).convert("RGB").crop((x0, int(top), int(x0 + length_in_widths * w), int(bot)))
    k = width_px / w
    return img.resize((int(img.width * k), int(img.height * k)))


def textbook_strip(width_px: float, length_in_widths: float = 6.0) -> Image.Image:
    """The textbook's braid, a piece `length_in_widths` widths long from x = 20, scaled so its width is width_px."""
    t = textbook_read()
    w = t["width"]
    img = Image.open(TEXTBOOK).convert("RGB")
    mid = 70.0
    img = img.crop((20, int(mid - 0.75 * w), int(20 + length_in_widths * w), int(mid + 0.75 * w)))
    k = width_px / w
    return img.resize((int(img.width * k), int(img.height * k)))


def model_strip(img: Image.Image, width_px_in: float, width_px: float, length_in_widths: float = 6.0) -> Image.Image:
    """A picture of the model from the broad face (its braid width_px_in px, centred), cut to the photo strip's frame."""
    mid = img.height / 2.0
    cut = img.crop((0, int(mid - 0.75 * width_px_in), int(length_in_widths * width_px_in), int(mid + 0.75 * width_px_in)))
    k = width_px / width_px_in
    return cut.resize((int(cut.width * k), int(cut.height * k)))


def compare(items: list[tuple[str, Image.Image]], path: str, gap: int = 12) -> str:
    """Pictures one under another on white, each under its label."""
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 18)
    width = max(im.width for _, im in items)
    height = sum(im.height + 26 + gap for _, im in items)
    out = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(out)
    y = 0
    for label, im in items:
        d.text((4, y + 2), label, fill=(0, 0, 0), font=font)
        out.paste(im, (0, y + 26))
        y += im.height + 26 + gap
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


def main(argv: list[str]) -> None:
    r = read()
    print(f"photo {r['size'][0]} x {r['size'][1]} px")
    print(f"width {r['width']:.0f} px (10-90 %: {r['width_q'][0]:.0f}-{r['width_q'][1]:.0f}), navy band {r['navy']:.0f} px, "
          f"navy share of the width {r['navy_share']:.2f}")
    print("period by band: " + ", ".join(f"{b}: {v:.1f}" for b, v in r["periods"]))
    print(f"period {r['period']:.1f} px, period / width {r['period_over_width']:.3f}")
    t = textbook_read()
    print(f"textbook p.96: width {t['width']:.0f} px, period by band " + ", ".join(f"{v:.1f}" for v in t["periods"]) +
          f", period {t['period']:.1f} px, period / width {t['period_over_width']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
