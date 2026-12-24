"""Task 127: a first look at a solve (silks or tubes): the cord from its broad face, its edge and the back, in the textbook's colourings. .build/task127/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task127/peek.py NAME [colouring ...]        # HIRAKARA_ORDER=swap: the other order's solves

What reads a solve (`broad`, `yarns`, `unit_of`) is Task 124's.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

one, fr, hd = base.one, base.fr, base.hd
broad = base.by_path("peek124", "task124", "peek.py").broad


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % hd.YARNS if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"])


def unit_of(g: dict) -> float:
    return float(g["unit"])


# the threads as the photos show them, 0-1 (`read_photos.py` reads by hue only)
YELLOW, VIOLET, TEAL = (0.95, 0.66, 0.20), (0.45, 0.20, 0.50), (0.05, 0.55, 0.66)
PINK, SKY = (0.80, 0.50, 0.58), (0.40, 0.60, 0.80)
AS = {"黄": YELLOW, "紫": VIOLET, "青緑": TEAL, "桃": PINK, "水色": SKY}
COLOURINGS = {"figure": tuple(AS[hd.COLOURS[y]] for y in range(12)), "edged": tuple(AS[hd.EDGED[y]] for y in range(12))}        # the 組みはじめ (p.72's photo); p.73, left
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(base.HOME, "peek"), os.path.join(base.HOME, "photo")      # whichever order the solves are of
TAG = "" if hd.ORDER == "book" else hd.ORDER + "-"


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn, deg = unit_of(g), yarns(sh, g), broad(sh)
    wd = {d: lk.width_of(sh, deg + d) / unit for d in (0, 90)}
    print(f"{TAG}{name}: the broad face from {deg:.0f} deg, {wd[0]:.2f} D wide, {wd[90]:.2f} D thick, {wd[0] / wd[90]:.2f}; a dan / width {float(g['lam']) / wd[0]:.3f}")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in (0, 90, 180):
            im = Image.fromarray(lk.drawn(sh, yn, c, deg + d, unit, 200.0 * wd[d % 180] / wd[0], max(12, int(24 / float(g["lam"]) + 1))).astype(np.uint8))
            ims.append((f"{TAG}{name}, {c}, from {deg + d:.0f} deg", im))
    out = Image.new("RGB", (min(1900, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, f"{TAG}{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["figure", "edged"])
