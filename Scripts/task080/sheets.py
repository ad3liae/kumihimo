"""Task 080: the one sheet, photo b from the recipe book's PDF above the nearest solve.

    .build/task075/venv/bin/python Scripts/task080/sheets.py [out_dir]

Writes .build/task080/sheets/b-photo-pdf.png (default out_dir .build/task080/sheets). Above, photo b
(the recipe book p.10 = PDF page 12, at 72 dpi, the PDF's own pixels, four times larger). Below, the
untwisted N = 10 solve whose 藤 runs nearest the photo's (`lambdas.py`: lambda = 4 D), turned the
photo's way (Task 079), in colouring b, from the side (-y, parallel), 地 left, 天 right, north up,
at the same braid width: its outline from the side = photo b's 72 px, both four times larger.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import lambdas as lm  # noqa: E402
import photo as ph  # noqa: E402

hd, br, st = lm.hd, lm.br, lm.st
OUT = os.path.join(ph.REPO, ".build", "task080", "sheets")
LAM = 4.0                           # the nearest by the 藤's slope (lambdas.py)
ZOOM = 4
PHOTO_COLUMNS = (400, 840)          # of the PDF page, inside photo b's window (rows 940-1086)
GAP = 16


def main() -> None:
    np.seterr(all="ignore")
    out_dir = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out_dir, exist_ok=True)
    page = Image.open(ph.page_png("recipe", 10, ph.RECIPE_DPI)).convert("RGB")
    _, y0, _, y1 = ph.RECIPE_P10["b"]
    photo = page.crop((PHOTO_COLUMNS[0], y0, PHOTO_COLUMNS[1], y1))
    photo = photo.resize((photo.width * ZOOM, photo.height * ZOOM), Image.LANCZOS)

    reading = next(r for r in ph.read_recipe() if r.name.endswith("b"))
    near = lm.row(LAM, zooms=(1,))
    far = lm.row(2.0, zooms=(1,))
    s = hd.load(br.TABLE_N, st.UNTWISTED, LAM, hd.PHOTO)
    sh = lm.sheets079()
    px_per_df = ph.PHOTO_B_WIDTH * ZOOM / lm.side_width(s)
    sh.MODEL_HEIGHT = photo.height + 160
    model = sh.model_image(s, hd.PALETTES["b"], photo.width, px_per_df)

    photo_angle = reading.get("藤・中心の帯", ph.FINE).mean
    solve_angle = dict(near.pictures)[1].get("藤・中心の帯", ph.FINE).mean
    far_angle = dict(far.pictures)[1].get("藤・中心の帯", ph.FINE).mean
    head = [
        "丸四つ組　上: 写真 b（レシピ本 p.10 ＝ PDF の 12 頁、72 dpi ＝ PDF の画素そのまま、4 倍）。",
        f"下: Task 078 の解を写真の向きに写したもの（Task 079）。撚り無し N = 10、λ = {LAM:g} D、c = 4。配色 b（北・南 163 白、東・西 148 藤）。",
        "横から（平行投影、-y の側から）。左＝地・右＝天、上＝北。",
        f"紐幅をそろえた: 解の横から見た輪郭の幅 {lm.side_width(s):.2f} d_f ＝ 写真 b の輪郭の幅 {ph.PHOTO_B_WIDTH:g} px（どちらも {ZOOM} 倍）。",
        f"λ は藤の傾きで選んだ: 藤の繊維は写真 {photo_angle:+.1f}°、この解の絵 {solve_angle:+.1f}°（λ = 2 D は {far_angle:+.1f}°）。"
        "中心の帯、同じ読み（photo.py）。",
        f"1サイクル ÷ 輪郭の幅は合わない: 写真 {lm.PHOTO_RATIO_054:.3f}、この解 {near.ratio:.3f}（λ = 2 D は {far.ratio:.3f}）。",
    ]
    font = ImageFont.truetype(sh.v078.FONT, 22) if sh.v078.FONT else ImageFont.load_default()
    for line in head:
        if font.getlength(line) > photo.width - 32:
            raise ValueError(f"a line of the sheet's head is too long: {line}")
    head_h = 24 + 32 * len(head)
    sheet = Image.new("RGB", (photo.width, head_h + photo.height + GAP + model.height), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.multiline_text((16, 12), "\n".join(head), fill=(30, 30, 30), font=font, spacing=10)
    sheet.paste(photo, (0, head_h))
    sheet.paste(model, (0, head_h + photo.height + GAP))
    path = os.path.join(out_dir, "b-photo-pdf.png")
    sheet.save(path)
    print("wrote", os.path.relpath(path, ph.REPO), flush=True)


if __name__ == "__main__":
    main()
