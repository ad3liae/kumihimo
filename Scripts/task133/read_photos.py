"""Task 133: the books' photos of 鎖つなぎ組 and 八つ土筆組 read, and pictures of the solves read by the same code (Task 129's straightening).

    .build/task075/venv/bin/python Scripts/task133/read_photos.py photos                            # both braids' photos: width, a dan / width, the lines' colours and leans
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/read_photos.py solves [NAME ...]  # every settled silk solve of the ladders (or those) by its own numbers, and the lambda the photos ask for
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/read_photos.py drawn NAME ...     # these drawn as each photo has the cord, and read as the photo is
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/read_photos.py beside NAME ...    # the photos over those solves, .build/task133/<braid>/peek/beside-NAME.png
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/read_photos.py app                # the photos over the app's 3D and card (.build/task133/<braid>/shots/, `shoot.sh`)

**The photos** (outside git): the recipe book's p.4, 1 (鎖つなぎ組 alone; the author's Kindle picture, 1920 px a page) is untwisted 組糸 and the main one; the textbook's headings (600 dpi) are plied yarn.
All three have the tassel at the right.

**What is read.** Every pair of threads makes two lines along the cord, over against each other, a 目 a dan in each (八つ土筆組's upright and flat pairs two): so
- **a dan / width**: the brightness along the photo's marked line (`Shot.line`: the pink one, the salmon one), its autocorrelation's first high peak, refined over its repeats. The width is the outline's.
- **the lines** (`lines`): from the top edge down, the colour each line has and how its 目 lean from the cord's axis, rising to the right (／) + (Task 123's `tensor_lean`).
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

import base
import peek as pk

r129 = base.by_path("photos129", "task129", "read_photos.py")           # reads this folder's `base` and `peek`
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS = lk.ROWS
WAY = r129.WAY


@dataclass(frozen=True)
class Shot(r129.Shot):
    line: str                           # the colour of the line the dan is read along (peek.AS)
    front: float                        # deg: the side a solve is drawn from to have its lines where the photo has them (縦 stands at 90 and 270 deg, 横 at 0 and 180, 右斜め at 45, 左斜め at 135)


SHOTS_OF = {"kusari": {"r": Shot("レシピ本 p.4 の 1", "n6-000.jpg", (0, 560, 1180, 730), False, "recipe", "", "photo", "131", 111.0),
                       "t": Shot("教科書 p.54 の頭", "t-054.jpg", (0, 760, 2730, 960), False, "textbook", "", "figure", "桃", 87.0)},
            "tsukushi": {"t": Shot("教科書 p.56 の頭", "t-056.jpg", (0, 750, 2740, 970), False, "textbook", "", "figure", "桃", 53.0)}}
SHOTS = SHOTS_OF[base.ORDER]
r129.SHOTS = SHOTS
lk.APP = os.path.join(base.HOME, base.ORDER, "shots")                    # `shoot.sh`
READ = os.path.join(base.HOME, "photo", f"_read-{base.ORDER}.json")
# the recipe book's cord is not in the colours of its own p.46: its lines go 101, 129, 131, 129 round, where the figure's go 101, 131, 129, 131 (`lines`): 129 and 131 stand in each other's places.
# So read, its four lines lean as the hands' do (`drawn`): 右斜め ＼, 縦 ／, 左斜め ／, 横 ＼ from the top edge down
pk.AS.setdefault("地", (0.6, 0.6, 0.58))
if base.ORDER == "kusari":
    swap = {"131": "129", "129": "131", "101": "101"}
    pk.NAMES["photo"] = tuple(swap[n] for n in pk.NAMES["recipe"])
    lk.COLOURINGS["photo"] = pk.COLOURINGS["photo"] = tuple(pk.AS[n] for n in pk.NAMES["photo"])


def on_cord(rgb: np.ndarray, kind: str) -> np.ndarray:
    colour, light = rgb.max(axis=-1) - rgb.min(axis=-1), rgb.mean(axis=-1)
    return (colour > 30.0) | (light > 190.0) if kind == "recipe" else (colour > 40.0) & (light > 60.0)


r129.on_cord = on_cord


def near(rgb: np.ndarray, colouring: str) -> tuple[list[str], np.ndarray]:
    """(the colouring's colours; which of them each pixel's hue is nearest)."""
    names = list(dict.fromkeys(pk.NAMES[colouring]))
    ref = np.array([pk.AS[n] for n in names])
    q = rgb / np.maximum(rgb.mean(axis=-1, keepdims=True), 8.0)
    return names, np.argmin(((q[..., None, :] - ref / ref.mean(axis=-1, keepdims=True)) ** 2).sum(axis=-1), axis=-1)


def band(st: lk.Straight, s: Shot) -> slice:
    """The rows where the marked line's colour is in the majority, the run nearest the middle."""
    names, k = near(gaussian_filter(st.rgb, (1.0, 1.0, 0.0)), s.colouring)
    on = gaussian_filter1d((k == names.index(s.line)).mean(axis=1), 1.5) > 0.5
    rows = np.flatnonzero(on)
    if not len(rows):
        raise ValueError(f"{s.title}: no line of {s.line}")
    runs = np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1)
    r = min((r for r in runs if len(r) > 5), key=lambda r: abs(r.mean() - ROWS / 2))
    return slice(int(r[0]), int(r[-1]) + 1)


def dan_of(st: lk.Straight, s: Shot) -> tuple[float, float]:
    """(a dan / width along the marked line; how high the autocorrelation stands there)."""
    lum = gaussian_filter(lk.brightness(st.rgb), 1.0)[band(st, s)]
    ac = lk.autocorr(lum, min(int(8.0 * ROWS), int(0.6 * lum.shape[1])))
    p = lk.first_peak(ac[:int(2.2 * ROWS)], int(0.35 * ROWS))
    n = 1
    for m in range(2, 7):
        lo, hi = int((m - 0.15) * p), int((m + 0.15) * p) + 1
        if hi >= len(ac) or ac[lo:hi].max() < 0.12:
            break
        k = lo + int(np.argmax(ac[lo:hi]))
        p, n = k / m, m
    return p / ROWS, float(ac[int(round(p * 1))])


def lines(st: lk.Straight, s: Shot) -> list[tuple[str, float, float, float]]:
    """From the top edge down: (the colour, where across the width it begins and ends, its 目's lean): the rows cut where the brightness along the cord has a valley or the colour changes."""
    names, k = near(gaussian_filter(st.rgb, (1.0, 1.0, 0.0)), s.colouring)
    share = np.array([gaussian_filter1d((k == q).mean(axis=1), 2.0) for q in range(len(names))])
    top = share.argmax(axis=0)
    out, a = [], 0
    for r in range(1, ROWS + 1):
        if r == ROWS or top[r] != top[a]:
            if r - a >= 6:
                cut = (r - a) // 6
                out.append((names[top[a]], a / ROWS, r / ROWS, lk.tensor_lean(lk.brightness(st.rgb)[a + cut:r - cut], 2.0)))
            a = r
    return out


def _photo(w: str) -> tuple[str, float]:
    np.seterr(all="ignore")
    s, st = SHOTS[w], r129.photo(w)
    got, high = dan_of(st, s)
    n = st.rgb.shape[1] // 2
    part = [dan_of(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s)[0] for k in range(2)]
    os.makedirs(lk.PEEK, exist_ok=True)
    Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(lk.PEEK, f"_straight-{w}.png"))
    said = (f"| {s.title} | {st.width:.1f}（{st.spread[0]:+.1f}・{st.spread[1]:+.1f}） | 幅の {st.rgb.shape[1] / ROWS:.1f} 倍 | {got:.3f}（山の高さ {high:.2f}） | " + "・".join(f"{p:.3f}" for p in part) + " | "
            + "、".join(f"{c} {a:.2f}〜{b:.2f} {v:+.0f}°" for c, a, b, v in lines(st, s)) + " | ")
    other = []
    for r129.SHARE in (0.25, 0.75):
        o = r129.photo(w)
        other.append(f"幅 {o.width:.1f} px で {dan_of(o, s)[0]:.3f}")
    r129.SHARE = 0.5
    return said + "・".join(other) + " |", got


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px、真ん中から上・下へ） | 写っている長さ | 1段 ÷ 幅 | 左半分・右半分 | 上の縁から下への線（色、幅の中の場所、目の傾き） | 輪郭を紐から地へ 1/4・3/4 移った所に取ると |\n|---|---|---|---|---|---|---|")
    out = {}
    for w in SHOTS:
        said, out[w] = _photo(w)
        print(said)
    with open(READ, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return out


def want() -> dict[str, float]:
    if not os.path.exists(READ):
        photos()
    with open(READ, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------- the solves

def ladders(turn: str = "zero") -> list[tuple[str, float, str]]:
    out = [(nm, float(g["lam"]), way) for nm, _, g in one.solves("silks_") for way in two.WAYS if nm.startswith(f"silks_{way}_{turn}_lam") and str(g["done"]) == "settled"]
    return sorted(out, key=lambda v: (v[2], -v[1]))


def solves(names: list[str]) -> None:
    ask, rows = want(), []
    print("| 解 | λ / D | 敷き方 | Σℓ ÷（80 L） | 1段のねじ | 外形の幅（D、向き 15° ごと 平均・最小〜最大） | 1段 ÷ 幅 |\n|---|---|---|---|---|---|---|")
    for nm in names or [n for n, _, _ in ladders()]:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        ws, lam = r129.widths(sh, float(g["unit"])), float(g["lam"])
        rows.append((str(g["way"]), lam, lam / ws.mean()))
        print(f"| {nm} | {lam:g} | {WAY[str(g['way'])]} | {one.ratio(sh):.5f} | {math.degrees(sh.psi) * lam * float(g['unit']) / sh.L:+.2f}° | {ws.mean():.3f}・{ws.min():.3f}〜{ws.max():.3f} | {lam / ws.mean():.3f} |", flush=True)
    if names:
        return
    print()
    for way in two.WAYS:
        mine = sorted((r for r in rows if r[0] == way), key=lambda r: r[2])
        if len(mine) < 2:
            continue
        seen, lam = np.array([r[2] for r in mine]), np.array([r[1] for r in mine])
        for w, s in SHOTS.items():
            inside = seen.min() < ask[w] < seen.max()
            print(f"{WAY[way]}、{s.title} の {ask[w]:.3f} になる λ = {float(np.interp(ask[w], seen, lam)):.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


def picture(sh: fr.Shape, g: dict, colouring: str, deg: float, long: float = 60.0) -> lk.Straight:
    return r129.picture(sh, g, colouring, deg, long)


def _drawn(job: tuple[str, str]) -> str:
    np.seterr(all="ignore")
    nm, w = job
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    s = SHOTS[w]
    st = picture(sh, g, s.colouring, s.front)
    got, high = dan_of(st, s)
    return f"| {nm} | {s.title}（{s.front:g}° から） | {got:.3f}（山の高さ {high:.2f}） | " + "、".join(f"{c} {a:.2f}〜{b:.2f} {v:+.0f}°" for c, a, b, v in lines(st, s)) + " |"


def drawn(names: list[str]) -> None:
    print("絵を写真と同じに読んだ値（左が地、右が天）\n\n| 解 | どの写真の配色と向きで | 1段 ÷ 幅 | 上の縁から下への線（色、幅の中の場所、目の傾き） |\n|---|---|---|---|")
    with ProcessPoolExecutor(4) as pool:
        for said in pool.map(_drawn, [(nm, w) for nm in names for w in SHOTS]):
            print(said, flush=True)


def beside(names: list[str]) -> str:
    strips = []
    for w, s in SHOTS.items():
        strips.append((s.title + "（房が右）", r129.photo(w).rgb))
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            strips.append((f"1段 {float(g['lam']):g} D の解、右が天", picture(sh, g, s.colouring, s.front).rgb))
    return r129.r124.stacked(strips, f"beside-{names[0]}.png", 9.0)


IN_THE_APP = {"101": (0.976, 0.961, 0.89), "129": (0.749, 0.741, 0.71), "131": (0.929, 0.757, 0.651)}     # the 30's 501, 522, 504 (`shoot.sh`)


def app() -> str:
    """Each photo over the app's 3D in its colours as near as the 30 have them, and the card in the sample colouring; read as the photos are."""
    strips = []
    for w, s in SHOTS.items():
        a, kept = lk.app_strip(f"{w}.png", 0.94), dict(pk.AS)
        pk.AS.update(IN_THE_APP if s.colouring == "photo" else {})
        got, across = dan_of(a, s)[0], lines(a, s)
        pk.AS.update(kept)
        print("、".join(f"{c} {x:.2f}〜{y:.2f} {v:+.0f}°" for c, x, y, v in across))
        print(f"{s.title}: アプリの3D を同じに読んで 1段 ÷ 幅 {got:.3f}")
        strips += [(s.title + "（房が右）", r129.photo(w).rgb), (f"アプリの 3D（右が天）　1段 ÷ 幅 {got:.2f}", a.rgb)]
    strips.append((f"アプリのカード（見本配色）", lk.app_strip("card.png", 0.94).rgb))
    return r129.r124.stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(lk.PEEK, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        photos()
    elif what == "solves":
        solves(sys.argv[2:])
    elif what == "drawn":
        drawn(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
