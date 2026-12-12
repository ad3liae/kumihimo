"""Task 077: the three sheets, shot off screen with the view's own drawing.

    .build/task075/venv/bin/python Scripts/task077/sheets.py [out_dir]

Writes to .build/task077/sheets/ (default), all N = 10, L = 8 D:
  a-oblique30.png   T = 2, oblique 30 deg (Task 075's oblique)
  b-sections.png    the same yarn cut at the middle: both bundles in the plane x = 0, and P
                    and Q each cut square to its centroid's path, with W and T
  c-side.png        T = 0.5, 1, 2, 4 from the side (parallel), one above the other

The solves are read from .build/task077/cache when `yarn.py table` has made them (what is
missing is solved and kept; T = 4 takes about an hour).
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yarn as y  # noqa: E402
import view as v  # noqa: E402

v075 = v.v075
OUT = os.path.join(y.REPO, ".build", "task077", "sheets")


def shoot(pl: pv.Plotter, path: str) -> None:
    pl.screenshot(path)
    pl.close()
    print("wrote", os.path.relpath(path, y.REPO), flush=True)


def summary(yarn: y.Yarn) -> str:
    s = yarn.setup
    d = s.gauge.diameter
    big_d = s.round_diameter
    m = y.measure(yarn)
    pitch = f"{m.pitch / big_d:.3f} D" if np.isfinite(m.pitch) else "—"
    return (f"N = {s.gauge.filaments}、T = {s.turns:g}、L = {s.length / big_d:g} D（P 生成り、Q 藍）　"
            f"中央の 1/2 で: ピッチ {pitch}、r = {m.radius / big_d:.3f} D、α = {m.alpha:.1f}°、"
            f"P の W/T = {m.ratio:.3f}\nΣℓ / 2NL = {m.total_over_2nl:.6f}　"
            f"最大めり込み {yarn.report.max_penetration / d:.1e} d_f")


def panel(pl: pv.Plotter, yarn: y.Yarn, kind: str, title: str, zoom: float = 1.0) -> None:
    pl.set_background(v.BACKGROUND)
    v.add_yarn(pl, yarn)
    v075.light_the_silk(pl)
    v.set_view(pl, kind, yarn, zoom=zoom)
    v075.fixed_title(pl, title, font_size=14)


def sections_sheet(yarn: y.Yarn, path: str, ppd: float = 110.0) -> None:
    """The yarn in the plane x = 0, then P and Q each square to its path, one scale."""
    d = yarn.setup.gauge.diameter
    big_d = yarn.setup.round_diameter
    plies = [y.ply_section(yarn, w, 0.0) for w in ("P", "Q")]
    pad = (30, 150, 50, 130)
    widths = [1000, 900, 900]
    pl = pv.Plotter(shape=(1, 3), window_size=(sum(widths), 1000), col_weights=widths, border=True,
                    border_color=(0.7, 0.7, 0.7))
    pl.subplot(0, 0)
    pl.set_background(v.BACKGROUND)
    bounds = v.add_cut(pl, yarn, 0.0)
    r = float(np.mean([np.linalg.norm(y.centroid(bd, 0.0)) for bd in yarn.bundles]))
    span = max(bounds[1] - bounds[0], bounds[3] - bounds[2]) * 1.1
    q = v075.look_at_section(pl, (-span / 2, span / 2, -span / 2, span / 2), (30, 30, 50, 130),
                             scale=d / ppd)
    outer = max(np.linalg.norm(y.plane_cut(bd, 0.0), axis=1).max() for bd in yarn.bundles) + d / 2
    v075.fixed_title(pl, f"(b) 中央 x = 0 で切った撚り糸（+x の端から見る。y 右、z 上）\n"
                         f"赤い点は束の重心、青い円はその軌道: r = {r / big_d:.3f} D = {r / d:.3f} d_f\n"
                         f"外径 {2 * outer / d:.3f} d_f（軸から最も遠い絹糸まで、丸の D は {big_d / d:.3f} d_f）",
                     font_size=14, name="cut-title")
    for i, (ply, which) in enumerate(zip(plies, ("P", "Q"))):
        pl.subplot(0, i + 1)
        pl.set_background(v.BACKGROUND)
        v.add_ply(pl, ply, which, f"ply{i}", label_size=16)
        v075.look_at_section(pl, v.ply_bounds(ply), pad, scale=q)
        other = "Q" if which == "P" else "P"
        v075.fixed_title(pl, f"束 {which} を重心の道に直交する面で切る（x = 0）\n"
                             f"W = 横の幅、T = {other} の向きの厚み（上が {other} の側）\n"
                             f"W/T = {ply.ratio:.3f}", font_size=14, name=f"ply{i}-title")
    pl.subplot(0, 0)
    pl.add_text(summary(yarn).replace("　中央", "\n中央"), position="lower_left", font_size=11, color=v.INK,
                font_file=v.FONT, name="summary")
    shoot(pl, path)


def side_sheet(yarns: list[y.Yarn], path: str) -> None:
    pl = pv.Plotter(shape=(len(yarns), 1), window_size=(2400, 820 * len(yarns)), border=True,
                    border_color=(0.7, 0.7, 0.7))
    for i, yarn in enumerate(yarns):
        pl.subplot(i, 0)
        panel(pl, yarn, "side", f"(c) T = {yarn.setup.turns:g}、横から（平行投影、-y の側から見る。x 右、z 上）。"
                                f"撚りの向き {y.measure(yarn).hand}（横に置いた Z 撚りの筋は \\ に見える）\n"
                                f"{summary(yarn)}")
    shoot(pl, path)


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    two = y.load_or_solve(y.make_setup(10, 2.0))
    pl = pv.Plotter(window_size=(2000, 1300))
    panel(pl, two, "oblique", "(a) 斜め 30°（水平から 30° 見下ろし、軸に直交する向きから +x 端の側へ 30° 回す）\n"
                              + summary(two), zoom=1.5)
    shoot(pl, os.path.join(out, "a-oblique30.png"))
    sections_sheet(two, os.path.join(out, "b-sections.png"))
    side_sheet([y.load_or_solve(y.make_setup(10, t)) for t in (0.5, 1.0, 2.0, 4.0)],
               os.path.join(out, "c-side.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
