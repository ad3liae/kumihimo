"""Task 081: the two sheets, shot off screen with Task 078's drawing (through Task 079's colouring).

    .build/task075/venv/bin/python Scripts/task081/sheets.py [out_dir]

Writes to .build/task081/sheets/ (default):
  a-textbook.png    above, the textbook p.52's headline photograph (600 dpi, four times larger); below,
                    the solves of N = 10, 19 and 37 at one lambda (LAM: the one whose 藤 and one cycle over
                    the width come nearest the photo's, measure.py), from the side (-y, parallel), 地 left,
                    天 right, north up, the vertical pair 緑 and the horizontal pair 紫 as in the photo; every
                    braid at the photo's width (its outline from the side = the photo's 62 px)
  b-oblique30.png   the largest N solved (37), oblique 30 deg (Task 075's oblique), the same colours

Nothing is solved here: the solves are read (solve.py `load`).
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import measure as ms  # noqa: E402
import silks as sk  # noqa: E402
import solve as sv  # noqa: E402

lm, ph, br, hd = ms.lm, ms.ph, ms.br, ms.hd
OUT = os.path.join(br.REPO, ".build", "task081", "sheets")
LAM = 3.0                           # from the table: one cycle / width nearest the photo's 1.04 for every N
                                    # (1.133, 1.033, 1.090); the 紫's angle meets the photo at no lambda of the
                                    # table but lambda = 2 D, where N = 37 was not solved (the results)
NS = (10, 19, 37)
ZOOM = 4
PHOTO_COLUMNS = (1050, 1490)        # of the textbook photo's body (TEXTBOOK_BODY), 600 dpi. The PDF's page has thin
                                    # vertical lines (green in the braid at body columns ~647 and ~2054, a pale
                                    # yellow seam over the whole height at ~1000); this stretch has none
GAP = 16
TEXT = (30, 30, 30)


def textbook_palette() -> hd.Palette:
    """The textbook photo's colours: the median under Task 080's masks (not a measured yarn colour).
    Yarn i starts in slot i (north, east, south, west): the vertical pair 緑, the horizontal pair 紫."""
    green, purple = ms.textbook_colours()
    return hd.Palette("教科書", ("—",) * 4, ("緑", "紫", "緑", "紫"), (green, purple, green, purple))


def _font(size: int):
    sh = lm.sheets079()
    return ImageFont.truetype(sh.v078.FONT, size) if sh.v078.FONT else ImageFont.load_default()


def _check_width(font, lines: list[str], width: int) -> None:
    for line in lines:
        if font.getlength(line) > width - 32:
            raise ValueError(f"a line of the sheet's head is too long: {line}")


def textbook_sheet(out_dir: str, lam: float = LAM) -> str:
    sh = lm.sheets079()
    palette = textbook_palette()
    page = Image.fromarray(ms._textbook_px().astype(np.uint8))
    tp = ms.textbook_period()
    tb = ms.textbook_reading()
    x0, x1 = PHOTO_COLUMNS
    o = ph.outline(np.asarray(page).astype(float), 73, ph.TEXTBOOK_THRESHOLD)
    mid = int(round(float(np.median(o.middle[x0:x1]))))
    half_h = int(round(1.2 * tp.width))
    photo = page.crop((x0, mid - half_h, x1, mid + half_h))
    photo = photo.resize((photo.width * ZOOM, photo.height * ZOOM), Image.LANCZOS)
    width = photo.width
    font, big = _font(22), _font(26)
    blocks = []
    for n in NS:
        try:
            s = sv.load(n, lam)
        except (br.Jammed, sv.OutOfTime, FileNotFoundError) as e:
            blocks.append((f"N = {n}: 解が無い（{type(e).__name__}）", None))
            continue
        r = ms.row(n, 1.0, lam)
        px_per_df = tp.width * ZOOM / lm.side_width(s)
        old = sh.MODEL_HEIGHT
        sh.MODEL_HEIGHT = int(round(2.2 * tp.width * ZOOM)) // 2 * 2
        try:
            model = sh.model_image(s, palette, width, px_per_df)
        finally:
            sh.MODEL_HEIGHT = old
        title = (f"N = {n}（d_f = D / {sk.round_ratio(n):.3f}）: 紫の傾き {r.fuji_fine:+.1f}°（細かい）/ {r.fuji_coarse:+.1f}°（粗い）、"
                 f"1サイクル ÷ 輪郭の幅 {r.ratio:.3f}、糸の W/T {r.wt:.2f}")
        blocks.append((title, model))
    head = [
        "丸四つ組　上: 教科書 p.52 頁頭の写真（600 dpi、4 倍）。下: 解いた組み（撚り無し、本文の向き、c = 4）を横から。",
        f"λ = {lam:g} D（N = 10・19・37 で同じ）。平行投影、-y の側から。左＝地・右＝天、上＝北。縦の対が緑・横の対が紫（写真から拾った色）。",
        f"紐幅をそろえた: 解の横から見た輪郭の幅 ＝ 写真の輪郭の幅 {tp.width:.0f} px（Task 080 の輪郭、どちらも {ZOOM} 倍）。",
        f"写真: 紫・中心の帯の筋 {tb.get('紫・中心の帯', ph.COARSE).mean:+.1f}°（粗い読み。繊維は写っていない）、"
        f"1サイクル ÷ 紐幅 {tp.ratio:.2f}（周期 {tp.period:.1f} px、紐幅の切り方で {min(tp.ratios):.2f}〜{max(tp.ratios):.2f}）。",
        "解の数は、同じ読みを配色 b の絵に掛けたもの（measure.py、Task 080 の読み）。",
    ]
    _check_width(font, head, width)
    for title, _ in blocks:
        _check_width(big, [title], width)
    head_h = 24 + 32 * len(head)
    title_h = 40
    model_h = max((m.height for _, m in blocks if m is not None), default=0)
    sheet = Image.new("RGB", (width, head_h + photo.height + GAP + len(blocks) * (title_h + model_h + GAP)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.multiline_text((16, 12), "\n".join(head), fill=TEXT, font=font, spacing=10)
    sheet.paste(photo, (0, head_h))
    y = head_h + photo.height + GAP
    for title, model in blocks:
        draw.text((16, y + 6), title, fill=TEXT, font=big)
        if model is not None:
            sheet.paste(model, (0, y + title_h))
        y += title_h + model_h + GAP
    path = os.path.join(out_dir, "a-textbook.png")
    sheet.save(path)
    return path


def oblique_sheet(out_dir: str, lam: float = LAM) -> str:
    import pyvista as pv
    sh = lm.sheets079()
    v078, v075 = sh.v078, sh.v075
    s, n = None, None
    for n in sorted(NS, reverse=True):
        try:
            s = sv.load(n, lam)
            break
        except (br.Jammed, sv.OutOfTime, FileNotFoundError):
            continue
    if s is None:
        raise RuntimeError("no solve to draw")
    r = ms.row(n, 1.0, lam, pictures=False)
    sh.v.paint(textbook_palette())
    pl = pv.Plotter(window_size=(2000, 1300))
    pl.set_background(v078.BACKGROUND)
    v078.add_braid(pl, s)
    v075.light_the_silk(pl)
    v078.set_view(pl, "oblique", s, zoom=1.3)
    v075.fixed_title(pl, f"(b) 撚り無し N = {n}（d_f = D / {sk.round_ratio(n):.3f}）、λ = {lam:g} D、c = 4、本文の向き。"
                         f"縦の対が緑・横の対が紫（教科書 p.52 の写真から拾った色）\n"
                         f"斜め 30°（水平から 30° 見下ろし、軸に直交する向きから +x 端＝天の側へ 30° 回す）\n"
                         f"中央の2サイクル: 1サイクル ÷ 横から見た輪郭の幅 {r.ratio:.3f}、糸の W/T {r.wt:.2f}、"
                         f"Σℓ / (4NL) {r.total_over_fl:.4f}、最大めり込み {r.pen:.1e} d_f、交差 {r.crossings[0]} / {r.crossings[1]}、"
                         f"通り抜け {r.passed}", font_size=14)
    path = os.path.join(out_dir, "b-oblique30.png")
    pl.screenshot(path)
    pl.close()
    return path


def main() -> None:
    np.seterr(all="ignore")
    out_dir = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out_dir, exist_ok=True)
    for path in (textbook_sheet(out_dir), oblique_sheet(out_dir)):
        print("wrote", os.path.relpath(path, br.REPO), flush=True)


if __name__ == "__main__":
    main()
