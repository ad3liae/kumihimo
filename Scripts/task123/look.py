"""Task 123: the two books' photos of 江戸八つ組 read, and pictures of the solves read by the same code.

    .build/task075/venv/bin/python Scripts/task123/look.py photos          # the two photos: width, a dan / width, the 目's lean, the colours' order
    .build/task075/venv/bin/python Scripts/task123/look.py known           # the reading on drawn 目 whose period and lean are known
    .build/task075/venv/bin/python Scripts/task123/look.py solves          # every settled silk solve, drawn as each photo is, read the same way
    .build/task075/venv/bin/python Scripts/task123/look.py beside NAME     # the photos and that solve side by side, .build/task123/peek/
    .build/task075/venv/bin/python Scripts/task123/look.py app             # the photos and the app's card and 3D (shots in .build/task123/shots/, README)

**The photos** (outside git): the recipe book p.4, 3, as the author's Kindle enlarged it (`r04-enlarged-braid.png`, 3151 x 269, the braid about 210 px wide),
untwisted 組糸 in 131 and 129; the textbook p.64's heading (`t64-braid.png`, a crop of the 600 dpi scan, 2917 x 220, the braid about 100 px), plied yarn in four colours.
Both have the tassel at the right: they are turned so that 地 (where the braid began) is at the left, as the pictures of the solves are.

**What both show.** Rows of 目 along the cord, one row a place round it: the threads that go one way round (the odd numbers) make every other row, those that go the other
way the rows between. A row gets one 目 a dan, from the thread that has come round to it; its neighbours' 目 lie half a dan along and lean the other way (herringbone).
- the recipe book's colouring: one colour on the odd threads, the other on the even ones (the book's figure: 131 left of each pair). Each row is one colour.
- the textbook's: the odd threads magenta and cyan in turn, the even ones 生成り and yellow-green: in a row the colours alternate, they come back after two dans.

**Read**, the photos and the pictures alike:
- **straightened** (`straight`): at every column the braid's two edges, each fitted with a parabola; the rows between them resampled to `ROWS` across the width.
- **a dan / width** (`along`): the brightness along each line of the middle half of the width, its first high autocorrelation peak; the lines' mean.
- **two dans / width** (textbook only): the same of the colour signal (magenta - cyan, 生成り - yellow-green).
- **the rows** (`rows`): where across the width the colour of the odd threads gives way to the even ones' (the recipe: salmon against white; the textbook: how saturated).
- **lean** (`lean`): the 目's long sides, from the brightness's structure tensor in each row: the angle from the cord's axis, laid with 地 left, rising to the right (／) +.
  The row nearest the middle of the width is read (the sides the cord turns away at are foreshortened).
"""
from __future__ import annotations

import importlib
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import one  # noqa: E402

sys.path.insert(0, os.path.join(_HERE, "..", "task097"))
import draw as d97  # noqa: E402   (Task 097's strip: the balls of the silks, Task 093's slanting light)

hd, fr, fa = one.hd, one.fr, one.fa
PHOTOS = os.path.join(one.BUILD, "photo")
PEEK = os.path.join(one.BUILD, "peek")
ROWS = 120                              # px across the width of a straightened strip; its columns are as far apart as its rows


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    kind: str                           # recipe | textbook: the ground, the colours
    cols: tuple[int, int]               # the columns of the file that are braid (the textbook's tassel cut off)
    colouring: str                      # the colouring the photo is read as (COLOURINGS)


SHOTS = {"recipe": Shot("レシピ本 p.4 の 3（拡大）", "r04-enlarged-braid.png", "recipe", (0, 3151), "recipe"),
         "textbook": Shot("教科書 p.64 の頭", "t64-braid.png", "textbook", (0, 2700), "photoA")}

# the threads' colours as the photos have them, 0-1: the median of the pixels each hue picks out of the straightened photos (the recipe's 131 salmon, 129 a pale
# pink that looks white; the textbook's four), made as bright as a lit 目 (x 1.15, at most 0.95), for drawing. Classified by their hue alone (`classify`).
SALMON, PALE = (0.93, 0.62, 0.60), (0.86, 0.79, 0.85)
MAGENTA, CREAM, CYAN, GREEN = (0.95, 0.40, 0.62), (0.95, 0.92, 0.90), (0.12, 0.67, 0.80), (0.76, 0.83, 0.62)
REFS = {"recipe": (SALMON, PALE), "textbook": (MAGENTA, CREAM, CYAN, GREEN)}
# by thread number - 1 (the thread that begins at slit 4, 5, 12, 13, 20, 21, 28, 29)
COLOURINGS = {
    "recipe": (SALMON, PALE) * 4,                       # p.48 「糸の配色と配置」: 131 the first of every pair clockwise, 129 the second
    "figure": (MAGENTA, CREAM, CYAN, GREEN) * 2,        # the textbook's 組みはじめ: 4・20 magenta, 5・21 生成り, 12・28 cyan, 13・29 yellow-green
    "photoA": (MAGENTA, CYAN, GREEN, CREAM) * 2,        # the textbook's photo: its rows are magenta with yellow-green, cyan with 生成り (`photos`); two ways of
    "photoB": (MAGENTA, CREAM, GREEN, CYAN) * 2,        # putting that on the threads that differ but for a shift
}


def colours(colouring: str) -> np.ndarray:
    return np.array(COLOURINGS[colouring])


def kind_of(colouring: str) -> str:
    return "recipe" if colouring == "recipe" else "textbook"


# ------------------------------------------------------------------------------------------- straightening

def mask_of(rgb: np.ndarray, kind: str) -> np.ndarray:
    r, g, b = (rgb[..., k] for k in range(3))
    if kind == "recipe":                # on warm grey concrete (its r - b about 20, b - g below 0), the cord's lower half in its own shadow: the pale pink bluer than green, the salmon red
        return ((b - g > 2.5) & (rgb.mean(axis=-1) > 110.0)) | (r - b > 30.0)
    if kind == "render":                # Task 097's ground
        return np.abs(rgb - 255.0 * d97.GROUND).max(axis=-1) > 3.0
    if kind == "app":                   # the app's screen: its ground read off the shot (`app_strip`)
        return np.abs(rgb - APP_GROUND).max(axis=-1) > 12.0
    return (255.0 - rgb.min(axis=-1)) > 34.0                              # on white paper: anything darker in some channel


@dataclass
class Straight:
    rgb: np.ndarray                     # (ROWS, X, 3), 0-255; row 0 the top edge
    width: float                        # px of the original
    spread: tuple[float, float]


def straight(im: np.ndarray, kind: str) -> Straight:
    """Task 101's: each column's top and bottom edge (the first and last run of `need` braid pixels), each a parabola through the columns."""
    soft = np.stack([gaussian_filter1d(im[..., c], 3.0, axis=1) for c in range(3)], axis=-1)
    on = mask_of(soft, kind)
    need = 6
    run = np.array([on[i:im.shape[0] - need + 1 + i] for i in range(need)]).all(axis=0)
    xs = np.arange(im.shape[1])
    has = run.any(axis=0)
    top = np.argmax(run, axis=0).astype(float)
    bot = (run.shape[0] - 1 - np.argmax(run[::-1], axis=0) + need).astype(float)
    fits = []
    for e in (top, bot):
        keep = has.copy()
        for _ in range(8):
            r = e - np.polyval(np.polyfit(xs[keep], e[keep], 2), xs)
            keep = has & (np.abs(r - np.median(r[keep])) < max(1.5, 2.5 * np.median(np.abs(r[keep] - np.median(r[keep]))) * 1.4826))
        fits.append(np.polyval(np.polyfit(xs[keep], e[keep], 2), xs))
    t, b = fits
    width = float(np.median(b - t))
    # columns as far apart as rows: resample along x too
    n = int(round(im.shape[1] * ROWS / width))
    x = (np.arange(n) + 0.5) * width / ROWS - 0.5
    tt, bb = np.interp(x, xs, t), np.interp(x, xs, b)
    v = (np.arange(ROWS) + 0.5) / ROWS
    rows = tt[None] + v[:, None] * (bb - tt)[None]
    lo = np.clip(np.floor(rows).astype(int), 0, im.shape[0] - 2)
    w = (rows - lo)[..., None]
    xi = np.clip(np.floor(x).astype(int), 0, im.shape[1] - 2)
    u = (x - xi)[None, :, None]
    g = lambda yy, xx: im[yy, xx]  # noqa: E731
    top_row = g(lo, xi[None]) * (1 - u) + g(lo, xi[None] + 1) * u
    low_row = g(lo + 1, xi[None]) * (1 - u) + g(lo + 1, xi[None] + 1) * u
    return Straight(top_row * (1 - w) + low_row * w, width, (float((b - t).min()), float((b - t).max())))


# ------------------------------------------------------------------------------------------- reading

def brightness(rgb: np.ndarray) -> np.ndarray:
    return rgb.mean(axis=-1)


def classify(rgb: np.ndarray, kind: str) -> np.ndarray:
    """The index into REFS[kind] of the colour each pixel is nearest by hue (rgb over its mean: the light taken off)."""
    refs = np.array(REFS[kind])
    q = rgb / np.maximum(rgb.mean(axis=-1, keepdims=True), 8.0)
    r = refs / refs.mean(axis=-1, keepdims=True)
    return np.argmin(((q[..., None, :] - r) ** 2).sum(axis=-1), axis=-1)


def signal(rgb: np.ndarray, colouring: str, which: str) -> np.ndarray:
    """+1 / -1 a pixel. `odd`: + the colours of the odd threads (one way round), - the even ones'. `pair`: + the colours of threads 1 and 2 (and 5, 6), - those of 3, 4
    (7, 8): along a row they take turns, so this comes back after two dans."""
    kind = kind_of(colouring)
    refs, col = REFS[kind], COLOURINGS[colouring]
    k = classify(rgb, kind)
    if which == "odd":
        plus = {refs.index(c) for c in col[0::2]}
    else:
        plus = {refs.index(c) for c in (col[0], col[1])}
    return np.where(np.isin(k, list(plus)), 1.0, -1.0)


def autocorr(lines: np.ndarray, most: int) -> np.ndarray:
    """The lines' (each its slow part taken off) autocorrelation, their mean, shifts 0 .. most."""
    most = min(most, lines.shape[1] - 2)
    n = (2 * most) | 1
    out = np.zeros(most + 1)
    for p in lines:
        slow = np.convolve(np.pad(p, n // 2, mode="edge"), np.ones(n) / n, "valid")
        q = p - slow
        ac = np.correlate(q, q, "full")[len(q) - 1:len(q) + most] / np.arange(len(q), len(q) - most - 1, -1)
        out += ac / max(ac[0], 1e-12)
    return out / len(lines)


def first_peak(ac: np.ndarray, least: int, share: float = 0.6) -> float:
    """The first autocorrelation peak past `least` that is nearly (share) as high as the highest: the same pattern repeats as well after two periods as after one."""
    ks = [k for k in range(max(2, least), len(ac) - 1) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1] and ac[k] > 0.0]
    if not ks:
        return math.nan
    k = next(q for q in ks if ac[q] > share * max(ac[j] for j in ks))
    a, b, c = ac[k - 1], ac[k], ac[k + 1]
    return k + 0.5 * (a - c) / (a - 2 * b + c)


def runs(s: np.ndarray) -> list[slice]:
    """The rows across the width: runs of one sign of the smoothed odd/even signal (its mean along the cord)."""
    out, a = [], 0
    for k in range(1, len(s) + 1):
        if k == len(s) or (s[k] > 0) != (s[a] > 0):
            out.append(slice(a, k))
            a = k
    return out


def tensor_lean(lum: np.ndarray, sigma: float = 3.0) -> float:
    """deg from the cord's axis, rising to the right +: the edges' direction over a patch (the structure tensor of the brightness smoothed by sigma px, which takes off
    the yarns' own fine texture): the long sides of its 目."""
    g = gaussian_filter(lum, sigma)
    gy, gx = np.gradient(g)
    jxx, jyy, jxy = (gx * gx).sum(), (gy * gy).sum(), (gx * gy).sum()
    edge = 0.5 * math.atan2(2 * jxy, jxx - jyy) + math.pi / 2                # the gradients' direction, turned a quarter: the edges
    deg = -math.degrees(math.atan2(math.sin(edge), math.cos(edge)))     # rows go down the picture: rising to the right is -y
    return (deg + 90.0) % 180.0 - 90.0


def diagonals(st: Straight, colouring: str, dan: float) -> dict[str, tuple[str, str]]:
    """For each colour, the colour most often half a dan along the row below it, to the right and to the left: each row's middle line (`runs`, the two at the edges
    left out) against the middle line of the row under it."""
    kind = kind_of(colouring)
    k = classify(gaussian_filter(st.rgb, (1.5, 1.5, 0.0)), kind)
    names = {MAGENTA: "マゼンタ", CREAM: "生成り", CYAN: "シアン", GREEN: "黄緑", SALMON: "サーモン", PALE: "淡い桃"}
    refs = REFS[kind]
    s = gaussian_filter1d(signal(st.rgb, colouring, "odd").mean(axis=1), 2.0)
    rs = [r for r in runs(s) if r.stop - r.start >= 8]
    dx = int(round(0.5 * dan * ROWS))
    tally = np.zeros((len(refs), 2, len(refs)), dtype=int)
    for up, down in zip(rs[:-1], rs[1:]):
        a, b = (up.start + up.stop) // 2, (down.start + down.stop) // 2
        here = k[a, dx:-dx]
        for side, there in ((0, k[b, 2 * dx:]), (1, k[b, :-2 * dx])):
            np.add.at(tally, (here, side, there), 1)
    return {names[refs[c]]: (names[refs[int(tally[c, 0].argmax())]], names[refs[int(tally[c, 1].argmax())]]) for c in range(len(refs)) if tally[c].sum()}


@dataclass
class Read:
    dan: float                          # the brightness's period along the cord / width: a dan (the textbook's photo: its colours, two)
    two: float                          # the colours that take turns along a row: their period / width, two dans (nan for the recipe's colouring)
    lean: float                         # deg, the 目 of the row in the middle of the width
    lean_next: float                    # deg, the rows on either side of it (their mean): the other way round's
    row: tuple[float, float]            # the middle row's edges across the width, shares from the top
    rows_seen: int                      # how many rows lie across the width, the two cut by the edges included
    odd_middle: bool                    # the middle row is an odd thread's


def read(st: Straight, colouring: str) -> Read:
    rgb = st.rgb
    lum = gaussian_filter(brightness(rgb), 1.0)
    inner = slice(int(0.25 * ROWS), int(0.75 * ROWS))
    dan = first_peak(autocorr(lum[inner], int(2.0 * ROWS)), int(0.3 * ROWS)) / ROWS
    two = math.nan
    if kind_of(colouring) == "textbook":
        c = gaussian_filter(signal(rgb, colouring, "pair"), 1.0)[inner]
        two = first_peak(autocorr(c, int(3.5 * ROWS)), int(0.6 * ROWS)) / ROWS
    s = gaussian_filter1d(signal(rgb, colouring, "odd").mean(axis=1), 2.0)
    rs = runs(s)
    k = next(j for j, r in enumerate(rs) if r.start <= ROWS // 2 < r.stop)
    raw = brightness(rgb)

    def lean_of(r: slice) -> float:
        cut = (r.stop - r.start) // 5
        sub = raw[r.start + cut:r.stop - cut]
        return tensor_lean(sub) if len(sub) >= 5 else math.nan

    nexts = [lean_of(rs[j]) for j in (k - 1, k + 1) if 0 <= j < len(rs) and rs[j].stop - rs[j].start >= 8]
    nexts = [v for v in nexts if math.isfinite(v)]
    mid = rs[k]
    return Read(dan, two, lean_of(mid), float(np.mean(nexts)) if nexts else math.nan, (mid.start / ROWS, mid.stop / ROWS), len(rs), bool(s[ROWS // 2] > 0))


def photo(which: str) -> Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB")).astype(float)[:, s.cols[0]:s.cols[1]][:, ::-1]      # the tassel to the left of the page: 地 left
    return straight(im, s.kind)


def photos() -> None:
    os.makedirs(PEEK, exist_ok=True)
    print("| 写真 | 紐の幅（px） | 1段 ÷ 幅 | 2段 ÷ 幅（色） | 真ん中の列の目の傾き / その両隣 | 真ん中の列（上から） | 幅に見える列の数 |\n|---|---|---|---|---|---|---|")
    for which, s in SHOTS.items():
        st = photo(which)
        r = read(st, s.colouring)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | {r.dan:.3f} | {r.two:.3f} | {r.lean:+.1f}° / {r.lean_next:+.1f}° | "
              f"{r.row[0]:.2f}〜{r.row[1]:.2f}（{'奇数' if r.odd_middle else '偶数'}の糸） | {r.rows_seen} |")
        n = st.rgb.shape[1] // 3
        part = [read(Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.colouring) for k in range(3)]
        print("|   3 つに分けて | | " + "・".join(f"{p.dan:.3f}" for p in part) + " | " + "・".join(f"{p.two:.3f}" for p in part) + " | "
              + "・".join(f"{p.lean:+.0f}/{p.lean_next:+.0f}" for p in part) + " | | |")
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{which}.png"))


# ------------------------------------------------------------------------------------------- the solves, drawn

def lines_of(sh: fr.Shape, sections: int) -> list[np.ndarray]:
    """Every silk followed over `sections` repeats, the cord's middle on the axis; in silk thicknesses."""
    mid = np.concatenate([sh.followed(f, 1)[:-1] for f in range(sh.silks)]).mean(axis=0) * np.array([0.0, 1.0, 1.0])
    return [sh.followed(f, sections) - mid for f in range(sh.silks)]


def light() -> None:
    """Task 112's `sheet.light`: Task 093's light for `draw.strip`, loaded while every other task's modules stand aside (many share a name)."""
    if "maru_report" in sys.modules:
        return
    ours = os.path.abspath(fa._SCRIPTS)
    away = {k: m for k, m in sys.modules.items() if k != "__main__" and os.path.abspath(getattr(m, "__file__", None) or "/").startswith(ours)}
    for k in away:
        del sys.modules[k]
    path = list(sys.path)
    sys.path[:] = [os.path.join(ours, "task094")] + [q for q in path if not os.path.abspath(q).startswith(ours)]
    importlib.import_module("maru_report")
    mine = sys.modules["maru_report"]
    sys.path[:] = path
    sys.modules.update(away)
    sys.modules["maru_report"] = mine


def drawn(sh: fr.Shape, yarn_of: np.ndarray, colouring: str, deg: float, unit: float, wide: float = 240.0, sections: int | None = None) -> np.ndarray:
    """The cord as Task 097 draws it, the light from above as in both photos, the start at the left; (H, W, 3) 0-255. `sections`: by default as many dans as make
    the cord some 60 D long (at least 12); unit: D in the shape's lengths."""
    light()
    if sections is None:
        sections = max(12, int(math.ceil(60.0 * unit / sh.L)))
    lines = lines_of(sh, sections)
    col = colours(colouring)[np.asarray(yarn_of)]
    return np.asarray(d97.strip(lines, 1.0, col, deg, wide, False)).astype(float)


def solve_read(sh: fr.Shape, yarn_of: np.ndarray, colouring: str, deg: float, unit: float) -> tuple[Read, Straight]:
    """Drawn, straightened and read as the photos are; the two cut ends of the drawing left out."""
    st = straight(drawn(sh, yarn_of, colouring, deg, unit), "render")
    n = st.rgb.shape[1]
    st = Straight(st.rgb[:, n // 12:n - n // 12], st.width, st.spread)
    return read(st, colouring), st


def width_of(sh: fr.Shape, deg: float) -> float:
    """The silks' extent across seen from deg, the median along the cord (Task 097's strip's outline), in silk thicknesses."""
    q = [d97.seen(p, deg) for p in lines_of(sh, 3)]
    allq = np.concatenate(q)
    on = (allq[:, 0] > sh.L) & (allq[:, 0] < 2 * sh.L)
    allq = allq[on]
    k = ((allq[:, 0] - sh.L) / sh.L * 40).astype(int)
    hi, lo = np.full(k.max() + 1, -np.inf), np.full(k.max() + 1, np.inf)
    np.maximum.at(hi, k, allq[:, 1])
    np.minimum.at(lo, k, allq[:, 1])
    return float(np.median(hi - lo)) + 1.0


def silk_solves(ways=("least", "own")) -> list[tuple[str, float, str]]:
    """(name, lambda, laying) of every settled silk solve of the ladders, turn 0."""
    import json
    out = []
    for nm in sorted(os.listdir(one.RUNS)):
        if not nm.startswith("silks_") or not nm.endswith(".npz"):
            continue
        tag = nm[len("silks_"):nm.index("_lam")]
        way, turn = tag.split("_")[0], tag.split("_")[-1]
        if way not in ways or turn != "zero" or tag != f"{way}_zero":
            continue
        _, g = fr.load(os.path.join(one.RUNS, nm))
        if str(g.get("done")) == "settled":
            out.append((nm[:-4], float(g["lam"]), way))
    return sorted(out, key=lambda v: (v[2], -v[1]))


def _one(args: tuple[str, float]) -> dict:
    nm, deg = args
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    unit = float(g["unit"])
    out = dict(name=nm, lam=float(g["lam"]), way=str(g["way"]) if "way" in g else nm.split("_")[1], width=width_of(sh, deg) / unit, deg=deg)
    for col in ("recipe", "photoA", "photoB", "figure"):
        r, st = solve_read(sh, g["yarn_of"], col, deg, unit)
        out[col] = r
        if col != "recipe":
            out[col + "_diag"] = diagonals(st, col, r.two / 2.0)
    return out


def solves(deg: float = 0.0) -> None:
    from concurrent.futures import ProcessPoolExecutor
    want = {w: read(photo(w), SHOTS[w].colouring) for w in SHOTS}
    st = photo("textbook")
    print(f"写真: レシピ本 1段 ÷ 幅 {want['recipe'].dan:.3f}、教科書 2段 ÷ 幅 {want['textbook'].two:.3f}（1段 {want['textbook'].two / 2:.3f}）")
    print("教科書の写真の斜めの隣（右下・左下）: " + "、".join(f"{c}→{a}・{b}" for c, (a, b) in diagonals(st, "photoA", want["textbook"].two / 2).items()))
    names = [nm for nm, _, _ in silk_solves()]
    with ProcessPoolExecutor(4) as pool:
        got = []
        for v in pool.map(_one, [(nm, deg) for nm in names]):
            got.append(v)
            print(f"  read {v['name']}", flush=True)
    print(f"\n| λ / D | 敷き方 | 幅（D、{deg:g}° から） | λ ÷ 幅 | レシピ本の配色: 1段 ÷ 幅（読み）・目の傾き 真ん中の列 / 両隣・見える列 | 写真の配色: 2段 ÷ 幅（読み）・1段・見える列 |\n|---|---|---|---|---|---|")
    for v in got:
        r, t = v["recipe"], v["photoA"]
        print(f"| {v['lam']:g} | {dict(own='ねじる', least='ねじらない')[v['way']]} | {v['width']:.2f} | {v['lam'] / v['width']:.3f} | {r.dan:.3f}・{r.lean:+.0f}° / {r.lean_next:+.0f}°・{r.rows_seen} | "
              f"{t.two:.3f}・{t.two / 2:.3f}・{t.rows_seen} |")
    for col in ("photoA", "photoB", "figure"):
        print(f"\n{col} の斜めの隣（右下・左下）、λ ごと:")
        for v in got:
            print(f"  {v['lam']:g} {v['way']}: " + "、".join(f"{c}→{a}・{b}" for c, (a, b) in v[col + "_diag"].items()))
    print()
    for way in ("least", "own"):
        rows = sorted((v for v in got if v["way"] == way), key=lambda v: v["lam"])
        if len(rows) < 2:
            continue
        lam = np.array([v["lam"] for v in rows])
        for what, seen, p in (("レシピ本 1段 ÷ 幅", np.array([v["recipe"].dan for v in rows]), want["recipe"].dan),
                              ("教科書 2段 ÷ 幅", np.array([v["photoA"].two for v in rows]), want["textbook"].two),
                              ("レシピ本、λ ÷ 幅（描いた紐の真の値）で", np.array([v["lam"] / v["width"] for v in rows]), want["recipe"].dan),
                              ("教科書、2 λ ÷ 幅（真の値）で", np.array([2 * v["lam"] / v["width"] for v in rows]), want["textbook"].two)):
            order = np.argsort(seen)
            inside = seen.min() <= p <= seen.max()
            at = float(np.interp(p, seen[order], lam[order]))
            print(f"{dict(own='ねじる', least='ねじらない')[way]}、{what} {p:.3f} になる λ = {at:.3f} D" + ("（解けた λ の間）" if inside else "（解けた範囲の外: 端の値）"))


def beside(name: str, widths: float = 7.0) -> str:
    """The two photos straightened, each over a drawing of the solve in its colouring, and the textbook figure's colouring (the app's sample) last; as long as
    `widths` widths, 2 px a row. .build/task123/peek/beside-<name>.png"""
    from PIL import ImageDraw, ImageFont
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit = float(g["unit"])
    n = int(widths * ROWS)
    strips = []
    for title, st in ((SHOTS["recipe"].title, photo("recipe")), (f"{g['lam']:g} D、レシピ本の配色", solve_read(sh, g["yarn_of"], "recipe", 0.0, unit)[1]),
                      (SHOTS["textbook"].title, photo("textbook")), (f"{g['lam']:g} D、教科書の写真の配色（4・20 マゼンタ、5・21 シアン、12・28 黄緑、13・29 生成り）", solve_read(sh, g["yarn_of"], "photoA", 0.0, unit)[1]),
                      (f"{g['lam']:g} D、教科書の組みはじめの図の配色（アプリの見本）", solve_read(sh, g["yarn_of"], "figure", 0.0, unit)[1])):
        rgb = np.clip(st.rgb[:, ROWS:ROWS + n], 0, 255).astype(np.uint8)
        im = Image.fromarray(rgb).resize((2 * rgb.shape[1], 2 * rgb.shape[0]), Image.Resampling.LANCZOS)
        strips.append((title, im))
    font = ImageFont.truetype(d97.FONT, 22)
    out = Image.new("RGB", (max(im.width for _, im in strips), sum(im.height + 34 for _, im in strips)), (255, 255, 255))
    y = 0
    for title, im in strips:
        ImageDraw.Draw(out).text((8, y + 4), title, fill=(0, 0, 0), font=font)
        out.paste(im, (0, y + 34))
        y += im.height + 34
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"beside-{name}.png")
    out.save(path)
    return path


APP_GROUND = np.zeros(3)
APP = os.path.join(one.BUILD, "shots")     # the app's comparison screen, iPad (A16), Release, the book colouring: see README


def app_strip(file: str, share: float) -> Straight:
    """A shot of the app straightened as the photos are. `share`: the middle of the screen this much (the 3D narrows at its ends)."""
    global APP_GROUND
    a = np.asarray(Image.open(os.path.join(APP, file)).convert("RGB"), dtype=float)
    side = int((1 - share) / 2 * a.shape[1])
    a = a[:, side:a.shape[1] - side]
    rows = np.flatnonzero((a.max(axis=2) - a.min(axis=2) > 25).mean(axis=1) > 0.5)
    pieces = np.split(rows, np.flatnonzero(np.diff(rows) > 6) + 1)
    top, bottom = max(((r[0], r[-1]) for r in pieces), key=lambda r: r[1] - r[0])
    # the saturated rows may be the middle row of 目 alone (the pale threads at the edges are not): the ground is the commonest colour about them,
    # the band every row of which mostly differs from it
    near = a[max(0, top - 300):bottom + 300].reshape(-1, 3).astype(int)
    keys, counts = np.unique(near // 2, axis=0, return_counts=True)
    APP_GROUND = 2.0 * keys[np.argmax(counts)] + 1.0
    off = (np.abs(a - APP_GROUND).max(axis=2) > 16).mean(axis=1) > 0.5
    while top > 0 and off[top - 1]:
        top -= 1
    while bottom < len(a) - 1 and off[bottom + 1]:
        bottom += 1
    reach = int(0.15 * (bottom - top))
    return straight(a[top - reach:bottom + reach], "app")


def app_beside(widths: float = 7.0) -> str:
    """The two photos straightened, over the app's card and 3D (the book colouring), each as long as `widths` widths, 2 px a row; 地 left, as the
    photos are turned and as the app draws. .build/task123/peek/app-beside.png"""
    from PIL import ImageDraw, ImageFont
    n = int(widths * ROWS)
    strips = []
    for title, st in ((SHOTS["recipe"].title + "（左右を返して、左が地）", photo("recipe")),
                      (SHOTS["textbook"].title + "（同じ）", photo("textbook")),
                      ("アプリのカード（見本配色: 505・501・528・530）", app_strip("book-card.png", 0.94)),
                      ("アプリの 3D、0.65 倍（同じ配色、画面の真ん中 7 割）", app_strip("book-solid.png", 0.7))):
        rgb = np.clip(st.rgb[:, :n], 0, 255).astype(np.uint8)
        im = Image.fromarray(rgb).resize((2 * rgb.shape[1], 2 * rgb.shape[0]), Image.Resampling.LANCZOS)
        r = read(st, "recipe")        # the brightness's period: the textbook photo's colours make it two dans (`photos`)
        said = f"2段 ÷ 幅 {r.dan:.3f}（1段 {r.dan / 2:.3f}）" if "教科書" in title else f"1段 ÷ 幅 {r.dan:.3f}"
        strips.append((f"{title}　{said}", im))
    font = ImageFont.truetype(d97.FONT, 22)
    out = Image.new("RGB", (max(im.width for _, im in strips), sum(im.height + 34 for _, im in strips)), (255, 255, 255))
    y = 0
    for title, im in strips:
        ImageDraw.Draw(out).text((8, y + 4), title, fill=(0, 0, 0), font=font)
        out.paste(im, (0, y + 34))
        y += im.height + 34
        print(title)
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, "app-beside.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "solves":
        solves(float(sys.argv[2]) if len(sys.argv) > 2 else 0.0)
    elif what == "beside":
        print(beside(sys.argv[2]))
    elif what == "app":
        print(app_beside())
    else:
        {"photos": photos}[what]()
