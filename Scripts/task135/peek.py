"""Task 135: a first look at a solve (silks or tubes): the cord from its broad face, its edge and the other two sides, in the recipe book's two colourings. .build/task135/<braid>/peek/<name>.png

    TASK135=maru .build/task075/venv/bin/python Scripts/task135/peek.py NAME [colouring ...]

**The colourings**: `a` and `b`, the book's 「糸の配色と配置」 (`hands.COLOURS`), in the colours p.21's photo shows; `loops`: the two loops the threads go round in, each one colour (丸唐組: those that go
clockwise and those that go the other way; 平唐組: side 1's and side 3's); `each`: every thread its own.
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
# the threads as p.21 shows them, 0-1: the median of the pixels each hue picks out of the lit middle of the four cords (`read_photos.py` reads by hue only)
AS = {"105": (0.93, 0.78, 0.42), "120": (0.78, 0.90, 0.55), "158": (0.50, 0.75, 0.84), "132": (0.95, 0.62, 0.78), "輪1": (0.93, 0.55, 0.30), "輪2": (0.30, 0.55, 0.85)}
NAMES = {k: tuple(v) for k, v in hd.COLOURS[base.ORDER].items()}
LOOP = {y: n for n, c in enumerate(hd.loops(base.ORDER)) for y in c}
NAMES["loops"] = tuple(f"輪{LOOP[y] + 1}" for y in range(hd.YARNS))
COLOURINGS = {k: tuple(AS[n] for n in v) for k, v in NAMES.items()}
COLOURINGS["each"] = tuple(tuple(np.array(c) / 255.0) for c in ((230, 60, 60), (240, 150, 150), (240, 150, 40), (250, 205, 140), (235, 215, 60), (245, 238, 170), (110, 185, 70), (185, 225, 160),
                                                                (40, 160, 150), (150, 215, 210), (60, 120, 210), (160, 195, 240), (120, 80, 190), (200, 175, 230), (200, 70, 160), (235, 170, 215)))
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(one.BUILD, "peek"), os.path.join(base.HOME, "photo")
TAG = ""


def lines_of(sh: fr.Shape, sections: int) -> list[np.ndarray]:
    """Task 123's puts the section's middle on the axis; where the section turns, the axis it turns about is the middle already."""
    return [sh.followed(f, sections) for f in range(sh.silks)]


if lk.lines_of is not lines_of:
    _straight = lk.lines_of
    lk.lines_of = lambda sh, sections: lines_of(sh, sections) if abs(sh.psi) > 1e-9 else _straight(sh, sections)


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % hd.YARNS if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"]).astype(int)


def unit_of(g: dict) -> float:
    return float(g["unit"])


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn, deg = unit_of(g), yarns(sh, g), broad(sh)
    wd = {d: lk.width_of(sh, deg + d) / unit for d in (0, 90)}
    print(f"{name}: the broad face from {deg:.0f} deg, {wd[0]:.2f} D wide, {wd[90]:.2f} D thick, {wd[0] / wd[90]:.2f}; a dan / width {float(g['lam']) / wd[0]:.3f}")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in (0, 90, 180, 270):
            im = Image.fromarray(lk.drawn(sh, yn, c, deg + d, unit, 200.0 * wd[d % 180] / wd[0], max(12, int(24 / float(g["lam"]) + 1))).astype(np.uint8))
            ims.append((f"{name}, {c}, from {deg + d:.0f} deg", im))
    out = Image.new("RGB", (min(1500, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, f"{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["a", "b"])
