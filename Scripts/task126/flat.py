"""Task 126: how flat 江戸源氏組 is in the textbook p.75's right photo (「配色を変えてみると」, 600 dpi): the cord lies in a loop there with its edge to the camera, the near and the far threads of
sides 2 and 4 magenta and violet, the thick ones white.

    .build/task075/venv/bin/python Scripts/task126/flat.py FOLDER/NAME ...     # e.g. 4-12-1/silks_least_zero_lam2.5: the photo's and the solves' thickness; .build/task126/peek/edge.png

**The photo.** The stretch from the loop's left over its bottom (`LINE`, taken by eye) is laid straight. Along it the dark gaps between the magenta 目 (`GAPS`, one a dan) and across it the four
edges (`ACROSS`: white, magenta, violet, white: x 330-400, where as much white shows on either side, so the edge stands square to the camera) are **points taken by eye** from it six times
enlarged, once as it is and once with the lights stretched (white yarn on white paper): good to 1 px along and 2 (inner) or 3 px (outer) across. A cord that leans looks thicker than it is: what is read is
**the most** the thickness can be. A dan / width is the heading's (`read_photos.py photos`), the same yarns three to one.

**The solves** are measured straight from the silks (`look.width_of`), and drawn from the edge in the photo's colours to lay beside it.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import splev, splprep
from scipy.ndimage import map_coordinates

import base
import peek as pk

lk, one, fr = pk.lk, base.one, base.fr
CORNER = (2230, 4090)                   # the photo's upper left in t-075.jpg (4225 x 5434)
LINE = ((300, 310), (240, 345), (190, 400), (163, 470), (157, 530), (170, 590), (205, 650), (260, 695), (325, 717), (390, 712), (450, 685), (500, 630))      # px of the photo
HALF = 70                               # px to each side of the line
GAPS = (240, 291, 340, 387, 437, 483)   # px along
ACROSS = (34, 42, 99, 112)              # px across
GOOD = (3, 2, 2, 3)
DAN_OVER_WIDTH = 0.417                  # the heading of p.74


def straight() -> np.ndarray:
    page = np.asarray(Image.open(os.path.join(pk.lk.PHOTOS, "t-075.jpg")).convert("RGB")).astype(float)
    tck, _ = splprep(np.array(LINE, float).T, s=30, k=3)
    p = np.stack(splev(np.linspace(0, 1, 4000), tck), axis=1)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    line = np.stack([np.interp(np.arange(0.0, d[-1]), d, p[:, k]) for k in (0, 1)], axis=1)
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    at = line[None] + np.arange(-HALF, HALF + 1)[:, None, None] * np.stack([-t[:, 1], t[:, 0]], axis=1)[None] + np.array(CORNER)
    return np.stack([map_coordinates(page[..., c], [at[..., 1], at[..., 0]], order=1) for c in range(3)], axis=-1)


def main(names: list[str]) -> None:
    dan = (GAPS[-1] - GAPS[0]) / (len(GAPS) - 1)
    thick, off = ACROSS[3] - ACROSS[0], float(np.hypot(GOOD[0], GOOD[3]))
    mid, lo, hi = thick / dan, (thick - off) / dan, (thick + off) / dan
    of = lambda t: 1.0 / DAN_OVER_WIDTH / t  # noqa: E731
    seen = of(mid)
    print(f"写真: 1段 {dan:.1f} px（すき間 {len(GAPS)} つ）、縁の見え方 {thick} ± {off:.0f} px = {mid:.2f} 段（{lo:.2f}〜{hi:.2f}）、うち色の糸（細い糸） {(ACROSS[2] - ACROSS[1]) / thick:.2f}")
    print(f"幅 1 ÷ {DAN_OVER_WIDTH:g} = {1 / DAN_OVER_WIDTH:.2f} 段 → 幅 ÷ 厚さ {seen:.2f}（{of(hi):.2f}〜{of(lo):.2f}。傾いて写っていれば、本当はこれより平たい）。±25%: {0.75 * seen:.2f}〜{1.25 * seen:.2f}\n")
    print("| 解 | λ / D | 幅・厚さ（段） | 幅 ÷ 厚さ | 写真に対して | λ ÷ 幅 |\n|---|---|---|---|---|---|")
    strips = [("教科書 p.75 の右の写真、輪の左から下（縁）", straight()[:, GAPS[0] - 20:GAPS[-1] + 20], dan)]
    for v in names:
        sh, g = fr.load(os.path.join(base.HOME, os.path.dirname(v), "runs", os.path.basename(v) + ".npz"))
        unit, deg, lam = pk.unit_of(g), pk.broad(sh), float(g["lam"])
        w, t = (lk.width_of(sh, deg + d) / unit for d in (0.0, 90.0))
        print(f"| {v} | {lam:g} | {w / lam:.2f}・{t / lam:.2f} | {w / t:.2f} | {100 * (w / t / seen - 1):+.0f}% | {lam / w:.3f} |")
        im = lk.drawn(sh, np.asarray(g["yarn_of"]), "halves", deg + 90.0, unit, 4.0 * t * dan / lam, 8)
        strips.append((f"{v}、縁", im, 4.0 * dan))
    font = ImageFont.truetype(lk.d97.FONT, 18)
    rows = [(s, Image.fromarray(np.clip(i, 0, 255).astype(np.uint8)).resize((int(i.shape[1] * 4 * dan / d), int(i.shape[0] * 4 * dan / d)), Image.Resampling.LANCZOS)) for s, i, d in strips]
    out = Image.new("RGB", (max(rows[0][1].width, 1100), sum(i.height + 28 for _, i in rows)), "white")
    y = 0
    for s, i in rows:
        ImageDraw.Draw(out).text((6, y + 3), s, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 28))
        y += i.height + 28
    out.save(os.path.join(lk.PEEK, "edge.png"))
    print("\n" + os.path.join(lk.PEEK, "edge.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
