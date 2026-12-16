"""Task 101: the solves drawn in the books' colours beside the photos. All in .build/task101/peek/ (outside git: the photos are the books').

    .build/task075/venv/bin/python Scripts/task101/draw.py beside [--way least] [--lams 2.67,1.65,1.5]     # recipe.png, textbook.png
    .build/task075/venv/bin/python Scripts/task101/draw.py round LAM [--way least]                        # round.png: one solve from eight sides
    .build/task075/venv/bin/python Scripts/task101/draw.py patterns LAM [--way least]                     # patterns.png: p.59's two colourings
    .build/task075/venv/bin/python Scripts/task101/draw.py cuts [--way least]                             # cuts.png: the cross-sections, 八つ金剛 S beside them

Every braid lies with its start (地) at the left and is drawn equally wide, under Task 094's slanting light.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo as ph  # noqa: E402
import silks as sk  # noqa: E402
import square as sq  # noqa: E402

tu, kk, fr = ph.tu, ph.kk, ph.fr
PEEK = os.path.join(tu.BUILD, "peek")
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
WIDE, LONG, PAD = 150, 1500, 8           # px
C = {"橙": (0.97, 0.45, 0.32), "青": (0.06, 0.49, 0.64), "緑": (0.59, 0.71, 0.36), "黄": (0.96, 0.83, 0.55), "灰": (0.86, 0.86, 0.82)}


def load(way: str, lam: float) -> tuple[ph.Cord, dict]:
    sh, g = fr.load(sk.path_of(way, lam))
    if g["done"] != "settled":
        raise SystemExit(f"{way} {lam:g} D is not settled")
    return ph.Cord(sh, g["yarn_of"], 2 + max(8, int(math.ceil(LONG / WIDE * 4.2 / lam)))), g


def drawn(c: ph.Cord, colours: np.ndarray, deg: float) -> tuple[Image.Image, float]:
    """(the braid, WIDE px across, LONG px of it, its outline not cut off; its width, D is the caller's)."""
    rgb, width = ph.picture(c, colours, deg, WIDE, margin=0.06)
    px = (c.sections - 2) * c.L * WIDE / width
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((int(round(px)), int(round(WIDE * 1.12))), Image.Resampling.LANCZOS)
    return im.crop((0, 0, LONG, im.height)), width


def photo(which: str) -> Image.Image:
    st = ph.straight(which, margin=0.06)
    im = Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8))
    return im.resize((int(round(im.width * WIDE / st.width)), int(round(WIDE * 1.12))), Image.Resampling.LANCZOS).crop((0, 0, LONG, int(round(WIDE * 1.12))))


def sheet(rows: list[tuple[str, Image.Image]], name: str) -> None:
    f = ImageFont.truetype(FONT, 20)
    h = sum(im.height + 30 + PAD for _, im in rows)
    out = Image.new("RGB", (max(im.width for _, im in rows) + 2 * PAD, h + PAD), "white")
    d, y = ImageDraw.Draw(out), PAD
    for text, im in rows:
        d.text((PAD, y), text, fill=(20, 20, 20), font=f)
        out.paste(im, (PAD, y + 28))
        y += im.height + 30 + PAD
    path = os.path.join(PEEK, name)
    out.save(path)
    print(path)


def beside(way: str, lams: list[float]) -> None:
    cords = {lam: load(way, lam) for lam in lams}
    st = ph.straight("recipe")
    r = ph.read(st.rgb, st.width, "recipe")
    deg = {lam: ph.best_view(c, "recipe", r) for lam, (c, _) in cords.items()}
    rows = [(f"レシピ本 p.5 の写真: 4 段 ÷ 幅 {r.period:.2f}、目の傾き {r.lean:+.0f}°", photo("recipe"))]
    for lam, (c, g) in cords.items():
        im, w = drawn(c, ph.threads_colours("recipe"), deg[lam])
        rows.append((f"解 λ {lam:g} D（写真の配色、{deg[lam]:.0f}° から）: 4 λ ÷ 幅 {4 * c.L / w:.2f}", im))
    sheet(rows, "recipe.png")
    st = ph.straight("textbook")
    r = ph.read(st.rgb, st.width, "textbook")
    rows = [(f"教科書 p.58 の写真: 4 段 ÷ 幅 {r.period:.2f}、目の傾き {r.lean:+.0f}°", photo("textbook"))]
    for lam, (c, g) in cords.items():
        im, w = drawn(c, ph.as_shot("textbook"), ph.best_view(c, "textbook", r))
        rows.append((f"解 λ {lam:g} D（写真のとおり、橙が時計回りの4本）: 4 λ ÷ 幅 {4 * c.L / w:.2f}", im))
    im, w = drawn(cords[lams[-1]][0], ph.threads_colours("textbook"), deg[lams[-1]])
    rows.append((f"解 λ {lams[-1]:g} D（図と本文のとおり、橙が「特徴」の4本）", im))
    sheet(rows, "textbook.png")


def round_(way: str, lam: float) -> None:
    c, g = load(way, lam)
    rows = []
    for k in range(8):
        im, w = drawn(c, ph.threads_colours("recipe"), 45.0 * k)
        rows.append((f"λ {lam:g} D、{45 * k}° から: 幅 {w / float(g['unit']):.2f} D", im))
    sheet(rows, "round.png")


def patterns(way: str, lam: float) -> None:
    c, _ = load(way, lam)
    dashed = np.array([C["緑"]] * 5 + [C["灰"]] * 2 + [C["緑"]])
    arrows = np.array([C["青"]] * 2 + [C["緑"]] * 4 + [C["青"]] * 2)
    rows = []
    for what, col in (("p.59 左（6・7番だけ灰、残りは緑）", dashed), ("p.59 右（1・2面が青、3・4面が黄緑）", arrows)):
        for deg in (0.0, 45.0, 90.0, 135.0):
            rows.append((f"{what}、{deg:.0f}° から", drawn(c, col, deg)[0]))
    sheet(rows, "patterns.png")


def cuts(way: str) -> None:
    """The outline of a single cut (grey, eight of them) and the mean one (black), the 特徴's share in red."""
    names = [(f"λ {g['lam']:g} D", sq.Section(sh, float(g["unit"]), g["yarn_of"])) for _, sh, g in sk.solves() if g["way"] == way and g["done"] == "settled" and g["lam"] in (5.0, 3.0, 2.67, 1.65, 1.5)]
    names.append(("八つ金剛 S 2.67 D", sq.kongo()))
    size = 300
    out = Image.new("RGB", (size * len(names), size + 40), "white")
    d, f = ImageDraw.Draw(out), ImageFont.truetype(FONT, 18)
    for i, (title, s) in enumerate(names):
        k = size / 2 / (2.5 * s.unit)
        at = lambda r, t: (size * i + size / 2 + k * r * math.cos(t), 40 + size / 2 - k * r * math.sin(t))  # noqa: E731,B023
        for j in range(0, len(s.r), max(1, len(s.r) // 8)):
            d.line([at(r, t) for r, t in zip(s.r[j], sq.THETA)] + [at(s.r[j][0], sq.THETA[0])], fill=(190, 190, 190))
        ours = sq.CORNER_GROUP[s.yarn_of[s.owner]].mean(axis=0)
        m = len(sq.THETA)
        for j in range(m):
            v = ours[j]
            d.line([at(s.mean[j], sq.THETA[j]), at(s.mean[(j + 1) % m], sq.THETA[(j + 1) % m])], fill=(int(40 + 190 * v), 40, int(230 - 190 * v)), width=4)
        d.text((size * i + 8, 8), title, fill=(20, 20, 20), font=f)
    path = os.path.join(PEEK, "cuts.png")
    out.save(path)
    print(path)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("beside", "round", "patterns", "cuts"))
    ap.add_argument("lam", nargs="?", type=float)
    ap.add_argument("--way", choices=sk.WAYS, default="least")
    ap.add_argument("--lams", default="2.67,1.65,1.5")
    a = ap.parse_args()
    if a.what == "beside":
        beside(a.way, [float(v) for v in a.lams.split(",")])
    elif a.what == "round":
        round_(a.way, a.lam)
    elif a.what == "patterns":
        patterns(a.way, a.lam)
    else:
        cuts(a.way)
