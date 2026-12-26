"""Task 131: a first look at a solve (silks or tubes) of 内記組: the cord in the books' colourings, and in one colour a thread. .build/task131/peek/<shape>-<name>.png

    .build/task075/venv/bin/python Scripts/task131/peek.py SHAPE/NAME [colouring ...]

**The colourings** are the figures' (`hands.py`), in the colours of the photos: `recipe` (p.22 of the recipe book), `figure` (the heading of the textbook's p.102), `houndstooth` and `check` (p.103).
A flat cord is seen on its broad face and on its edge, a round one from two sides (`face`).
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
AS = {"紺": (0.10, 0.16, 0.42), "赤": (0.80, 0.20, 0.23), "白": (0.95, 0.94, 0.92), "桃": (0.97, 0.66, 0.53), "青": (0.10, 0.55, 0.68), "黄": (0.96, 0.82, 0.50), "朱": (0.92, 0.38, 0.27),
      "緑": (0.50, 0.68, 0.40), "生成り": (0.95, 0.90, 0.84)}
NAMES = {k: tuple(v[y] for y in range(16)) for k, v in dict(recipe=hd.RECIPE_COLOURS, figure=hd.FIGURE, houndstooth=hd.HOUNDSTOOTH, check=hd.CHECK).items()}
COLOURINGS = {k: tuple(AS[n] for n in v) for k, v in NAMES.items()}
COLOURINGS["each"] = tuple(tuple(np.array(c) / 255.0) for c in ((230, 60, 60), (240, 150, 150), (240, 150, 40), (250, 205, 140), (235, 215, 60), (245, 238, 170), (110, 185, 70), (185, 225, 160),
                                                                (40, 160, 150), (150, 215, 210), (60, 120, 210), (160, 195, 240), (120, 80, 190), (200, 175, 230), (200, 70, 160), (235, 170, 215)))
COLOURINGS["ways"] = tuple((0.86, 0.35, 0.25) if y % 2 == 0 else (0.25, 0.45, 0.80) for y in range(16))           # clockwise threads, anticlockwise threads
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


def load(name: str) -> tuple[fr.Shape, float, np.ndarray, dict]:
    sh, g = fr.load(os.path.join(base.ALL_RUNS, name + ".npz"))
    return sh, float(g["unit"]), yarns(sh, g), g


def face(sh: fr.Shape) -> float:
    """deg: the side the broad face is seen best from (the outline is widest)."""
    ds = np.arange(0.0, 180.0, 5.0)
    return float(ds[int(np.argmax([lk.width_of(sh, d) for d in ds]))])


def main(name: str, which: list[str]) -> None:
    sh, unit, yn, _ = load(name)
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims, at = [], face(sh)
    for c in which:
        for d in (at, at + 90.0):
            im = Image.fromarray(lk.drawn(sh, yn, c, d, unit, 150.0, max(8, int(60.0 * unit / sh.L) + 1)).astype(np.uint8))
            ims.append((f"{name}, {c}, {d:g} deg", im))
    out = Image.new("RGB", (min(1600, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, name.replace("/", "-") + ".png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["recipe", "figure"])
