"""Task 084: the photograph compared against, measured -- the recipe book p.8, 7 yatsu-kongo S (and 8 Z, a).

    .build/task075/venv/bin/python Scripts/task084/recipe_photo.py

『うつくしい組ひもと小物のレシピ』p.8 is the PDF's page 10 (`.build/sources/`, outside git: `docs/sources.md`), one
JPEG of 1920 x 1836 px (72 ppi). It is taken out as it is (`pdfimages -j`, no resampling) into
`.build/task084/recipe/`. The braids stand on concrete; **7 八つ金剛組S** is the rightmost, **8 八つ金剛組Z** a the
one left of it (the instructions, 2.).

**Measured with measuring procedure 6 (`docs/measurement-procedures.md`), Task 031's code unchanged**
(`Scripts/task031/measure_photographs.py`): the braid cut from the concrete (`braidness`, `body`), the centre strip
(+-22 % of the width, the perspective correction) straightened (`strip`), the colour bands' angle (`colour_angle`:
unblurred, then blurred by 0.13, 0.26, 0.39 of the width as Task 071 scaled Task 031's 31, 61, 91 px; the reading is
the median of the three blurred), the strip sheared by its slant (`band_slope`, `sheared`) and the colour's period
read down it (`colour_signal`, `turn_length`). One cycle is the colour's period / 4: the colouring is yellow, yellow,
orange, orange round the stand (p.54's figure: 105 north and south, 108 east and west) and the table carries every
thread three places a cycle, so a place comes back to its colour in c / gcd(c, s) = 4 / gcd(4, 3) = 4 cycles
(procedure 6, step 6, written for exactly these braids).

**The page is small**: a braid is about 60 px across here. Procedure 6 warns that on the spread (60-78 px) the same
steps gave the stripe's sign reversed, and to use the zoom (230-260 px). So the same steps are also run on Task 031's
zoom of the same page (`.build/task031-photos/bookA-p8-9-zoom-b-a-S.png`, where Task 031 read S +54.5 deg and 0.403,
Z-a -51 deg and 0.506), and both are printed. Signs: standing, falling to the right (\\) positive (procedure 6), which
no turn in the picture changes; only a mirror does.

The picture is laid down (turned a quarter counter-clockwise: the tassel, at the top of the page, to the left):
`.build/task084/recipe/p8-7S-lying.png`.
"""
from __future__ import annotations

import os
import subprocess
import sys

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(_HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "Scripts", "task031"))
import measure_photographs as mp  # noqa: E402  (Task 031's; nothing else in this repo has that name)

PDF = os.path.join(REPO, ".build", "sources", "うつくしい組ひもと小物のレシピ.pdf")
OUT = os.path.join(REPO, ".build", "task084", "recipe")
PAGE = 10                                   # the PDF's page of the book's p.8
ZOOM = os.path.join(REPO, mp.PHOTO)          # Task 031's zoom of the same page
BLUR_FRACTIONS = (0.13, 0.26, 0.39)          # Task 071's
CYCLES_PER_COLOUR_TURN = 4                   # procedure 6, step 6 (above)

# Each braid on the page (columns of the 1920 px image), wide enough to hold it and no part of its neighbour.
ON_PAGE = [("8 八つ金剛組Z a", 930, 1180), ("7 八つ金剛組S", 1220, 1500)]
ON_ZOOM = [("8 八つ金剛組Z a", 1150, 1720), ("7 八つ金剛組S", 2060, 2680)]     # Task 031's windows


def page_image() -> str:
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"p{PAGE}-000.jpg")
    if not os.path.exists(path):
        subprocess.run(["pdfimages", "-f", str(PAGE), "-l", str(PAGE), "-j", PDF, os.path.join(OUT, f"p{PAGE}")],
                       check=True)
    return path


def measure(image: Image.Image, left: int, right: int) -> dict:
    pixels = np.asarray(image).astype(float)
    score = mp.braidness(image)
    rows, edges, width = mp.body(score, left, right)
    patch = mp.strip(pixels, rows, edges, width)
    blurs = [1] + [max(1, int(round(f * width)) | 1) for f in BLUR_FRACTIONS]
    readings = [(b,) + mp.colour_angle(patch, b) for b in blurs]
    slope, down, across = mp.band_slope(patch)
    turn, strength = mp.turn_length(mp.colour_signal(mp.sheared(patch, slope)))
    return dict(rows=(rows[0], rows[-1], len(rows)), width=width, readings=readings,
                angle=float(np.median([a for _, a, _ in readings[1:]])),
                turn=turn, strength=strength, per_width=turn / width,
                cycle_per_width=turn / width / CYCLES_PER_COLOUR_TURN, edges=edges)


def lying(image: Image.Image, m: dict, path: str) -> None:
    """The braid's body cut out with a margin and turned a quarter counter-clockwise (the top of the page to the left)."""
    r0, r1, _ = m["rows"]
    xs = [m["edges"][r][0] for r in range(r0, r1 + 1) if r in m["edges"]] + \
         [m["edges"][r][1] for r in range(r0, r1 + 1) if r in m["edges"]]
    pad = int(m["width"])
    box = (max(0, min(xs) - pad), r0, min(image.width, max(xs) + pad), r1 + 1)
    image.crop(box).transpose(Image.Transpose.ROTATE_90).save(path)


def main() -> None:
    page = Image.open(page_image()).convert("RGB")
    zoom = Image.open(ZOOM).convert("RGB") if os.path.exists(ZOOM) else None
    print(f"レシピ本 p.8（PDF {PAGE} 頁、{page.width} x {page.height} px）と Task 031 の拡大（{zoom.size if zoom else '無い'}）")
    print("| 写真 | 紐 | 本体の行 | 紐の幅（px） | 色の帯の向き（ぼかし無し / 3つ、°） | 読み（°） | 色の縦周期（px） | 周期 ÷ 幅 | 1サイクル ÷ 幅 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for label, image, braids in (("PDF 10 頁", page, ON_PAGE), ("031 の拡大", zoom, ON_ZOOM)):
        if image is None:
            continue
        for name, left, right in braids:
            m = measure(image, left, right)
            said = " / ".join(f"{a:+.1f}" for _, a, _ in m["readings"])
            print(f"| {label} | {name} | {m['rows'][0]}–{m['rows'][1]}（{m['rows'][2]}） | {m['width']:.0f} | {said} "
                  f"| {m['angle']:+.1f} | {m['turn']:.1f}（峰 {m['strength']:.2f}） | {m['per_width']:.3f} "
                  f"| {m['cycle_per_width']:.3f} |", flush=True)
            if label == "PDF 10 頁" and name.startswith("7"):
                lying(image, m, os.path.join(OUT, "p8-7S-lying.png"))
    print(f"横にした写真: {os.path.join(OUT, 'p8-7S-lying.png')}")


if __name__ == "__main__":
    main()
