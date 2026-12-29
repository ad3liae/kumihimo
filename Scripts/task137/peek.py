"""Task 137: solves of 十六金剛返し組 drawn, and laid under the recipe book's photo (p.20, 17). .build/task137/peek/

    .build/task075/venv/bin/python Scripts/task137/peek.py sides NAME               # one solve from eight sides, the recipe book's colours
    .build/task075/venv/bin/python Scripts/task137/peek.py beside NAME ... [figure]   # the photo over every one of them, each turned to the side that is most like it; `figure`: the textbook's heading of p.46, in its colours
    .build/task075/venv/bin/python Scripts/task137/peek.py close NAME ... [turned]   # two turns enlarged, the photo's and every solve's: whose order of hands is it? `turned`: the photo the other way up
    .build/task075/venv/bin/python Scripts/task137/peek.py app                        # the photo over the app's 3D and card (`shoot137.sh`'s shots)

天 to the right in all (the photo is turned half round for it, as Task 129's: its S has the colours in the same order as the page's 15). The four colours fill half the circle, so eight sides over
half a turn show all there is; `best_side` lays the picture along the photo, side by side, and takes the side and the place where the colours agree best (over a round, nothing stretched).
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base
import look as lk                       # Task 123's drawing

one, fr, hd, gl = base.one, base.fr, base.hd, base.gl
AS = {"132 桃": (0.93, 0.62, 0.78), "120 黄緑": (0.77, 0.87, 0.48), "158 水色": (0.55, 0.80, 0.90), "172 金": (0.74, 0.60, 0.30)}      # Task 129's, as the photo shows them
AS |= {"灰緑": (0.89, 0.86, 0.82), "茶": (0.86, 0.74, 0.65), "桃": (0.89, 0.56, 0.57), "水色": (0.55, 0.79, 0.89)}
lk.COLOURINGS["figure"] = tuple(AS[hd.FIGURE[y]] for y in range(hd.YARNS))
PHOTOS = {"recipe": ("_photo17.png", "レシピ本 p.20 の 17（右が天）"), "figure": ("_photo46.png", "教科書 p.46 の頭（右が天）")}
lk.COLOURINGS["recipe"] = tuple(AS[hd.RECIPE_COLOURS[y]] for y in range(hd.YARNS))
lk.PEEK = os.path.join(base.HOME, "peek")
# the photo's cord: 金 is the stitch in the middle of its turns, 水色 and 桃 the long and the short one beside it. The same colours round the stand, begun two pairs on (the recipe book's order of
# hands, whose middle stitch is of the pair 5・6) or three (the textbook's, 1・2)
for _book, _by in (("recipe", 4), ("textbook", 6)):
    lk.COLOURINGS["photo-" + _book] = tuple(lk.COLOURINGS["recipe"][(y + _by) % hd.YARNS] for y in range(hd.YARNS))
# the other way up: 天 to the left in the photo, which its colours allow only if they stood round the disk the other way (`close ... turned`)
for _book, _at in (("recipe", 0), ("textbook", 3)):
    lk.COLOURINGS["turned-" + _book] = tuple(lk.COLOURINGS["recipe"][2 * ((_at - y // 2) % 4)] for y in range(hd.YARNS))
if not hasattr(lk, "_plain137"):
    lk._plain137 = lk.lines_of
    lk.lines_of = lambda sh, sections: [sh.followed(f, sections) for f in range(sh.silks)]         # the mirror's own line and the axis stay where they are
R = lk.ROWS
FONT = ImageFont.truetype(lk.d97.FONT, 20)


def load(name: str) -> tuple[fr.Shape, dict]:
    return fr.load(os.path.join(one.RUNS, name + ".npz"))


def centred(sh: fr.Shape) -> fr.Shape:
    """The middle of the section across the mirror's line put on the axis; the mirror itself fixes the other direction."""
    p = sh.p.copy()
    p[:, 1] -= 0.5 * (p[:, 1].min() + p[:, 1].max())
    return fr.Shape(p, sh.off, sh.src, sh.psi, sh.L)


def strip(name: str, deg: float, colouring: str = "recipe", rounds: float = 1.5) -> lk.Straight:
    sh, g = load(name)
    unit = float(g["unit"])
    yn = np.asarray(g["yarn_of"]).astype(int)
    st = lk.straight(lk.drawn(centred(sh), yn, colouring, deg, unit, 150.0, max(4, int(2 * rounds))), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 20:n - n // 20], st.width, st.spread)


def _strip(job: tuple) -> np.ndarray:
    np.seterr(all="ignore")
    return strip(*job).rgb


def photo(colouring: str = "recipe") -> np.ndarray:
    """(ROWS, X, 3), 天 to the right (`read_photos.py` lays it straight)."""
    return np.asarray(Image.open(os.path.join(lk.PEEK, PHOTOS[colouring][0])).convert("RGB")).astype(float)


def tint(rgb: np.ndarray) -> np.ndarray:
    from scipy.ndimage import gaussian_filter
    q = gaussian_filter(rgb, (4.0, 4.0, 0.0))
    q = q / np.maximum(q.sum(axis=-1, keepdims=True), 1.0) - 1.0 / 3.0
    return q / np.sqrt((q ** 2).sum(axis=-1).mean())


def alike(ph: np.ndarray, im: np.ndarray, over: float = 6.0) -> tuple[float, int, int]:
    """(correlation of the colours, where in the photo, where in the picture): the middle 0.7 of the width, `over` widths long."""
    rows = slice(int(0.15 * R), int(0.85 * R))
    from scipy.signal import fftconvolve
    a, b = tint(ph)[rows][:, ::4], tint(im)[rows][:, ::4]
    n = int(over * R / 4)
    best = (-1.0, 0, 0)
    for i in range(0, a.shape[1] - n, max(1, n // 4)):
        p = a[:, i:i + n]
        v = sum(fftconvolve(b[..., c], p[::-1, ::-1, c], mode="valid")[0] for c in range(3)) / (p.shape[0] * n)
        j = int(np.argmax(v))
        if v[j] > best[0]:
            best = (float(v[j]), 4 * i, 4 * j)
    return best


def stacked(strips: list[tuple[str, np.ndarray]], name: str, wide: float) -> str:
    w = int(wide * R)
    out = Image.new("RGB", (w, len(strips) * (R + 34)), "white")
    for k, (title, rgb) in enumerate(strips):
        ImageDraw.Draw(out).text((6, k * (R + 34) + 4), title, fill=(0, 0, 0), font=FONT)
        out.paste(Image.fromarray(np.clip(rgb[:, :w], 0, 255).astype(np.uint8)), (0, k * (R + 34) + 28))
    path = os.path.join(lk.PEEK, name)
    out.save(path)
    return path


def sides(name: str) -> str:
    degs = [22.5 * k for k in range(8)]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_strip, [(name, d) for d in degs]))
    return stacked([(f"{name}, {d:g} deg", g) for d, g in zip(degs, got)], f"sides-{name}.png", 13.0)


def beside(names: list[str], colouring: str = "recipe") -> str:
    ph = photo(colouring)
    degs = [22.5 * k for k in range(16)]
    strips = []
    with ProcessPoolExecutor(6) as pool:
        for nm in names:
            got = list(pool.map(_strip, [(nm, d, colouring) for d in degs]))
            fits = list(pool.map(alike, [ph] * len(got), got))
            k = max(range(len(got)), key=lambda q: fits[q][0])
            near = [degs[k] + d for d in (-15.0, -7.5, 7.5, 15.0)]      # then finer about the best
            more = list(pool.map(_strip, [(nm, d, colouring) for d in near]))
            at, got = [*degs, *near], got + more
            fits += list(pool.map(alike, [ph] * 4, more))
            k = max(range(len(got)), key=lambda q: fits[q][0])
            v, i, j = fits[k]
            shift = j - i                                               # the picture's column under the photo's first
            im = got[k][:, max(0, shift):]
            pad = np.full((R, max(0, -shift), 3), 255.0)
            strips += [(PHOTOS[colouring][1], ph), (f"{nm}、{at[k] % 360:g}°の側、色の合い方 {v:.2f}", np.concatenate([pad, im], axis=1))]
            print(f"{nm}: いちばん似た側 {at[k] % 360:g}°、色の合い方 {v:.3f}（側ごとの最大の幅 {min(f[0] for f in fits):.3f}〜{v:.3f}）", flush=True)
    return stacked(strips, f"beside-{colouring}-" + "-".join(n.replace("silks_", "") for n in names)[:80] + ".png", 14.0)


def _turn(job: tuple) -> list[tuple[float, int]]:
    """For each window of the photo, the best correlation anywhere along this one side of the picture, and where."""
    from scipy.signal import fftconvolve
    np.seterr(all="ignore")
    nm, deg, colouring, ats, half = job
    rows = slice(int(0.12 * R), int(0.88 * R))
    ph = photo("recipe" if colouring.startswith(("photo", "turned")) else colouring)
    a, b = tint(ph[::-1, ::-1] if colouring.startswith("turned") else ph)[rows][:, ::2], tint(strip(nm, deg, colouring).rgb)[rows][:, ::2]
    out = []
    for t in ats:
        i, j = max(0, int((t - half) * R / 2)), min(a.shape[1], int((t + half) * R / 2))
        q = a[:, i:j]
        q = q / np.sqrt((q ** 2).sum(axis=-1).mean())
        v = sum(fftconvolve(b[..., c], q[::-1, ::-1, c], mode="valid")[0] for c in range(3)) / (q.shape[0] * q.shape[1])
        out.append((float(v.max()), int(v.argmax()) * 2 + int(half * R)))
    return out


def close(names: list[str], turned: bool = False, half: float = 1.25) -> str:
    """Two of the recipe photo's turns enlarged, and under each the like turn of every solve from the side where the colours lie as in the photo."""
    import read_photos as rp
    ph = photo()[::-1, ::-1] if turned else photo()
    ats = rp.read(ph)["turns"][1:3]
    degs, big = [22.5 * k for k in range(16)], 3
    w = int(2 * half * R)
    out = Image.new("RGB", (2 * w * big + 20, (len(names) + 1) * (R * big + 34)), "white")

    def put(rgb: np.ndarray, col: int, row: int, title: str) -> None:
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((rgb.shape[1] * big, R * big), 3)
        out.paste(im, (col * (w * big + 20), row * (R * big + 34) + 30))
        ImageDraw.Draw(out).text((col * (w * big + 20) + 6, row * (R * big + 34) + 4), title, fill=(0, 0, 0), font=FONT)
    for k, t in enumerate(ats):
        put(ph[:, int((t - half) * R):int((t - half) * R) + w], k, 0, f"レシピ本 p.20 の 17（右が{'地と見たとき' if turned else '天'}）、返し目 {k + 1}")
    with ProcessPoolExecutor(6) as pool:
        for row, nm in enumerate(names, 1):
            col = ("turned-" if turned else "photo-") + ("textbook" if "textbook" in nm else "recipe")
            got = list(pool.map(_turn, [(nm, d, col, ats, half) for d in degs]))
            for k in range(2):
                v, d = max((g[k][0], d) for g, d in zip(got, degs))
                at = got[degs.index(d)][k][1]
                put(strip(nm, d, col).rgb[:, max(0, at - w // 2):][:, :w], k, row, f"{'教科書の順' if 'textbook' in nm else 'レシピ本の順'}で解いた形（{d:g}°の側、色の合い方 {v:.2f}）")
                print(f"{nm} 返し目 {k + 1}: {d:g}°、色の合い方 {v:.3f}")
    path = os.path.join(lk.PEEK, "turns-turned.png" if turned else "turns.png")
    out.save(path)
    return path


def app() -> str:
    """The app's 3D in the photo's colouring, from the side most like it, laid where it agrees best; then in the sample colouring, and the card."""
    lk.APP = os.path.join(base.HOME, "shots")
    ph = photo()
    shots = [(float(f[6:-4]), lk.app_strip(f, 0.94).rgb) for f in sorted(os.listdir(lk.APP)) if f.startswith("photo-")]
    got = [(alike(ph, im, 4.0), d, im) for d, im in shots]
    (v, i, j), d, im = max(got, key=lambda g: g[0][0])
    pad = np.full((R, max(0, i - j), 3), 255.0)
    strips = [(PHOTOS["recipe"][1], ph), (f"アプリの 3D、写真に合わせた配色（{d:g}° 回した所、色の合い方 {v:.2f}）", np.concatenate([pad, im[:, max(0, j - i):]], axis=1)),
              ("アプリの 3D、見本配色（初めの向き）", lk.app_strip("book.png", 0.94).rgb), ("アプリのカード（見本配色）", lk.app_strip("card.png", 0.94).rgb)]
    print("、".join(f"{q:g}° {g[0]:.2f}" for g, q, _ in got))
    return stacked(strips, "app-beside.png", 14.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "app":
        print(app())
        raise SystemExit
    if sys.argv[1] == "close":
        print(close([a for a in sys.argv[2:] if a != "turned"], "turned" in sys.argv))
        raise SystemExit
    print(sides(sys.argv[2]) if sys.argv[1] == "sides" else beside([a for a in sys.argv[2:] if a not in PHOTOS], next((a for a in sys.argv[2:] if a in PHOTOS), "recipe")))
