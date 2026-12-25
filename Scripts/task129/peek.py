"""Task 129: a first look at a solve (silks or tubes) of 十六金剛組: the cord in the recipe book's and the textbook's colourings, and in one colour a thread. .build/task129/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task129/peek.py NAME [colouring ...]

**The colourings** are the figures' (`hands.py`): a pair and the pair over against it alike, four colours round half the stand. `...Z` is for a solve of S that is shown in the mirror as Z: the
colours the book has on Z's threads, put on the S threads they are the mirror of. A section turns by itself, so there is no front: the sides are degrees about the axis.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

one, fr, hd = base.one, base.fr, base.hd
# the threads as the photos show them, 0-1
AS = {"132 桃": (0.93, 0.62, 0.78), "120 黄緑": (0.77, 0.87, 0.48), "158 水色": (0.55, 0.80, 0.90), "172 金": (0.74, 0.60, 0.30),
      "灰": (0.89, 0.86, 0.82), "藤鼠": (0.86, 0.74, 0.65), "桃": (0.89, 0.56, 0.57), "水色": (0.55, 0.79, 0.89)}
NAMES = {"recipe": tuple(hd.RECIPE_COLOURS[y] for y in range(16)), "figure": tuple(hd.FIGURE[y] for y in range(16))}
NAMES |= {k + "Z": tuple(v[hd.in_mirror(y)] for y in range(16)) for k, v in list(NAMES.items())}
COLOURINGS = {k: tuple(AS[n] for n in v) for k, v in NAMES.items()}
COLOURINGS["each"] = tuple(tuple(np.array(c) / 255.0) for c in ((230, 60, 60), (240, 150, 150), (240, 150, 40), (250, 205, 140), (235, 215, 60), (245, 238, 170), (110, 185, 70), (185, 225, 160),
                                                                (40, 160, 150), (150, 215, 210), (60, 120, 210), (160, 195, 240), (120, 80, 190), (200, 175, 230), (200, 70, 160), (235, 170, 215)))
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(base.HOME, "peek"), os.path.join(base.HOME, "photo")


def lines_of(sh: fr.Shape, sections: int) -> list[np.ndarray]:
    """Task 123's puts the section's middle on the axis; where the section turns, the axis it turns about is the middle already."""
    return [sh.followed(f, sections) for f in range(sh.silks)]


if lk.lines_of is not lines_of:
    _straight = lk.lines_of
    lk.lines_of = lambda sh, sections: lines_of(sh, sections) if abs(sh.psi) > 1e-9 else _straight(sh, sections)


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % hd.YARNS if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"]).astype(int)


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn = float(g["unit"]), yarns(sh, g)
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in (20.0, 110.0):
            im = Image.fromarray(lk.drawn(sh, yn, c, d, unit, 150.0, max(8, int(60.0 * unit / sh.L) + 1)).astype(np.uint8))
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
    main(sys.argv[1], sys.argv[2:] or ["recipe", "each"])
