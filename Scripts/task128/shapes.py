"""Task 128: how flat and how square the solves of 綾杉組 are, beside 丸四つ組 (whose two hands are these with one thread where this braid has three) and the other braids as exported
(Task 125's `shapes.py`: its `corners`, `across`).

    .build/task075/venv/bin/python Scripts/task128/shapes.py                 # every settled silk solve, and the exported braids
    .build/task075/venv/bin/python Scripts/task128/shapes.py of NAME ...     # these solves, silks or tubes
    .build/task075/venv/bin/python Scripts/task128/shapes.py cuts NAME ...   # these cut square to the axis, 1面 up, over 丸四つ組's, .build/task128/peek/cuts-NAME.png
    .build/task075/venv/bin/python Scripts/task128/shapes.py apart NAME ...  # how far the bundles' middles are from the first one's, laid on it
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import minimize
from scipy.spatial import cKDTree

import base
import peek as pk
import read_photos as pc

sys.modules.setdefault("read_photos", pc)
s125 = base.by_path("shapes125", "task125", "shapes.py")                # reads this folder's `base`, `peek`, `read_photos`
one, fr, lk = base.one, base.fr, pk.lk
EXPORTS = {"丸四つ組": ("maru-yotsu-4", "task097"), "角八つ組": ("kaku-yatsu-8", "task101"), "江戸八つ組": ("edo-yatsu-8", "task123"), "十二平唐組": ("juni-hirakara-12", "task127"),
           "江戸源氏組": ("edo-genji-12", "task126"), "平源氏組": ("hira-genji-16", "task097")}
HEAD = ("| 解 | 区間 / D | 主軸の幅・厚さ（D） | 幅 ÷ 厚さ | 箱を埋める割合 | 4倍の波 − 楕円の波 | 4倍の波: 平均の外形 / 切り口ごと | 幅 0°・45°・90°・135°（D、1面の側から） | 1番広い ÷ 1番狭い |\n|---|---|---|---|---|---|---|---|---|")


def round_it(sh: fr.Shape, unit: float, north: float) -> tuple[list[float], float]:
    """The width seen from the north and every 45 deg on; the widest over the narrowest of every 5 deg."""
    w = {d: lk.width_of(sh, north + d) / unit for d in range(0, 180, 5)}
    return [w[d] for d in (0, 45, 90, 135)], max(w.values()) / min(w.values())


def row(title: str, lam: float, sh: fr.Shape, unit: float, yn: np.ndarray, north: float) -> str:
    four, ratio = round_it(sh, unit, north)
    return f"| {title} | {lam:g} | " + s125.said(sh, unit, yn) + " | " + "・".join(f"{v:.2f}" for v in four) + f" | {ratio:.2f} |"


def load(name: str) -> tuple:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    return sh, float(g["unit"]), pk.yarns(sh, g), float(g["lam"])


def solved(names: list[str]) -> None:
    print(HEAD)
    for nm in names:
        sh, unit, yn, lam = load(nm)
        print(row(nm, lam, sh, unit, yn, pk.north(sh, yn)), flush=True)


def beside() -> None:
    for title, (name, folder) in EXPORTS.items():
        sh, unit, yn, head = s125.exported(name, folder)
        print(row(title + "（書き出し）", sh.L / unit, sh, unit, yn, 90.0), flush=True)


def cuts(names: list[str], n: int = 4, px: int = 60) -> str:
    font = ImageFont.truetype(lk.d97.FONT, 20)
    rows = []
    for nm in names:
        sh, unit, yn, lam = load(nm)
        rows.append((f"綾杉組 1段 {3 * lam:g} D（{nm}）", sh, unit, yn, pk.COLOURINGS["figure"], pk.north(sh, yn)))
    s, unit, yn, head = s125.exported(*EXPORTS["丸四つ組"])
    rows.append((f"丸四つ組 {head['pitch']:g} D", s, unit, yn, (pk.BLACK, pk.PINK) * 2, 90.0))
    ims = []
    for title, s, unit, yn, col, north in rows:
        lines = [lk.d97.seen(p, north) for p in lk.lines_of(s, 3)]      # 1面 up
        w, h = 7 * px, 6 * px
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
        d.text((6, 2), f"{title} の切り口（区間の 1/{n} ごと、上が 1面）", fill=(0, 0, 0), font=font)
        ims.append(im)
    out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 6 for i in ims)), "white")
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height + 6
    path = os.path.join(pc.PEEK, f"cuts-{names[0]}.png")
    out.save(path)
    return path


def middles(name: str, a: int = 60) -> tuple[list[np.ndarray], float, int]:
    """Every bundle's middle followed over the six repeats to where its thread is home, `a` points a repeat (D); the repeat's length; the repeats in the solve's section."""
    sh, unit, yn, lam = load(name)
    dans = int(fr.load(os.path.join(one.RUNS, name + ".npz"))[1].get("dans", 1))
    out = []
    for y in range(12):
        silks = []
        for f in np.flatnonzero(yn == y):
            q = np.asarray(sh.followed(int(f), 6 // dans)) / unit
            t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            silks.append(np.stack([np.interp(np.linspace(0.0, t[-1], 6 * a + 1), t, q[:, c]) for c in range(3)], axis=1))
        out.append(np.mean(silks, axis=0))
    return out, sh.L / unit / dans, dans


def apart(names: list[str]) -> None:
    """The middles of each solve against the first's, turned about the axis and slid along it to lie closest: point to the nearest of the same bundle's line."""
    ref, lam, _ = middles(names[0])
    fine = [np.stack([np.interp(np.linspace(0, len(c) - 1, 12 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1) for c in ref]
    trees = [cKDTree(np.concatenate([c - [6 * lam, 0, 0], c, c + [6 * lam, 0, 0]])) for c in fine]
    print(f"{names[0]} に重ねた束の芯のずれ（D）\n\n| 解 | 二乗平均 | 95% | 最大 | 重ねるのに回した角・ずらした長さ | 区間の中のくり返しごとの二乗平均 |\n|---|---|---|---|---|---|")
    for nm in names[1:]:
        cores, its, dans = middles(nm)
        cores = [c * [lam / its, 1.0, 1.0] for c in cores]              # a solve at another lambda is laid on it by its share of the repeat

        def off(v: np.ndarray) -> list[np.ndarray]:
            c, s = np.cos(v[1]), np.sin(v[1])
            return [t.query(q @ np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]]) + [v[0], 0, 0])[0] for t, q in zip(trees, cores)]
        best = minimize(lambda v: float(np.mean(np.concatenate(off(v)) ** 2)), np.zeros(2), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-7, initial_simplex=[[0, 0], [0.1, 0], [0, 0.05]]))
        d = off(best.x)
        flat = np.concatenate(d)
        a = (len(d[0]) - 1) // 6
        each = [np.sqrt(np.mean(np.concatenate([q[k * a:(k + 1) * a] for q in d for k in range(j, 6, dans)]) ** 2)) for j in range(dans)]
        print(f"| {nm} | {np.sqrt(np.mean(flat ** 2)):.3f} | {np.quantile(flat, 0.95):.3f} | {flat.max():.3f} | {np.degrees(best.x[1]):+.2f}°・{best.x[0]:+.3f} | " + "・".join(f"{v:.3f}" for v in each) + " |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(sys.argv[2:]))
    elif sys.argv[1:2] == ["apart"]:
        apart(sys.argv[2:])
    elif sys.argv[1:2] == ["of"]:
        solved(sys.argv[2:])
    else:
        solved([nm for nm, _, _ in pc.ladders()])
        beside()
