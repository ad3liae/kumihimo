"""Task 082: the two sheets, shot off screen with Task 078's drawing (through Task 079's colouring).

    .build/task075/venv/bin/python Scripts/task082/sheets.py [--n 10] [--lam 3] [out_dir]

Writes to .build/task082/sheets/ (default):
  a-textbook.png    above, the textbook p.37 headline photograph (8S; 600 dpi, ZOOM times larger); below, the
                    solve at the lambda whose band comes nearest the photo's (measure.py), from the side (-y,
                    parallel), 地 left, 天 right, north up, in the photo's two colours, its outline from the side
                    at the photo's width; under it the picture the band was read on (the middle two cycles
                    repeated by the braid's screw, measure.py), at the same scale
  b-oblique30.png   the same solve, oblique 30 deg (Task 075's oblique), the same colours

Nothing is solved here: the solves are read (solve.py `load`).
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import measure as ms  # noqa: E402

sv, kg, br, lm, sk = ms.sv, ms.kg, ms.br, ms.lm, ms.sk
OUT = os.path.join(br.REPO, ".build", "task082", "sheets")
ZOOM = 3
PHOTO_STRETCH = (1100, 1700)        # columns of p.37's band (600 dpi) shown: a stretch of Task 071's
GAP = 16
TEXT = (30, 30, 30)


def _font(size: int):
    sh = lm.sheets079()
    return ImageFont.truetype(sh.v078.FONT, size) if sh.v078.FONT else ImageFont.load_default()


def _check_width(font, lines: list[str], width: int) -> None:
    for line in lines:
        if font.getlength(line) > width - 32:
            raise ValueError(f"a line of the sheet's head is too long: {line}")


def _photo_crop() -> Image.Image:
    band = Image.open(ms.PHOTO_PNG).convert("RGB")
    x0, x1 = PHOTO_STRETCH
    p = ms.photo()
    half = int(round(1.25 * p.width))
    # the braid's middle in this stretch: the rows the colour covers (chroma over 15), median of the columns
    px = np.asarray(band.crop((x0, ms.sa.TITLE_CLEARANCE, x1, band.height))).astype(float)
    chroma = px.max(2) - px.min(2)
    mids = [np.flatnonzero(chroma[:, c] > 15).mean() for c in range(0, px.shape[1], 10)
            if (chroma[:, c] > 15).sum() > 10]
    mid = int(round(float(np.median(mids)))) + ms.sa.TITLE_CLEARANCE
    crop = band.crop((x0, mid - half, x1, mid + half))
    return crop.resize((crop.width * ZOOM, crop.height * ZOOM), Image.LANCZOS)


def textbook_sheet(out_dir: str, n: int, lam: float) -> str:
    sh = lm.sheets079()
    s = sv.load(n, lam)
    r = ms.row(n, lam)
    p = ms.photo()
    photo = _photo_crop()
    width = photo.width
    px_per_df = p.width * ZOOM / ms.side_width(s)
    old = sh.MODEL_HEIGHT
    sh.MODEL_HEIGHT = int(round(2.4 * p.width * ZOOM)) // 2 * 2
    try:
        model = sh.model_image(s, ms.palette(), width, px_per_df)
    finally:
        sh.MODEL_HEIGHT = old
    strip, t = ms.picture(s, p.width * ZOOM, length_in_widths=width / (p.width * ZOOM))
    yellow, pink = p.colours
    head = [
        "八つ金剛組（8S）　上: 教科書 p.37 頁頭の写真（600 dpi、3 倍）。中: 解いた組み（撚り無し、c = 4）を横から。下: 帯を読んだ絵。",
        f"解: N = {n}、λ = {lam:g} D（表のうち色の帯の傾きが写真に最も近い λ）。平行投影、-y の側から。左＝地・右＝天、上＝北。",
        "色: 北と南から始まる糸が黄、東と西が桃（組みはじめの図のとおり。色は写真の帯から拾った）。",
        f"紐幅をそろえた: 解の横から見た輪郭の幅 {ms.side_width(s):.2f} d_f ＝ 写真の紐幅 {p.width:.0f} px（どちらも 3 倍）。",
        f"色の帯の傾き（測り方 6、Task 071 の手順。右上がりが正）: 写真 {p.angle:+.1f}°（{p.said()}）、"
        f"解 {r.band.angle:+.1f}°（{r.band.said()}）。",
        f"下の絵は中央の2サイクルを、組みのねじれ（2サイクルで反時計回り {2 * np.degrees(ms.turn_of(s)):.1f}°）で"
        f"写して並べたもの。継ぎ目のずれ 中央値 {t.seam_median:.2f} d_f・最大 {t.seam_max:.2f} d_f。",
        f"1サイクル ÷ 横から見た輪郭の幅 {r.ratio:.3f}、組みの外径 {r.outer:.3f} D、糸の W/T {r.wt:.2f}。",
    ]
    font = _font(22)
    _check_width(font, head, width)
    head_h = 24 + 32 * len(head)
    sheet = Image.new("RGB", (width, head_h + photo.height + GAP + model.height + GAP + strip.height),
                      (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.multiline_text((16, 12), "\n".join(head), fill=TEXT, font=font, spacing=10)
    y = head_h
    sheet.paste(photo, (0, y))
    y += photo.height + GAP
    sheet.paste(model, (0, y))
    y += model.height + GAP
    sheet.paste(strip, (0, y))
    path = os.path.join(out_dir, "a-textbook.png")
    sheet.save(path)
    return path


def oblique_sheet(out_dir: str, n: int, lam: float) -> str:
    import pyvista as pv
    sh = lm.sheets079()
    v078, v075 = sh.v078, sh.v075
    s = sv.load(n, lam)
    r = ms.row(n, lam, band=False)
    sh.v.paint(ms.palette())
    pl = pv.Plotter(off_screen=True, window_size=(2000, 1300))
    pl.set_background(v078.BACKGROUND)
    v078.add_braid(pl, s)
    v075.light_the_silk(pl)
    v078.set_view(pl, "oblique", s, zoom=1.3)
    v075.fixed_title(pl, f"(b) 八つ金剛組（8S）撚り無し N = {n}（d_f = D / {sk.round_ratio(n):.3f}）、λ = {lam:g} D、c = 4。"
                         f"北と南から始まる糸が黄・東と西が桃（教科書 p.37 の写真から拾った色）\n"
                         f"斜め 30°（水平から 30° 見下ろし、軸に直交する向きから +x 端＝天の側へ 30° 回す）\n"
                         f"中央の2サイクル: 1サイクル ÷ 横から見た輪郭の幅 {r.ratio:.3f}、糸の W/T {r.wt:.2f}、"
                         f"Σℓ / (8NL) {r.total_over_fl:.4f}、最大めり込み {r.pen:.1e} d_f、交差 {r.crossings[0]} / {r.crossings[1]}、"
                         f"通り抜け {r.passed}", font_size=14)
    path = os.path.join(out_dir, "b-oblique30.png")
    pl.screenshot(path)
    pl.close()
    return path


def main(argv: list[str]) -> None:
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out_dir", nargs="?", default=OUT)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--lam", type=float, default=3.0)
    ap.add_argument("--per-hand", type=int, default=None, help="stage two's planes a move (kongo.PER_HAND, 3)")
    a = ap.parse_args(argv)
    if a.per_hand:
        ms.sv.set_per_hand(a.per_hand)
    os.makedirs(a.out_dir, exist_ok=True)
    for path in (textbook_sheet(a.out_dir, a.n, a.lam), oblique_sheet(a.out_dir, a.n, a.lam)):
        print("wrote", os.path.relpath(path, br.REPO), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
