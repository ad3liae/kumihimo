"""Task 135: the recipe book's p.21, 丸唐組 a and b and 平唐組 a and b, read, and pictures of the solves read by the same code (Task 129's straightening).

    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py photos            # this braid's two cords: width, a dan / width
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py solves [NAME ...] # every settled silk solve of the ladders (or those) by its own numbers, and the lambda the photos ask for
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py drawn NAME ...    # these drawn as the photos have the cord, and read as the photos are
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py colours NAME      # the solve in the book's colours laid over the photos from every side, the photo either way up, and (平唐組) in the mirror
    TASK135=hira .build/task075/venv/bin/python Scripts/task135/read_photos.py crossing NAME     # 平唐組 a: which of the two columns down the middle is the wider, on the photo, on the solve and on its mirror
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py beside NAME ...   # the photos over those solves, .build/task135/<braid>/peek/beside-NAME.png
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/read_photos.py app               # the photos over the app's 3D and card (.build/task135/<braid>/shots/, `shoot.sh`)

**The photo** (outside git): one page with all four, untwisted 組糸, the tassels below. Here a cord lies with its tassel **to the right**.

**What is read.** Every line of 目 along either cord has one 目 a dan. **A dan / width** is the light's autocorrelation along the lines of the middle of the width where the colours stay from dan to
dan (丸唐 a, 平唐 b), and the hue's where they change (丸唐 b: back after two dans; 平唐 a: its three coloured threads' 目 after four, the green and the blue in each other's place). Refined over
the repeats. The width is the outline's. A solve has both of its own numbers: 丸唐組's width is the mean of all sides', 平唐組's its broad face's.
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
from scipy.ndimage import gaussian_filter

import base
import peek as pk

sys.modules.setdefault("peek", pk)
r124 = base.by_path("photos124", "task124", "read_photos.py")
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS = lk.ROWS
r124.ROWS, r124.PEEK = ROWS, lk.PEEK
lk.APP = os.path.join(one.BUILD, "shots")                                # `shoot.sh`
WAY = dict(own="ねじる", least="ねじらない")
Image.MAX_IMAGE_PIXELS = None
PAGE, FINE = "r600-23.jpg", 4            # 600 dpi, read at a quarter: a cord is about 115 px wide
ROUND = base.ORDER == "maru"


@dataclass(frozen=True)
class Shot:
    title: str
    box: tuple[int, int, int, int]      # px of the page at 600 dpi: the cord with ground on both sides, the tassel and its knot left out
    colouring: str
    dans: int                           # what the reading finds comes back after so many
    hue: bool                           # read by the hue, not the light


SHOTS_OF = {"maru": {"a": Shot("レシピ本 p.21 の 19 a", (3600, 0, 4600, 8700), "a", 1, False), "b": Shot("レシピ本 p.21 の 19 b", (5660, 0, 6640, 8300), "b", 2, True)},
            "hira": {"a": Shot("レシピ本 p.21 の 20 a", (7390, 0, 8380, 8500), "a", 4, True), "b": Shot("レシピ本 p.21 の 20 b", (11740, 0, 12740, 8500), "b", 1, False)}}
SHOTS = SHOTS_OF[base.ORDER]
READ = os.path.join(base.HOME, "photo", f"_read-{base.ORDER}.json")
SHARE = 0.5                             # the outline: so much of the way from the cord's light to the ground's


def photo(which: str) -> lk.Straight:
    """Straightened: the middle a parabola through the coloured pixels' centres (grey concrete), the outline where the median light along the cord steps to the ground's."""
    s = SHOTS[which]
    im = Image.open(os.path.join(lk.PHOTOS, PAGE)).convert("RGB").crop(s.box).reduce(FINE).transpose(Image.Transpose.ROTATE_90)      # the bottom to the right
    im = np.asarray(im).astype(float)
    sat = lambda v: v.max(axis=-1) - v.min(axis=-1)  # noqa: E731
    on = sat(gaussian_filter(im, (2.0, 2.0, 0.0))) > 45.0
    xs, ys = np.arange(im.shape[1]), np.arange(im.shape[0])
    c = (on * ys[:, None]).sum(axis=0) / np.maximum(on.sum(axis=0), 1)
    keep = on.sum(axis=0) > 0.6 * np.median(on.sum(axis=0))
    for _ in range(6):
        fit = np.polyfit(xs[keep], c[keep], 2)
        r = np.abs(c - np.polyval(fit, xs))
        keep = keep & (r < 3.0 * np.median(r[keep]) + 0.5)
    mid = np.polyval(fit, xs)
    reach = int(min(mid.min(), im.shape[0] - 1 - mid.max()))
    at = np.arange(-reach, reach + 1.0)

    def cut(rows: np.ndarray, x: np.ndarray) -> np.ndarray:
        y = np.polyval(fit, x)[None] + rows[:, None]
        lo = np.clip(np.floor(y).astype(int), 0, im.shape[0] - 2)
        xi = np.clip(np.floor(x).astype(int), 0, im.shape[1] - 2)
        w, u = np.clip(y - lo, 0, 1)[..., None], np.clip(x - xi, 0, 1)[None, :, None]
        return (im[lo, xi] * (1 - u) + im[lo, xi + 1] * u) * (1 - w) + (im[lo + 1, xi] * (1 - u) + im[lo + 1, xi + 1] * u) * w
    line = np.median(np.log(np.maximum(gaussian_filter(cut(at, xs.astype(float)), (0.5, 2.0, 0.0)).mean(axis=-1), 8.0)), axis=1)
    half, ends = int(np.median(on.sum(axis=0)) / 2), []
    for way in (-1, 1):                                                 # the page's left side of a cord is lit against the grey, its right lies in the cord's shadow: each side has its own step
        v = line[reach::way]
        step = np.abs(v[3:] - v[:-3])                                   # over three px; the ground is even, so the outermost step near the largest is the cord's edge
        far = np.arange(int(0.72 * half), min(int(1.9 * half), len(step)))
        i = int(far[step[far] > 0.6 * step[far].max()].max()) + 1
        cord, ground = float(np.median(v[i - 6:i - 2])), float(np.median(v[i + 4:i + 8]))
        q = (cord - v) / (cord - ground)
        k = next(j for j in range(i - 5, len(q) - 2) if (q[j:j + 2] > SHARE).all())
        ends.append(way * (k - (q[k] - SHARE) / (q[k] - q[k - 1])))
    low, high = ends
    width = high - low
    n = int(im.shape[1] * ROWS / width)
    return lk.Straight(cut(low + (np.arange(ROWS) + 0.5) / ROWS * width, (np.arange(n) + 0.5) * width / ROWS - 0.5), width, (low, high))


def dan_of(st: lk.Straight, s: Shot) -> tuple[float, float]:
    """(a dan / width; how high the autocorrelation stands at the first repeat)."""
    rows = slice(int(0.2 * ROWS), int(0.8 * ROWS))
    lines = r124.tint(st.rgb, 1.5)[rows].transpose(2, 0, 1) if s.hue else gaussian_filter(lk.brightness(st.rgb), 1.0)[rows][None]
    most = min(int(3.3 * s.dans * ROWS), int(0.6 * st.rgb.shape[1]))
    ac = np.mean([lk.autocorr(v, most) for v in lines], axis=0)
    a, b = int(0.22 * s.dans * ROWS), int(0.95 * s.dans * ROWS)
    p = first = lk.first_peak(ac[:b], a)
    for m in range(2, 9):
        lo, hi = int((m - 0.2) * p), int((m + 0.2) * p) + 1
        if hi >= len(ac) or ac[lo:hi].max() < 0.1:
            break
        p = (lo + int(np.argmax(ac[lo:hi]))) / m
    return p / ROWS / s.dans, float(ac[int(round(first))])


def _photo(w: str) -> tuple[str, float]:
    global SHARE
    np.seterr(all="ignore")
    s, st = SHOTS[w], photo(w)
    got, high = dan_of(st, s)
    n = st.rgb.shape[1] // 2
    part = [dan_of(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s)[0] for k in range(2)]
    os.makedirs(lk.PEEK, exist_ok=True)
    Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(lk.PEEK, f"_straight-{w}.png"))
    other = []
    for SHARE in (0.25, 0.75):
        o = photo(w)
        other.append(f"幅 {o.width:.1f} px で {dan_of(o, s)[0]:.3f}")
    SHARE = 0.5
    return (f"| {s.title} | {st.width:.1f}（{st.spread[0]:+.1f}・{st.spread[1]:+.1f}） | 幅の {st.rgb.shape[1] / ROWS:.1f} 倍 | {got:.3f}（山の高さ {high:.2f}） | " + "・".join(f"{p:.3f}" for p in part) + " | "
            + "・".join(other) + " |"), got


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px、真ん中から上・下へ） | 写っている長さ | 1段 ÷ 幅 | 上半分・下半分（房の側） | 輪郭を紐から地へ 1/4・3/4 移った所に取ると |\n|---|---|---|---|---|---|")
    out = {}
    for w in SHOTS:
        said, out[w] = _photo(w)
        print(said)
    m = 0.5 * (out["a"] + out["b"])
    print(f"a と b の差 {abs(out['a'] - out['b']) / m * 100:.1f}%、平均 {m:.3f}")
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


def seen_width(sh: fr.Shape, unit: float) -> float:
    return float(widths(sh, unit).mean()) if ROUND else lk.width_of(sh, pk.broad(sh)) / unit


def ladders(turn: str = "zero") -> list[tuple[str, float, str]]:
    out = [(nm, float(g["lam"]), way) for nm, _, g in one.solves("silks_") for way in two.WAYS if nm.startswith(f"silks_{way}_{turn}_lam") and str(g["done"]) == "settled"]
    return sorted(out, key=lambda v: (v[2], -v[1]))


def solves(names: list[str]) -> None:
    ask, rows = want(), []
    ask["平均"] = 0.5 * (ask["a"] + ask["b"])
    print("| 解 | λ / D | 敷き方 | Σℓ ÷（160 L） | 1段のねじ | 幅（D。" + ("向き 15° ごとの平均・最小〜最大" if ROUND else "広い面・厚さ") + "） | 1段 ÷ 幅 |\n|---|---|---|---|---|---|---|")
    for nm in names or [n for n, _, _ in ladders()]:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        unit, lam = float(g["unit"]), float(g["lam"])
        w, ws = seen_width(sh, unit), widths(sh, unit)
        rows.append((str(g["way"]), lam, lam / w))
        said = f"{w:.3f}・{ws.min():.3f}〜{ws.max():.3f}" if ROUND else f"{w:.3f}・{lk.width_of(sh, pk.broad(sh) + 90.0) / unit:.3f}"
        print(f"| {nm} | {lam:g} | {WAY[str(g['way'])]} | {one.ratio(sh):.5f} | {math.degrees(sh.psi) * lam * unit / sh.L:+.2f}° | {said} | {lam / w:.3f} |", flush=True)
    if names:
        return
    print()
    for way in two.WAYS:
        mine = sorted((r for r in rows if r[0] == way), key=lambda r: r[2])
        if len(mine) < 2:
            continue
        seen, lam = np.array([r[2] for r in mine]), np.array([r[1] for r in mine])
        for w, v in ask.items():
            inside = seen.min() < v < seen.max()
            print(f"{WAY[way]}、{'写真 ' + w if w in SHOTS else 'a と b の平均'} の {v:.3f} になる λ = {float(np.interp(v, seen, lam)):.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


def picture(sh: fr.Shape, g: dict, colouring: str, deg: float, long: float = 60.0) -> lk.Straight:
    """Drawn from `deg`, the start (地) at the left, and straightened, the two cut ends left out; `long` D of it."""
    unit = float(g["unit"])
    st = lk.straight(lk.drawn(sh, pk.yarns(sh, g), colouring, deg, unit, sections=int(long * unit / sh.L) + 1), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 16:n - n // 16], st.width, st.spread)


def facing(sh: fr.Shape) -> float:
    """deg: the side a solve is drawn from: 平唐組's broad face of side 3 (the photo's: `colours`); 丸唐組's broad face."""
    deg = pk.broad(sh)
    if not ROUND and math.sin(math.radians(deg)) > 0.0:                  # side 1 stands at 90 deg
        deg += 180.0
    return deg


def turned(st: lk.Straight) -> lk.Straight:
    return lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread)


def _drawn(job: tuple[str, str]) -> str:
    np.seterr(all="ignore")
    nm, w = job
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    got, high = dan_of(picture(sh, g, SHOTS[w].colouring, facing(sh)), SHOTS[w])
    return f"| {nm} | {w} | {got:.3f}（山の高さ {high:.2f}） |"


def drawn(names: list[str]) -> None:
    print("絵を写真と同じに読んだ値\n\n| 解 | 配色 | 1段 ÷ 幅 |\n|---|---|---|")
    with ProcessPoolExecutor(3) as pool:
        for said in pool.map(_drawn, [(nm, w) for nm in names for w in SHOTS]):
            print(said, flush=True)


# ------------------------------------------------------------------------------------------- the colours

def _laid(job: tuple[str, str, float, bool]) -> list[float]:
    np.seterr(all="ignore")
    nm, w, deg, mirrored = job
    s, st = SHOTS[w], photo(w)
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    m = picture(sh, g, s.colouring, deg, 90.0)
    if mirrored:
        m = lk.Straight(m.rgb[::-1], m.width, m.spread)
    own, dan = dan_of(m, s)[0], dan_of(st, s)[0]
    back = hd.colours_back(base.ORDER, s.colouring)
    return [r124.laid_over(q, dan, m, own, back) for q in (st, turned(st))]


def colours(name: str) -> None:
    """丸唐組 is its own mirror: drawn once from every side, and not mirrored."""
    sh, _ = fr.load(os.path.join(one.RUNS, name + ".npz"))
    b = pk.broad(sh)
    sides = [("", b + d) for d in range(0, 360, 45)] if ROUND else [("表（1面の側）", facing(sh) + 180.0), ("裏（3面の側）", facing(sh))]
    ways = (False,) if ROUND else (False, True)
    jobs = [(name, w, d, m) for w in SHOTS for _, d in sides for m in ways]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_laid, jobs))
    print("写真と、同じ配色で描いた解の、色の重なり（1 が同じ）\n\n| 写真 | 解をどちらから | 房を天に | 房を地に |" + ("" if ROUND else " 鏡に映した紐: 房を天に | 房を地に |") + "\n" + "|---" * (2 + 2 * len(ways)) + "|")
    for k in range(0, len(jobs), len(ways)):
        said = [v for at in got[k:k + len(ways)] for v in at]
        print(f"| {jobs[k][1]} | {sides[(k // len(ways)) % len(sides)][0]} {jobs[k][2] % 360:.0f}° | " + " | ".join(f"{v:+.3f}" for v in said) + " |")


# ------------------------------------------------------------------------------- which way the threads cross

def two_columns(st: lk.Straight, dan: float) -> tuple[float, float, float]:
    """平唐組 in colouring a, 天 to the right: how wide the two columns down the middle are, the upper and the lower, over the cord's width, and the border between them from the upper edge.

    The green and the blue thread take turns in a column, back after eight dans, and the other column has them the other way about; nothing else comes back only after eight. So of the
    picture's red (the blue has little) the wave eight dans long is the two columns' alone, and turns over from one to the other."""
    red = np.asarray(st.rgb, float)[..., 0]
    red = red / max(red.max(), 1.0)
    rows, n = red.shape
    x = np.arange(n) / rows                                              # over the cord's width
    red = (red - red.mean(axis=1, keepdims=True)) * np.hanning(n)
    waves = {f: red @ np.exp(-2j * np.pi * f * x) for f in np.linspace(0.96, 1.04, 81) / (8 * dan)}
    w = max(waves.values(), key=lambda v: float((np.abs(v) ** 2).sum()))
    v = np.real(w * np.exp(-0.5j * np.angle((w ** 2).sum())))             # one line through both: + in the one, - in the other
    v[: rows // 7] = v[-(rows // 7):] = 0.0                                # past the yellow edges the other face's threads may peep
    up = int(np.argmax(np.abs(v[: rows // 2])))
    side = np.sign(v[up])
    low = int(np.argmax(-side * v))
    border = next(i for i in range(min(up, low), max(up, low)) if v[i] * v[i + 1] <= 0.0) + 0.5
    if low < up:
        up, low = low, up
    outer = lambda at, way: next((i for i in range(at, rows if way > 0 else -1, way) if abs(v[i]) < 0.5 * abs(v[at])), 0 if way < 0 else rows - 1)  # noqa: E731
    return (border - outer(up, -1)) / rows, (outer(low, 1) - border) / rows, border / rows


def crossing(names: list[str]) -> None:
    print("平唐組の配色 a（天を右に）: 真ん中の2列の幅（紐の幅を 1 として）\n\n| | 上の列 | 下の列 | 下 ÷ 上 |\n|---|---|---|---|")
    st = photo("a")
    dan = dan_of(st, SHOTS["a"])[0]
    said = [("レシピ本 p.21 の 20 a", st if TASSEL_AT_TOP["a"] else turned(st), dan)]
    n = st.rgb.shape[1] // 2
    said += [(f"　その{t}", lk.Straight(said[0][1].rgb[:, k], st.width, st.spread), dan) for t, k in (("左半分", slice(0, n)), ("右半分", slice(n, None)))]
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        for roll in (-20, 0, 20):
            m = picture(sh, g, "a", facing(sh) + roll, 90.0)
            own = dan_of(m, SHOTS["a"])[0]
            said.append((f"{nm}" + (f"、{roll:+d}° 転がして" if roll else ""), m, own))
            if not roll:
                said.append(("　それを鏡に映したもの", lk.Straight(m.rgb[::-1], m.width, m.spread), own))
    for t, m, d in said:
        up, low, _ = two_columns(m, d)
        print(f"| {t} | {up:.3f} | {low:.3f} | {low / up:.2f} |")


# ------------------------------------------------------------------------------------------- pictures

# By `colours` and by the way the columns lean; False: the photo is turned half round so that 天 is at the right. 平唐組's two cords lie the two ways about.
TASSEL_AT_TOP = {"maru": {"a": True, "b": False}, "hira": {"a": False, "b": True}}[base.ORDER]


def way_up(w: str) -> tuple[str, np.ndarray]:
    st = photo(w)
    return SHOTS[w].title + ("、房が右" if TASSEL_AT_TOP[w] else "、180° 回して、房が左"), (st if TASSEL_AT_TOP[w] else turned(st)).rgb


def beside(names: list[str]) -> str:
    """NAME, or NAME@30 to look 30 deg round from its broad face; a whole path without .npz for the other start's."""
    strips = []
    for w, s in SHOTS.items():
        strips.append(way_up(w))
        for said in names:
            nm, _, round_by = said.partition("@")
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            title = f"1段 {float(g['lam']):g} D の解（{os.path.basename(os.path.dirname(os.path.dirname(nm))) or base.ORDER} の {os.path.basename(nm)}" + (f"、広い面から {round_by}°" if round_by else "") + "）、右が天"
            strips.append((title, picture(sh, g, s.colouring, facing(sh) + float(round_by or 0)).rgb))
    return r124.stacked(strips, f"beside-{names[0].partition('@')[0]}.png", 9.0)


def app() -> str:
    """The photos over the app's 3D and card in the sample colouring (`shoot.sh`'s shots)."""
    strips = []
    for w, s in SHOTS.items():
        strips.append(way_up(w))
        if os.path.exists(os.path.join(lk.APP, f"{w}.png")):
            a = lk.app_strip(f"{w}.png", 0.94)
            strips.append((f"アプリの 3D（右が天）　1段 ÷ 幅 {dan_of(a, s)[0]:.3f}", a.rgb))
    strips.append(("アプリのカード（見本配色）", lk.app_strip("card.png", 0.94).rgb))
    return r124.stacked(strips, "app-beside.png", 7.0)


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
    elif what == "colours":
        colours(sys.argv[2])
    elif what == "crossing":
        crossing(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
