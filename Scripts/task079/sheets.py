"""Task 079: one sheet, photos a, b, c (the recipe book, bookA, p.10) each above the photo's-way solve in the
same colouring, shot off screen with Task 078's drawing.

    .build/task075/venv/bin/python Scripts/task079/sheets.py [out_dir]

Writes .build/task079/sheets/abc-photo.png (default out_dir .build/task079/sheets): three rows,
a, b, c. In each, the photo cut from the page (Task 054's window of that braid, columns 330-690,
four times larger) and below it the untwisted N = 10, lambda = 2 D solve in the photo's way,
from the side (-y, parallel), x to the right (地 left, 天 right), at the same braid width as
Task 078's sheet (b): the solve's outline from the side (11.08 d_f) = photo b's 59 px (Task
054). One scale for all three rows: the three photographs are on one page at one scale, and
the solve is the same; Task 054 read photo a's width as 60.0 px and could not read c's.
"""
from __future__ import annotations

import importlib.util
import os
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

pv.OFF_SCREEN = True
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import handedness as hd  # noqa: E402


def _load(path: str, name: str):
    """This folder's view.py by its path: Task 078's braid.py puts its own folder, which also
    has a view.py, first on sys.path."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v = _load(os.path.join(_HERE, "view.py"), "task079_view")

br, st, v075, v078 = hd.br, hd.st, v.v075, v.v078
OUT = os.path.join(br.REPO, ".build", "task079", "sheets")
PHOTO = os.path.join(br.REPO, ".build", "task054", "source", "bookA-p10-maru-yotsu-photograph.png")
# Task 054's windows (Scripts/task054/measure_photograph.py, on the page turned upright), back on
# the page as it is: rows 1505 - column. Columns 330-690 as Task 078's sheet (b).
CROPS = {"a": (330, 530, 690, 650), "b": (330, 772, 690, 892), "c": (330, 1010, 690, 1130)}
PHOTO_WIDTH = 59.0                      # px: photo b's outline width (Task 054, measurement 6)
ZOOM = 4
MODEL_HEIGHT = 420                      # px of the solve below each photo
GAP = 16


def model_image(s: br.Solved, palette: hd.Palette, width: int, px_per_df: float) -> Image.Image:
    v.paint(palette)
    pl = pv.Plotter(window_size=(width, MODEL_HEIGHT))
    pl.set_background(v078.BACKGROUND)
    v078.add_braid(pl, s)
    v075.light_the_silk(pl)
    view, up = v075.view_direction("side")
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(view * s.braid.length * 3.0)
    pl.camera.up = up
    pl.enable_parallel_projection()
    pl.reset_camera()
    pl.camera.parallel_scale = MODEL_HEIGHT / 2.0 / px_per_df
    out = Image.fromarray(pl.screenshot(None, return_img=True))
    pl.close()
    return out


def side_width(s: br.Solved) -> float:
    """Task 078's: the outline from the side (-y), z extent of the silks + d_f, median over
    the middle two cycles' planes."""
    z = s.nodes[:, br.middle(s), 2]
    return float(np.median(z.max(axis=0) - z.min(axis=0))) + 1.0


def main() -> None:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out_dir, exist_ok=True)
    s = hd.load(br.TABLE_N, st.UNTWISTED, 2.0, hd.PHOTO)
    page = Image.open(PHOTO).convert("RGB")
    font = ImageFont.truetype(v078.FONT, 22) if v078.FONT else ImageFont.load_default()
    big = ImageFont.truetype(v078.FONT, 28) if v078.FONT else font
    px_per_df = PHOTO_WIDTH * ZOOM / side_width(s)
    fuji = hd.slope(s, hd.horizontal_pair(), "-y")
    m = br.measure(s)
    head = "\n".join([
        "丸四つ組　向き: 写真 b に合わせた（本文の鏡）",
        f"各段の上: 写真（レシピ本 p.10、{ZOOM} 倍）。下: 同じ配色の解を横から（平行投影、-y の側から）。",
        "解は撚り無し N = 10、λ = 2 D、c = 4。Task 078 の解を y → -y で写したもの。",
        "左＝地（古い端）・右＝天（組み点）、上＝北。",
        f"紐幅は Task 078 の (b) と同じそろえ方: 横から見た輪郭の幅 {side_width(s):.2f} d_f を、写真 b の紐幅 {PHOTO_WIDTH:g} px に。",
        "3段とも同じ縮尺（Task 054 は写真 a の紐幅を 60.0 px と読み、c は読めていない）。",
        "上から見て縦の対が反時計回り、横の対が時計回り（中央の2サイクルで "
        + "・".join(f"{n} {t:+.2f}" for n, t in zip(s.braid.method.slot_names, m.turns)) + " 回）。",
        f"横の対の絹糸は、横から見て平均 {fuji.mean:+.1f}°（右上がり /）。"])
    for line in head.split("\n"):
        if font.getlength(line) > (CROPS["b"][2] - CROPS["b"][0]) * ZOOM - 32:
            raise ValueError(f"a line of the sheet's head is too long: {line}")
    rows = []
    width = (CROPS["b"][2] - CROPS["b"][0]) * ZOOM
    for key in hd.PALETTE_KEYS:
        palette = hd.PALETTES[key]
        photo = page.crop(CROPS[key])
        photo = photo.resize((photo.width * ZOOM, photo.height * ZOOM), Image.LANCZOS)
        model = model_image(s, palette, width, px_per_df)
        title = f"({key}) 配色 {key}（レシピ本 p.56）: {palette.label()}"
        rows.append((title, photo, model))
    title_h = 44
    head_h = 24 + 32 * (head.count("\n") + 1)
    row_h = title_h + rows[0][1].height + GAP + MODEL_HEIGHT + 30
    sheet = Image.new("RGB", (width, head_h + row_h * len(rows)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.multiline_text((16, 12), head, fill=(30, 30, 30), font=font, spacing=10)
    y = head_h
    for title, photo, model in rows:
        draw.text((16, y + 6), title, fill=(30, 30, 30), font=big)
        sheet.paste(photo, (0, y + title_h))
        sheet.paste(model, (0, y + title_h + photo.height + GAP))
        y += row_h
    path = os.path.join(out_dir, "abc-photo.png")
    sheet.save(path)
    print("wrote", os.path.relpath(path, br.REPO), flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
