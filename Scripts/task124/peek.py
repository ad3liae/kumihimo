"""Task 124: a first look at a solve: the cord from its broad face, its edge and the back, in the recipe book's two colourings and the textbook's. .build/task124/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task124/peek.py NAME [colouring ...]
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's, on this braid's solves

one, fr = base.one, base.fr
SALMON, PALE, MAGENTA, CREAM, CYAN, GREEN = lk.SALMON, lk.PALE, lk.MAGENTA, lk.CREAM, lk.CYAN, lk.GREEN
COLOURINGS = {"a": (SALMON, PALE) * 4, "b": (SALMON, SALMON, PALE, PALE) * 2, "figure": (MAGENTA, CREAM, CYAN, GREEN) * 2,
              "green": (CREAM, CREAM, GREEN, GREEN) * 2, "two": (MAGENTA,) * 4 + (CREAM,) * 2 + (MAGENTA,) * 2}
lk.COLOURINGS.update(COLOURINGS)


def unit_of(g: dict) -> float:
    return float(g["unit"])


def yarns(sh: fr.Shape, g: dict) -> np.ndarray:
    return np.arange(sh.silks) % 8 if float(g["unit"]) == 1.0 else np.asarray(g["yarn_of"])


def broad(sh: fr.Shape) -> float:
    """deg: the side (`draw.seen`'s) from which the broad face is seen flat on: along the short principal axis of the section's points (evenly weighted by length)."""
    pts, wts = [], []
    for f in range(sh.silks):
        p = sh.followed(f, 1)
        d = np.linalg.norm(np.diff(p, axis=0), axis=1)
        pts.append(0.5 * (p[1:, 1:] + p[:-1, 1:]))
        wts.append(d)
    p, w = np.concatenate(pts), np.concatenate(wts)
    p = p - (p * w[:, None]).sum(axis=0) / w.sum()
    _, v = np.linalg.eigh((p * w[:, None]).T @ p)
    return float(np.degrees(np.arctan2(v[1, 0], v[0, 0])) % 180.0)


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn, deg = unit_of(g), yarns(sh, g), broad(sh)
    wd = {d: lk.width_of(sh, deg + d) / unit for d in (0, 90)}
    print(f"{name}: the broad face from {deg:.0f} deg, {wd[0]:.2f} D wide, {wd[90]:.2f} D thick, {wd[0] / wd[90]:.2f}")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for d in ((0, 90, 180) if c == which[0] else (0,)):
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
    main(sys.argv[1], sys.argv[2:] or ["a", "b", "figure"])
