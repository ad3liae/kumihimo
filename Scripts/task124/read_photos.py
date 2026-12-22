"""Task 124: the two books' photos of 八つ瀬組 read, and pictures of the solves read by the same code.

    .build/task075/venv/bin/python Scripts/task124/read_photos.py photos        # the three photos: width, a dan / width
    .build/task075/venv/bin/python Scripts/task124/read_photos.py solves        # every settled silk solve of the ladders, drawn as each photo is, read the same way; the lambda the photos ask for
    .build/task075/venv/bin/python Scripts/task124/read_photos.py colours NAME  # which thread has which colour in each photo: every arrangement laid over it
    .build/task075/venv/bin/python Scripts/task124/read_photos.py beside NAME   # the photos and that solve one above the other, .build/task124/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task124/read_photos.py app           # the photos and the app's card and 3D (.build/task124/shots/)

**The photos** (outside git; README): the recipe book p.5, 6 a and b (1920 x 1836, the braid about 90 px wide), untwisted 組糸 in 131 and 129; the textbook p.66's heading (600 dpi, about
115 px), plied yarn in four colours. Straightened with Task 123's `straight`.

**Which way they lie.** The 目 of the two edges lean towards each other, closing at one end of the cord; in the solves they close towards 天 (the end that grows). In all three photos they
close at the tassel: **the tassel is at 天** and the photos are laid with it at the right (the recipe book's turned half round in the page). Half a turn about the cord's own axis leaves
this braid as it is, so front and back look the same.

**Read**, the photos and the pictures alike:
- **a dan / width** (`period`): the autocorrelation along the cord of the colours with the light taken off (each pixel over its mean: with it, the 目 alone come back after one dan whatever
  their colours), over the rows from 0.08 to 0.92 of the width, its first high peak. Colouring a comes back after one dan; b and the textbook's after two.
- **the colours** (`laid_over`): a solve drawn in an arrangement, stretched along the cord until its period is the photo's, laid over a stretch of the photo at every shift: the
  correlation of the colours with the light taken off (each pixel over its mean, less the strip's mean), averaged over stretches of `STRETCH` dans.
"""
from __future__ import annotations

import itertools
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

import base
import peek as pk

lk, one, two, fr = pk.lk, base.one, base.two, base.fr
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
PLACES = "4・20、5・21、12・28、13・29"


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    kind: str
    box: tuple[int, int, int, int]
    turned: bool                        # the tassel at the left of the page
    colouring: str
    dans: int                           # the colours come back after so many


SHOTS = {"a": Shot("レシピ本 p.5 の 6 a", "r07-000.jpg", "recipe", (800, 1000, 1920, 1160), True, "a", 1),
         "b": Shot("レシピ本 p.5 の 6 b", "r07-000.jpg", "recipe", (1100, 1420, 1920, 1570), True, "b", 2),
         "textbook": Shot("教科書 p.66 の頭", "t-000.jpg", "textbook", (0, 770, 2600, 985), False, "figure", 2)}


def photo(which: str) -> lk.Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)).astype(float)
    return lk.straight(im[::-1, ::-1] if s.turned else im, s.kind)


def period(st: lk.Straight, dans: int) -> float:
    """A dan / width."""
    a, b = int(0.08 * ROWS), int(0.92 * ROWS)
    q = tint(st.rgb, 1.0)[a:b]
    ac = np.mean([lk.autocorr(q[..., c], int(1.6 * dans * ROWS)) for c in range(3)], axis=0)
    return lk.first_peak(ac, int(0.3 * dans * ROWS)) / ROWS / dans


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px） | 色が戻るまで | 1段 ÷ 幅 | 3 つに分けて |\n|---|---|---|---|---|")
    out = {}
    for w, s in SHOTS.items():
        st = photo(w)
        n = st.rgb.shape[1] // 3
        part = [period(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.dans) for k in range(3)]
        out[w] = period(st, s.dans)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | {s.dans} 段 | {out[w]:.3f} | " + "・".join(f"{p:.3f}" for p in part) + " |")
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    return out


def drawn(sh: fr.Shape, g: dict, colouring: str, off: float = 0.0) -> lk.Straight:
    """The broad face, drawn and straightened as the photos are, the two cut ends left out."""
    st = lk.straight(lk.drawn(sh, pk.yarns(sh, g), colouring, pk.broad(sh) + off, pk.unit_of(g)), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 12:n - n // 12], st.width, st.spread)


def ladders() -> list[tuple[str, float, str]]:
    out = []
    for nm, _, g in one.solves("silks_"):
        for way in two.WAYS:
            if nm.startswith(f"silks_{way}_zero_lam") and str(g["done"]) == "settled":
                out.append((nm, float(g["lam"]), way))
    return sorted(out, key=lambda v: (v[2], -v[1]))


def _one(name: str) -> dict:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, deg = pk.unit_of(g), pk.broad(sh)
    out = dict(name=name, lam=float(g["lam"]), way=str(g["way"]), wide=lk.width_of(sh, deg) / unit, thin=lk.width_of(sh, deg + 90.0) / unit, ratio=one.ratio(sh))
    for w, s in SHOTS.items():
        out[w] = period(drawn(sh, g, s.colouring), s.dans)
    return out


WAY = dict(own="ねじる", least="ねじらない")


def solves(names: list[str]) -> None:
    from concurrent.futures import ProcessPoolExecutor
    want = photos()
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_one, names or [nm for nm, _, _ in ladders()]))
    print("\n| 解 | λ / D | 敷き方 | Σℓ ÷（80 L） | 幅（D） | 厚さ（D） | 幅 ÷ 厚さ | λ ÷ 幅 | 1段 ÷ 幅の読み a・b・教科書の配色 |\n|---|---|---|---|---|---|---|---|---|")
    for v in got:
        print(f"| {v['name']} | {v['lam']:g} | {WAY[v['way']]} | {v['ratio']:.5f} | {v['wide']:.2f} | {v['thin']:.2f} | {v['wide'] / v['thin']:.2f} | {v['lam'] / v['wide']:.3f} | "
              + "・".join(f"{v[w]:.3f}" for w in SHOTS) + " |")
    print()
    if names:
        return
    for way in two.WAYS:
        rows = sorted((v for v in got if v["way"] == way), key=lambda v: v["lam"])
        if len(rows) < 2:
            continue
        lam = np.array([v["lam"] for v in rows])
        for w, s in SHOTS.items():
            for what, seen in (("読み", np.array([v[w] for v in rows])), ("真の λ ÷ 幅", np.array([v["lam"] / v["wide"] for v in rows]))):
                order = np.argsort(seen)
                inside = seen.min() <= want[w] <= seen.max()
                print(f"{WAY[way]}、{s.title} の {want[w]:.3f} になる λ（{what}で）= {np.interp(want[w], seen[order], lam[order]):.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


# ------------------------------------------------------------------------------------------- the colours

STRETCH = 6


def tint(rgb: np.ndarray, sigma: float) -> np.ndarray:
    s = gaussian_filter(rgb, (sigma, sigma, 0.0))
    return s / np.maximum(s.mean(axis=-1, keepdims=True), 8.0)


def laid_over(st: lk.Straight, dan: float, model: lk.Straight, own: float, dans: int) -> float:
    """dan, own: a dan / width in the photo and in the model."""
    a, b = int(0.06 * ROWS), int(0.94 * ROWS)
    p, m = tint(st.rgb, 2.0)[a:b], tint(model.rgb, 2.0)[a:b]
    n = int(round(m.shape[1] * dan / own))
    x = np.linspace(0, m.shape[1] - 1, n)
    m = np.stack([[np.interp(x, np.arange(m.shape[1]), row) for row in m[..., c]] for c in range(3)], axis=-1)
    size, best = int(STRETCH * dan * ROWS), []
    for at in range(0, p.shape[1] - size + 1, size):
        q = p[:, at:at + size]
        q = q - q.mean(axis=(0, 1))
        got = []
        for k in range(0, min(int(dans * dan * ROWS) + 1, m.shape[1] - size), 2):
            r = m[:, k:k + size]
            r = r - r.mean(axis=(0, 1))
            got.append(float((q * r).sum() / np.sqrt((q * q).sum() * (r * r).sum())))
        best.append(max(got))
    return float(np.mean(best))


def colours(name: str) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    names = {pk.SALMON: "131", pk.PALE: "129", pk.MAGENTA: "マゼンタ", pk.CREAM: "生成り", pk.CYAN: "シアン", pk.GREEN: "黄緑"}
    for w, s in SHOTS.items():
        st = photo(w)
        dan = period(st, s.dans)
        book = pk.COLOURINGS[s.colouring][:4]
        rows = []
        for four in sorted(set(itertools.permutations(book))):
            if four > (four[2], four[3], four[0], four[1]):             # a dan along, the same cord
                continue
            lk.COLOURINGS["_try"] = four * 2
            model = drawn(sh, g, "_try")
            rows.append((laid_over(st, dan, model, float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g)), 2), four))
        print(f"\n{s.title}、{name}（{PLACES} の色。1 段ずらしただけのものは 1 つに数える）:")
        for c, four in sorted(rows, reverse=True):
            print(f"  {c:+.3f}  " + "、".join(names[v] for v in four) + ("  ← 図の配色" if four in (book, book[2:] + book[:2]) else ""))


# ------------------------------------------------------------------------------------------- pictures

def stacked(strips: list[tuple[str, np.ndarray]], path: str, widths: float) -> str:
    from PIL import ImageDraw, ImageFont
    ims = []
    for title, rgb in strips:
        q = np.clip(rgb[:, :int(widths * ROWS)], 0, 255).astype(np.uint8)
        ims.append((title, Image.fromarray(q).resize((2 * q.shape[1], 2 * q.shape[0]), Image.Resampling.LANCZOS)))
    font = ImageFont.truetype(lk.d97.FONT, 22)
    out = Image.new("RGB", (max(i.width for _, i in ims), sum(i.height + 34 for _, i in ims)), "white")
    y = 0
    for title, i in ims:
        ImageDraw.Draw(out).text((8, y + 4), title, fill=(0, 0, 0), font=font)
        out.paste(i, (0, y + 34))
        y += i.height + 34
    path = os.path.join(PEEK, path)
    out.save(path)
    return path


def beside(name: str) -> str:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    lk.COLOURINGS["swapped"] = (pk.PALE, pk.SALMON) * 4
    strips = []
    for w, col, said in (("a", "swapped", "131 と 129 を入れかえた a の配色"), ("b", "b", "b の配色"), ("textbook", "figure", "教科書の組みはじめの図の配色")):
        s = SHOTS[w]
        strips.append((s.title + ("（180° 回して、左が地）" if s.turned else "（左が地）"), photo(w).rgb[:, ROWS // 2:]))
        strips.append((f"{float(g['lam']):g} D、{said}", drawn(sh, g, col).rgb))
    return stacked(strips, f"beside-{name}.png", 7.0)


def app() -> str:
    """The photos over the app's card and 3D in the book colouring (.build/task124/shots/book-card.png, book-solid.png at 0.65), read the same way; 地 left."""
    strips = []
    for title, st, dans in ((SHOTS["b"].title + "（180° 回して、左が地）", photo("b"), 2), (SHOTS["textbook"].title + "（左が地）", photo("textbook"), 2),
                            ("アプリのカード（見本配色: 505・501・528・530）", lk.app_strip("book-card.png", 0.94), 2),
                            ("アプリの 3D、0.65 倍（同じ配色、画面の真ん中 7 割）", lk.app_strip("book-solid.png", 0.7), 2)):
        title += f"　1段 ÷ 幅 {period(st, dans):.3f}"
        print(title)
        strips.append((title, st.rgb))
    return stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        photos()
    elif what == "solves":
        solves(sys.argv[2:])
    elif what == "colours":
        colours(sys.argv[2])
    elif what == "beside":
        print(beside(sys.argv[2]))
    elif what == "app":
        print(app())
