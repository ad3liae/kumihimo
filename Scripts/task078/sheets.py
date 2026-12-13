"""Task 078: the three sheets, shot off screen with the view's own drawing.

    .build/task075/venv/bin/python Scripts/task078/sheets.py [out_dir]

Writes to .build/task078/sheets/ (default), colours as bookA p.56 b (the vertical pair 生成り,
the horizontal pair 藤色):
  a-oblique30.png   untwisted, lambda = 2 D, oblique 30 deg (Task 075's oblique)
  b-photo.png       photo b (bookA p.10) above, and below, from the side, the untwisted solve
                    whose one cycle / outer diameter is nearest the photo's 0.80, at the same
                    braid width (its silhouette from the side = the photo's 59 px, Task 054)
  c-side.png        untwisted and two-ply at lambda = 2 D from the side, one above the other

The solves are read from .build/task078/cache when `braid.py table` has made them (what is
missing is solved and kept).
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont

pv.OFF_SCREEN = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import braid as br  # noqa: E402
import strands as st  # noqa: E402
import view as v  # noqa: E402

v075 = v.v075
OUT = os.path.join(br.REPO, ".build", "task078", "sheets")
PHOTO = os.path.join(br.REPO, ".build", "task054", "source", "bookA-p10-maru-yotsu-photograph.png")
PHOTO_B = (330, 772, 690, 892)          # photo b: columns 330-690, rows 772-892 (the braid is rows ~802-862)
PHOTO_WIDTH = 59.0                      # px: photo b's outline width (Task 054, measurement 6)
PHOTO_RATIO = 0.80                      # one cycle / width, photo b (Task 054)
ZOOM = 4                                # the photo is drawn this many times larger


def shoot(pl: pv.Plotter, path: str) -> None:
    pl.screenshot(path)
    pl.close()
    print("wrote", os.path.relpath(path, br.REPO), flush=True)


def summary(s: br.Solved) -> str:
    b = s.braid
    big_d = b.unit
    m = br.measure(s)
    checks = br.crossing_checks(s)
    return (f"{b.yarns[0].label}、N = {b.filaments // b.method.yarns}、λ = {b.cycle / big_d:g} D、c = {b.cycles}"
            f"（D = {big_d:.3f} d_f、撚り無しの糸の丸）\n"
            f"中央の2サイクルで: 外径 {m.outer / big_d:.3f} D、1サイクル ÷ 外径 {m.cycle / m.outer:.3f}、"
            f"糸の撚りの角 {m.alpha:.1f}°、糸の断面 W/T {m.ratio:.3f}\n"
            f"Σℓ / (4NL) {m.total_over_fl:.4f}　最大めり込み {s.report.max_penetration:.1e} d_f　"
            f"交差で上の糸が外側 {sum(c.ok for c in checks)} / {len(checks)}　"
            f"通り抜けた絹糸の組 {br.passed_through(s)}")


def panel(pl: pv.Plotter, s: br.Solved, kind: str, title: str, zoom: float = 1.0) -> None:
    pl.set_background(v.BACKGROUND)
    v.add_braid(pl, s)
    v075.light_the_silk(pl)
    v.set_view(pl, kind, s, zoom=zoom)
    v075.fixed_title(pl, title, font_size=14)


def side_width(s: br.Solved) -> float:
    """The braid's outline from the side (from -y): z extent of the silks, median over the
    middle two cycles' planes."""
    z = s.nodes[:, br.middle(s), 2]
    return float(np.median(z.max(axis=0) - z.min(axis=0))) + 1.0


def photo_sheet(s: br.Solved, path: str) -> None:
    """Photo b above, the solve from the side below, at the same braid width."""
    photo = Image.open(PHOTO).crop(PHOTO_B)
    photo = photo.resize((photo.width * ZOOM, photo.height * ZOOM), Image.LANCZOS)
    w = photo.width
    px_per_df = PHOTO_WIDTH * ZOOM / side_width(s)
    h = int(round(max(side_width(s) * px_per_df * 2.2, 560)))
    pl = pv.Plotter(window_size=(w, h))
    pl.set_background(v.BACKGROUND)
    v.add_braid(pl, s)
    v075.light_the_silk(pl)
    view, up = v075.view_direction("side")
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(view * s.braid.length * 3.0)
    pl.camera.up = up
    pl.enable_parallel_projection()
    pl.reset_camera()
    pl.camera.parallel_scale = h / 2.0 / px_per_df
    model = Image.fromarray(pl.screenshot(None, return_img=True))
    pl.close()
    m = br.measure(s)
    font = ImageFont.truetype(v.FONT, 22) if v.FONT else ImageFont.load_default()
    text = (f"(b) 上: 写真 b（bookA p.10、{ZOOM} 倍）。紐幅 {PHOTO_WIDTH:g} px、1サイクル ÷ 紐幅 {PHOTO_RATIO}（Task 054、測り方 6）\n"
            f"下: 解いた組み（撚り無し N = {s.braid.filaments // s.braid.method.yarns}、λ = {s.braid.cycle / s.braid.unit:g} D。"
            f"1サイクル ÷ 横から見た輪郭の幅 {side_ratio(s):.3f} が表の行で 0.80 に最も近い。÷ 外径なら {m.cycle / m.outer:.3f}）を横から\n"
            f"（平行投影、-y＝西の側から。x 右＝組み点の側、z 上＝北）。\n"
            f"同じ紐幅に揃えた: 横から見た輪郭の幅（中央2サイクルの中央値）{side_width(s):.2f} d_f を写真の {PHOTO_WIDTH:g} px に。\n"
            f"写真のどちらの端が組み点の側かは分からない（螺旋の向きは見る端によらない）")
    head = 24 + 30 * (text.count("\n") + 1)
    sheet = Image.new("RGB", (w, head + photo.height + 40 + model.height), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    draw.multiline_text((16, 12), text, fill=(30, 30, 30), font=font, spacing=8)
    sheet.paste(photo, (0, head))
    sheet.paste(model, (0, head + photo.height + 40))
    sheet.save(path)
    print("wrote", os.path.relpath(path, br.REPO), flush=True)


def side_sheet(solves: list[br.Solved], path: str) -> None:
    pl = pv.Plotter(shape=(len(solves), 1), window_size=(2000, 800 * len(solves)), border=True,
                    border_color=(0.7, 0.7, 0.7))
    span = max(s.braid.length for s in solves)
    tall = max(2.0 * float(np.linalg.norm(s.nodes[:, :, 1:], axis=2).max()) + 1.0 for s in solves)
    for i, s in enumerate(solves):
        pl.subplot(i, 0)
        panel(pl, s, "side", f"(c) {st.KIND_NAMES[s.braid.yarn_kind]}、横から（平行投影、-y の側から見る。x 右、z 上。"
                             f"上下とも同じ縮尺）\n" + summary(s))
        # one scale for both: the whole length across, the thickest braid with room for the text above
        pl.camera.parallel_scale = max(span / 2 * 1.05 / max(1e-9, v075.viewport_aspect(pl)), tall / 2 * 1.5)
        pl.camera.focal_point = (0.0, 0.0, tall * 0.18)
        pl.camera.position = (0.0, -span * 3.0, tall * 0.18)
    shoot(pl, path)


def side_ratio(s: br.Solved) -> float:
    """One cycle over the outline's width from the side: the photo's 0.80 is measured so
    (Task 054: the cycle over the cord's width in the photograph). The table's column is
    over the outer diameter (2 x the furthest silk + d_f), which is wider."""
    return br.measure(s).cycle / side_width(s)


def nearest_photo(solves: list[br.Solved]) -> br.Solved:
    return min(solves, key=lambda s: abs(side_ratio(s) - PHOTO_RATIO))


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    rows = [r for r in br.TABLE if r[1] == st.UNTWISTED]
    untwisted = []
    for n, kind, lam in rows:
        try:
            untwisted.append(br.load_or_solve(st.make_braid(n, kind, lam)))
        except br.Jammed as e:
            print(f"λ = {lam:g} D: {e}")
    two = next(s for s in untwisted if abs(s.braid.cycle / s.braid.unit - 2.0) < 1e-9)
    pl = pv.Plotter(window_size=(2000, 1300))
    panel(pl, two, "oblique", "(a) 撚り無し λ = 2 D、斜め 30°（水平から 30° 見下ろし、軸に直交する向きから +x 端の側へ 30° 回す）\n"
                              + summary(two), zoom=1.3)
    shoot(pl, os.path.join(out, "a-oblique30.png"))
    photo_sheet(nearest_photo(untwisted), os.path.join(out, "b-photo.png"))
    n, kind, lam = next(r for r in br.TABLE if r[1] == st.TWO_PLY)
    side_sheet([br.load_or_solve(st.make_braid(n, st.UNTWISTED, lam)), br.load_or_solve(st.make_braid(n, kind, lam))],
               os.path.join(out, "c-side.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
