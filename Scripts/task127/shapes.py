"""Task 127: how flat and how oblong the solves of 十二平唐組 are, beside 唐八つ組, 平源氏組, 江戸源氏組 and the other braids as exported (Task 125's `shapes.py`: its `corners`, `filled`, `across`),
and whether the section is a trapezoid.

    .build/task075/venv/bin/python Scripts/task127/shapes.py                 # every settled silk solve, and the exported braids
    .build/task075/venv/bin/python Scripts/task127/shapes.py of NAME ...     # these solves, silks or tubes (HIRAKARA_ORDER=swap: figure 4 before figure 3)
    .build/task075/venv/bin/python Scripts/task127/shapes.py cuts NAME ...   # these cut square to the axis, one above the other, .build/task127/peek/cuts-NAME.png; swap:NAME, a solve of the other order

**A trapezoid** (`taper`): the section's hull lies with its broad face up; its width at a fifth of the thickness below the one broad face over its width at a fifth above the other, the front
(1面's side) over the back: 1 for a rectangle, an ellipse, anything alike above and below. The median of the cuts over a dan, and of the outline wrapped round all of them.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull

import base
import peek as pk
import read_photos as pc

sys.modules.setdefault("read_photos", pc)
s125 = base.by_path("shapes125", "task125", "shapes.py")                # reads this folder's `base`, `peek`, `read_photos`
one, fr, lk, sq = base.one, base.fr, pk.lk, s125.sq
EXPORTS = {"江戸源氏組": ("edo-genji-12", "task126"), "平源氏組": ("hira-genji-16", "task097"), "唐八つ組": ("kara-yatsu-8", "task125"), "八つ瀬組": ("yatsuse-8", "task124"), "角八つ組": ("kaku-yatsu-8", "task101")}
HEAD = ("| 解 | λ / D | 幅・厚さ（D） | 幅 ÷ 厚さ | 箱を埋める割合 | 4倍の波 − 楕円の波 | 4倍の波: 平均の外形 / 切り口ごと | 表の側の幅 ÷ 裏の側の幅 切り口ごと / 1段を重ねた外形 |\n|---|---|---|---|---|---|---|---|")


def chord(p: np.ndarray, at: float) -> float:
    """The width of the hull of points (n, 2) at the height `at` (0 the lowest, 1 the highest)."""
    q = p[ConvexHull(p).vertices]
    y = q[:, 1].min() + at * np.ptp(q[:, 1])
    a, b = q, np.roll(q, -1, axis=0)
    cut = (a[:, 1] - y) * (b[:, 1] - y) < 0
    x = a[cut, 0] + (y - a[cut, 1]) / (b[cut, 1] - a[cut, 1]) * (b[cut, 0] - a[cut, 0])
    return float(np.ptp(x))


def taper(sh: fr.Shape, unit: float, yarn_of: np.ndarray, cuts: int = 24) -> tuple[float, float]:
    _, _, deg = s125.across(sh, unit, yarn_of, cuts)                    # deg: along the width
    s = sq.Section(sh, unit, yarn_of, cuts=cuts)
    a = np.radians(deg)
    if np.sin(a + np.pi / 2.0) < 0.0:                                   # the front up: y (the disk's north) grows towards side 1
        a += np.pi
    r = np.concatenate([s.r, s.r.max(axis=0)[None]])
    both = [chord(p, 0.8) / chord(p, 0.2) for p in (np.stack([v * np.cos(sq.THETA - a), v * np.sin(sq.THETA - a)], axis=1) for v in r)]
    return float(np.median(both[:-1])), both[-1]


def row(title: str, lam: float, sh: fr.Shape, unit: float, yn: np.ndarray) -> str:
    t = taper(sh, unit, yn)
    return f"| {title} | {lam:g} | " + s125.said(sh, unit, yn) + f" | {t[0]:.3f} / {t[1]:.3f} |"


def load(name: str) -> tuple:
    """NAME, or swap:NAME."""
    runs = one.RUNS if ":" not in name else os.path.join(base.HOME, name.split(":")[0], "runs")
    sh, g = fr.load(os.path.join(runs, name.split(":")[-1] + ".npz"))
    return sh, float(g["unit"]), pk.yarns(sh, g), float(g["lam"])


def solved(names: list[str]) -> None:
    print(HEAD)
    for nm in names:
        sh, unit, yn, lam = load(nm)
        print(row(pk.TAG + nm, lam, sh, unit, yn), flush=True)


def beside() -> None:
    for title, (name, folder) in EXPORTS.items():
        sh, unit, yn, head = s125.exported(name, folder)
        print(row(title + "（書き出し）", head["pitch"], sh, unit, yn), flush=True)


def cuts(names: list[str], n: int = 4, px: int = 60) -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    rows = []
    for nm in names:
        sh, unit, yn, lam = load(nm)
        rows.append((f"十二平唐組 {lam:g} D（{nm}）", sh, unit, yn, pk.COLOURINGS["figure"]))
    plain = {"hira-genji-16": tuple(pk.TEAL if p in (3, 4, 5, 6, 11, 12, 13, 14) else pk.YELLOW for p in range(1, 17)), "kara-yatsu-8": (pk.YELLOW, pk.YELLOW, pk.VIOLET, pk.VIOLET) * 2}
    for title in ("唐八つ組", "平源氏組"):
        nm, folder = EXPORTS[title]
        s, unit, yn, head = s125.exported(nm, folder)
        rows.append((f"{title} {head['pitch']:g} D", s, unit, yn, plain[nm]))
    ims = []
    for title, s, unit, yn, col in rows:
        deg = pk.broad(s)
        if np.sin(np.radians(deg)) < 0.0:
            deg += 180.0
        lines = [lk.d97.seen(p, deg) for p in lk.lines_of(s, 3)]        # the broad face up
        w, h = 8 * px, 5 * px
        im = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(im)
        for k in range(n):
            x0 = s.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                p = p if unit != 1.0 else np.stack([np.interp(np.linspace(0, len(p) - 1, 12 * len(p)), np.arange(len(p)), p[:, c]) for c in range(3)], axis=1)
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
    path = os.path.join(pc.PEEK, f"cuts-{names[0].replace(':', '-')}.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(sys.argv[2:]))
    elif sys.argv[1:2] == ["of"]:
        solved(sys.argv[2:])
    else:
        solved([nm for nm, _, _ in pc.ladders()])
        beside()
