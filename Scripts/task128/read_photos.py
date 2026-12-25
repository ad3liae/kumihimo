"""Task 128: the textbook's photos of 綾杉組 read, and pictures of the solves read by the same code (Task 124's `period`, `tint`, `laid_over`, `stacked`).

    .build/task075/venv/bin/python Scripts/task128/read_photos.py photos        # p.77's loop (矢絣模様) and straight arm (6色のらせん模様), p.76's heading: width, a dan / width
    .build/task075/venv/bin/python Scripts/task128/read_photos.py solves                    # every settled silk solve of the ladder by its widths, and the lambda the photos ask for
    .build/task075/venv/bin/python Scripts/task128/read_photos.py solves NAME ...       # these, their pictures read as the photos are too
    .build/task075/venv/bin/python Scripts/task128/read_photos.py lines NAME    # which group's columns stand where across the cord, from the face and from the corner; the photos' the same way
    .build/task075/venv/bin/python Scripts/task128/read_photos.py order NAME    # the 6 colours' order along the cord and the way the 「く」 of 矢絣 points, photos and solve
    .build/task075/venv/bin/python Scripts/task128/read_photos.py beside NAME ...      # the photos over those solves, .build/task128/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task128/read_photos.py app           # the photos and the app's card and 3D (.build/task128/shots/)

**The photos** (outside git; README; 600 dpi, plied yarn, all twelve alike). The cord has four columns of 目 round it, the two groups' by turns, and shows one of two views:

- **the face** (`loop`: p.77, left, a loop laid flat): two columns, one of each group, their 目 meeting in a 「く」 down the middle. The three colours come back after a dan. It is the side of
  4面 (or 2面, the same) that is seen, not 1面's: with the colours going 赤紫→紫→紺 to the right, as they go towards 天, the 「く」 points right, and 1面's points left. The photo turned half round
  would have the colours the other way too, so it is not that. (Towards the loop's crossing the next face comes round.)
- **the corner** (`arm`: p.77, right, the straight upper arm; `head`: p.76's heading): one group's column in the middle and the other's at both edges. In `arm` the six colours come back after two
  dans; `head` is one colour a group, so a dan is read off the pink column's own 目, three to a dan.

**Followed along its bend** (`along_path`): the cord's middle is found from its two edges in cuts square to it, begun from a few points put by hand (`PATHS`), and straightened so. A dan is
measured along the middle.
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
from scipy.interpolate import splev, splprep
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates

import base
import peek as pk

sys.modules.setdefault("peek", pk)
r124 = base.by_path("photos124", "task124", "read_photos.py")
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
r124.ROWS, r124.PEEK = ROWS, PEEK
lk.APP = os.path.join(base.HOME, "shots")
stacked = r124.stacked
WAY = dict(own="ねじる", least="ねじらない")


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    box: tuple[int, int, int, int]
    path: tuple[tuple[float, float], ...]       # points along the cord's middle, px of the box
    view: str                                   # face | corner
    colouring: str
    dans: float                                 # what is read comes back after so many dans


SHOTS = {
    "loop": Shot("教科書 p.77 左の輪（矢絣模様）", "t-077.jpg", (359, 4127, 1270, 5032),
                 ((685, 350), (615, 305), (525, 265), (440, 255), (350, 270), (270, 305), (220, 360), (202, 425), (215, 500), (265, 555), (350, 590), (440, 582), (525, 555), (600, 515), (655, 475)),
                 "face", "yabane", 1.0),
    "arm": Shot("教科書 p.77 右の、まっすぐな所（6色のらせん模様）", "t-077.jpg", (2235, 4116, 3146, 5027), ((38, 45), (90, 100), (150, 160), (210, 215), (245, 245)), "corner", "six", 2.0),
    "head": Shot("教科書 p.76 の頭（黒と桃）", "t-076.jpg", (0, 700, 2250, 1010), ((10, 122), (700, 140), (1500, 162), (2240, 185)), "corner", "figure", 1.0 / 3.0),
}


READ = os.path.join(one.BUILD, "photo", "_read.json")                    # what `photos` read last
COLOURFUL = {"loop": 45.0, "arm": 28.0, "head": 45.0}                    # the ground's is 10-15


def on_cord(im: np.ndarray, which: str, more: float = 1.0) -> np.ndarray:
    g = gaussian_filter(im, (1.5, 1.5, 0.0))
    colour, dark = g.max(axis=-1) - g.min(axis=-1), g.mean(axis=-1)
    return (colour > more * COLOURFUL[which]) | (dark < 120.0)          # `arm`: its edges are the coloured columns, one of them pale; the 生成り one is between them


def along_path(which: str, half: float = 40.0, more: float = 1.0) -> tuple[lk.Straight, float]:
    """(the cord straightened along its middle; how many widths of it). more: the bound of cord and ground, times what it is."""
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)).astype(float)
    half = 90.0 if which == "head" else half * 1.25 if which == "arm" else half
    on = on_cord(im, which, more).astype(float)
    ts = np.arange(-half, half + 0.25, 0.5)
    p = np.array(s.path, float)
    for turn in range(6):
        tck, _ = splprep(p.T, s=0.0 if turn == 0 else 1.0 * len(p), k=min(3, len(p) - 1))
        u = np.linspace(0.0, 1.0, 4000)
        d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.array(splev(u, tck)), axis=1)))])

        def at(n: int) -> tuple[np.ndarray, ...]:
            v = np.interp((np.arange(n) + 0.5) / n * d[-1], d, u)
            x, y = np.array(splev(v, tck))
            dx, dy = np.array(splev(v, tck, der=1))
            long = np.hypot(dx, dy)
            return x, y, -dy / long, dx / long                          # square to the way, to its right on the page (y down)
        x, y, nx, ny = at(int(d[-1] / 2.0))
        cut = map_coordinates(on, [y[:, None] + ny[:, None] * ts, x[:, None] + nx[:, None] * ts], order=1) > 0.5
        ends = np.array([(ts[j[0]], ts[j[-1]]) if len(j := np.nonzero(c)[0]) else (np.nan, np.nan) for c in cut])
        wide = ends[:, 1] - ends[:, 0]
        width = float(np.nanmedian(wide))
        good = np.abs(wide - width) < 0.12 * width
        mid = ends.mean(axis=1)
        q = np.column_stack([x + nx * mid, y + ny * mid])[good]
        p = q[np.unique(np.linspace(0, len(q) - 1, 24).astype(int))]
    x, y, nx, ny = at(int(round(d[-1] * ROWS / width)))
    v = ((np.arange(ROWS) + 0.5) / ROWS - 0.5) * width
    where = [(y[:, None] + ny[:, None] * v).T, (x[:, None] + nx[:, None] * v).T]
    rgb = np.stack([map_coordinates(im[..., c], where, order=1, mode="nearest") for c in range(3)], axis=-1)
    return lk.Straight(rgb, width, (float(np.percentile(wide[good], 5)), float(np.percentile(wide[good], 95)))), d[-1] / width


def period(st: lk.Straight, dans: float) -> float:
    """A dan / width, by the colours' (Task 124's)."""
    return r124.period(st, 1) if dans == 1.0 else _peak(r124.tint(st.rgb, 1.0), 1.4 * dans, 0.6 * dans) / dans


def _peak(q: np.ndarray, most: float, least: float) -> float:
    a, b = int(0.08 * ROWS), int(0.92 * ROWS)
    ac = np.mean([lk.autocorr(q[a:b, :, c], min(int(most * ROWS), q.shape[1] * 3 // 4)) for c in range(q.shape[-1])], axis=0)
    k = int(least * ROWS) + int(np.argmax(ac[int(least * ROWS):]))
    return k / ROWS


def eyes(st: lk.Straight) -> float:
    """A 目 of the middle column / width: the highest of the first peak of its brightness' autocorrelation, refined over its next four."""
    a, b = int(0.38 * ROWS), int(0.62 * ROWS)
    lum = st.rgb.mean(axis=-1)[a:b]
    lum = gaussian_filter1d(lum - gaussian_filter1d(lum, 0.35 * ROWS, axis=1), 1.2, axis=1)
    ac = lk.autocorr(lum, int(1.9 * ROWS))
    k = int(0.18 * ROWS) + int(np.argmax(ac[int(0.18 * ROWS):int(0.45 * ROWS)]))
    one_, n = float(k), 1
    for m in range(2, 6):
        lo, hi = int((m - 0.35) * one_), int((m + 0.35) * one_) + 1
        if hi >= len(ac):
            break
        one_, n = (lo + int(np.argmax(ac[lo:hi]))) / m, m
    return one_ / ROWS


def read(which: str, st: lk.Straight) -> float:
    s = SHOTS[which]
    return 3.0 * eyes(st) if which == "head" else period(st, s.dans)


def photos() -> dict[str, float]:
    print("| 写真 | 見える向き | 紐の幅（px、5〜95%） | 写っている長さ | 1段 ÷ 幅 | 分けて読むと | 1段（px） |\n|---|---|---|---|---|---|---|")
    out = {}
    for w, s in SHOTS.items():
        st, long = along_path(w)
        parts = {"loop": 3, "arm": 1, "head": 3}[w]
        n = st.rgb.shape[1] // parts
        part = [read(w, lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread)) for k in range(parts)]
        out[w] = read(w, st)
        print(f"| {s.title} | {'面（2列）' if s.view == 'face' else '角（3列）'} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | 幅の {long:.1f} 倍 | {out[w]:.3f} | "
              + "・".join(f"{v:.3f}" for v in part) + f" | {out[w] * st.width:.1f} |")
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    print("\n地との境を 0.7 倍・1.4 倍にすると: " + "、".join(f"{SHOTS[w].title[:9]} " + "・".join(f"幅 {st.width:.1f} px で {read(w, st):.3f}" for st in (along_path(w, more=m)[0] for m in (0.7, 1.4))) for w in SHOTS))
    with open(READ, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return out


# ------------------------------------------------------------------------------------------- the solves

VIEWS = {"face": ("表（1面）", "右（4面）"), "corner": ("右前", "左前")}


def drawn(sh: fr.Shape, g: dict, colouring: str, side: str) -> lk.Straight:
    """Drawn from one of `peek.SIDES` and straightened, the two cut ends left out."""
    yn, unit = pk.yarns(sh, g), pk.unit_of(g)
    lam = sh.L / unit
    st = lk.straight(lk.drawn(sh, yn, colouring, pk.north(sh, yn) + pk.SIDES[side], unit, sections=max(12, int(30 / lam) + 1)), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 12:n - n // 12], st.width, st.spread)


def ladders() -> list[tuple[str, float, str]]:
    out = []
    for nm, _, g in one.solves("silks_"):
        for way in two.WAYS:
            if nm.startswith(f"silks_{way}_zero_lam") and str(g["done"]) == "settled":
                out.append((nm, float(g["lam"]), way))
    return sorted(out, key=lambda v: (v[2], -v[1]))


def _one(name: str, pictures: bool = True) -> dict:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, up = pk.unit_of(g), pk.north(sh, pk.yarns(sh, g))
    out = dict(name=name, lam=float(g["lam"]), way=str(g["way"]), ratio=one.ratio(sh), up=up, wide={s: lk.width_of(sh, up + d) / unit for s, d in pk.SIDES.items()})
    for w, s in SHOTS.items():
        if w != "head":
            out[w] = [period(drawn(sh, g, s.colouring, side), s.dans) for side in VIEWS[s.view]] if pictures else [math.nan] * 2
    return out


def solves(names: list[str]) -> None:
    """All settled ones by their widths alone (seconds); those named drawn and read as the photos are, too (half a minute each)."""
    if not os.path.exists(READ):
        photos()
    with open(READ, encoding="utf-8") as f:
        want = json.load(f)
    todo = names or [nm for nm, _, _ in ladders()]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_one, todo, [bool(names)] * len(todo)))
    print("\n| 解 | 2手 / D | 1段 / D | 敷き方 | Σℓ ÷（120 L） | 幅（D） 表・右・右前・左前 | 1段 ÷ 幅 面から（表・右） | 1段 ÷ 幅 角から（右前・左前） | 絵を写真と同じに読んだ値 面・角 |\n|---|---|---|---|---|---|---|---|---|")
    for v in got:
        dan, wd = hd.A_DAN * v["lam"], v["wide"]
        print(f"| {v['name']} | {v['lam']:g} | {dan:g} | {WAY[v['way']]} | {v['ratio']:.5f} | " + "・".join(f"{wd[s]:.2f}" for s in ("表（1面）", "右（4面）", "右前", "左前")) + " | "
              + " | ".join("・".join(f"{dan / wd[s]:.3f}" for s in VIEWS[k]) for k in ("face", "corner")) + " | " + "、".join("・".join(f"{q:.3f}" for q in v[w]) for w in ("loop", "arm")) + " |")
    print()
    if names or len(got) < 2:
        return
    least = {}
    for v in got:
        if v["lam"] not in least or v["ratio"] < least[v["lam"]]["ratio"]:
            least[v["lam"]] = v
    rows = sorted(least.values(), key=lambda v: v["lam"])
    lam = np.array([v["lam"] for v in rows])
    for w, s in SHOTS.items():
        seen = np.array([hd.A_DAN * v["lam"] / np.mean([v["wide"][q] for q in VIEWS[s.view]]) for v in rows])
        order = np.argsort(seen)
        inside = seen.min() < want[w] < seen.max()
        at = float(np.interp(want[w], seen[order], lam[order]))
        print(f"{s.title} の {want[w]:.3f} になる λ（真の 1段 ÷ 幅で、2 つの向きの平均）= {at:.3f} D（1段 {3 * at:.2f} D）" + ("" if inside else "（解けた範囲の外: 端の値）"))


# ------------------------------------------------------------------------------------------- the lines, the order

def shares(st: lk.Straight, names: list[str], parts: int = 12) -> list[dict[str, float]]:
    """At each twelfth of the width, how much of the length is of each colour (by hue; the photos' and the pictures' alike)."""
    ref = np.array([pk.AS[n] for n in names])
    ref = 255.0 * ref
    q = gaussian_filter(st.rgb, (1.0, 1.0, 0.0))
    if set(names) == {"黒", "桃"}:                                       # by how light and how red
        on = ((q[..., 0] - q[..., 1]) > 0.22 * q[..., 0]).astype(int)
        pick = {names.index("桃"): 1, names.index("黒"): 0}
        return [{n: float((on[int(k * ROWS / parts):int((k + 1) * ROWS / parts)] == pick[i]).mean()) for i, n in enumerate(names)} for k in range(parts)]
    d = ((r124.tint(q, 0.7)[:, :, None] - (ref / ref.mean(axis=1, keepdims=True))[None, None]) ** 2).sum(axis=-1)
    on = np.argmin(d, axis=-1)
    return [{n: float((on[int(k * ROWS / parts):int((k + 1) * ROWS / parts)] == i).mean()) for i, n in enumerate(names)} for k in range(parts)]


def lines(name: str) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    names = ["桃", "黒"]
    rows = [(SHOTS["head"].title, shares(along_path("head")[0], names))] + [(f"{name}、{side}から", shares(drawn(sh, g, "figure", side), names)) for side in pk.SIDES]
    print("桃（右斜めの組）の割合、幅を 12 に分けて上の縁から下の縁へ（残りは黒＝左斜めの組）\n\n| | " + " | ".join(str(k + 1) for k in range(12)) + " |\n|" + "---|" * 13)
    for title, got in rows:
        print(f"| {title} | " + " | ".join(f"{v['桃']:.2f}" for v in got) + " |")


def order_of(st: lk.Straight, names: list[str], rows: slice) -> str:
    """The colours met along the cord in those rows, left to right, each once a stretch."""
    ref = np.array([pk.AS[n] for n in names])
    q = r124.tint(st.rgb, 3.0)[rows].mean(axis=0)
    on = np.argmin(((q[:, None] - (ref / ref.mean(axis=1, keepdims=True))[None]) ** 2).sum(axis=-1), axis=-1)
    out, run = [], 0
    for k in range(1, len(on) + 1):
        if k == len(on) or on[k] != on[k - 1]:
            if k - run > 0.10 * ROWS and (not out or out[-1] != names[on[k - 1]]):
                out.append(names[on[k - 1]])
            run = k
    return "→".join(out[:14])


def lean(st: lk.Straight, rows: slice) -> float:
    """deg from the axis, a 目's long side rising to the right +, by the colours' structure tensor in those rows."""
    q = r124.tint(st.rgb, 1.5)
    gy, gx = np.gradient(q, axis=0)[rows], np.gradient(q, axis=1)[rows]
    a, b, c = (gx * gx).sum(), (gx * gy).sum(), (gy * gy).sum()
    across = 0.5 * np.arctan2(2.0 * b, a - c)                          # the way the colour changes fastest; the 目 lies square to it
    deg = np.degrees(across) + 90.0
    return float(-((deg + 90.0) % 180.0 - 90.0))


def order(name: str) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    six, up, low = ["緑", "青", "濃紫", "黄緑", "水色", "山吹"], slice(int(0.08 * ROWS), int(0.24 * ROWS)), slice(int(0.76 * ROWS), int(0.92 * ROWS))
    arm = along_path("arm")[0]
    print("**6色の順**（左から右。解は左が地、右が天）")
    for title, st in ((SHOTS["arm"].title, arm), (f"{name}、右前から" , drawn(sh, g, "six", "右前")), (f"{name}、左前から（黒の組の列は真ん中）", drawn(sh, g, "six", "左前"))):
        print(f"- {title}: 上の縁 {order_of(st, six, up)}")
        print(f"  下の縁 {order_of(st, six, low)}")
    print("\n**目の傾き**（紐の軸から、右上がりが正。左が地）\n\n| | 上の列 | 下の列 |\n|---|---|---|")
    a, b = slice(int(0.12 * ROWS), int(0.42 * ROWS)), slice(int(0.58 * ROWS), int(0.88 * ROWS))
    loop = along_path("loop")[0]
    for title, st in ((SHOTS["loop"].title + "（たどった向きのまま）", loop), ("同じ、180° 回して", lk.Straight(loop.rgb[::-1, ::-1], loop.width, loop.spread)), (f"{name}、表から", drawn(sh, g, "yabane", "表（1面）")),
                      (f"{name}、右から", drawn(sh, g, "yabane", "右（4面）"))):
        print(f"| {title} | {lean(st, a):+.0f}° | {lean(st, b):+.0f}° |")
    names = ["赤紫", "紫", "紺"]
    print("\n矢絣の色の順（左から右）: 写真 " + order_of(loop, names, a) + f" / 解の表 " + order_of(drawn(sh, g, "yabane", "表（1面）"), names, a))


# ------------------------------------------------------------------------------------------- pictures

def turned(st: lk.Straight) -> np.ndarray:
    return st.rgb[::-1, ::-1]


def beside(names: list[str]) -> str:
    """Each photo over the solves seen as it sees the cord."""
    strips = []
    for w, side in (("loop", "右（4面）"), ("arm", "右前"), ("head", "右前")):
        st = along_path(w)[0]
        strips.append((SHOTS[w].title, st.rgb))
        if w == "head":
            strips[-1] = (SHOTS[w].title, st.rgb[:, ROWS:])
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            strips.append((f"1段 {3 * float(g['lam']):g} D の解、{side}から、右が天", drawn(sh, g, SHOTS[w].colouring, side).rgb))
    return stacked(strips, f"beside-{names[0]}.png", 7.0)


def app() -> str:
    """Each photo over the app's 3D from the side it sees, in its colours as near as the 30 have them, and the card in the sample colouring; read as the photos are (`shoot.sh`'s shots)."""
    strips = []
    for w, shot, side in (("loop", "loop", "4面の側"), ("arm", "arm", "右前の角"), ("head", "head", "右前の角")):
        st = along_path(w)[0]
        a = lk.app_strip(f"{shot}.png", 0.94)
        got = read(w, a)
        print(f"{SHOTS[w].title}: アプリの3D（{side}）を同じに読んで 1段 ÷ 幅 {got:.3f}")
        strips += [(SHOTS[w].title, st.rgb[:, ROWS:] if w == "head" else st.rgb), (f"アプリの 3D（{side}、右が天）　1段 ÷ 幅 {got:.3f}", a.rgb)]
    strips.append(("アプリのカード（見本配色、右前の角）", lk.app_strip("card.png", 0.94).rgb))
    return stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(PEEK, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        photos()
    elif what == "solves":
        solves(sys.argv[2:])
    elif what == "lines":
        lines(sys.argv[2])
    elif what == "order":
        order(sys.argv[2])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
