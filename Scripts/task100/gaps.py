"""Task 100: what can be seen through the five braids, and how wide they are drawn, with the tube's corners on the silk (before) and its flats (after).

    .build/task075/venv/bin/python Scripts/task100/gaps.py card              # the card's picture, as the app's test counts it, and finely
    .build/task075/venv/bin/python Scripts/task100/gaps.py solid [zoom]      # the solid, as the iPad's camera has it (1 and 1.8 unless given)
    .build/task075/venv/bin/python Scripts/task100/gaps.py shots FOLDER      # the app's own screenshots: {before,after}-{ipad,iphone}-{hira,...}-{0.65,1,1.8}.png
    .build/task075/venv/bin/python Scripts/task100/gaps.py bright PICTURE.png ...   # white pixels along the outline, bright ones inside (light look, iPad)

`card` and `solid` make the app's drawing again from the exported files (`Scripts/task099/edge.py`) and change nothing but how far out the corners stand.
`shots` measures pixels of the app's pictures: the gaps, and the outline's width (the median over the columns of how far the braid reaches from top to bottom).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task099"))
import edge  # noqa: E402

SIDES = 8
REACH = {"前": 1.0, "後": 1.0 / math.cos(math.pi / SIDES)}
BRAIDS = (("yotsu", "maru-yotsu-4", "丸四つ"), ("s", "yatsu-kongo-s-8", "八つ金剛 S"), ("z", "yatsu-kongo-z-8", "八つ金剛 Z"),
          ("hira", "hira-genji-16", "平源氏"), ("maru", "maru-genji-16", "丸源氏"))
POINTS = {"ipad": 2, "iphone": 3}           # pixels a point


def card() -> None:
    print("| 組み | | 試験と同じ絵（480×160 点）で透けた点 | 細かい絵で透けた面積、1 区間（d_f²） |\n|---|---|---|---|")
    for _, name, title in BRAIDS:
        s = edge.rd.load(name)
        thick = float(s.head["silkDiameter"])
        wide = round(2 * s.length * 0.84 * 1200 / s.head["outline"]["widest"])       # two sections
        for when, out in REACH.items():
            coarse, _ = edge.card_holes(s, SIDES, out, 480, 160)
            n, a = edge.card_holes(s, SIDES, out, wide, 1200)
            print(f"| {title} | {when} | {coarse} | {n / a ** 2 / thick ** 2 / 2:.4f} |", flush=True)


def solid(zooms: list[float]) -> None:
    print("| 組み | 倍率 | | 透けた所の数 | 面積の合計（pt²） | 大きい順に 3 つ（pt²、真ん中から右・上へ pt、糸） |\n|---|---|---|---|---|---|")
    for _, name, title in BRAIDS:
        s = edge.rd.load(name)
        for zoom in zooms:
            scale = 8 if zoom <= 1 else 5
            for when, out in REACH.items():
                d = edge.draw(s, SIDES, scale, out, zoom)
                hs = sorted(edge.holes(d, scale), key=lambda h: -h["size"])
                big = "、".join(f"{h['size']:.2f}（{h['x']:+.0f}, {h['y']:+.0f}、糸 {' '.join(str(v) for v in sorted({int(s.yarn[int(o) % len(s.lines)]) for o in h['by']}))}）" for h in hs[:3])
                print(f"| {title} | {zoom:g} | {when} | {len(hs)} | {sum(h['size'] for h in hs):.2f} | {big or '—'} |", flush=True)


def look(path: str, per: int) -> tuple[float, float, float, int, float, list]:
    """(the outline's width, its upper edge, its lower edge: medians over the columns, px; gaps; their area, square points; each gap's size and place, points)."""
    px = np.asarray(Image.open(path).convert("RGB")).astype(int)
    h, w = px.shape[:2]
    # the card: rows of its own ground down a column a little in from the side, between the page's whites
    ground = np.array([242, 242, 247])
    side = np.nonzero(np.abs(px[:, w // 2] - ground).max(axis=1) <= 2)[0]
    y0, y1, margin = side[0] + 4, side[-1] - 4, 20 * per
    part = px[y0:y1, margin:w - margin]
    same = np.abs(part - ground).max(axis=2) <= 6
    braid = ~same
    top, bottom = braid.argmax(axis=0), braid.shape[0] - 1 - braid[::-1].argmax(axis=0)
    lab, n = ndimage.label(same)
    outside = set(np.unique(np.concatenate([lab[0], lab[-1]])).tolist()) - {0}
    rim = ndimage.binary_dilation(np.isin(lab, list(outside)), iterations=4)               # the outline's bright line has ground-like pixels in it
    gaps = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if k in outside or sl is None:
            continue
        y, x = np.nonzero(lab[sl] == k)
        y, x = y + sl[0].start, x + sl[1].start
        if x.min() == 0 or x.max() == same.shape[1] - 1 or rim[y, x].any():
            continue
        gaps.append((len(y) / per ** 2, (x.mean() + margin - w / 2) / per, ((y0 + y1) / 2 - y.mean() - y0) / per))
    return float(np.median(bottom - top + 1)), float(np.median(top + y0)), float(np.median(bottom + y0)), len(gaps), sum(g[0] for g in gaps), sorted(gaps, reverse=True)


def shots(folder: str) -> None:
    print("| 機体 | 組み | 倍率 | 外形の幅（画素）前 → 後 | 差 | 透けた所の数 前 → 後 | 面積（pt²）前 → 後 | 後の一番大きい所（pt²、右・上へ pt） |\n|" + "---|" * 8)
    for device, per in POINTS.items():
        for key, _, title in BRAIDS:
            for zoom in ("0.65", "1", "1.8"):
                a, b = (look(os.path.join(folder, f"{when}-{device}-{key}-{zoom}.png"), per) for when in ("before", "after"))
                big = f"{b[5][0][0]:.2f}（{b[5][0][1]:+.0f}, {b[5][0][2]:+.0f}）" if b[5] else "—"
                print(f"| {device} | {title} | {zoom} | {a[0]:g} → {b[0]:g} | {100 * (b[0] / a[0] - 1):+.2f}% | {a[3]} → {b[3]} | {a[4]:.2f} → {b[4]:.2f} | {big} |", flush=True)


def bright(paths: list[str]) -> None:
    """White pixels (all but 255) within 5 pixels of the outline, and pixels inside that are brighter by 25 than the middle of the 7 x 7 round them
    (the crests' own light is among these)."""
    print("| 絵 | 外形に沿った白い画素 上 / 下 | 内側の、まわりより明るい画素 |\n|---|---|---|")
    for path in paths:
        px = np.asarray(Image.open(path).convert("RGB")).astype(int)
        ground = np.array([242, 242, 247])
        rows = np.nonzero(np.abs(px[:, px.shape[1] // 2] - ground).max(axis=1) <= 2)[0]
        p = px[rows[0] + 4:rows[-1] - 4, 60:-60]
        on = np.abs(p - ground).max(axis=2) > 6
        top, bottom = on.argmax(axis=0), on.shape[0] - 1 - on[::-1].argmax(axis=0)
        light = p @ np.array([0.2126, 0.7152, 0.0722])
        y = np.arange(p.shape[0])[:, None]
        inside = (y > top + 5) & (y < bottom - 5)
        white = (p.min(axis=2) >= 250) & on & ~inside
        pop = inside & (light - ndimage.median_filter(light, 7) > 25)
        upper = y < (top + bottom) / 2
        print(f"| {os.path.basename(path)} | {int((white & upper).sum())} / {int((white & ~upper).sum())} | {int(pop.sum())} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "card":
        card()
    elif what == "solid":
        solid([float(v) for v in rest] or [1.0, 1.8])
    elif what == "bright":
        bright(rest)
    else:
        shots(rest[0])
