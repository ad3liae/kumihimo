"""Task 133: a first look at a solve (silks or tubes): the cord in the books' colourings, the four pairs each its own colour, or a colour a thread. .build/task133/<braid>/peek/<name>.png

    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/peek.py NAME [colouring ...]

**The colourings**, a pair one colour in all but `each`:
- `figure`: the textbook's 組みはじめ and its heading's photo: one pair pink (`hands.PINK`), the rest teal.
- `recipe` (鎖つなぎ組 alone): the recipe book's p.46: upright and flat 131, left diagonal 129, right diagonal 101.
- `pairs`: 縦 red, 横 yellow, 左斜め green, 右斜め blue.
- `each`: every thread its own.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

one, fr, hd = base.one, base.fr, base.hd
AS = {"桃": (0.91, 0.32, 0.58), "青緑": (0.10, 0.62, 0.74), "131": (0.93, 0.62, 0.55), "129": (0.93, 0.80, 0.86), "101": (0.95, 0.94, 0.93),
      "縦": (0.90, 0.25, 0.25), "横": (0.95, 0.80, 0.30), "左斜め": (0.40, 0.72, 0.35), "右斜め": (0.30, 0.50, 0.90)}
RECIPE = {"縦": "131", "横": "131", "左斜め": "129", "右斜め": "101"}
NAMES = {"figure": hd.figures_colours(base.ORDER), "recipe": tuple(RECIPE[hd.WAY_OF[y]] for y in range(hd.YARNS)), "pairs": tuple(hd.WAY_OF[y] for y in range(hd.YARNS))}
COLOURINGS = {k: tuple(AS[n] for n in v) for k, v in NAMES.items()}
COLOURINGS["each"] = tuple(tuple(np.array(c) / 255.0) for c in ((230, 60, 60), (240, 150, 40), (240, 220, 90), (110, 185, 70), (40, 160, 150), (60, 120, 210), (120, 80, 190), (240, 150, 190)))
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(one.BUILD, "peek"), os.path.join(base.HOME, "photo")


def lines_of(sh: fr.Shape, sections: int) -> list[np.ndarray]:
    """Task 123's puts the section's middle on the axis; where the section turns, the axis it turns about is the middle already."""
    return [sh.followed(f, sections) for f in range(sh.silks)]


if lk.lines_of is not lines_of:
    _straight = lk.lines_of
    lk.lines_of = lambda sh, sections: lines_of(sh, sections) if abs(sh.psi) > 1e-9 else _straight(sh, sections)


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % hd.YARNS if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"]).astype(int)


def main(name: str, which: list[str], sides: tuple[float, ...] = (0.0, 90.0, 180.0, 270.0), long: float = 40.0) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn = float(g["unit"]), yarns(sh, g)
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in sides:
            im = Image.fromarray(lk.drawn(sh, yn, c, d, unit, 150.0, int(long * unit / sh.L) + 1).astype(np.uint8))
            ims.append((f"{name}, {c}, {d:g} deg", im))
    out = Image.new("RGB", (min(1600, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, f"{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["figure", "pairs"])
