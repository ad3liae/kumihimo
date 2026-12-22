"""Task 124: how flat the solves of 八つ瀬組 are, beside 江戸八つ組's at the same lambda, the other braids as exported, and the recipe book's photo.

    .build/task075/venv/bin/python Scripts/task124/shapes.py            # the tables
    .build/task075/venv/bin/python Scripts/task124/shapes.py waves NAME ...    # Task 123's measures (its `shape.py`): the outline's waves, the two helices
    .build/task075/venv/bin/python Scripts/task124/shapes.py cuts LAM   # both braids cut square to the axis and drawn at that lambda, .build/task124/peek/edo-and-yatsuse-LAM.png

**Width and thickness** (`across`): the extent across along the section's long principal axis and square to it (the section's slow turn taken off, Task 101's `Section`), the median along
the cord, the silks' thickness counted. The axes are those of the silks' lengths (`peek.broad`'s), so that the broad face is seen flat on; the greatest extent of all lies a few degrees
off it, corner to corner, and the one square to that is no thickness. The same for every braid here.

**The width in D from the photo**: the recipe book's p.5 shows 角八つ組 (4) at the same scale, of the same yarn (1/8 x 8). Its width in px (it lies on a side) is Task 101's solve's
narrowest width in D.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import peek as pk
import read_photos as pc
import shape as s123                    # Task 123's: `Section`, the exports' reader, `helices`

one, fr, lk, sq, rd = base.one, base.fr, pk.lk, s123.sq, s123.rd
EXPORTS = {"江戸八つ組（123）": ("edo-yatsu-8", "task123"), "角八つ組（101）": ("kaku-yatsu-8", "task101"), "八つ金剛 S（097）": ("yatsu-kongo-s-8", "task097"),
           "十六平源氏組（097）": ("hira-genji-16", "task097"), "十六金剛ねじり組 Z（110）": ("jyuroku-kongo-nejiri-16", "task110")}


def across(sh: fr.Shape, unit: float, yarn_of: np.ndarray, cuts: int = 24) -> tuple[float, float, float]:
    """(width, thickness square to it, D; the width's direction, deg)."""
    s = sq.Section(sh, unit, yarn_of, cuts=cuts)
    q = s.p[(s.p[:, 0] >= 0.0) & (s.p[:, 0] < sh.L), 1:]                # evenly spaced along the silks
    _, v = np.linalg.eigh(np.cov(q.T))
    bins = np.minimum((s.p[(s.p[:, 0] >= 0.0) & (s.p[:, 0] < sh.L), 0] / sh.L * 40).astype(int), 39)

    def extent(axis: np.ndarray) -> float:
        d = q @ axis
        return (float(np.median([np.ptp(d[bins == k]) for k in range(40)])) + 1.0) / unit
    return extent(v[:, 1]), extent(v[:, 0]), float(np.degrees(np.arctan2(v[1, 1], v[0, 1])) % 180.0)


def exported(name: str, folder: str) -> tuple[fr.Shape, float, np.ndarray, dict]:
    sec = rd.load(name, os.path.join(base.fa._SCRIPTS, folder, "export"))
    thick = float(sec.head["silkDiameter"])
    return fr.from_chains([p / thick for p in sec.lines], sec.next, sec.turn, sec.length / thick), 1.0 / thick, sec.yarn - 1, sec.head


def table() -> None:
    print("| λ / D | 八つ瀬 Σℓ ÷（80 L） | 幅・厚さ（D） | 幅 ÷ 厚さ | 江戸八つ Σℓ ÷（80 L） | 幅・厚さ（D） | 幅 ÷ 厚さ | Σℓ の比 |\n|---|---|---|---|---|---|---|---|")
    for nm, lam, way in pc.ladders():
        if way != "least":
            continue
        cells = [f"{lam:g}"]
        r = []
        for runs in (one.RUNS, base.EDO_RUNS):
            path = os.path.join(runs, nm + ".npz")
            if not os.path.exists(path):
                cells += ["—"] * 3
                continue
            sh, g = fr.load(path)
            w, t, _ = across(sh, float(g["unit"]), np.asarray(g["yarn_of"]))
            r.append(one.ratio(sh))
            cells += [f"{r[-1]:.5f}", f"{w:.2f}・{t:.2f}", f"{w / t:.2f}"]
        print("| " + " | ".join(cells) + f" | {r[0] / r[1]:.3f} |" if len(r) == 2 else "| " + " | ".join(cells) + " | — |", flush=True)
    print("\n| 書き出してある組み | λ / D | 幅・厚さ（D） | 幅 ÷ 厚さ |\n|---|---|---|---|")
    kaku = None
    for title, (name, folder) in EXPORTS.items():
        try:
            sh, unit, yn, head = exported(name, folder)
        except FileNotFoundError:
            print(f"| {title} | 書き出しが無い |")
            continue
        w, t, _ = across(sh, unit, yn)
        if name.startswith("kaku"):
            s = sq.Section(sh, unit, yn, cuts=24)
            kaku = float(s.widths(3.0)[1].min())
        print(f"| {title} | {head['pitch']:g} | {w:.2f}・{t:.2f} | {w / t:.2f} |", flush=True)
    page = Image.open(os.path.join(pc.PHOTOS, "r07-000.jpg")).convert("RGB")
    st = lk.straight(np.asarray(page.crop((800, 250, 1920, 385))).astype(float)[::-1, ::-1], "recipe")
    Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(pc.PEEK, "_straight-kaku.png"))
    print(f"\nレシピ本 p.5 の 4（角八つ組）の幅 {st.width:.1f} px（{st.spread[0]:.0f}〜{st.spread[1]:.0f}）＝ 解の {kaku:.2f} D → 1 D = {st.width / kaku:.1f} px")
    for w in ("a", "b"):
        q = pc.photo(w)
        print(f"  6 {w}: 幅 {q.width:.1f} px ＝ {q.width / st.width * kaku:.2f} D、1 段 {pc.period(q, pc.SHOTS[w].dans) * q.width / st.width * kaku:.2f} D")


def cuts(lam: float, n: int = 4, px: int = 56) -> str:
    col = [tuple(int(255 * v) for v in c) for c in pk.COLOURINGS["figure"]]
    font = ImageFont.truetype(lk.d97.FONT, 20)
    rows = []
    for title, runs in (("八つ瀬", one.RUNS), ("江戸八つ", base.EDO_RUNS)):
        sh, g = fr.load(os.path.join(runs, f"silks_least_zero_lam{lam:g}.npz"))
        unit, yn, deg = float(g["unit"]), np.asarray(g["yarn_of"]), pk.broad(sh)
        lines = [lk.d97.seen(p, deg) for p in lk.lines_of(sh, 3)]      # the broad face up
        w, h = 6 * px, 4 * px
        row = Image.new("RGB", (w * n, h + 28), (158, 158, 153))
        d = ImageDraw.Draw(row)
        for k in range(n):
            x0 = sh.L * (1.0 + k / n)
            for f, p in enumerate(lines):
                for q in p[np.abs(p[:, 0] - x0) < 0.5]:
                    rad = np.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = w * k + w / 2 + q[1] / unit * px, 28 + h / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=col[yn[f]])
        d.text((6, 2), f"{title}、{lam:g} D の切り口（1/{n} 段ごと）", fill=(0, 0, 0), font=font)
        wide = 200.0 * lk.width_of(sh, deg) / unit / 5.0
        im = Image.fromarray(lk.drawn(sh, yn, "figure", deg, unit, wide, 8).astype(np.uint8))
        rows += [row, im.crop((0, 0, min(im.width, row.width), im.height))]
    out = Image.new("RGB", (max(r.width for r in rows), sum(r.height + 6 for r in rows)), "white")
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height + 6
    path = os.path.join(pc.PEEK, f"edo-and-yatsuse-{lam:g}.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["cuts"]:
        print(cuts(float(sys.argv[2])))
    elif sys.argv[1:2] == ["waves"]:
        s123.ours(sys.argv[2:])
    else:
        table()
