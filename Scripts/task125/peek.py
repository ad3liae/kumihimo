"""Task 125: a first look at a solve: the cord from its broad face, its edge and the back, in the books' colourings. .build/task125/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task125/peek.py NAME [colouring ...]        # KARA_ORDER=swap: the other order's solves

What reads a solve (`broad`, `yarns`, `unit_of`) is Task 124's.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

p124 = base.hd._by_path("peek124", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task124", "peek.py"))
one, fr = base.one, base.fr
broad, yarns, unit_of = p124.broad, p124.yarns, p124.unit_of
SALMON, PALE, CREAM, GREEN = lk.SALMON, lk.PALE, lk.CREAM, lk.GREEN
VIOLET, ORANGE, SKY, SAND = (0.42, 0.16, 0.45), (0.97, 0.62, 0.45), (0.45, 0.76, 0.86), (0.90, 0.71, 0.40)      # the textbook's yarns, as its photos show them
COLOURINGS = {"recipe": (SALMON, PALE) * 4, "figure": (ORANGE, ORANGE, VIOLET, VIOLET) * 2, "ladder": (CREAM,) * 4 + (GREEN, ORANGE) + (CREAM,) * 2,
              "halves": (SKY, SKY, SKY, SAND, SAND, SAND, SAND, SKY)}
lk.COLOURINGS.update(COLOURINGS)
lk.PHOTOS = os.path.join(base.HOME, "photo")      # whichever order the solves are of


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn, deg = unit_of(g), yarns(sh, g), broad(sh)
    wd = {d: lk.width_of(sh, deg + d) / unit for d in (0, 90)}
    print(f"{name}: the broad face from {deg:.0f} deg, {wd[0]:.2f} D wide, {wd[90]:.2f} D thick, {wd[0] / wd[90]:.2f}")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in ((0, 90, 180, 270) if c == which[0] else (0, 180)):
            im = Image.fromarray(lk.drawn(sh, yn, c, deg + d, unit, 200.0 * wd[d % 180] / wd[0], 12).astype(np.uint8))
            ims.append((f"{name}, {c}, from {deg + d:.0f} deg", im))
    out = Image.new("RGB", (min(1900, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, name + ".png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["figure", "recipe"])
