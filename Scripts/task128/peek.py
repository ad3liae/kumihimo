"""Task 128: a first look at a solve (silks or tubes): the cord from four sides 45 deg apart, in the textbook's colourings. .build/task128/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task128/peek.py NAME [colouring ...]

**The sides** (`SIDES`) are named by the stand, whose places the section keeps: `表` is seen from side 1 (north), `右` from side 4 (east), and the two corners between, `右前` (north-east) and `左前`
(north-west), look at one group's column with the other group's on both sides of it, as the heading's photo of p.76 does. A solve's own place round the axis is found from where its
threads stand (`north`): with the turn held at 0 it is the stand's to a few degrees.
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


def north(sh: fr.Shape, yn: np.ndarray) -> float:
    """deg, anticlockwise from the east: where the stand's north is in the solve: 90 and what the threads, all together, stand round from where the hands have them as the repeat begins."""
    laid = hd.first_shape(2.0)
    at = np.array([np.mean([sh.p[sh.off[f], 1:] for f in np.nonzero(yn == y)[0]], axis=0) for y in range(hd.YARNS)]) - sh.p[:, 1:].mean(axis=0)
    want = np.array([laid.p[a, 1:] for a in laid.off[:-1]])
    z, w = at[:, 0] + 1j * at[:, 1], want[:, 0] + 1j * want[:, 1]
    return 90.0 + float(np.degrees(np.angle((z * w.conj()).sum())))


SIDES = {"表（1面）": 0.0, "右前": -45.0, "右（4面）": -90.0, "左前": 45.0}        # from the north, deg anticlockwise
# the threads as the photos show them, 0-1
BLACK, PINK = (0.20, 0.17, 0.22), (0.92, 0.58, 0.60)
MAGENTA, VIOLET, NAVY = (0.86, 0.22, 0.48), (0.45, 0.25, 0.52), (0.14, 0.13, 0.24)
AS = {"黒": BLACK, "桃": PINK, "赤紫": MAGENTA, "紫": VIOLET, "紺": NAVY, "緑": (0.05, 0.55, 0.50), "青": (0.03, 0.48, 0.72), "濃紫": (0.36, 0.18, 0.40), "黄緑": (0.55, 0.72, 0.42), "水色": (0.60, 0.82, 0.92),
      "山吹": (0.95, 0.66, 0.20), "生成り": (0.90, 0.88, 0.83)}
COLOURINGS = {"figure": tuple(AS[hd.COLOURS[y]] for y in range(12)), "yabane": tuple(AS[hd.YABANE[y]] for y in range(12)), "six": tuple(AS[hd.SIX[y]] for y in range(12))}
lk.COLOURINGS.update(COLOURINGS)
lk.PEEK, lk.PHOTOS = os.path.join(base.HOME, "peek"), os.path.join(base.HOME, "photo")


def main(name: str, which: list[str]) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, yn = unit_of(g), yarns(sh, g)
    up, deg = north(sh, yn), broad(sh)
    wd = {s: lk.width_of(sh, up + d) / unit for s, d in SIDES.items()}
    flat = [lk.width_of(sh, deg + d) / unit for d in (0.0, 90.0)]
    dan = hd.A_DAN * float(g["lam"])
    print(f"{name}: north at {up:.0f} deg, the broad face from {deg:.0f} deg {flat[0]:.2f} D wide, {flat[1]:.2f} D thick, {flat[0] / flat[1]:.2f}; " + "、".join(f"{s} {w:.2f} D（1段 ÷ 幅 {dan / w:.3f}）" for s, w in wd.items()))
    font = ImageFont.truetype(lk.d97.FONT, 18)
    ims = []
    for c in which:
        for s, d in SIDES.items():
            im = Image.fromarray(lk.drawn(sh, yn, c, up + d, unit, 150.0 * wd[s] / max(wd.values()), max(12, int(24 / float(g["lam"]) + 1))).astype(np.uint8))
            ims.append((f"{name}, {c}, {s}", im))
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
    main(sys.argv[1], sys.argv[2:] or ["figure", "yabane"])
