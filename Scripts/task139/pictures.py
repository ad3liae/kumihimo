"""Task 139: the app before and after, side by side (`shoot139.sh`'s shots): .build/task139/shots/{before,after}-{ipad,iphone}/

    .build/task075/venv/bin/python Scripts/task139/pictures.py same                    # the braids that are not changed: how many pixels differ
    .build/task075/venv/bin/python Scripts/task139/pictures.py beside                  # the changed ones: before over after; .build/task139/peek/app-*.png
    .build/task075/venv/bin/python Scripts/task139/pictures.py photo                   # the books' photographs over them, one width of cord; peek/app-photo.png (a scan: never into git)
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".build", "task139")
SHOTS = os.path.join(HOME, "shots")
CHANGED = {"kongo16-s": "十六金剛S", "kongo16-z": "十六金剛Z", "kongo16-gaeshi": "十六金剛返し", "kongo12-s": "十二金剛S", "kongo12-z": "十二金剛Z"}
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"


def picture(folder: str, name: str) -> np.ndarray:
    return np.asarray(Image.open(os.path.join(SHOTS, folder, name)).convert("RGB")).astype(int)


def same() -> None:
    print("| 機体 | 絵 | 違う画素 | いちばん大きい差 | 違う所 |\n|---|---|---|---|---|")
    for dev in ("ipad", "iphone"):
        for nm in sorted(os.listdir(os.path.join(SHOTS, f"after-{dev}"))):
            if any(nm.startswith(b + "-solid") or nm.startswith(b + "-card") for b in CHANGED) or not os.path.exists(os.path.join(SHOTS, f"before-{dev}", nm)):
                continue
            d = np.abs(picture(f"before-{dev}", nm) - picture(f"after-{dev}", nm)).max(axis=-1)
            y, x = np.nonzero(d)
            print(f"| {dev} | {nm[:-4]} | {len(y)} | {d.max()} | " + (f"x {x.min()}–{x.max()}、y {y.min()}–{y.max()} |" if len(y) else "— |"))


def cord(im: np.ndarray, high: int = 220) -> Image.Image:
    """The rows where the cord (or the card's picture of it) is, a little round it."""
    colour = (im.max(axis=-1) - im.min(axis=-1)) > 25
    rows = np.flatnonzero(colour.mean(axis=1) > 0.3)
    runs = np.split(rows, np.flatnonzero(np.diff(rows) > 12) + 1)
    r = max(runs, key=len)
    a, b = max(0, r[0] - 12), r[-1] + 12
    cut = Image.fromarray(im[a:b].astype(np.uint8))
    return cut.resize((int(cut.width * high / cut.height), high), 1)


def tight(im: np.ndarray, high: int, long: float) -> Image.Image:
    """The cord alone, its middle `long` widths."""
    a = np.asarray(cord(im, im.shape[0])).astype(int) if im.shape[0] > 1000 else im
    colour = (a.max(axis=-1) - a.min(axis=-1)) > 25
    rows, cols = np.flatnonzero(colour.mean(axis=1) > 0.2), np.flatnonzero(colour.mean(axis=0) > 0.2)
    a = a[rows[0]:rows[-1] + 1, cols[0] + 4:cols[-1] - 4]
    w = min(a.shape[1], int(long * a.shape[0]))
    x = (a.shape[1] - w) // 2
    return Image.fromarray(a[:, x:x + w].astype(np.uint8)).resize((int(w * high / a.shape[0]), high), 1)


def photo() -> None:
    """The 3D on the iPad under the photograph of the same braid, 天 to the right."""
    sys.argv = [sys.argv[0], "129"]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task138"))
    import photos as ph
    lk, r129 = ph.lk, ph.r129
    font = ImageFont.truetype(FONT, 22)
    rows = []
    for key, b in (("16S", "kongo16-s"), ("16Z", "kongo16-z"), ("17", "kongo16-gaeshi"), ("t12S", "kongo12-s"), ("t12Z", "kongo12-z")):
        rgb = r129.photo(key).rgb
        rgb = rgb[::-1, ::-1] if r129.SHOTS[key].kind == "recipe" else rgb
        at = max(0, int((ph.turns()[1] - 2.2) * lk.ROWS)) if key == "17" else lk.ROWS // 2
        cut = rgb[:, at:at + int(4.4 * lk.ROWS)]
        rows.append((f"{ph.SHOTS[key][0].title}（写真）", Image.fromarray(np.clip(cut, 0, 255).astype(np.uint8)).resize((880, 200), 1)))
        rows += [(f"{CHANGED[b]}（アプリの3D、{w}）", tight(picture(f"{when}-ipad", f"{b}-solid.png"), 200, 4.4)) for when, w in (("before", "いま"), ("after", "新しい形"))]
    out = Image.new("RGB", (3 * 900, 5 * 244), "white")
    for k, (t, im) in enumerate(rows):
        x, y = k % 3 * 900, k // 3 * 244
        ImageDraw.Draw(out).text((x + 4, y + 4), t, fill=(0, 0, 0), font=font)
        out.paste(im, (x, y + 34))
    path = os.path.join(HOME, "peek", "app-photo.png")
    out.save(path)
    print(path)


def beside() -> None:
    font = ImageFont.truetype(FONT, 22)
    for dev in ("ipad", "iphone"):
        for kind, title in (("solid", "3D"), ("card", "カード")):
            strips = []
            for b, name in CHANGED.items():
                for when, w in (("before", "いま"), ("after", "新しい形")):
                    strips.append((f"{name}（{title}、{w}）", cord(picture(f"{when}-{dev}", f"{b}-{kind}.png"))))
            wide = max(s.width for _, s in strips)
            out = Image.new("RGB", (wide, len(strips) * 256), "white")
            for k, (t, s) in enumerate(strips):
                ImageDraw.Draw(out).text((6, k * 256 + 4), t, fill=(0, 0, 0), font=font)
                out.paste(s, (0, k * 256 + 32))
            path = os.path.join(HOME, "peek", f"app-{kind}-{dev}.png")
            out.save(path)
            print(path)


if __name__ == "__main__":
    dict(same=same, beside=beside, photo=photo)[sys.argv[1]]()
