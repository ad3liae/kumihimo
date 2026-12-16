"""Task 101: the two books' photos of 角八つ組 read, and the same reading for pictures of the solves.

    .build/task075/venv/bin/python Scripts/task101/photo.py            # the two photos
    .build/task075/venv/bin/python Scripts/task101/photo.py solves     # every solve by the same steps, seen from all round
    .build/task075/venv/bin/python Scripts/task101/photo.py known      # the steps on drawn stripes whose period and lean are known

**The photos** (outside git, taken out of the PDFs as they are by `pdfimages -j`): the recipe book p.5, 4 (PDF page 7, 1920 x 1836; the braid is 60 px wide), untwisted 組糸; the
textbook p.58's heading (4208 x 5414; the braid is 80 px), plied yarn.

**What both show.** One row of slanting 目 down the middle, two and two of two colours (the textbook: blue, green, yellow, yellow), one 目 a dan, and beside it a row of one
colour on either side: a corner of the square is seen nearly head on, and the corners to its two sides. Each corner's row is made by the four threads that go one
way round, one a dan, so **the middle row's colours come back after four dans**.

**Read** (Task 094's steps, with this braid's colours):
- straightened: at every column the braid's two edges, each fitted with a parabola; the rows between them resampled to ROWS across the width.
- `four dans / width`: the first high autocorrelation peak of the colour along the middle row.
- `lean`: the angle of the 目's edges from the braid's axis: how far along the colour's wave is moved from one line across the middle row to the next, a straight line through
  it (`shifts`). The sign: lying, rising to the right (／) is written +. No turn of the picture changes it, only a mirror.
- `row`: where across the width the middle row lies (0 the top), by its two colours.
"""
from __future__ import annotations

import importlib
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tubes as tu  # noqa: E402

kk, fa, fr = tu.kk, tu.fa, tu.fr
mp = kk.rv.ss.by_path("maru_photo094", "task094", "maru_photo.py")
ROWS = mp.ROWS
PHOTOS = os.path.join(tu.BUILD, "photo")
DEGS = np.arange(0.0, 360.0, 5.0)
DANS = 4                                # the middle row's colours come back


@dataclass(frozen=True)
class Shot:
    title: str
    file: str
    box: tuple[int, int, int, int]      # x0, x1, y0, y1


SHOTS = {"recipe": Shot("レシピ本 p.5", "r07-000.jpg", (790, 1915, 262, 372)), "textbook": Shot("教科書 p.58", "t-000.jpg", (30, 2640, 760, 960))}


def braid_mask(rgb: np.ndarray, which: str) -> np.ndarray:
    r, g, b = (rgb[..., k] for k in range(3))
    if which == "recipe":               # pink, salmon and white threads on grey concrete, its shadow below
        return (r - g > 14.0) | (rgb.mean(axis=-1) > 205.0)
    return (rgb.max(axis=-1) - rgb.min(axis=-1)) > 60.0                  # on white paper with a pale shadow


def colour(rgb: np.ndarray, which: str) -> np.ndarray:
    """The middle row's signal: how salmon (the recipe), how blue (the textbook), whatever the light."""
    s = (rgb[..., 0] - rgb[..., 2]) / np.maximum(rgb.mean(axis=-1), 8.0)
    return s if which == "recipe" else -s


@dataclass
class Straight:
    rgb: np.ndarray                     # (ROWS, X, 3)
    width: float                        # px
    spread: tuple[float, float]


def straight(which: str, margin: float = 0.0) -> Straight:
    """Task 094's `straight` with this task's mask. `margin`: so much of the width more on either side, for pictures."""
    s = SHOTS[which]
    x0, x1, y0, y1 = s.box
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB")).astype(float)[y0:y1, x0:x1]
    k = 3
    pad = np.pad(im, ((0, 0), (k, k), (0, 0)), mode="edge")
    on = braid_mask(np.mean([pad[:, i:i + im.shape[1]] for i in range(2 * k + 1)], axis=0), which)
    need = 8
    run = np.array([on[i:im.shape[0] - need + 1 + i] for i in range(need)]).all(axis=0)
    xs = np.arange(im.shape[1])
    top = np.argmax(run, axis=0).astype(float)
    bot = (run.shape[0] - 1 - np.argmax(run[::-1], axis=0) + need).astype(float)
    fits = []
    for e in (top, bot):
        keep = np.ones(len(xs), bool)
        for _ in range(8):
            r = e - np.polyval(np.polyfit(xs[keep], e[keep], 2), xs)
            keep = np.abs(r - np.median(r[keep])) < max(1.5, 2.5 * np.median(np.abs(r[keep] - np.median(r[keep]))) * 1.4826)
        fits.append(np.polyval(np.polyfit(xs[keep], e[keep], 2), xs))
    t, b = fits
    v = -margin + (np.arange(ROWS) + 0.5) / ROWS * (1.0 + 2.0 * margin)
    rows = t[None] + v[:, None] * (b - t)[None]
    lo = np.clip(np.floor(rows).astype(int), 0, im.shape[0] - 2)
    w = (rows - lo)[..., None]
    return Straight(im[lo, xs[None]] * (1 - w) + im[lo + 1, xs[None]] * w, float(np.median(b - t)), (float((b - t).min()), float((b - t).max())))


def period(profile: np.ndarray, least: float, most: float) -> float:
    """Task 094's `period`, but the first peak that is nearly (0.85) as high as the highest: the same stripes repeat as well after two periods as after one."""
    n = int(most) | 1
    slow = np.convolve(np.pad(profile, n // 2, mode="edge"), np.ones(n) / n, "valid")
    pr = profile - slow
    ac = np.correlate(pr, pr, "full")[len(pr) - 1:] / np.arange(len(pr), 0, -1)
    ks = [k for k in range(max(2, int(least)), min(int(most), len(ac) - 2)) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1] and ac[k] > 0.0]
    if not ks:
        return math.nan
    k = next(q for q in ks if ac[q] > 0.85 * max(ac[j] for j in ks))
    a, b, c = ac[k - 1], ac[k], ac[k + 1]
    return k + 0.5 * (a - c) / (a - 2 * b + c)


@dataclass
class Read:
    period: float                       # four dans / width
    lean: float                         # deg from the axis, + for ／
    row: tuple[float, float]            # the middle row's edges, shares of the width from the top
    strength: float                     # the wave's size at the row's middle over its size if every 目 were one flat colour


def read(rgb: np.ndarray, width: float, which: str) -> Read:
    s = colour(rgb, which)
    size = np.array([np.std(q) for q in s])
    k = np.ones(9) / 9
    size = np.convolve(np.pad(size, 4, mode="edge"), k, "valid")
    mid = slice(int(0.15 * ROWS), int(0.85 * ROWS))
    best = int(np.argmax(size[mid])) + mid.start
    half = 0.5 * size[best]
    a, b = best, best
    while a > 0 and size[a - 1] > half:
        a -= 1
    while b < ROWS - 1 and size[b + 1] > half:
        b += 1
    core = slice(a + (b - a) // 5, b - (b - a) // 5 + 1)                 # the row without its two ends, where the 目 are round
    per = period(s[core].mean(axis=0), 0.6 * width, 6.0 * width)
    if not math.isfinite(per) or core.stop - core.start < 3:                # a side with no such row in the middle
        return Read(math.nan, math.nan, (a / ROWS, (b + 1) / ROWS), 0.0)
    sh, amp = mp.shifts(s[core], per)
    y = np.arange(core.start, core.stop) / ROWS * width
    slope = np.polyfit(y, sh, 1, w=amp)[0]                                # px along (right) a px down
    return Read(per / width, math.degrees(math.atan2(1.0, -slope)) if slope < 0 else -math.degrees(math.atan2(1.0, slope)), (a / ROWS, (b + 1) / ROWS), float(amp[len(amp) // 2]))


# ------------------------------------------------------------------------------------ the solves, the same way

def threads_colours(which: str) -> np.ndarray:
    """(8, 3): every thread's colour as the photo has it, read off the photo: the row of one colour on the four that go anticlockwise (the 特徴), the two and two on the
    clockwise ones in the book's places. For the recipe that is the book's figure with 131 and 129 the other way about (the results)."""
    if which == "recipe":
        c = {"サーモン": (0.91, 0.55, 0.47), "白": (0.90, 0.91, 0.88), "桃": (0.94, 0.80, 0.82)}
        swap = {"サーモン": "桃", "桃": "サーモン", "白": "白"}
        return np.array([c[swap[n]] for n in kk.RECIPE_COLOURS])
    c = {"橙": (0.97, 0.49, 0.36), "青": (0.06, 0.49, 0.64), "緑": (0.59, 0.71, 0.36), "黄": (0.96, 0.83, 0.55)}
    return np.array([c[n] for n in kk.TEXTBOOK_COLOURS])


def shade():
    """Task 094's slanting light. Its modules look for earlier tasks' `tubes` and `photo` by those names, so this task's step aside while they load."""
    if "maru_report" not in sys.modules:
        here = os.path.dirname(os.path.abspath(__file__))
        mine = {nm: m for nm, m in sys.modules.items() if nm != "__main__" and os.path.dirname(os.path.abspath(getattr(m, "__file__", None) or "/")) == here}
        for nm in mine:
            del sys.modules[nm]
        path = list(sys.path)
        sys.path[:] = [os.path.join(fa._SCRIPTS, "task094")] + [q for q in path if os.path.abspath(q) != here]
        importlib.import_module("maru_report")
        sys.path[:] = path
        sys.modules.update(mine)
    return sys.modules["maru_report"].shade


def draw097():
    """Task 097's drawing (loaded after the light, which it asks for by name)."""
    shade()
    return kk.rv.ss.by_path("draw097", "task097", "draw.py")


class Cord:
    """`sections` dans of a solve: the silks followed, their threads' colours (a thread keeps its colour; the silk that begins as number p is the thread p)."""

    def __init__(self, sh: fr.Shape, yarn_of: np.ndarray, sections: int = 26) -> None:
        mid = np.concatenate([sh.followed(f, 1)[:-1] for f in range(sh.silks)]).mean(axis=0) * np.array([0.0, 1.0, 1.0])
        self.lines = [sh.followed(f, sections) - mid for f in range(sh.silks)]
        self.yarn_of, self.L, self.sections = np.asarray(yarn_of), sh.L, sections


def picture(c: Cord, colours: np.ndarray, deg: float, wide: int, light: bool = True, margin: float = 0.0) -> tuple[np.ndarray, float]:
    """(the braid between its edges, (ROWS, X, 3) 0-255, the start at the left, seen from deg; its width, silk thicknesses). Without `light` every silk is its flat colour."""
    d97 = draw097()
    q = [d97.seen(p, deg) for p in c.lines]
    x0, x1 = c.L, (c.sections - 1) * c.L
    rough = np.concatenate(q)
    cell = (np.ptp(rough[:, 1]) + 1.0) / (2 * wide)
    _, ys, h, g = fa.relief(d97._Uneven(q), 1, x0, x1, cell)
    pad = int(margin * 2 * wide) + 2 if margin else 0
    h, g = (np.pad(v, ((0, 0), (pad, pad)), constant_values=c0) for v, c0 in ((h, -np.inf), (g, -1)))
    none = g < 0
    lo = np.where(~none.all(axis=1), np.argmax(~none, axis=1), 0)
    hi = np.where(~none.all(axis=1), none.shape[1] - np.argmax(~none[:, ::-1], axis=1), 0)
    a, b = float(np.mean(lo)), float(np.mean(hi))
    if light:
        bright = shade()(h[:, ::-1], none[:, ::-1], cell)[:, ::-1]
    else:
        bright = np.ones_like(h)
    rgb = np.where(none[..., None], d97.GROUND, colours[c.yarn_of[np.maximum(g, 0)]] * bright[..., None]) * 255.0
    rows = b + margin * (b - a) - (np.arange(ROWS) + 0.5) / ROWS * (1.0 + 2.0 * margin) * (b - a) - 0.5               # from the top down
    i = np.clip(np.floor(rows).astype(int), 0, rgb.shape[1] - 2)
    w = (rows - i)[:, None, None]
    out = rgb.transpose(1, 0, 2)
    return out[i] * (1 - w) + out[i + 1] * w, (b - a) * cell


def solve_read(c: Cord, which: str, deg: float, wide: int = 120, light: bool = True) -> tuple[Read, float]:
    """Read as the photo is, the picture's columns made as wide as its rows are."""
    rgb, width = picture(c, as_shot(which), deg, wide, light)
    px = rgb.shape[1] / ((c.sections - 2) * c.L) * width                    # the braid's width in columns
    return read(rgb, px, which), width


def known() -> None:
    """Stripes two and two, leaning, in a row between two plain ones."""
    for lean, per in ((40.0, 1.9), (-55.0, 1.9), (70.0, 2.6)):
        width, n = 120.0, 2400
        y = (np.arange(ROWS) + 0.5) / ROWS * width
        x = np.arange(n)
        phase = ((x[None] + y[:, None] / math.tan(math.radians(lean))) / (per * width)) % 1.0
        rgb = np.where((phase < 0.5)[..., None], np.array([230.0, 140.0, 120.0]), np.array([230.0, 232.0, 224.0]))
        rgb[(y < 0.3 * width) | (y > 0.7 * width)] = (240.0, 204.0, 209.0)
        r = read(rgb, width, "recipe")
        print(f"傾き {lean:+.0f}°・周期 {per} の縞: 傾き {r.lean:+.1f}°、周期 ÷ 幅 {r.period:.3f}、列 {r.row[0]:.2f}〜{r.row[1]:.2f}")


def main() -> None:
    print("| 写真 | 紐の幅（px） | 4 段 ÷ 幅 | 1 段 ÷ 幅 | 目の傾き（軸から、横に置いて ／ が正） | 真ん中の列の場所（上から） |\n|---|---|---|---|---|---|")
    for which, s in SHOTS.items():
        st = straight(which)
        r = read(st.rgb, st.width, which)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.1f}〜{st.spread[1]:.1f}） | {r.period:.3f} | {r.period / DANS:.3f} | {r.lean:+.1f}° | {r.row[0]:.2f}〜{r.row[1]:.2f} |")
        n = st.rgb.shape[1] // 3                                         # thirds of the photo, for how far a reading is to be trusted
        part = [read(st.rgb[:, k * n:(k + 1) * n], st.width, which) for k in range(3)]
        print("|   3 つに分けて | | " + "・".join(f"{p.period:.3f}" for p in part) + " | | " + "・".join(f"{p.lean:+.1f}°" for p in part) + " | |")
        os.makedirs(os.path.join(tu.BUILD, "peek"), exist_ok=True)
        Image.fromarray(st.rgb.astype(np.uint8)).save(os.path.join(tu.BUILD, "peek", f"_straight-{which}.png"))


def as_shot(which: str) -> np.ndarray:
    """The threads' colours that give the photo's picture: p.5's is `threads_colours`; p.58's has the orange on the clockwise four and the four colours on the 特徴's."""
    if which == "recipe":
        return threads_colours(which)
    col = threads_colours(which)                                          # 橙 青 緑 橙 橙 黄 黄 橙
    out = np.repeat(col[:1], 8, axis=0)
    for p, q in zip((4, 5, 8, 1), (2, 3, 6, 7)):
        out[p - 1] = col[q - 1]
    return out


def best_view(c: Cord, which: str, want: Read) -> float:
    """The side (deg) from which the middle row lies across the width as in the photo: the corners nearest the photo's (two opposite corners show it)."""
    off = []
    for d in DEGS:
        r, _ = solve_read(c, which, d, 60, light=False)
        off.append(abs(r.row[0] - want.row[0]) + abs(r.row[1] - want.row[1]) + (10.0 if not r.lean * want.lean > 0 else 0.0))
    return float(DEGS[int(np.argmin(off))])


def _one(nm: str) -> tuple[str, dict]:
    import silks as sk
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(tu.RUNS, nm + ".npz"))
    unit = float(g["unit"])
    c = Cord(sh, g["yarn_of"])
    out = {"lam": g["lam"], "way": g["way"], "turn": g["turn"]}
    for which in SHOTS:
        st = straight(which)
        want = read(st.rgb, st.width, which)
        deg = best_view(Cord(sh, g["yarn_of"], 10), which, want)
        r, w = solve_read(c, which, deg)
        out[which] = dict(deg=deg, read=r.period, true=4 * sh.L / w, lean=r.lean, row=r.row, width=w / unit)
    w = [picture(c, threads_colours("recipe"), d, 60, light=False)[1] for d in np.arange(0.0, 180.0, 10.0)]
    out["all"] = (4 * sh.L / max(w), 4 * sh.L / min(w))
    return nm, out


def solves() -> None:
    import silks as sk
    from concurrent.futures import ProcessPoolExecutor
    want = {}
    for which, s in SHOTS.items():
        st = straight(which)
        want[which] = read(st.rgb, st.width, which)
        print(f"{s.title}: 4 段 ÷ 幅 {want[which].period:.3f}、傾き {want[which].lean:+.1f}°、列 {want[which].row[0]:.2f}〜{want[which].row[1]:.2f}")
    names = [nm for nm, _, g in sk.solves() if g["done"] == "settled"]
    with ProcessPoolExecutor(6) as pool:
        got = [v for _, v in pool.map(_one, names)]
    print("\n| λ / D | 敷き方 | " + " | ".join(f"{s.title} の向きで: 見る向き・幅（D）・4 λ ÷ 幅（写真と同じ読み）・目の傾き・列の場所" for s in SHOTS.values()) + " | 全部の向き: 4 λ ÷ 幅 |\n|---|---|---|---|---|")
    for v in got:
        cell = [f"{v[w]['deg']:.0f}°・{v[w]['width']:.2f}・{v[w]['true']:.3f}（{v[w]['read']:.3f}）・{v[w]['lean']:+.1f}°・{v[w]['row'][0]:.2f}〜{v[w]['row'][1]:.2f}" for w in SHOTS]
        print(f"| {v['lam']:g} | {dict(own='ねじる', least='ねじらない')[v['way']]} | " + " | ".join(cell) + f" | {v['all'][0]:.3f}〜{v['all'][1]:.3f} |")
    print()
    for way in sk.WAYS:
        rows = sorted((v for v in got if v["way"] == way), key=lambda v: v["lam"])
        for which, s in SHOTS.items():
            lam, seen = np.array([v["lam"] for v in rows]), np.array([v[which]["true"] for v in rows])
            p, inside = want[which].period, seen.min() <= want[which].period <= seen.max()
            at = float(np.interp(p, seen, lam))
            print(f"{dict(own='ねじる', least='ねじらない')[way]}、{s.title}: 4 λ ÷ 幅 {p:.3f} になる λ = {at:.3f} D" + ("（解けた λ の間）" if inside else "（解けた範囲の外、端の値）")
                  + f"、そこの目の傾き {np.interp(at, lam, np.abs([v[which]['lean'] for v in rows])):.1f}°（写真 {abs(want[which].lean):.1f}°）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    {"": main, "solves": solves, "known": known}[what]()
