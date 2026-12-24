"""Task 126: a first look at a solve: the cord from its broad face, its edge and the back, in the books' colourings. .build/task126/peek/<folder>-<name>.png

    .build/task075/venv/bin/python Scripts/task126/peek.py NAME [colouring ...]        # GENJI_SILKS, GENJI_PULL: whose solves (`base.py`)

What reads a solve (`broad`) is Task 124's.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

one, fr, hd = base.one, base.fr, base.hd
p124 = base.by_path("peek124", "task124", "peek.py")
broad = p124.broad


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % hd.YARNS if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"])


def unit_of(g: dict) -> float:
    return float(g["unit"])


# the threads as the photos show them, 0-1 (`read_photos.py` reads by hue only)
RED, SILVER, PEACH, BRICK = (0.78, 0.10, 0.14), (0.80, 0.83, 0.84), (0.95, 0.78, 0.69), (0.82, 0.38, 0.33)
YELLOW, VIOLET, TEAL = (0.95, 0.66, 0.20), (0.45, 0.20, 0.50), (0.05, 0.55, 0.66)
CREAM, PINK, MAGENTA, INDIGO = (0.90, 0.82, 0.72), (0.93, 0.55, 0.55), (0.85, 0.12, 0.42), (0.32, 0.16, 0.45)


def by_side(one_: tuple, four: tuple, three: tuple, two_: tuple) -> tuple:
    """Colours by the stand's sides: side 1 (threads 1, 2), 4 (3-6), 3 (7, 8), 2 (9-12)."""
    return (one_,) * 2 + (four,) * 4 + (three,) * 2 + (two_,) * 4


COLOURINGS = {
    "a": by_side(RED, SILVER, RED, SILVER),                             # the recipe book p.59, a: 140 and 173
    "b": by_side(PEACH, RED, BRICK, RED),                               # b: 142 on side 1, 143 on side 3, 140
    "figure": by_side(YELLOW, TEAL, VIOLET, TEAL),                      # the textbook's 組みはじめ
    "facing": (CREAM, PINK) + (CREAM,) * 4 + (CREAM, PINK) + (CREAM,) * 4,                    # the textbook p.75, left: threads facing each other across the stand alike
    "halves": (CREAM,) * 2 + (MAGENTA, MAGENTA, INDIGO, INDIGO) + (CREAM,) * 2 + (INDIGO, INDIGO, MAGENTA, MAGENTA),     # right: the far and the near ones of sides 2 and 4
}
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(base.HOME, "peek"), os.path.join(base.HOME, "photo")


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn, deg = unit_of(g), yarns(sh, g), broad(sh)
    wd = {d: lk.width_of(sh, deg + d) / unit for d in (0, 90)}
    print(f"{name}: the broad face from {deg:.0f} deg, {wd[0]:.2f} D wide, {wd[90]:.2f} D thick, {wd[0] / wd[90]:.2f}; a dan / width {float(g['lam']) / wd[0]:.3f}")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in ((0, 90, 180) if c == which[0] else (0,)):
            im = Image.fromarray(lk.drawn(sh, yn, c, deg + d, unit, 200.0 * wd[d % 180] / wd[0], max(12, int(24 / float(g["lam"]) + 1))).astype(np.uint8))
            ims.append((f"{name}, {c}, from {deg + d:.0f} deg", im))
    out = Image.new("RGB", (min(1900, max(i.width for _, i in ims)), sum(i.height + 26 for _, i in ims)), "white")
    y = 0
    for t, i in ims:
        ImageDraw.Draw(out).text((6, y + 2), t, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 26))
        y += i.height + 26
    os.makedirs(lk.PEEK, exist_ok=True)
    out.save(os.path.join(lk.PEEK, f"{os.path.basename(one.BUILD)}-{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2:] or ["b", "a", "figure"])
