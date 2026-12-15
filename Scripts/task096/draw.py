"""Task 096's pictures: 目 enlarged, and 八つ金剛 beside its photo, all in Task 093's slanting light.

    .build/task075/venv/bin/python Scripts/task096/draw.py yatsu [twisted]   # compare-photo-yatsu-least.png, or compare-photo-yatsu.png
    .build/task075/venv/bin/python Scripts/task096/draw.py eyes [twisted]    # eyes-zoom-maru.png, and eyes-zoom-yatsu-least.png or eyes-zoom-yatsu.png

Every silk is a string of balls of its solved thickness on its solved line, in its yarn's one colour (checked: a silk that goes
on as another across the section's end goes on in that one's colour). The photo's light comes from the left of S, from above on a
(turned half round, as the solves lie): the solves are lit from the same side.

八つ金剛 is drawn with its bundles laid with the least turn, the standard since 2026-12-15; `twisted`: as Task 096's first results had them.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eyes as ey  # noqa: E402

bu, fa, fr, sp = ey.bu, ey.fa, ey.fr, ey.sp
sys.path.insert(5, os.path.join(fa._SCRIPTS, "task094"))
import maru_report as mr  # noqa: E402   (its `shade`, COLOUR and 丸源氏's colours)

sys.path.insert(6, os.path.join(fa._SCRIPTS, "task086"))
import photo_period as pp  # noqa: E402

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
RUNS = {"maru": [(10, "maru2.4_n10"), (19, "maru2.4_n19"), (37, "maru2.4_n37")], "yatsu": [(10, "yatsu2.75_n10_least"), (19, "yatsu2.75_n19_least"), (37, "yatsu2.75_n37_least")]}
TWISTED = [(10, "yatsu2.75_n10"), (19, "yatsu2.75_n19"), (37, "yatsu2.75_n37"), (37, "yatsu2.75_n37_least")]


def font(size: int):
    return ImageFont.truetype(FONT, size) if os.path.exists(FONT) else ImageFont.load_default()


def colours(kind: str, n: int) -> np.ndarray:
    """Every yarn's colour, 0-1: 八つ金剛 p.54's in the photo's own colours; 丸源氏 photo a's, the yarn that begins the section at a
    place being the one set there (Task 094's `Piece.colours`)."""
    if kind == "yatsu":
        return np.asarray(pp.palette().colours, dtype=float)
    import maru as ma
    _, p, _, _ = ma.cases([f"maru2.4_n{n}"])[0]
    return np.array([mr.COLOUR[mr.mg.SCHEMES["a"][int(p.place_of[y])]] for y in range(mr.mg.YARNS)])


def one_colour(kind: str, sh: fr.Shape, yarn_of: np.ndarray, cols: np.ndarray) -> None:
    """Before drawing. A silk is drawn along its own unbroken line (`shapes.lines` raises at a gap) in its yarn's one colour. 八つ金剛's
    colours repeat with the section, so there the colour must also go on across its end; 丸源氏's yarns change places every dan."""
    if len(yarn_of) != sh.silks or len(cols) != yarn_of.max() + 1 or not (0.1 < cols.max() <= 1.0):
        raise RuntimeError("colours missing")
    if kind == "yatsu" and np.abs(cols[yarn_of] - cols[yarn_of[sh.src]]).max() > 1e-9:
        raise RuntimeError("silks change colour across the section's end")


def view(kind: str, sh: fr.Shape, yarn_of: np.ndarray, deg: float, sections: int, px: float, from_above: bool = True) -> tuple[Image.Image, float]:
    """(`sections` sections lying, the start at the left, seen from `deg`, the braid px wide and lit aslant; its width, d_f)."""
    cols = colours(kind, len(yarn_of) // (int(yarn_of.max()) + 1))
    one_colour(kind, sh, yarn_of, cols)
    q = ey.seen(sp.lines(sh, sections + 2, 0.2), deg)
    wide = ey.outline(q, sh.L, sections)
    cell = wide / px
    _, _, h, g = fa.relief(q, 1, sh.L, (sections + 1) * sh.L, cell)
    h, g = h[:, ::-1], g[:, ::-1]
    none = g < 0
    bright = mr.shade(h, none, cell) if from_above else mr.shade(h[:, ::-1], none[:, ::-1], cell)[:, ::-1]
    rgb = np.where(none[..., None], mr.GROUND, cols[yarn_of[np.maximum(g, 0)]] * bright[..., None])
    return Image.fromarray((255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2)), wide


def beside(panels: list[tuple[str, Image.Image]], name: str, gap: int = 16, head: int = 34, across: bool = True) -> str:
    f = font(18)
    wide = [max(im.width, int(f.getlength(t)) + 8) for t, im in panels]
    if across:
        out = Image.new("RGB", (sum(wide) + gap * (len(panels) - 1), max(im.height for _, im in panels) + head), "white")
    else:
        out = Image.new("RGB", (max(wide), sum(im.height + head for _, im in panels) + gap * (len(panels) - 1)), "white")
    d, at = ImageDraw.Draw(out), 0
    for (t, im), v in zip(panels, wide):
        x, y = (at, 0) if across else (0, at)
        d.text((x + 4, y + 6), t, fill="black", font=f)
        out.paste(im, (x, y + head))
        at += v + gap if across else im.height + head + gap
    os.makedirs(ey.PEEK, exist_ok=True)
    path = os.path.join(ey.PEEK, name)
    out.save(path)
    return path


def loaded(kind: str, runs: list | None = None):
    for n, nm in runs or RUNS[kind]:
        path = os.path.join(fa.BUILD, "runs", nm + ".npz")
        if os.path.exists(path):
            sh, g = fr.load(path)
            yield n, nm, sh, g


def yatsu_beside(height: int = 900, runs: list | None = None, name: str = "compare-photo-yatsu-least.png") -> str:
    image = Image.open(pp.PHOTO).convert("RGB")
    r = pp.photographs()["S"][0]
    _, left, right = next(b for b in pp.mp.BRAIDS if b[0] == "S")
    rows, _, _ = pp.mp.body(pp.mp.braidness(image), left, right)
    top = rows[0] + max(0, (rows[-1] - rows[0] - height) // 2)
    panels = [(f"写真 S（p.8）　帯 {r.band:+.0f}°、周期 ÷ 幅 {r.ratio:.2f}", image.crop((left, top, right, top + height)))]
    for n, nm, sh, g in loaded("yatsu", runs):
        im, _ = view("yatsu", sh, g["yarn_of"], 30.0, int(math.ceil(height / r.width * 4.5 * bu.outer(n) / sh.L)), r.width, from_above=False)
        im = im.transpose(Image.Transpose.ROTATE_270).crop((0, 0, im.height, height))
        panels.append((f"N = {n}、{g['lam']:g} D" + ("、ねじらず" if "least" in nm else "") + ("" if g["done"] == "settled" else f"（{g['done']}）"), im))
    return beside(panels, name)


def typical(sh: fr.Shape, yarn_of: np.ndarray, sections: int, up: bool | None) -> ey.Found:
    """The 目 whose narrowing, length and width are nearest this solve's medians, of those that lean `up` (丸源氏's V has both)."""
    found = ey.eyes_of(sh, yarn_of, sections)
    if up is not None:
        found = [f for f in found if (f.nar.lean > 0) == up]
    end = sections * sh.L / ey.outline(ey.seen(sp.lines(sh, sections + 2, 0.2), 0.0), sh.L, sections)
    found = [f for f in found if 0.75 < (f.at[0] + 0.5 * f.mask.shape[0]) * ey.CELL < end - 0.75] or found      # room round it in the picture
    v = np.array([[f.nar.ends, f.nar.length, f.nar.width, f.nar.first] for f in found])
    return found[int(np.argmin((((v - np.median(v, axis=0)) / (v.std(axis=0) + 1e-9)) ** 2).sum(axis=1)))]


def eyes_zoom(kind: str, runs: list | None = None, name: str = "", px: float = 620.0) -> str:
    """One 目 of the photo and the typical one of every solve, the braids equally wide, the measured regions' edges drawn."""
    key, eye = ("S", "黄1") if kind == "yatsu" else ("a", "白 上1")
    crop, wide = ey.photo_crop(key)
    k = px / wide
    crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.LANCZOS)
    poly = [(x * k, y * k) for x, y in ey.TRACED[key]["eyes"][eye]]
    if kind == "maru":                                  # the start at the left, as the solves
        crop = crop.transpose(Image.Transpose.ROTATE_180)
        poly = [(crop.width - x, crop.height - y) for x, y in poly]
    nar = dict(ey.photo_eyes(key))[eye]
    box = (round(px * 0.9), round(px * 1.25)) if kind == "yatsu" else (round(px * 1.15), round(px * 0.8))

    def cut(im: Image.Image, line: list[tuple[float, float]]) -> Image.Image:
        ImageDraw.Draw(im).line(line + line[:1], fill=(0, 230, 60), width=3)
        cx, cy = (0.5 * (min(p[i] for p in line) + max(p[i] for p in line)) for i in (0, 1))
        x0, y0 = round(cx - box[0] / 2), round(cy - box[1] / 2)
        out = Image.new("RGB", box, "white")
        out.paste(im, (-x0, -y0))
        return out

    said = lambda n: f"両端 ÷ 真ん中 {n.ends:.2f}"  # noqa: E731
    panels = [(f"写真　{said(nar)}", cut(crop, poly))]
    for n, nm, sh, g in loaded(kind, runs):
        f = typical(sh, g["yarn_of"], 3 if kind == "yatsu" else 6, up=True if kind == "maru" else None)
        im, _ = view(kind, sh, g["yarn_of"], f.deg, 3 if kind == "yatsu" else 6, px, from_above=kind == "maru")
        # the region's edge in this picture's px: the mask's rows run along the braid from the section's start, its columns upward
        edge = outline_of(f, px)
        line = [(x, im.height - y) for x, y in edge]
        if kind == "yatsu":                             # standing: ROTATE_270 puts (x, y) at (height - y, x)
            im, line = im.transpose(Image.Transpose.ROTATE_270), [(im.height - y, x) for x, y in line]
        panels.append((f"N = {n}" + ("、ねじらず" if "least" in nm else "") + f"　{said(f.nar)}", cut(im, line)))
    return beside(panels, name or f"eyes-zoom-{kind}.png")


def outline_of(f: ey.Found, px: float) -> list[tuple[float, float]]:
    """The region's edge, in px of a picture with the braid px wide: (along from the section's start, up from the outline's bottom)."""
    import contourpy
    m = np.pad(f.mask.astype(float), 1)
    lines = contourpy.contour_generator(z=m.T).lines(0.5)
    c = max(lines, key=len) - 1.0
    k = px * ey.CELL
    return [((x + f.at[0]) * k, (y + f.at[1]) * k) for x, y in c[::4]]


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "eyes"
    old = "twisted" in sys.argv[2:]
    if what == "yatsu":
        print(yatsu_beside(runs=TWISTED, name="compare-photo-yatsu.png") if old else yatsu_beside())
    else:
        print(eyes_zoom("yatsu", TWISTED) if old else eyes_zoom("yatsu", name="eyes-zoom-yatsu-least.png"))
        print(eyes_zoom("maru"))
