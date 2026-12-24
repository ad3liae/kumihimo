"""Task 125: how flat 唐八つ組 is in the textbook p.61's right photo (「配色を変えてみると」, 600 dpi), where nothing shows an edge flat on, but a loop leans.

    .build/task075/venv/bin/python Scripts/task125/flat.py NAME      # the solve NAME laid over each stretch of the photo, leaned and thinned; .build/task125/peek/lean-NAME.png

**What a lean tells.** A length along the cord is the same however it leans; the width seen and where the middle 目 stand in it are not. So a stretch of the photo (`SPOTS`, its middle
line through points taken by eye, put right to the middle of the two edges) is laid straight with a dan `DAN` px long, and beside it the solve, drawn in that photo's colours from every lean
(-60 .. 60 deg from the broad face, front and back) with its thickness times `THIN` (the silks' middles alone are moved, the silks stay round), **its broad face made as wide, in dans, as
the photo is where it lies flat** (the two arms): what is left to choose is the thickness and the lean. Both are read as sky +1, sand -1, ground 0;
the score is the correlation of that map and of the cord against the ground together over four dans, the best over every shift along and a few px across. **The best score of each thickness, over the
leans**, says which thickness the photo has. A stretch that lies flat on says nothing of it, and is there as a check: it should ask for a lean near 0.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import splev, splprep
from scipy.ndimage import binary_closing, binary_fill_holes, binary_opening, gaussian_filter, map_coordinates

import base
import peek as pk

lk, one, fr = pk.lk, base.one, base.fr
PAGE = os.path.join(lk.PHOTOS, "t-001.jpg")
DAN, HALF = 32, 48                      # px: a dan along, and how far across to each side of the middle line
WINDOW = (84, 4 * DAN)                  # px: what is laid over the solve, the middle of a stretch
SPOTS = {"右へ出る腕（平らに寝た所）": [(2720, 4432), (2800, 4432), (2880, 4438), (2960, 4447), (3040, 4456), (3120, 4466)],
         "左上から来る腕（平らに寝た所）": [(2560, 4148), (2604, 4206), (2648, 4264), (2692, 4322), (2730, 4372)],
         "輪の左": [(2463, 4580), (2438, 4633), (2431, 4690), (2447, 4757), (2477, 4800)],
         "輪の下": [(2510, 4825), (2550, 4840), (2600, 4846), (2650, 4840), (2697, 4823)],
         "輪の右": [(2768, 4507), (2777, 4560), (2780, 4610), (2780, 4657), (2773, 4707), (2755, 4760)]}
THIN = (0.6, 0.75, 0.9, 1.0, 1.15, 1.3, 1.5)
LEANS = tuple(range(-60, 61, 10))


def maps(rgb: np.ndarray, ground: np.ndarray) -> np.ndarray:
    """(H, W, 2): sky +1 / sand -1 / ground 0, and cord +1 / ground -1, both softened by a px and a half."""
    q = rgb / np.maximum(rgb.mean(axis=-1, keepdims=True), 8.0)
    s = np.where(ground, 0.0, np.where(q[..., 2] > q[..., 0], 1.0, -1.0))
    return np.stack([gaussian_filter(s, 1.5), gaussian_filter(np.where(ground, -1.0, 1.0), 1.5)], axis=-1)


def is_cord(rgb: np.ndarray) -> np.ndarray:
    s = gaussian_filter(rgb, (1.5, 1.5, 0.0))
    on = np.pad(s.max(axis=-1) - s.min(axis=-1) > 26.0, 6)              # the paper and the cord's shadow are grey
    return binary_opening(binary_fill_holes(binary_closing(on, iterations=5))[6:-6, 6:-6], iterations=2)


def sampled(page: np.ndarray, line: np.ndarray) -> np.ndarray:
    """The page along a line (n, 2) of px a px apart, HALF to each side."""
    t = np.gradient(line, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    side = np.stack([-t[:, 1], t[:, 0]], axis=1)
    at = line[None] + np.arange(-HALF, HALF + 1)[:, None, None] * side[None]
    return np.stack([map_coordinates(page[..., c], [at[..., 1], at[..., 0]], order=1, mode="nearest") for c in range(3)], axis=-1)


def through(points: np.ndarray) -> np.ndarray:
    tck, _ = splprep(points.T, s=len(points) * 1.0, k=3)
    u = np.linspace(0.0, 1.0, 2000)
    p = np.stack(splev(u, tck), axis=1)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    v = np.arange(0.0, d[-1])
    return np.stack([np.interp(v, d, p[:, k]) for k in range(2)], axis=1)


def stretch(page: np.ndarray, points: list) -> tuple[np.ndarray, float, float]:
    """(the stretch laid straight, a dan DAN px long; px a dan; the width seen in dans)."""
    line = through(np.array(points, float))
    for _ in range(3):                                                  # to the middle of the two edges
        on = is_cord(sampled(page, line))
        on[:8], on[-8:] = False, False
        has = on.sum(axis=0) > 20
        top, bot = np.argmax(on, axis=0), on.shape[0] - 1 - np.argmax(on[::-1], axis=0)
        x = np.arange(len(line))
        off = np.polyval(np.polyfit(x[has], (0.5 * (top + bot) - HALF)[has], 3), x)
        t = np.gradient(line, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        line = through((line + off[:, None] * np.stack([-t[:, 1], t[:, 0]], axis=1))[::12])
    rgb = sampled(page, line)
    on = is_cord(rgb)
    wide = float(np.median(on.sum(axis=0)))
    m = maps(rgb, ~on)
    mid = m[HALF - 20:HALF + 21, :, 0]
    dan = lk.first_peak(lk.autocorr(mid, 100), 40) / 2.0                # the colours come back after two dans
    n, k = int(round(rgb.shape[1] * DAN / dan)), int(round(rgb.shape[0] * DAN / dan))
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((n, k), Image.Resampling.LANCZOS)
    return np.asarray(im).astype(float), dan, wide / dan


def thinned(sh: fr.Shape, deg: float, by: float, wide: float = 1.0) -> fr.Shape:
    """The silks' middles brought together along the line of sight onto the broad face (its short axis) by `by`, about the cord's middle, and across it by `wide`."""
    a = np.radians(deg)
    n = np.array([np.cos(a), np.sin(a)])
    q = sh.p[:, 1:] - sh.p[:, 1:].mean(axis=0)
    p = sh.p.copy()
    p[:, 1:] = wide * q + (by - wide) * (q @ n)[:, None] * n
    return fr.Shape(p, sh.off, sh.src, sh.psi, sh.L)


def model(job: tuple[str, float, float, float, float]) -> tuple[np.ndarray, np.ndarray]:
    """(the maps, the picture): the solve from its face `face` (0, 180) leaned by `lean`, thinned; a dan DAN px long."""
    name, face, lean, by, wide = job
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, deg = pk.unit_of(g), pk.broad(sh)
    sh = thinned(sh, deg, by, wide)
    seen = lk.width_of(sh, deg + face + lean) / unit                    # D
    px = DAN / float(g["lam"])
    im = lk.drawn(sh, pk.yarns(sh, g), "halves", deg + face + lean, unit, max(60.0, 3.0 * seen * px), 10)
    ground = np.abs(im - 255.0 * lk.d97.GROUND).max(axis=-1) <= 3.0
    rows = np.nonzero((~ground).any(axis=1))[0]
    mid, k = 0.5 * (rows[0] + rows[-1]), (rows[-1] - rows[0] + 1) / (seen * px)
    cols = np.arange(int(0.1 * im.shape[1] / k), int(0.9 * im.shape[1] / k)) * k
    r = np.arange(-60, 61) * k + mid
    rr, cc = np.meshgrid(r, cols, indexing="ij")
    ground_px = 255.0 * np.asarray(lk.d97.GROUND) * np.ones(3)
    pic = np.stack([map_coordinates(gaussian_filter(im[..., c], 0.4 * k), [rr, cc], order=1, cval=float(ground_px[c])) for c in range(3)], axis=-1)
    gr = map_coordinates(ground.astype(float), [rr, cc], order=1, cval=1.0) > 0.5
    return maps(pic, gr), pic


def window(m: np.ndarray) -> np.ndarray:
    """The middle WINDOW of a photo's maps, its mean taken off and its length 1, as one row."""
    y, x = (m.shape[0] - WINDOW[0]) // 2, (m.shape[1] - WINDOW[1]) // 2
    p = m[y:y + WINDOW[0], x:x + WINDOW[1]]
    p = p - p.mean(axis=(0, 1))
    return (p / np.sqrt((p * p).sum())).ravel()


def scored(job: tuple[tuple[str, float, float, float, float], np.ndarray]) -> tuple:
    """(the model's job, the best correlation with each photo row, where: (y, x) in the model's picture). The colours come back after two dans: that many shifts along, and 4 px across."""
    what, photos_ = job
    m, _ = model(what)
    rows, at = [], []
    for dy in range(-4, 5):
        y = (m.shape[0] - WINDOW[0]) // 2 + dy
        for x in range(0, 2 * DAN, 2):
            b = m[y:y + WINDOW[0], x:x + WINDOW[1]]
            b = b - b.mean(axis=(0, 1))
            rows.append((b / np.sqrt((b * b).sum())).ravel())
            at.append((y, x))
    c = photos_ @ np.stack(rows).T
    k = c.argmax(axis=1)
    return what, c[np.arange(len(c)), k], [at[i] for i in k]


def main(name: str) -> None:
    page = np.asarray(Image.open(PAGE).convert("RGB")).astype(float)
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    lam, unit, deg = float(g["lam"]), pk.unit_of(g), pk.broad(sh)
    got = {k: stretch(page, v) for k, v in SPOTS.items()}
    rows = np.stack([window(maps(q, ~is_cord(q))) for rgb, _, _ in got.values() for q in (rgb, rgb[::-1, ::-1])])      # as it lies, and turned half round in the page
    flat = float(np.mean([w for k, (_, _, w) in got.items() if "平ら" in k]))
    own = lk.width_of(sh, deg) / unit                                   # D; the silks' own thickness 1 / unit stays as it is
    wide = (flat * lam - 1.0 / unit) / (own - 1.0 / unit)
    size = {b: (lk.width_of(thinned(sh, deg, b, wide), deg) / unit, lk.width_of(thinned(sh, deg, b, wide), deg + 90.0) / unit) for b in THIN}
    print(f"{name}（λ {lam:g} D）: 写真の平らな所の幅 {flat:.2f} 段、解の広い面 {own / lam:.2f} 段 → 幅を {wide:.3f} 倍にそろえる。厚さの倍率ごとの 幅 ÷ 厚さ: " + "、".join(f"{b:g} → {w / t:.2f}" for b, (w, t) in size.items()))
    jobs = [((name, f, l, b, wide), rows) for b in THIN for f in (0.0, 180.0) for l in LEANS]
    with ProcessPoolExecutor(4) as pool:
        done = list(pool.map(scored, jobs, chunksize=4))
    print("\n| 写真の所 | 1段（px） | 見える幅（段） | いちばん合う傾き・倍率 | 重なり | " + " | ".join(f"{b:g}" for b in THIN) + " |\n|" + "---|" * (5 + len(THIN)))
    strips, total = [], np.zeros(len(THIN))
    for i, (k, (rgb, dan, wide)) in enumerate(got.items()):
        cells = [(c[2 * i + t], at[2 * i + t], job, bool(t)) for job, c, at in done for t in (0, 1)]
        by = [max((r for r in cells if r[2][3] == b), key=lambda r: r[0]) for b in THIN]
        top = max(by, key=lambda r: r[0])
        if "輪" in k:
            total += np.array([r[0] for r in by])
        print(f"| {k} | {dan:.1f} | {wide:.2f} | {top[2][2]:+.0f}°・{top[2][3]:g} 倍 | {top[0]:.3f} | " + " | ".join(f"{r[0]:.3f}（{r[2][2]:+.0f}°）" for r in by) + " |", flush=True)
        (y, x), q = top[1], rgb[::-1, ::-1] if top[3] else rgb
        y0, x0 = (q.shape[0] - WINDOW[0]) // 2, (q.shape[1] - WINDOW[1]) // 2
        strips.append((f"{k}: 写真（左）、解を {top[2][2]:+.0f}° 傾けて厚さ {top[2][3]:g} 倍（右）", q[y0:y0 + WINDOW[0], x0:x0 + WINDOW[1]], model(top[2])[1][y:y + WINDOW[0], x:x + WINDOW[1]]))
    best = int(np.argmax(total))
    print("\n輪の3か所の重なりの和: " + "、".join(f"{b:g} 倍 {v:.3f}" for b, v in zip(THIN, total)) + f" → いちばん合うのは {THIN[best]:g} 倍、幅 ÷ 厚さ {size[THIN[best]][0] / size[THIN[best]][1]:.2f}（解は {own / (lk.width_of(sh, deg + 90.0) / unit):.2f}）")
    font = ImageFont.truetype(lk.d97.FONT, 18)
    big = lambda q: Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).resize((q.shape[1] * 4, q.shape[0] * 4), Image.Resampling.BICUBIC)  # noqa: E731
    w, h = WINDOW[1] * 4, WINDOW[0] * 4
    out = Image.new("RGB", (2 * w + 8, len(strips) * (h + 30)), "white")
    for k, (t, a, b) in enumerate(strips):
        ImageDraw.Draw(out).text((6, k * (h + 30) + 4), t, fill=(0, 0, 0), font=font)
        out.paste(big(a), (0, k * (h + 30) + 28))
        out.paste(big(b), (w + 8, k * (h + 30) + 28))
    out.save(os.path.join(lk.PEEK, f"lean-{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1])
