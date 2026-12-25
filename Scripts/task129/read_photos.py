"""Task 129: the books' photos of 十六金剛組 S and Z read, and pictures of the solves read by the same code.

    .build/task075/venv/bin/python Scripts/task129/read_photos.py photos             # the recipe book's p.20, 15 (S) and 16 (Z), the textbook's headings of p.45 and p.44: width, the colours' period / width, the bands' lean, the colours' order
    .build/task075/venv/bin/python Scripts/task129/read_photos.py solves [NAME ...]  # every settled silk solve of the ladder (or those) by its own numbers, and the lambda the photos ask for
    .build/task075/venv/bin/python Scripts/task129/read_photos.py drawn NAME ...     # these drawn from eight sides and read as the photos are
    .build/task075/venv/bin/python Scripts/task129/read_photos.py beside NAME ...    # the photos over those solves, .build/task129/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task129/read_photos.py app                # the photos and the app's card and 3D (.build/task129/shots/)

**The photos** (outside git; README): both books lay the cord with its tassel at one end; here it lies with the tassel **to the right**, half a turn on the page changing neither the lean's sign
nor the period. The recipe book's (the author's Kindle picture, 1920 px a page) is untwisted 組糸 and the main one; the textbook's (600 dpi) plied yarn.

**What is read.** Every place of the stand keeps its colour from dan to dan, and the four colours fill half the circle: the cord is the same after half a turn. So **the colours' period along the
cord / width** is (180 deg / the turn of a dan) x lambda / W: a solve has it of its own numbers (`own_period`), a photo by the colours' autocorrelation along the lines of the middle of its width.
**The lean** is Task 031's `colour_angle` as it is (procedure 6), from across the cord, stood up and falling to the right +, with Task 071's blurs (0.13, 0.26, 0.39 of the width).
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
from scipy.ndimage import gaussian_filter, map_coordinates

import base
import peek as pk

sys.modules.setdefault("peek", pk)
r124 = base.by_path("photos124", "task124", "read_photos.py")
m031 = base.by_path("photos031", "task031", "measure_photographs.py")
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
r124.ROWS, r124.PEEK = ROWS, PEEK
lk.APP = os.path.join(base.HOME, "shots")
WAY = dict(own="ねじる", least="ねじらない")
BLURS = (0.13, 0.26, 0.39)


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    box: tuple[int, int, int, int]
    upright: bool                       # it stands on the page, its tassel below
    kind: str                           # recipe | textbook: the ground
    braid: str
    colouring: str


SHOTS = {"rS": Shot("レシピ本 p.20 の 15（S）", "r22-000.jpg", (700, 60, 880, 1010), True, "recipe", "S", "recipe"),
         "rZ": Shot("レシピ本 p.20 の 16（Z）", "r22-000.jpg", (410, 60, 590, 1010), True, "recipe", "Z", "recipe"),
         "tS": Shot("教科書 p.45 の頭（S）", "t-045.jpg", (0, 745, 2700, 935), False, "textbook", "S", "figure"),
         "tZ": Shot("教科書 p.44 の頭（Z）", "t-044.jpg", (950, 745, 2700, 935), False, "textbook", "Z", "figure")}       # right of the yellow disc
READ = os.path.join(base.HOME, "photo", "_read.json")
SHARE = 0.5                             # the outline: where the cord's median across gives way to the ground's, half way


def on_cord(rgb: np.ndarray, kind: str) -> np.ndarray:
    """Surely cord (not all of it): only its middle line is taken from this."""
    colour, light = rgb.max(axis=-1) - rgb.min(axis=-1), rgb.mean(axis=-1)
    return colour > 30.0 if kind == "recipe" else (colour > 22.0) & (light > 100.0)


def edges(line: np.ndarray, middle: int, reach: int) -> tuple[float, float]:
    """Where `line` (a value a row, high or low on the cord) goes `SHARE` of the way from the ground's to the cord's, up from the middle and down. The ground beside a cord differs from side to
    side (its shadow), so each side has its own: the value `reach` rows from the middle; the cord's is the median of the rows 0.6 to 0.8 of the way there."""
    out = []
    for way in (-1, 1):
        v = line[middle::way][:reach + 1]
        cord, ground = float(np.median(v[int(0.45 * reach):int(0.58 * reach)])), float(np.median(v[int(0.92 * reach):]))
        q = (v - cord) / (ground - cord)
        k = next(i for i in range(int(0.5 * reach), reach) if (q[i:i + 3] > SHARE).all())
        out.append(way * (k - (q[k] - SHARE) / (q[k] - q[k - 1])))
    return out[0], out[1]


def photo(which: str) -> lk.Straight:
    """Straightened: the middle a parabola through the coloured pixels' centres, the outline from the medians along the cord of its light (the recipe book's: concrete, dark above the cord in
    its shadow and mid grey below) or its colour (the textbook's: white paper, a grey shadow below), which no single pixel's bound tells in both."""
    s = SHOTS[which]
    im = Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)
    if s.upright:
        im = im.transpose(Image.Transpose.ROTATE_90)                    # the bottom to the right
    im = np.asarray(im).astype(float)
    on = on_cord(gaussian_filter(im, (1.0, 1.0, 0.0)), s.kind)
    xs, ys = np.arange(im.shape[1]), np.arange(im.shape[0])
    c = (on * ys[:, None]).sum(axis=0) / np.maximum(on.sum(axis=0), 1)
    keep = on.sum(axis=0) > 0.3 * np.median(on.sum(axis=0))
    for _ in range(6):
        fit = np.polyfit(xs[keep], c[keep], 2)
        r = np.abs(c - np.polyval(fit, xs))
        keep = keep & (r < 3.0 * np.median(r[keep]) + 0.5)
    mid = np.polyval(fit, xs)
    reach = int(0.98 * min(mid.min(), im.shape[0] - 1 - mid.max(), 45 if s.kind == "recipe" else 82))

    def cut(rows: np.ndarray, x: np.ndarray) -> np.ndarray:
        return np.stack([map_coordinates(im[..., k], [np.polyval(fit, x)[None] + rows[:, None], np.broadcast_to(x, (len(rows), len(x)))], order=1, mode="nearest") for k in range(3)], axis=-1)
    q = cut(np.arange(-reach, reach + 1.0), xs.astype(float))
    line = np.median(q.mean(axis=-1) if s.kind == "recipe" else q.max(axis=-1) - q.min(axis=-1), axis=1)
    low, high = edges(line, reach, reach)
    width = high - low
    n = int(im.shape[1] * ROWS / width)
    return lk.Straight(cut(low + (np.arange(ROWS) + 0.5) / ROWS * width, (np.arange(n) + 0.5) * width / ROWS - 0.5), width, (low, high))


def period(st: lk.Straight) -> float:
    """The colours' / width: the highest autocorrelation of their hue between 1.2 and 7 widths, along the lines of the middle 0.6 of the width, refined over its repeats."""
    q = r124.tint(st.rgb, 2.0)[int(0.2 * ROWS):int(0.8 * ROWS)]
    ac = np.mean([lk.autocorr(q[..., c], min(int(16.0 * ROWS), int(0.7 * q.shape[1]))) for c in range(3)], axis=0)
    a, b = int(1.2 * ROWS), min(int(7.0 * ROWS), len(ac) - 1)
    k0 = a + int(np.argmax(ac[a:b]))
    for d in (2, 3, 4):                                                 # not twice the period
        lo, hi = int(k0 / d * 0.93), int(k0 / d * 1.07) + 1
        if lo > a and ac[lo:hi].max() > 0.85 * ac[k0]:
            k0 = lo + int(np.argmax(ac[lo:hi]))
            break
    p, n = float(k0), 1
    for m in range(2, 5):
        lo, hi = int((m - 0.12) * p), int((m + 0.12) * p) + 1
        if hi >= len(ac) or ac[lo:hi].max() < 0.3:
            break
        p, n = (lo + int(np.argmax(ac[lo:hi]))) / m, m
    return p / ROWS


def leans(st: lk.Straight) -> list[float]:
    """Task 031's reading, the cord stood up, its middle 0.44; `colour_angle` tells red from blue."""
    up = st.rgb.transpose(1, 0, 2)[::-1]                                # stood up: the right end (the tassel, 天) above
    half = int(ROWS * m031.CENTRE_FRACTION)
    strip = up[:, ROWS // 2 - half:ROWS // 2 + half]
    return [m031.colour_angle(strip, max(1, int(round(f * ROWS)) | 1))[0] for f in BLURS]


def order_of(st: lk.Straight, colouring: str, long: float, lean: float) -> str:
    """The four colours in the order met along the cord, left to right (begun at the first one's; it goes round): the bands laid square to the cord by their lean, the middle half of the width
    taken together, the line folded at the colours' period `long` (widths), and each colour put where the fold is most like it. (Read off pixel by pixel the edge of 水色 and 金 is 黄緑.)"""
    names = list(dict.fromkeys(pk.NAMES[colouring]))
    ref = np.array([pk.AS[n] for n in names])
    q = gaussian_filter(st.rgb, (1.5, 1.5, 0.0)) / 255.0
    rows, slope = np.arange(ROWS // 4, 3 * ROWS // 4), math.tan(math.radians(abs(lean)))
    laid = [np.mean([np.roll(q[r], int(round(way * slope * (r - ROWS // 2))), axis=0) for r in rows], axis=0) for way in (1, -1)]
    line = max(laid, key=lambda v: float(v.var(axis=0).sum()))
    over = int(slope * ROWS / 4) + 1
    line = line[over:-over]
    hue = lambda v: np.concatenate([v / v.mean(axis=-1, keepdims=True), 0.6 * v.mean(axis=-1, keepdims=True) / np.median(v.mean(axis=-1))], axis=-1)  # noqa: E731
    n = 48
    bins = (np.arange(len(line)) / (long * ROWS) % 1.0 * n).astype(int)
    fold = np.array([line[bins == k].mean(axis=0) for k in range(n)])
    d = ((hue(fold)[:, None] - hue(ref)[None]) ** 2).sum(axis=-1)
    d = np.mean([np.roll(d, k, axis=0) for k in range(-2, 3)], axis=0)
    at = np.argmin(d, axis=0)
    turn = sorted(range(len(names)), key=lambda k: (at[k] - at[0]) % n)
    return "→".join(names[k] for k in turn) + "（" + "・".join(f"{(at[k] - at[0]) % n / n:.2f}" for k in turn) + "）"


def _photo(w: str) -> tuple[str, float, float]:
    global SHARE
    s, st = SHOTS[w], photo(w)
    n = st.rgb.shape[1] // 2
    part = [period(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread)) for k in range(2)]
    ln, long = leans(st), period(st)
    Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    said = (f"| {s.title} | {st.width:.1f}（{st.spread[0]:+.1f}・{st.spread[1]:+.1f}） | 幅の {st.rgb.shape[1] / ROWS:.1f} 倍 | {long:.3f} | " + "・".join(f"{p:.3f}" for p in part)
            + " | " + "・".join(f"{v:+.1f}°" for v in ln) + f" | {order_of(st, s.colouring, long, float(np.median(ln)))} | ")
    got = []
    for SHARE in (0.25, 0.75):
        o = photo(w)
        got.append(f"幅 {o.width:.1f} px で {period(o):.3f}")
    SHARE = 0.5
    return said + "・".join(got) + " |", long, float(np.median(ln))


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px、真ん中から上・下へ） | 写っている長さ | 色の周期 ÷ 幅 | 前半・後半 | 帯の傾き（ぼかし 3 つ） | 色の順（房を右に、左から。周期の中の場所） | 輪郭を紐から地へ 1/4・3/4 移った所に取ると |\n|---|---|---|---|---|---|---|---|")
    out = {}
    with ProcessPoolExecutor(4) as pool:
        for w, (said, long, lean) in zip(SHOTS, pool.map(_photo, SHOTS)):
            print(said)
            out[w], out[w + "lean"] = long, lean
    with open(READ, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return out


def want() -> dict[str, float]:
    if not os.path.exists(READ):
        photos()
    with open(READ, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------- the solves

def widths(sh: fr.Shape, unit: float) -> np.ndarray:
    return np.array([lk.width_of(sh, d) / unit for d in range(0, 180, 15)])


def own_period(sh: fr.Shape, g: dict) -> tuple[float, float, float]:
    """(the colours' period / the mean width, the mean width in D, the lean the band has in the middle of a round cord: deg from across) of the solve's own numbers."""
    dans = max(1, round(sh.L / float(g["unit"]) / float(g["lam"])))
    w = float(widths(sh, float(g["unit"])).mean())
    p = math.pi / abs(sh.psi / dans) * float(g["lam"])
    return p / w, w, math.degrees(math.atan(p / (0.5 * math.pi * w)))


def picture(sh: fr.Shape, g: dict, colouring: str, deg: float, long: float = 90.0) -> lk.Straight:
    """Drawn from `deg`, the start (地) at the left, and straightened, the two cut ends left out; `long` D of it."""
    unit = float(g["unit"])
    st = lk.straight(lk.drawn(sh, pk.yarns(sh, g), colouring, deg, unit, sections=int(long * unit / sh.L) + 1), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 16:n - n // 16], st.width, st.spread)


def ladders() -> list[tuple[str, float, str]]:
    out = []
    for nm, _, g in one.solves("silks_"):
        for way in two.WAYS:
            if nm.startswith(f"silks_{way}_free_lam") and str(g["done"]) == "settled":
                out.append((nm, float(g["lam"]), way))
    return sorted(out, key=lambda v: (v[2], -v[1]))


def solves(names: list[str]) -> None:
    ask = want()
    rows = []
    print("| 解 | λ（1段） / D | 敷き方 | Σℓ ÷（160 L） | 1段のねじ | 幅（D、向き 15° ごと 平均・最小〜最大） | 色の周期 ÷ 幅 | 丸い面での帯の傾き |\n|---|---|---|---|---|---|---|---|")
    for nm in names or [n for n, _, _ in ladders()]:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        p, w, lean = own_period(sh, g)
        ws = widths(sh, float(g["unit"]))
        rows.append((str(g["way"]), float(g["lam"]), one.ratio(sh), p, w))
        print(f"| {nm} | {float(g['lam']):g} | {WAY[str(g['way'])]} | {one.ratio(sh):.5f} | {math.degrees(sh.psi) * float(g['lam']) * float(g['unit']) / sh.L:+.2f}° | {w:.3f}・{ws.min():.3f}〜{ws.max():.3f} | {p:.3f} | {lean:.1f}° |", flush=True)
    if names or len(rows) < 2:
        return
    print()
    for way in two.WAYS:
        mine = sorted((r for r in rows if r[0] == way), key=lambda r: r[3])
        if len(mine) < 2:
            continue
        seen, lam = np.array([r[3] for r in mine]), np.array([r[1] for r in mine])
        for w, s in SHOTS.items():
            inside = seen.min() < ask[w] < seen.max()
            at = float(np.exp(np.interp(math.log(ask[w]), np.log(seen), np.log(lam))))
            print(f"{WAY[way]}、{s.title} の {ask[w]:.3f} になる λ = {at:.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


def _drawn(job: tuple[str, str, int]) -> tuple[float, list[float], str]:
    np.seterr(all="ignore")
    nm, colouring, deg = job
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    st = picture(sh, g, colouring, float(deg), 60.0)
    ln, long = leans(st), period(st)
    return long, ln, order_of(st, colouring, long, float(np.median(ln)))


def drawn(names: list[str]) -> None:
    jobs = [(nm, c, d) for nm in names for c in ("recipe", "figure") for d in range(0, 180, 45)]        # the cord is the same after half a turn
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_drawn, jobs))
    print("絵を写真と同じに読んだ値（左が地、右が天）\n\n| 解・配色 | 色の周期 ÷ 幅（4 方向） | 帯の傾き（ぼかし 3 つ、4 方向の平均） | 色の順（左から。周期の中の場所） |\n|---|---|---|---|")
    for k in range(0, len(jobs), 4):
        four = got[k:k + 4]
        ln = np.array([v[1] for v in four]).mean(axis=0)
        print(f"| {jobs[k][0]}、{'レシピ本の配色' if jobs[k][1] == 'recipe' else '組みはじめの図の配色'} | " + "・".join(f"{v[0]:.3f}" for v in four) + " | " + "・".join(f"{v:+.1f}°" for v in ln) + f" | {four[0][2]} |")


# ------------------------------------------------------------------------------------------- pictures

def mirrored(st: lk.Straight) -> lk.Straight:
    return lk.Straight(st.rgb[::-1], st.width, st.spread)


def way_up(w: str) -> tuple[str, np.ndarray]:
    """A photo with 天 to the right. The colours' order says which end that is: the textbook's two have it at the tassel, the recipe book's two at the other end, and those are turned half round."""
    rgb = photo(w).rgb
    return (SHOTS[w].title + "、半回転させて右が天", rgb[::-1, ::-1]) if SHOTS[w].kind == "recipe" else (SHOTS[w].title + "、右が天", rgb)


def beside(names: list[str]) -> str:
    """Each photo over the solves. S is the solve; Z its mirror, with the colours the book has on Z's threads (`peek.COLOURINGS`)."""
    strips = []
    for w, s in SHOTS.items():
        strips.append(way_up(w))
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            st = picture(sh, g, s.colouring + ("Z" if s.braid == "Z" else ""), 20.0, 60.0)
            strips.append((f"1段 {float(g['lam']):g} D の解{'を鏡に映したもの' if s.braid == 'Z' else ''}、右が天", (mirrored(st) if s.braid == "Z" else st).rgb))
    return r124.stacked(strips, f"beside-{names[0]}.png", 9.0)


def app() -> str:
    """Each photo over the app's 3D in its colours as near as the 30 have them, and the two cards in the sample colouring; read as the photos are (`shoot.sh`'s shots)."""
    strips = []
    for w, s in SHOTS.items():
        a = lk.app_strip(f"{w}.png", 0.94)
        got = period(a)
        print(f"{s.title}: アプリの3D を同じに読んで 色の周期 ÷ 幅 {got:.3f}、帯の傾き " + "・".join(f"{v:+.1f}°" for v in leans(a)))
        strips += [way_up(w), (f"アプリの 3D（右が天）　色の周期 ÷ 幅 {got:.2f}", a.rgb)]
    for b in "sz":
        strips.append((f"アプリのカード 十六金剛{b.upper()}（見本配色）", lk.app_strip(f"card-{b}.png", 0.94).rgb))
    return r124.stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(PEEK, exist_ok=True)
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
