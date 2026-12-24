"""Task 126: how flat and how oblong the solves of 江戸源氏組 are, beside 平源氏組, 唐八つ組 and the other braids as exported (Task 125's `shapes.py`: its `corners`, `filled`, `across`).

    .build/task075/venv/bin/python Scripts/task126/shapes.py                 # every settled solve of the ladders, and the exported braids
    .build/task075/venv/bin/python Scripts/task126/shapes.py of NAME ...     # these solves (GENJI_SILKS, GENJI_PULL: whose)
    .build/task075/venv/bin/python Scripts/task126/shapes.py cuts NAME       # that solve cut square to the axis, beside 唐八つ組 and 平源氏組, .build/task126/peek/cuts-NAME.png

Width and thickness square to it as Task 124's `across`; the share of its box a section fills: a rectangle 1, an ellipse 0.785 (Task 125).
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import peek as pk
import read_photos as pc

sys.modules.setdefault("read_photos", pc)
s125 = base.by_path("shapes125", "task125", "shapes.py")                # reads this folder's `base`, `peek`, `read_photos`
one, fr, lk = base.one, base.fr, pk.lk
EXPORTS = {"平源氏組": ("hira-genji-16", "task097"), "唐八つ組": ("kara-yatsu-8", "task125"), "八つ瀬組": ("yatsuse-8", "task124")}
HEAD = "| 解 | λ / D | 幅・厚さ（D） | 幅 ÷ 厚さ | 箱を埋める割合 | 4倍の波 − 楕円の波 | 4倍の波: 平均の外形 / 切り口ごと |\n|---|---|---|---|---|---|---|"


def solved(names: list[str]) -> None:
    print(HEAD)
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        print(f"| {nm}（{base.SILKS}、張力 {base.PULL}） | {float(g['lam']):g} | " + s125.said(sh, float(g["unit"]), np.asarray(g["yarn_of"])) + " |", flush=True)


def beside() -> None:
    for title, (name, folder) in EXPORTS.items():
        sh, unit, yn, head = s125.exported(name, folder)
        print(f"| {title}（書き出し） | {head['pitch']:g} | " + s125.said(sh, unit, yn) + " |", flush=True)


def cuts(name: str, n: int = 4, px: int = 60) -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    rows = [(f"江戸源氏組 {float(g['lam']):g} D（{base.SILKS}、張力 {base.PULL}。黄・紫＝太い糸、青緑＝細い糸）", sh, float(g["unit"]), np.asarray(g["yarn_of"]), pk.COLOURINGS["figure"])]
    plain = {"hira-genji-16": tuple(pk.TEAL if p in (3, 4, 5, 6, 11, 12, 13, 14) else pk.YELLOW for p in range(1, 17)), "kara-yatsu-8": (pk.YELLOW, pk.YELLOW, pk.VIOLET, pk.VIOLET) * 2}
    for title in ("唐八つ組", "平源氏組"):
        nm, folder = EXPORTS[title]
        s, unit, yn, head = s125.exported(nm, folder)
        rows.append((f"{title} {head['pitch']:g} D", s, unit, yn, plain[nm]))
    ims = []
    for title, s, unit, yn, col in rows:
        deg = pk.broad(s)
        lines = [lk.d97.seen(p, deg) for p in lk.lines_of(s, 3)]        # the broad face up
        w, h = 8 * px, 4 * px
        im = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = s.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                for q in p[np.abs(p[:, 0] - x0) < 0.5]:
                    rad = np.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(255 * v) for v in col[yn[f]]))
        d.text((6, 2), f"{title} の切り口（1/{n} 段ごと）", fill=(0, 0, 0), font=font)
        ims.append(im)
    out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 6 for i in ims)), "white")
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height + 6
    path = os.path.join(pc.PEEK, f"cuts-{os.path.basename(one.BUILD)}-{name}.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(sys.argv[2]))
    elif sys.argv[1:2] == ["of"]:
        solved(sys.argv[2:])
    else:
        solved([nm for nm, _, _ in pc.ladders()])
        beside()
