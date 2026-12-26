"""Task 131: the books' photos of 内記組 read, and pictures of the solves read by the same code.

    .build/task075/venv/bin/python Scripts/task131/read_photos.py photos                 # the recipe book's p.22 and the textbook's heading of p.102: a dan, a cell and the way round, in widths
    .build/task075/venv/bin/python Scripts/task131/read_photos.py solves [SHAPE/NAME ...] # every settled silk solve (or those) by its own numbers, and the lambda each photo asks for
    .build/task075/venv/bin/python Scripts/task131/read_photos.py drawn SHAPE/NAME ...   # these drawn on their broad face and read as the photos are
    .build/task075/venv/bin/python Scripts/task131/read_photos.py beside SHAPE/NAME ...  # the photos over those solves, .build/task131/peek/beside-<the first>.png
    .build/task075/venv/bin/python Scripts/task131/read_photos.py app                    # the recipe book's photo over the app's 3D and card (`shoot.sh`'s shots/ipad), .build/task131/peek/app-beside.png
    .build/task075/venv/bin/python Scripts/task131/read_photos.py sheet OUT TITLE ... SHAPE/NAME ...   # the shapes to choose from: cuts, face and edge, to one scale, .build/task131/peek/OUT.png

**The photos** (outside git; README). The recipe book's cord is untwisted 組糸 (the author's Kindle picture, 300 dpi of the PDF), a tube **pressed flat**; the textbook's is plied yarn (600 dpi).

**What is read.** The surface is a plain weave of eight threads one way and eight the other. On the face, straight on, a thread shows once a dan, a dan farther along and a **cell** (an eighth of the
way round) to the side; and the colours of one place come back after four dans (the recipe's colouring) or two (the textbook's). So the pattern's autocorrelation in two dimensions has a peak at
(a dan, a cell) and one at (four or two dans, 0) (`lattice`), read in the middle of the width where the face is square to the eye. **Both are needed**: a cord lies a little twisted, and a tube
pressed flat a little askew (its near face slid along on its far one), which moves the first peak along and the second across: (d + k, c + s) and (n d, n s). The outline's width W is read besides.
**The way round the outside** then is
- **at least** eight cells (`8c`): a face not quite flat shows them narrower toward its edges. Read off a hollow solve's own picture eight cells come out a fifth to a quarter short (`drawn`), so
  a dan over them is an upper bound;
- for a cord pressed flat, 2 W and a little for the edges: 2 W + (pi - 2) t for a flat band t thick with round edges, t between 0.2 W and 0.5 W; for a round one pi W.
**The range used is the width's.** A round tube's cell is pi/8 = 0.39 W, a flat one's 0.28-0.32 W: the photo says itself which it is.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, uniform_filter1d
from scipy.signal import fftconvolve

import base
import peek as pk

ss = base.by_path("shapes131", "task131", "shapes.py")                  # by its path: other tasks have a shapes.py too
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
lk.APP = os.path.join(base.HOME, "shots")
r124 = base.by_path("photos124", "task124", "read_photos.py")
r124.PEEK = PEEK
READ = os.path.join(base.HOME, "photo", "_read.json")
WAY = dict(own="ねじる", least="ねじらない")


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    cols: tuple[int, int]               # the braid without its tassel
    kind: str
    colouring: str


SHOTS = {"r": Shot("レシピ本 p.22 の 21", "recipe.png", (0, 4950), "naiki-recipe", "recipe"), "t": Shot("教科書 p.102 の頭", "t102.png", (0, 2150), "naiki-textbook", "figure")}
STRICT = 1.0                            # scales the masks' thresholds: how much the outline moves with them


def _recipe(rgb: np.ndarray) -> np.ndarray:
    r, g, b = (rgb[..., k] for k in range(3))
    return ((b - r > 25.0 * STRICT) & (rgb.mean(axis=-1) < 130.0)) | (r - g > 60.0 * STRICT) | (rgb.min(axis=-1) > 235.0 - 20.0 / STRICT)


def _textbook(rgb: np.ndarray) -> np.ndarray:
    """Both yarns are warmer than the paper, but the white one hardly more than the print's bleeding beside the cord: the warmth's mean over two periods of the bands, and where it falls to half."""
    warm = uniform_filter1d(rgb[..., 0] - rgb[..., 2], 201, axis=1, mode="nearest")
    return warm > 0.5 * STRICT * np.median(warm.max(axis=0))


MASKS = {"naiki-recipe": _recipe, "naiki-textbook": _textbook}
_mask = lk.mask_of
lk.mask_of = lambda rgb, kind: MASKS[kind](rgb) if kind in MASKS else _mask(rgb, kind)


def photo(which: str) -> lk.Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB")).astype(float)[:, s.cols[0]:s.cols[1]]
    return lk.straight(im, s.kind)


def signals(rgb: np.ndarray, colouring: str) -> np.ndarray:
    """(H, W, k): how much each pixel is of each mark. The recipe's: white, red; the textbook's: pink against white."""
    q = gaussian_filter(rgb, (1.5, 1.5, 0.0))
    if colouring == "recipe":
        light, red = q.min(axis=-1), q[..., 0] - q[..., 1]
        return np.stack([np.clip(light / 200.0, 0.0, 1.0), np.clip(red / 100.0, 0.0, 1.0)], axis=-1)
    return ((q[..., 0] - q[..., 2]) / np.maximum(q.mean(axis=-1), 30.0))[..., None]


def autocorr(rgb: np.ndarray, colouring: str, band: tuple[float, float]) -> tuple[np.ndarray, int, int]:
    """(the marks' autocorrelation over the rows `band` of the width, 1 at no shift; the row and the column of no shift)."""
    q = signals(rgb, colouring)[int(band[0] * ROWS):int(band[1] * ROWS)]
    ac = 0.0
    for c in range(q.shape[-1]):
        v = q[..., c] - q[..., c].mean()
        a = fftconvolve(v, v[::-1, ::-1]) / np.maximum(fftconvolve(np.ones_like(v), np.ones_like(v)), 1.0)
        ac = ac + a / a[v.shape[0] - 1, v.shape[1] - 1]
    return ac / q.shape[-1], q.shape[0] - 1, q.shape[1] - 1


def lattice(st: lk.Straight, colouring: str, band: tuple[float, float] = (0.17, 0.83), near: tuple | None = None) -> tuple[float, float, int, float, float]:
    """(a dan; a cell; which way a clockwise thread's marks rise, +1 to the right; how far the face slides along a cell; how far the cord turns a dan), all in widths. `near`: what the whole length gave,
    for a part of it: only the peaks close to those are looked at."""
    ac, y0, x0 = autocorr(st.rgb, colouring, band)
    back = {"recipe": 4, "figure": 2}[colouring]

    def top(y: tuple[float, float], x: tuple[float, float]) -> tuple[float, float, float]:
        """(height, down, along): the highest point of a box of shifts (px), between the pixels."""
        ys, xs = np.arange(int(math.floor(y[0])), int(math.ceil(y[1])) + 1), np.arange(int(math.floor(x[0])), int(math.ceil(x[1])) + 1)
        ys = ys[(ys + y0 > 0) & (ys + y0 < ac.shape[0] - 1)]
        if not len(ys):
            return 0.0, 0.5 * (y[0] + y[1]), 0.5 * (x[0] + x[1])
        sub = ac[np.ix_(ys + y0, xs + x0)]
        i, j = np.unravel_index(np.argmax(sub), sub.shape)
        v, u = int(ys[i]) + y0, int(xs[j]) + x0
        off = lambda a, b, c: 0.0 if a - 2 * b + c >= 0 else 0.5 * (a - c) / (a - 2 * b + c)  # noqa: E731
        return float(ac[v, u]), v - y0 + off(ac[v - 1, u], ac[v, u], ac[v + 1, u]), u - x0 + off(ac[v, u - 1], ac[v, u], ac[v, u + 1])
    side = [(top((min(w * 0.17, w * 0.42) * ROWS, max(w * 0.17, w * 0.42) * ROWS), (0.15 * ROWS, 0.6 * ROWS)), -w) for w in (-1, 1)]       # rows go down the picture
    (_, y1, x1), way = max(side, key=lambda v: v[0][0])
    if near is not None:
        way = near[2]
        yy, xx = (-way * near[1] + near[4]) * ROWS, (near[0] + near[3]) * ROWS
        _, y1, x1 = top((yy - 0.08 * ROWS, yy + 0.08 * ROWS), (xx - 0.1 * ROWS, xx + 0.1 * ROWS))
    _, yn, xn = top((-0.13 * ROWS, 0.13 * ROWS), (0.65 * back * x1, 1.3 * back * x1))        # less than half a cell across: (3 dans, a cell back) is a peak too
    if near is not None:
        yy, xx = back * near[4] * ROWS, back * near[0] * ROWS
        _, yn, xn = top((yy - 0.1 * ROWS, yy + 0.1 * ROWS), (xx - 0.1 * back * ROWS, xx + 0.1 * back * ROWS))
    for m in (2, 3):                                                    # the same again farther on: finer
        if m * xn + 0.15 * ROWS < 0.7 * (ac.shape[1] - x0):
            h, y, x = top((m * yn - 0.12 * ROWS, m * yn + 0.12 * ROWS), (m * xn - 0.15 * ROWS, m * xn + 0.15 * ROWS))
            if h < 0.25:
                break
            yn, xn = y / m, x / m
    d, s = xn / back, yn / back
    return d / ROWS, abs(y1 - s) / ROWS, way, (x1 - d) / ROWS, s / ROWS


def between(st: lk.Straight, dan: float, cell: float, way: int, slide: float, turn: float) -> tuple[float, float]:
    """**Which of the lattices the marks allow** (recipe's colouring). White alone sits on a lattice that (a dan, a cell), (three dans, a cell back) and (four dans, 0) all span alike, so four dans might be
    mistaken for three with the cord a little more twisted. Red tells: it is white moved on by two dans straight along. (How well red falls on white so moved by the reading; by the other reading)."""
    q = signals(st.rgb, "recipe")
    w, r_ = q[..., 0] - q[..., 0].mean(), q[..., 1] - q[..., 1].mean()
    scale = math.sqrt(float((w ** 2).mean() * (r_ ** 2).mean()))

    def fall(y: float, x: float) -> float:
        dy, dx = int(round(y * ROWS)), int(round(x * ROWS))
        h = w.shape[0]
        a, b = w[max(0, -dy):h - max(0, dy), :w.shape[1] - dx], r_[max(0, dy):h - max(0, -dy), dx:]
        return float((a * b).mean() / scale)
    three = (0.5 * (way * cell + 3.0 * turn), 0.5 * (3.0 * dan - slide))        # half of (three dans, a cell back), what "two dans" would be were that four
    return fall(2.0 * turn, 2.0 * dan), fall(*three)


def around(w_cell: float) -> tuple[float, float, float]:
    """(eight cells; the least and the most a pressed cord is round by its width alone), in widths."""
    return 8.0 * w_cell, 2.0 + (math.pi - 2.0) * 0.2, 2.0 + (math.pi - 2.0) * 0.5


def photos() -> dict:
    global STRICT
    print("| 写真 | 紐の幅（px） | 写っている長さ | 1段 ÷ 幅 | 3つに分けて | 1目（外周の 1/8）÷ 幅 | 3つに分けて | 糸の上がる向き | 外周 ÷ 幅（8 目） | 1段 ÷ 外周（8 目） | 1段 ÷ 外周（幅から） | 輪郭のとり方を緩く・厳しく | 1目ごとの前後のずれ・1段ごとのねじれ（÷ 幅） |\n|" + "---|" * 13)
    out, checks = {}, []
    for w, s in SHOTS.items():
        st = photo(w)
        whole = dan, cell, way, slide, turn = lattice(st, s.colouring)
        n = st.rgb.shape[1] // 3
        part = [lattice(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.colouring, near=whole) for k in range(3)]
        loose = []
        for STRICT in (0.7, 1.3):
            o = photo(w)
            d, c, *_ = lattice(o, s.colouring, near=whole)
            loose.append(f"幅 {o.width:.0f} px、1段 {d:.3f}、1目 {c:.3f}")
        STRICT = 1.0
        if s.colouring == "recipe":
            checks.append("読みの確かめ（白から2段先に赤があるか、相関）: この読み {:+.2f}、4段を3段と取り違えた読み {:+.2f}".format(*between(st, dan, cell, way, slide, turn)))
        eight, lo, hi = around(cell)
        flat = eight < 0.5 * (hi + math.pi)
        said = f"{dan / hi:.3f}〜{dan / lo:.3f}（平たい）" if flat else f"{dan / math.pi:.3f}（丸い）"
        print(f"| {s.title} | {st.width:.0f} | 幅の {st.rgb.shape[1] / ROWS:.1f} 倍 | {dan:.3f} | " + "・".join(f"{p[0]:.3f}" for p in part) + f" | {cell:.3f} | " + "・".join(f"{p[1]:.3f}" for p in part)
              + f" | {'右上がり' if way > 0 else '右下がり'} | {eight:.2f} | {dan / eight:.4f} | {said} | " + "／".join(loose) + f" | {slide:+.3f}・{turn:+.3f} |")
        rng = [dan / hi, dan / lo] if flat else [dan / math.pi]
        out[w] = dict(dan=dan, cell=cell, way=int(way), round=dan / eight, low=min(rng), high=max(rng), flat=bool(flat))
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    print("\n" + "\n".join(checks))
    with open(READ, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return out


def want() -> dict:
    if not os.path.exists(READ):
        photos()
    with open(READ, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------- the solves

def _solve(name: str) -> tuple:
    np.seterr(all="ignore")
    sh, unit, _, g = pk.load(name)
    m = ss.measured(sh, unit)
    return name, float(g["lam"]), one.ratio(sh), float(np.median(m["round"])), float(m["ws"].max()), float(np.median(m["ratio"]))


def solves(names: list[str]) -> None:
    ask = want()
    names = names or [n for n, _, g in base.every("silks_") if str(g["done"]) == "settled"]
    print("| 解 | λ（1段） / D | Σℓ ÷ L | 外周（D） | 1段 ÷ 外周 | 広い面の幅（D） | 1段 ÷ 幅 |\n|---|---|---|---|---|---|---|")
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_solve, names))
    for nm, lam, long, ring, wide, _ in got:
        print(f"| {nm} | {lam:g} | {long:.5f} | {ring:.2f} | {lam / ring:.4f} | {wide:.2f} | {lam / wide:.3f} |")
    print()
    for kind in sorted({n.split("_lam")[0] for n in names}):
        mine = sorted((lam / ring, lam) for n, lam, _, ring, _, _ in got if n.split("_lam")[0] == kind and n.split("_lam")[1].replace(".", "").isdigit())
        if len(mine) < 2:
            continue
        seen, lam = np.log([m[0] for m in mine]), np.log([m[1] for m in mine])
        for w, s in SHOTS.items():
            v = ask[w]
            at = [float(np.exp(np.interp(math.log(v[k]), seen, lam))) for k in ("low", "round", "high")]
            inside = np.exp(seen[0]) < v["low"] and v["high"] < np.exp(seen[-1])
            print(f"{kind}、{s.title}: 1段 ÷ 外周 {v['low']:.3f}〜{v['high']:.3f}（8 目からの上の端 {v['round']:.3f}）→ λ = {at[0]:.2f}〜{at[2]:.2f} D（{at[1]:.2f} D）" + ("" if inside else "　解けた範囲をはみ出す: 端の値"))


def picture(name: str, colouring: str, long: float = 60.0, way: float = 0.0) -> lk.Straight:
    """Drawn on its broad face (`way` deg from it) and straightened, the cut ends left out; `long` D of it."""
    sh, unit, yn, _ = pk.load(name)
    st = lk.straight(lk.drawn(sh, yn, colouring, pk.face(sh) + way, unit, sections=int(long * unit / sh.L) + 1), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 16:n - n // 16], st.width, st.spread)


def _drawn(job: tuple[str, float]) -> tuple:
    np.seterr(all="ignore")
    name, way = job
    sh, unit, _, g = pk.load(name)
    m = ss.measured(sh, unit)
    ring, lam, wide = float(np.median(m["round"])), float(g["lam"]), float(m["ws"].max())
    return lam, ring, lattice(picture(name, "recipe", 80.0, way), "recipe", near=(lam / wide, ring / 8.0 / wide * 0.8, 1, 0.0, 0.0))


def drawn(names: list[str]) -> None:
    """The recipe book's colouring drawn on both broad faces and read as its photo is, the peaks looked for near where the solve's own numbers put them: **how far off the reading by cells is**. A
    face that is not quite flat shows its cells narrower toward the edges, so eight of them come out less than the way round."""
    jobs = [(nm, d) for nm in names for d in (0.0, 180.0)]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_drawn, jobs))
    print("絵を写真と同じに読んだ値（レシピ本の配色、右が後に組んだ方）\n\n| 解・面 | 1段 ÷ 幅 | 1目 ÷ 幅 | 1段 ÷ 外周（8 目から） | 1段 ÷ 外周（解の数から） | 読みすぎ |\n|---|---|---|---|---|---|")
    for (nm, d), (lam, ring, (dan, cell, *_)) in zip(jobs, got):
        print(f"| {nm}、{'裏' if d else '表'} | {dan:.3f} | {cell:.3f} | {dan / (8.0 * cell):.4f} | {lam / ring:.4f} | {dan / (8.0 * cell) / (lam / ring):.2f} 倍 |")


def beside(names: list[str]) -> str:
    """Each photo over the solves in its colours, all at one width, as long as the photo."""
    strips = []
    for w, s in SHOTS.items():
        strips.append((s.title, photo(w).rgb))
        for nm in names:
            strips.append((f"{nm}", picture(nm, s.colouring, 100.0).rgb))
    return r124.stacked(strips, f"beside-{names[0].replace('/', '-')}.png", 9.0)


def app() -> str:
    """The recipe book's photo over the app's 3D, face and back, and its card, in the sample colouring; read as the photo is."""
    strips = [(SHOTS["r"].title, photo("r").rgb)]
    dan, cell, *_ = lattice(photo("r"), "recipe")
    print(f"写真: 1段 ÷ 幅 {dan:.3f}、1目 ÷ 幅 {cell:.3f}")
    for name, said in (("far", "アプリの 3D（正面）"), ("back", "アプリの 3D（裏）"), ("card", "アプリのカード")):
        a = lk.app_strip(f"ipad/{name}.png", 0.94)
        dan, cell, *_ = lattice(a, "recipe", near=(0.358, 0.236, 1, 0.0, 0.0))
        print(f"{said}: 1段 ÷ 幅 {dan:.3f}、1目 ÷ 幅 {cell:.3f}")
        strips.append((f"{said}　1段 ÷ 幅 {dan:.2f}", a.rgb))
    return r124.stacked(strips, "app-beside.png", 7.0)


def _seen(job: tuple[str, str, float, float]) -> np.ndarray:
    """One view of a solve, so many pixels a D whatever its width, a fixed length of it, on grey."""
    np.seterr(all="ignore")
    name, colouring, way, long = job
    sh, unit, yn, _ = pk.load(name)
    px, deg = 1224.0 / long, pk.face(sh) + way
    im = lk.drawn(sh, yn, colouring, deg, unit, px * lk.width_of(sh, deg) / unit, int(long * unit / sh.L) + 4)
    n = int(long * px)
    a = max(0, (im.shape[1] - n) // 2)
    return np.clip(im[:, a:a + n], 0, 255).astype(np.uint8)


def sheet(out: str, titles: list[str], names: list[str]) -> str:
    """The shapes to choose from, one block a solve, all to one scale: cut square to the axis at four places of a dan, and seen on the broad face and on the edge in the recipe book's colours;
    the recipe book's photo last. .build/task131/peek/OUT.png"""
    long = 30.0
    font, small = ImageFont.truetype(lk.d97.FONT, 26), ImageFont.truetype(lk.d97.FONT, 20)
    with ProcessPoolExecutor(4) as pool:
        views = list(pool.map(_seen, [(n, "recipe", w, long) for n in names for w in (0.0, 90.0)]))
    blocks = []
    for k, nm in enumerate(names):
        cut = Image.open(ss.cuts(f"_{out}-{k}", [nm])).crop((0, 28, 4 * 9 * 34, 28 + 9 * 34))
        side = [Image.fromarray(v) for v in views[2 * k:2 * k + 2]]
        w = max(cut.width, *(v.width for v in side))
        im = Image.new("RGB", (w, 40 + cut.height + sum(v.height + 30 for v in side) + 24), "white")
        d = ImageDraw.Draw(im)
        d.text((6, 4), titles[k], fill=(0, 0, 0), font=font)
        im.paste(cut, (0, 40))
        y = 40 + cut.height
        for v, said in zip(side, ("広い面から", "横（90° 回した側）から")):
            d.text((6, y + 3), said, fill=(0, 0, 0), font=small)
            im.paste(v, (0, y + 30))
            y += v.height + 30
        blocks.append(im)
    st = photo("r")
    n = int(st.rgb.shape[1] * 200 / ROWS)
    ph = Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).resize((n, 200), Image.Resampling.LANCZOS)
    w = max(b.width for b in blocks)
    all_ = Image.new("RGB", (w, sum(b.height for b in blocks) + 240), "white")
    y = 0
    for b in blocks:
        all_.paste(b, (0, y))
        y += b.height
    ImageDraw.Draw(all_).text((6, y + 4), "写真: レシピ本 p.22 の 21（筒をつぶして平らにしたもの）", fill=(0, 0, 0), font=font)
    all_.paste(ph.crop((0, 0, min(n, w), 200)), (0, y + 40))
    path = os.path.join(PEEK, f"{out}.png")
    all_.save(path)
    return path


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
    elif what == "sheet":
        k = (len(sys.argv) - 3) // 2
        print(sheet(sys.argv[2], sys.argv[3:3 + k], sys.argv[3 + k:]))
