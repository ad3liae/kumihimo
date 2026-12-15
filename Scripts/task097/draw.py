"""Task 097: the cords put together from the exported files, drawn beside the earlier solve of the same braid and the book's photo.

    .build/task075/venv/bin/python Scripts/task097/draw.py            # the five pictures, .build/task097/peek/<recipe id>.png

Above the photo, in the middle an earlier solve (Tasks 081, 096, 090 and 095), below ten sections of the exported file (`read.py`
only), whole, the start at the left. Both drawings are made by the same function (`strip`): every silk a string of balls of its thickness, Task 093's slanting
light, the header's `checkColouring`, seen from the side the earlier pictures are. All braids of a picture are equally wide.
"""
from __future__ import annotations

import importlib
import math
import os
import subprocess
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import read as rd  # noqa: E402
import starts as ss  # noqa: E402

fa, fr = ss.fa, ss.fr
PEEK = os.path.join(ss.BUILD, "peek")
GROUND = np.array([0.62, 0.62, 0.60])
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
FINE = 2                                # cells of the relief a pixel
WIDE = 1500                             # px: the longest a picture is
SECTIONS = 10


@dataclass(frozen=True)
class View:
    deg: float                          # seen from this side (about the axis, from the east toward the north)
    below: bool                         # the light comes from below, as in the photo laid the start at the left
    earlier: str                        # what the middle strip is


VIEWS = {
    "maru-yotsu-4": View(180.0, False, "081 の N = 19、3 D（両端を留めた 4 サイクル）"),
    "yatsu-kongo-s-8": View(30.0, True, "096 の N = 10・ねじらず、2.75 D"),
    "yatsu-kongo-z-8": View(150.0, False, "090 の 8Z（直接解いたもの）、3 D"),
    "hira-genji-16": View(270.0, False, "095 の N = 10、2.5 D"),
    "maru-genji-16": View(225.0, True, "096 の N = 10、2.4 D"),
}


def seen(p: np.ndarray, deg: float) -> np.ndarray:
    """(x, up, toward the eye) from the side deg."""
    a = math.radians(deg)
    return np.stack([p[:, 0], math.sin(a) * p[:, 1] - math.cos(a) * p[:, 2], math.cos(a) * p[:, 1] + math.sin(a) * p[:, 2]], axis=1)


def strip(lines: list[np.ndarray], thick: float, colours: np.ndarray, deg: float, wide: float, below: bool) -> Image.Image:
    """The cord lying, its outline (the silks' extent across, the median along it) `wide` px; lines in any unit, thick in the same."""
    sys.path.insert(1, os.path.join(fa._SCRIPTS, "task094"))
    shade = importlib.import_module("maru_report").shade
    q = [seen(p, deg) / thick for p in lines]
    allq = np.concatenate(q)
    x0, x1 = float(allq[:, 0].min()) - 0.5, float(allq[:, 0].max()) + 0.5
    k = ((allq[:, 0] - x0) / (x1 - x0) * 200).astype(int)
    hi, lo = np.full(k.max() + 1, -np.inf), np.full(k.max() + 1, np.inf)
    np.maximum.at(hi, k, allq[:, 1])
    np.minimum.at(lo, k, allq[:, 1])
    ext = (hi - lo)[20:-20]
    across = float(np.median(ext[np.isfinite(ext)])) + 1.0                  # 081's planes are farther apart than these slices
    cell = across / (wide * FINE)
    _, _, h, g = fa.relief(_Uneven(q), 1, x0, x1, cell)
    pad = int(0.12 * wide * FINE)
    h, g = (np.pad(v[:, ::-1], ((0, 0), (pad, pad)), constant_values=c) for v, c in ((h, -np.inf), (g, -1)))
    none = g < 0
    bright = shade(h[:, ::-1], none[:, ::-1], cell)[:, ::-1] if below else shade(h, none, cell)
    rgb = np.where(none[..., None], GROUND, colours[np.maximum(g, 0)] * bright[..., None])
    im = Image.fromarray((255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2))
    return im.resize((im.width // FINE, im.height // FINE), Image.Resampling.BOX)


class _Uneven(list):
    """`fast.relief` takes an array of silks of one length each; it only walks them and asks for the extent across."""

    def __getitem__(self, k):
        if isinstance(k, tuple) and k == (Ellipsis, 1):
            return np.concatenate([p[:, 1] for p in self])
        return super().__getitem__(k)


def colours_of(sec: rd.Section, numbers) -> np.ndarray:
    c = sec.head["checkColouring"]
    return np.array([c["colours"][c["yarns"][str(int(n))]] for n in numbers], dtype=float)


def photo_apart(name: str, wide: float) -> tuple[str, Image.Image]:
    """`photo` in a process of its own: 丸四つ組's modules (Task 081) and the light's (Task 094) do not load together. For 丸四つ組 that process leaves 081's
    solve beside the photo too."""
    path = os.path.join(ss.BUILD, "photos", name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    done = subprocess.run([sys.executable, os.path.abspath(__file__), name, "photo", str(wide), path], check=True, capture_output=True, text=True)
    return done.stdout.strip().splitlines()[-1], Image.open(path).convert("RGB")


def photo(name: str, wide: float) -> tuple[str, Image.Image]:
    """The book's photo, its braid `wide` px, the start at the left, by the earlier tasks' own cuts."""
    if name == "maru-yotsu-4":
        sys.path.insert(0, os.path.join(fa._SCRIPTS, "task081"))
        ms = importlib.import_module("measure")
        px, w = ms._textbook_px(), ms.textbook_period().width
        o = ms.ph.outline(px, 73, ms.ph.TEXTBOOK_THRESHOLD)
        x0, x1 = 1050, 1490                                                 # Task 081's stretch
        mid = int(round(float(np.median(o.middle[x0:x1]))))
        im = Image.fromarray(px.astype(np.uint8)).crop((x0, mid - int(0.75 * w), x1, mid + int(0.75 * w)))
        return "教科書 p.52 の写真", im.resize((round(im.width * wide / w), round(im.height * wide / w)), Image.LANCZOS)
    if name.startswith("yatsu"):
        sys.path.insert(0, os.path.join(fa._SCRIPTS, "task086"))
        pp = importlib.import_module("photo_period")
        key = "S" if "-s-" in name else "Z-a"
        im = Image.open(pp.PHOTO).convert("RGB")
        _, left, right = next(b for b in pp.mp.BRAIDS if b[0] == key)
        rows, _, w = pp.mp.body(pp.mp.braidness(im), left, right)
        k = wide / w
        im = im.crop((left, rows[0], right, rows[-1])).transpose(Image.Transpose.ROTATE_90)        # its top at the left, as Task 096 stands the solves beside it
        return f"レシピ本 p.8 の写真（{key}）", im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    if name == "hira-genji-16":
        return "レシピ本 p.23 の写真", ss.by_path("p23", "task092", "p23_photo.py").photo_strip(wide, WIDE / wide)
    sys.path.insert(1, os.path.join(fa._SCRIPTS, "task094"))
    mr = importlib.import_module("maru_report")
    im, _ = mr.photo_strip("a", turned=True)
    return "レシピ本 p.23 の写真 a（180° 回した）", im.resize((round(im.width * wide / mr.WIDE), round(im.height * wide / mr.WIDE)), Image.LANCZOS)


def earlier(name: str, sec: rd.Section, long: float) -> tuple[list[np.ndarray], float, np.ndarray]:
    """(the silks of the earlier solve followed over at least `long` D, d_f; their thickness; their colours). Its yarns are named as that task named them, so the colours
    are laid on by the numbers those names have."""
    import export as ex
    if name == "maru-yotsu-4":
        with np.load(os.path.join(ss.BUILD, "photos", name + ".npz")) as f:             # laid there by `photo_apart`
            return list(f["nodes"]), 1.0, colours_of(sec, f["yarn_of"] + 1)
    path = {"yatsu-kongo-s-8": "task096/runs/yatsu2.75_n10_least.npz", "yatsu-kongo-z-8": "task097/starts/yatsuZ3.npz", "hira-genji-16": "task095/runs/hira2.5.npz",
            "maru-genji-16": "task096/runs/maru2.4_n10.npz"}[name]
    sh, g = fr.load(os.path.join(fa.REPO, ".build", path))
    number = {"yatsu-kongo-s-8": lambda: list(range(1, 9)), "yatsu-kongo-z-8": lambda: [ex.MIRRORED[i] for i in range(1, 9)],
              "hira-genji-16": lambda: ex.genji_numbers(ex._after_a_dan("hira")), "maru-genji-16": lambda: ex.genji_numbers(ex._after_a_dan("maru"))}[name]()
    n = int(math.ceil(long * float(g["unit"]) / sh.L))
    return [sh.followed(f, n) for f in range(sh.silks)], 1.0, colours_of(sec, [number[int(y)] for y in g["yarn_of"]])


def picture(name: str) -> str:
    sec, v = rd.load(name), VIEWS[name]
    lines, threads = rd.cord(sec, SECTIONS)
    thick = float(sec.head["silkDiameter"])
    long = SECTIONS * sec.length
    wide = min(230.0, WIDE / (long / sec.head["outline"]["widest"]))
    shot = photo_apart(name, wide)
    old, t, cols = earlier(name, sec, long)
    items = [shot, (v.earlier, strip(old, t, cols, v.deg, wide, v.below)),
             (f"書き出したファイルから（{sec.head['pitch']:g} D、{SECTIONS} 区間）", strip(lines, thick, colours_of(sec, threads), v.deg, wide, v.below))]
    font = ImageFont.truetype(FONT, 18)
    full = max(items[1][1].width, items[2][1].width)
    items = [(text, im.crop((0, 0, min(im.width, full), im.height))) for text, im in items]
    head = 30
    out = Image.new("RGB", (max(full, *(int(font.getlength(text)) + 8 for text, _ in items)), sum(im.height + head for _, im in items)), "white")
    d, y = ImageDraw.Draw(out), 0
    for text, im in items:
        d.text((4, y + 5), text, fill="black", font=font)
        out.paste(im, (0, y + head))
        y += im.height + head
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, name + ".png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) > 2:
        text, im = photo(sys.argv[1], float(sys.argv[3]))
        im.save(sys.argv[4])
        if sys.argv[1] == "maru-yotsu-4":
            s081 = importlib.import_module("measure").sv.load(19, 3.0)
            np.savez(sys.argv[4][:-4] + ".npz", nodes=s081.nodes, yarn_of=s081.yarn_of)
        print(text)
    elif len(sys.argv) > 1:
        print(picture(sys.argv[1]))
    else:                               # a process each: the earlier tasks' modules do not all load together
        for nm in VIEWS:
            subprocess.run([sys.executable, os.path.abspath(__file__), nm], check=True)
