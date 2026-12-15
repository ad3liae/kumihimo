"""Task 096: how far one 目 (a yarn's stretch seen on the outside) narrows toward its ends, the same on photos and solves.

    .build/task075/venv/bin/python Scripts/task096/eyes.py photo                         # the traced 目 of the two photos, a check picture
    .build/task075/venv/bin/python Scripts/task096/eyes.py solves [maru2.4 yatsu2.75]    # every solve

**The region.** On a solve: the picture in which every point shows which yarn is in front (Task 093's relief, every silk a string of balls
of its solved thickness), one connected piece of one yarn. On a photo: the 目's edge traced by eye on the enlarged photo
(colour edges where the neighbour has the other colour, the shaded groove where it has the same) (`TRACED`).
Both then go the same way: what is thinner than 2 x OPEN is taken off (a lone silk seen between two other yarns would
make a tail), and the largest piece left is kept.

**The numbers** (`narrowing`): the long axis from the region's second moments; the width square to it in BINS equal shares of the length.
- ends / middle: the mean width over 5-15% and 85-95% of the length over that of 45-55%. `check.py shapes`: an ellipse (0.60)
  reads 0.59-0.64, a rectangle 1.00; a lozenge (0.20) reads 0.35, its thin tips being taken off by the opening.
- each end by itself (the end nearer the braid's start, the other), where the widest bin is (0 the start's end, 1 the
  other), the length over the greatest width.
Only 目 near the middle of the braid's outline are read (their middle within MIDDLE of the half width from the centre line),
whole ones, seen from every STEP deg: the photo shows one side, and which is not known.

Lengths in D on the solves, in the braid's own width on both (`/ 幅`).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundles as bu  # noqa: E402

fa, fr = bu.fa, bu.fr
sys.path.insert(3, os.path.join(fa._SCRIPTS, "task095"))
import shapes as sp  # noqa: E402

PEEK = os.path.join(fa.BUILD, "peek")
OPEN = 0.035                            # of the braid's width
BINS = 20
MIDDLE = 0.40
STEP = 15.0                             # deg
CELL = 1.0 / 220.0                      # of the braid's width

# The photos' 目, traced by eye: corners in the enlarged crop's px; box: the crop in the photo's own px, zoom: crop px a photo px;
# standing: the braid stands in the picture (S), else it lies (a) with its start at the right, so its rows are read from the right.
# Which end of S is the start is not known.
TRACED = {
    "S": dict(box=(2210, 1264, 2510, 1764), zoom=3, standing=True, eyes={
        "黄1": [(470, 300), (480, 360), (500, 430), (520, 500), (528, 560), (515, 620), (495, 680), (475, 730), (462, 765), (445, 812), (395, 840), (350, 860),
               (335, 790), (312, 730), (298, 660), (295, 590), (302, 520), (322, 450), (350, 390), (400, 345)],
        "黄2": [(612, 515), (625, 560), (648, 620), (665, 680), (675, 740), (675, 800), (655, 870), (630, 930), (608, 980), (595, 1020), (510, 1070), (500, 1010),
               (480, 930), (460, 860), (458, 800), (475, 740), (500, 680), (530, 620), (565, 560)],
        "橙1": [(440, 815), (460, 870), (475, 930), (495, 1000), (503, 1080), (495, 1150), (470, 1230), (430, 1310), (412, 1370), (405, 1420), (320, 1465),
               (295, 1400), (265, 1320), (245, 1240), (240, 1150), (258, 1070), (300, 990), (345, 910), (390, 850)]}),
    "S2": dict(box=(2240, 930, 2520, 1290), zoom=4, standing=True, eyes={
        "黄3": [(600, 255), (615, 300), (630, 360), (640, 420), (655, 490), (662, 560), (655, 640), (640, 720), (615, 800), (590, 870), (560, 920), (530, 960),
               (420, 960), (395, 900), (370, 840), (350, 770), (342, 700), (350, 620), (370, 550), (400, 490), (430, 430), (470, 370), (510, 310), (560, 275)],
        "黄4": [(755, 545), (790, 590), (810, 650), (825, 710), (840, 770), (855, 830), (850, 900), (835, 980), (810, 1080), (790, 1150), (755, 1215), (720, 1250),
               (625, 1290), (605, 1200), (570, 1110), (545, 1040), (542, 980), (560, 920), (590, 870), (615, 800), (640, 720), (660, 660), (700, 590)]}),
    "a": dict(zoom=4, standing=False, eyes={
        "白 上1": [(640, 305), (700, 245), (750, 200), (810, 165), (900, 130), (1000, 110), (1060, 112), (1110, 125), (1145, 142), (1080, 200), (1020, 250), (985, 290),
                 (890, 350), (795, 410), (730, 360), (680, 325)],
        "白 上2": [(1145, 142), (1200, 115), (1300, 95), (1400, 85), (1470, 92), (1505, 100), (1450, 130), (1400, 180), (1350, 220), (1300, 265), (1230, 330), (1150, 390),
                 (1100, 360), (1040, 320), (1000, 300), (985, 290), (1020, 250), (1080, 200)],
        "白 下1": [(470, 425), (500, 395), (560, 350), (620, 305), (640, 305), (680, 325), (730, 360), (795, 410), (840, 440), (900, 480), (980, 530), (1040, 575),
                 (1000, 610), (950, 625), (890, 630), (820, 620), (750, 605), (690, 595), (640, 560), (600, 525), (540, 475)],
        "白 下2": [(795, 410), (890, 350), (985, 290), (1000, 300), (1040, 320), (1100, 360), (1150, 390), (1200, 440), (1260, 490), (1320, 530), (1360, 550), (1330, 580),
                 (1280, 600), (1200, 605), (1120, 598), (1060, 582), (1040, 575), (980, 530), (900, 480), (840, 440)],
        "青 上": [(310, 320), (350, 250), (400, 190), (450, 180), (500, 150), (600, 125), (690, 118), (750, 130), (800, 155), (750, 195), (690, 250), (620, 305),
                (560, 350), (470, 400), (430, 380), (380, 350)]}),
}



@dataclass
class Narrowing:
    ends: float                         # both ends over the middle
    first: float                        # the end at the braid's start
    last: float
    widest: float
    slender: float                      # length / greatest width
    length: float                       # over the braid's width
    width: float                        # the greatest, over the braid's width
    lean: float                         # deg, the long axis from the braid's (+ up, the start at the left)
    profile: np.ndarray


def opened(mask: np.ndarray, r: float) -> np.ndarray:
    """The largest piece of the mask after an opening with a disc of r px."""
    d = ndimage.distance_transform_edt(mask)
    core = d > r
    if not core.any():
        return np.zeros_like(mask)
    out = ndimage.distance_transform_edt(~core) <= r
    out &= mask
    lab, n = ndimage.label(out)
    if n > 1:
        out = lab == 1 + int(np.argmax(ndimage.sum_labels(out, lab, np.arange(1, n + 1))))
    return out


def narrowing(mask: np.ndarray, cell: float) -> Narrowing:
    """`mask[i, j]`: i along the braid from its start, j across. `cell`: a px in the braid's widths."""
    mask = ndimage.binary_fill_holes(opened(np.pad(mask, 4), OPEN / cell))
    p = np.argwhere(mask).astype(float)
    q = p - p.mean(axis=0)
    val, vec = np.linalg.eigh(q.T @ q)
    a = vec[:, 1] * (1.0 if vec[0, 1] >= 0 else -1.0)
    s = q @ a
    lo, hi = s.min(), s.max() + 1e-9
    size = (hi - lo) / BINS
    prof = np.bincount(np.minimum(((s - lo) / size).astype(int), BINS - 1), minlength=BINS) / size * cell
    end = lambda i: float(prof[i:i + 2].mean())  # noqa: E731     bins 1-2 are 5-15%, 17-18 are 85-95%
    mid = float(prof[9:11].mean())
    soft = np.convolve(np.pad(prof, 1, mode="edge"), np.ones(3) / 3.0, mode="valid")
    top = float(soft.max())
    return Narrowing(0.5 * (end(1) + end(17)) / mid, end(1) / mid, end(17) / mid, (int(np.argmax(soft)) + 0.5) / BINS, (hi - lo) * cell / top, (hi - lo) * cell, top,
                     math.degrees(math.atan2(a[1], a[0])), prof)


def seen(lines: np.ndarray, deg: float) -> np.ndarray:
    """Task 094's `seen`: (x, up, out) from the direction deg."""
    a = math.radians(deg)
    y, z = lines[..., 1], lines[..., 2]
    return np.stack([lines[..., 0], math.sin(a) * y - math.cos(a) * z, math.cos(a) * y + math.sin(a) * z], axis=-1)


@dataclass
class Found:
    deg: float
    yarn: int
    mask: np.ndarray
    at: tuple                           # (along, across) of the region's corner in the picture, px
    nar: Narrowing
    aslant: float                       # deg, the silks seen in it from its long axis (+ the way that turns the axis up)


def outline(q: np.ndarray, L: float, sections: int) -> float:
    """The outline's width (d_f) of silks already turned to the view: the median over slices a tenth of a section long."""
    x, up = q[..., 0], q[..., 1]
    on = (x > L) & (x < (sections + 1) * L)
    k = ((x[on] - L) / (0.1 * L)).astype(int)
    hi, lo = np.full(k.max() + 1, -np.inf), np.full(k.max() + 1, np.inf)
    np.maximum.at(hi, k, up[on])
    np.minimum.at(lo, k, up[on])
    return float(np.median(hi - lo)) + 1.0


def silks_lean(part: np.ndarray, silk: np.ndarray, few: int = 60) -> float:
    """The mean direction (deg, from the braid's axis, + up) of the silks seen in a region: each silk's seen strip by its own long
    axis, weighted by its px; strips under `few` px or less than twice as long as wide say nothing."""
    tot, n = 0.0, 0
    for f in np.unique(silk[part]):
        p = np.argwhere(part & (silk == f)).astype(float)
        if len(p) < few:
            continue
        q = p - p.mean(axis=0)
        val, vec = np.linalg.eigh(q.T @ q)
        if val[1] < 4.0 * val[0]:
            continue
        a = vec[:, 1] * (1.0 if vec[0, 1] >= 0 else -1.0)
        tot, n = tot + len(p) * math.degrees(math.atan2(a[1], a[0])), n + len(p)
    return tot / n if n else math.nan


def yarns_in_front(sh: fr.Shape, yarn_of: np.ndarray, deg: float, sections: int, lines: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, float]:
    """((along, across) the yarn in front, -1 none; the silk; px in the braid's widths): `sections` sections from the second copy on."""
    lines = sp.lines(sh, sections + 2, 0.2) if lines is None else lines
    q = seen(lines, deg)
    wide = outline(q, sh.L, sections)
    _, _, _, g = fa.relief(q, 1, sh.L, (sections + 1) * sh.L, CELL * wide)
    return np.where(g < 0, -1, np.asarray(yarn_of)[np.maximum(g, 0)]), g, CELL


def eyes_of(sh: fr.Shape, yarn_of: np.ndarray, sections: int, degs=None) -> list[Found]:
    out = []
    lines = sp.lines(sh, sections + 2, 0.2)
    for deg in (np.arange(0.0, 360.0, STEP) if degs is None else degs):
        who, silk, cell = yarns_in_front(sh, yarn_of, float(deg), sections, lines)
        rows = np.nonzero((who >= 0).any(axis=0))[0]
        c, half = 0.5 * (rows.min() + rows.max()), 0.5 / cell
        for y in range(int(max(yarn_of)) + 1):
            m = opened_all(who == y, OPEN / cell)
            lab, n = ndimage.label(m)
            for k, box in enumerate(ndimage.find_objects(lab), 1):
                if box[0].start <= 1 or box[0].stop >= who.shape[0] - 1:
                    continue                            # cut by the picture's end
                part = lab[box] == k
                if part.sum() * cell * cell < 0.01:
                    continue
                mid = box[1].start + float(np.nonzero(part)[1].mean())
                if abs(mid - c) > MIDDLE * half:
                    continue
                nar = narrowing(part, cell)
                out.append(Found(float(deg), y, part, (box[0].start, box[1].start), nar, silks_lean(part, silk[box]) - nar.lean))
    return out


def opened_all(mask: np.ndarray, r: float) -> np.ndarray:
    """The opening with a disc of r px, every piece kept."""
    core = ndimage.distance_transform_edt(mask) > r
    return mask & (ndimage.distance_transform_edt(~core) <= r) if core.any() else np.zeros_like(mask)


# ------------------------------------------------------------------------------------ the photos

def photo_crop(key: str) -> tuple[Image.Image, float]:
    """(the enlarged crop the 目 were traced on, the braid's width in its px)."""
    t = TRACED[key]
    if key.startswith("S"):
        sys.path.insert(0, os.path.join(fa._SCRIPTS, "task086"))
        import photo_period as pp
        path, box, width = pp.PHOTO, t["box"], pp.photographs()["S"][0].width
    else:
        sys.path.insert(0, os.path.join(fa._SCRIPTS, "task094"))
        import maru_photo as ph
        path, x0, x1, y0, _ = ph.BOX[key]
        c = x0 + (x1 - x0) // 2
        box, width = (c - 260, y0 + 90, c + 140, y0 + 300), ph.straight(key).width
    im = Image.open(path).convert("RGB").crop(box)
    return im.resize((im.width * t["zoom"], im.height * t["zoom"]), Image.LANCZOS), width * t["zoom"]


def photo_eyes(key: str) -> list[tuple[str, Narrowing]]:
    im, width = photo_crop(key)
    out = []
    for nm, poly in TRACED[key]["eyes"].items():
        m = Image.new("1", im.size)
        ImageDraw.Draw(m).polygon(poly, fill=1)
        a = np.asarray(m)
        out.append((nm, narrowing(a if TRACED[key]["standing"] else a.T[::-1], 1.0 / width)))
    return out


def traced_picture() -> str:
    ims = []
    for key, t in TRACED.items():
        im, _ = photo_crop(key)
        d = ImageDraw.Draw(im)
        for poly in t["eyes"].values():
            d.line(poly + poly[:1], fill=(0, 255, 60), width=3)
        ims.append(im)
    out = Image.new("RGB", (sum(i.width for i in ims) + 20 * (len(ims) - 1), max(i.height for i in ims)), "white")
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + 20
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, "eyes-traced.png")
    out.save(path)
    return path


def spread(v: list[float]) -> str:
    return f"{np.median(v):.2f}（{np.percentile(v, 25):.2f}〜{np.percentile(v, 75):.2f}）" if len(v) > 5 else f"{np.mean(v):.2f}（{min(v):.2f}〜{max(v):.2f}）"


HEAD = "| 形 | 目の数 | 両端 ÷ 真ん中 | 端ごと（始め / 終わり） | 一番広い所（0〜1） | 長さ ÷ 一番広い幅 | 長さ / 紐の幅 | 一番広い幅 / 紐の幅 |\n|" + "---|" * 8


def row(label: str, ns: list[Narrowing]) -> str:
    g = lambda k: spread([getattr(n, k) for n in ns])  # noqa: E731
    return f"| {label} | {len(ns)} | {g('ends')} | {g('first')} / {g('last')} | {g('widest')} | {g('slender')} | {g('length')} | {g('width')} |"


def main(argv: list[str]) -> None:
    np.seterr(all="ignore")
    if argv[:1] == ["photo"]:
        print(HEAD)
        for label, keys in (("写真 S（八つ金剛、レシピ本 p.8）", ("S", "S2")), ("写真 a（丸源氏、レシピ本 p.23）", ("a",))):
            got = [e for k in keys for e in photo_eyes(k)]
            print(row(label, [n for _, n in got]))
            for nm, n in got:
                print(f"|  {nm} | 1 | {n.ends:.2f} | {n.first:.2f} / {n.last:.2f} | {n.widest:.2f} | {n.slender:.2f} | {n.length:.2f} | {n.width:.2f} |")
        print(traced_picture())
        return
    print(HEAD.replace("\n|", " 絹糸が目の軸となす角（°） |\n|") + "---|")
    for name in argv[1:] or ["yatsu2.75", "maru2.4"]:
        paths = [(f"{name} 095（N = 10）", os.path.join(bu.RUNS095, f"{name}.npz"))]
        paths += [(f"{name} N = {n}{said}", os.path.join(fa.BUILD, "runs", f"{name}_n{n}{tag}.npz"))
                  for tag, said in (("", ""), ("_least", "、ねじらず"), ("_lam2.6", "、2.6 D"), ("_lam2.98", "、2.98 D")) for n in (10, 19, 37)]
        for label, path in paths:
            if os.path.exists(path):
                sh, g = fr.load(path)
                found = eyes_of(sh, g["yarn_of"], 2 if name.startswith("yatsu") else 4)
                print(row(f"{label}（{g['done']}）", [f.nar for f in found]) + f" {spread([abs(f.aslant) for f in found])} |", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
