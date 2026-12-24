"""Task 125: the two books' photos of 唐八つ組 read, and pictures of the solves read by the same code (Task 124's `read_photos.py`: its `period`, `tint`, `laid_over`, `stacked`).

    .build/task075/venv/bin/python Scripts/task125/read_photos.py photos        # the two photos: width, a dan / width; the width in D beside 角八つ組's
    .build/task075/venv/bin/python Scripts/task125/read_photos.py solves        # every settled silk solve of the ladders, drawn as each photo is, read the same way; the lambda the photos ask for
    .build/task075/venv/bin/python Scripts/task125/read_photos.py colours NAME  # which thread has which colour in each photo, and which end the tassel is at: every arrangement laid over it, both ways about
    .build/task075/venv/bin/python Scripts/task125/read_photos.py vee NAME ...  # the shape of the 「く」 in the photos and in solves: where a dan's colour stands across the cord
    .build/task075/venv/bin/python Scripts/task125/read_photos.py beside NAME   # the photos and that solve one above the other, .build/task125/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task125/read_photos.py app           # the photos and the app's card and 3D (.build/task125/shots/)

**The photos** (outside git; README): the recipe book p.5, 5 (1920 x 1836, the braid about 85 px wide), untwisted 組糸 in 131 and 129; the textbook p.60's heading (600 dpi, about
115 px), plied yarn in salmon and violet. Straightened with Task 123's `straight`.

**Which way they lie: the tassel is at 天, and it is the back** (the south) that is seen. The two faces of the solve are not alike: along the front the edge at the top slants "\\", the 目 next to it
(a small one) "/", the big one "\\", the edge at the bottom "/"; along the back "/", big "\\", small "/", "\\". A photo turned half round in the page passes from the one to the other, so the slants alone
leave two readings, (the back, tassel at 天) and (the front, tassel at 地); the colours follow the threads and tell them apart (`colours`): laid as the book's own figure they fit with the tassel at 天,
as Task 124 read of 八つ瀬組 on the same page of the recipe book. The photos are laid with it at the right (the recipe book's turned half round in the page).
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter

import base
import peek as pk

r124 = base.hd._by_path("photos124", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task124", "read_photos.py"))
lk, one, two, fr = pk.lk, base.one, base.two, base.fr
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
Shot, period, drawn, ladders, stacked, WAY = r124.Shot, r124.period, r124.drawn, r124.ladders, r124.stacked, r124.WAY
SHOTS = {"recipe": Shot("レシピ本 p.5 の 5", "r07-000.jpg", "recipe", (1100, 640, 1920, 790), True, "pairs", 2),
         "textbook": Shot("教科書 p.60 の頭", "t-000.jpg", "textbook", (0, 740, 2640, 980), False, "figure", 2)}
lk.COLOURINGS["pairs"] = (pk.SALMON, pk.SALMON, pk.PALE, pk.PALE) * 2
KAKU = 3.37                             # D: 角八つ組's width as Task 101 solved it (Task 124's `shapes.py`), of the same yarn at the same scale on the recipe book's p.5


SHADOW = 75.0                           # the textbook's page: 255 less a pixel's darkest channel; the cord's own shadow on the paper is under 50, both yarns over 90


def photo(which: str, shadow: float = SHADOW) -> lk.Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)).astype(float)
    if s.kind == "textbook":                                            # the shadow made paper, for the edges alone
        soft = gaussian_filter(im, (1.5, 1.5, 0.0))
        on = binary_fill_holes(binary_closing(255.0 - soft.min(axis=-1) > shadow, iterations=4))
        im = np.where(on[..., None], im, 255.0)
    return lk.straight(im[::-1, ::-1] if s.turned else im, s.kind)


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
    print("教科書の影を切る境を変えると: " + "、".join(f"{v:.0f} で 幅 {photo('textbook', v).width:.1f} px・1段 ÷ 幅 {period(photo('textbook', v), 2):.3f}" for v in (60.0, 75.0, 90.0)))
    page = Image.open(os.path.join(PHOTOS, "r07-000.jpg")).convert("RGB")
    kaku = lk.straight(np.asarray(page.crop((800, 250, 1920, 385))).astype(float), "recipe").width
    wide = photo("recipe").width / kaku * KAKU
    print(f"\nレシピ本 p.5 の 4（角八つ組）の幅 {kaku:.1f} px ＝ {KAKU} D とすると、5 の幅 {wide:.2f} D、1 段 {wide * out['recipe']:.2f} D")
    return out


def _one(name: str) -> dict:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, deg = pk.unit_of(g), pk.broad(sh)
    out = dict(name=name, lam=float(g["lam"]), way=str(g["way"]), wide=lk.width_of(sh, deg) / unit, thin=lk.width_of(sh, deg + 90.0) / unit, ratio=one.ratio(sh))
    for w, s in SHOTS.items():
        out[w] = float(np.mean([period(drawn(sh, g, s.colouring, off), s.dans) for off in (0.0, 180.0)]))
    return out


def solves(names: list[str]) -> None:
    want = photos()
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_one, names or [nm for nm, _, _ in ladders()]))
    print("\n| 解 | λ / D | 敷き方 | Σℓ ÷（80 L） | 幅（D） | 厚さ（D） | 幅 ÷ 厚さ | λ ÷ 幅 | 1段 ÷ 幅の読み レシピ本・教科書の配色 |\n|---|---|---|---|---|---|---|---|---|")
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


def _laid(job: tuple) -> list[tuple]:
    """One arrangement on one face, over the photo as it is laid and turned half round."""
    np.seterr(all="ignore")
    name, w, c, face, st, dan, own = job
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    pair = (pk.SALMON, pk.PALE) if w == "recipe" else (pk.ORANGE, pk.VIOLET)
    lk.COLOURINGS["_try"] = tuple(pair[0] if v else pair[1] for v in c)
    model = drawn(sh, g, "_try", face)
    return [(r124.laid_over(lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread) if turned else st, dan, model, own, 4), c, face, turned) for turned in (False, True)]


def colours(name: str) -> None:
    """Two colours, four threads each: every arrangement that comes back after two dans or fewer, or after four, up to a shift along the cord; the front and the back; the photo as it is
    laid and turned half round in the page."""
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    goes = base.hd.goes()
    own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
    seen, ways = set(), []
    for on in itertools.combinations(range(8), 4):
        c = tuple(int(y in on) for y in range(8))
        orbit = []
        for _ in range(4):
            orbit.append(c)
            n = [0] * 8
            for y in range(8):
                n[goes[y]] = c[y]
            c = tuple(n)
        if min(orbit) not in seen:
            seen.add(min(orbit))
            ways.append(orbit[0])
    book, recipe = (1, 1, 0, 0) * 2, (1, 0) * 4
    for w, s in SHOTS.items():
        st = photo(w)
        dan = period(st, s.dans)
        with ProcessPoolExecutor(6) as pool:
            rows = sorted((r for got in pool.map(_laid, [(name, w, c, face, st, dan, own) for c in ways for face in (0.0, 180.0)]) for r in got), reverse=True)
        print(f"\n{s.title}、{name}（場所 1〜8 の色。サーモンか 131 ＝ ●。並べ方 {len(ways)} 通り × 表・裏 × 房が地・天）:")
        for k, (v, c, face, turned) in enumerate(rows):
            if k < 5 or c in (book, recipe) or tuple(1 - x for x in c) in (book, recipe):
                if k < 5 or c == book or tuple(1 - x for x in c) == book or (c == recipe and k < 60):
                    print(f"  {k + 1:3d}. {v:+.3f}  {''.join('●' if x else '○' for x in c)}  {'裏' if face else '表'}、房のある端が{'地' if turned else '天'}"
                          + ("  ← 教科書の組みはじめの図" if book in (c, tuple(1 - x for x in c)) else "  ← レシピ本 p.50 の図" if c == recipe else ""))


def vee(st: lk.Straight, dan: float) -> np.ndarray:
    """(ROWS,): where a dan's colour stands along the cord at each place across it, in widths, towards 天, its mean taken off: the shape of the 「く」. The phase of the colours'
    two-dan wave, read over stretches of four dans (so a period that drifts does not matter)."""
    q = r124.tint(st.rgb, 1.0)
    axis = np.linalg.eigh(np.cov(q[ROWS // 10:-ROWS // 10].reshape(-1, 3).T))[1][:, -1]
    v = q @ axis
    two, size = 2.0 * dan * ROWS, int(round(4.0 * dan * ROWS))
    turn = np.exp(-2j * np.pi * np.arange(size) / two)
    total = np.zeros(ROWS, dtype=complex)
    for at in range(0, v.shape[1] - size + 1, size):
        c = (v[:, at:at + size] - v[:, at:at + size].mean(axis=1, keepdims=True)) @ turn
        total += c * np.exp(-1j * np.angle(c[ROWS // 10:-ROWS // 10].sum()))
    ph = -np.unwrap(np.angle(total)) / (2.0 * np.pi) * 2.0 * dan
    return ph - ph[int(0.08 * ROWS):int(0.92 * ROWS)].mean()


def vees(names: list[str]) -> None:
    """The 「く」 of the two photos and of solves, front and back: how far along each place across stands, and how it slants (the angle from the cord's length)."""
    at = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    inside = slice(int(0.08 * ROWS), int(0.92 * ROWS))
    got = {s.title: vee(photo(w), period(photo(w), s.dans)) for w, s in SHOTS.items()}
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
        for off, face in ((0.0, "表"), (180.0, "裏")):
            got[f"{nm} {face}"] = vee(drawn(sh, g, "figure", off), own)
    print("| 紐の幅の中の所（上の縁 0、下の縁 1） | " + " | ".join(f"{a:g}" for a in at) + " | 縁の傾き 上・下 | レシピ本の写真との差（rms） | 教科書の写真との差（rms） |\n|" + "---|" * (len(at) + 4))
    first = list(got.values())[:2]
    for title, v in got.items():
        slope = [np.degrees(np.arctan2(1.0, abs(np.polyfit(np.arange(ROWS)[a:b] / ROWS, v[a:b], 1)[0]))) for a, b in ((int(0.06 * ROWS), int(0.24 * ROWS)), (int(0.76 * ROWS), int(0.94 * ROWS)))]
        off = [float(np.sqrt(np.mean((v - f)[inside] ** 2))) for f in first]
        print(f"| {title} | " + " | ".join(f"{np.interp(a * ROWS, np.arange(ROWS), v):+.2f}" for a in at) + f" | {slope[0]:.0f}°・{slope[1]:.0f}° | {off[0]:.3f} | {off[1]:.3f} |")


def beside(name: str) -> str:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    strips = []
    for w, col, said in (("recipe", "pairs", "北と南が 131、東と西が 129"), ("textbook", "figure", "教科書の組みはじめの図の配色")):
        s = SHOTS[w]
        strips.append((s.title + ("（180° 回して、右が天）" if s.turned else "（右が天）"), photo(w).rgb[:, ROWS // 2:]))
        for off, face in ((0.0, "表"), (180.0, "裏")):
            strips.append((f"{float(g['lam']):g} D、{said}、{face}", drawn(sh, g, col, off).rgb))
    return stacked(strips, f"beside-{name}.png", 7.0)


def app() -> str:
    """The photos over the app's card and 3D in the book colouring (.build/task125/shots/book-card.png, book-solid.png at 0.65), read the same way; 天 right."""
    strips = []
    for title, st in ((SHOTS["recipe"].title + "（180° 回して、右が天）", photo("recipe")), (SHOTS["textbook"].title + "（右が天）", photo("textbook")),
                      ("アプリのカード（見本配色）", lk.app_strip("book-card.png", 0.94)), ("アプリの 3D、0.65 倍（同じ配色、画面の真ん中 7 割）", lk.app_strip("book-solid.png", 0.7))):
        title += f"　1段 ÷ 幅 {period(st, 2):.3f}"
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
    elif what == "vee":
        vees(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2]))
    elif what == "app":
        print(app())
