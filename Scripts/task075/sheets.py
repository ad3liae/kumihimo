"""Task 075: the comparison sheets, shot off screen with the view's own drawing.

    .build/task075/venv/bin/python Scripts/task075/sheets.py [out_dir]

Writes to .build/task075/sheets/ (default):
  a-side-N10.png             N = 10, 20 D long, flat (m = 1) and round, from above and
                             from the side (parallel views, one scale)
  b-sections-N10.png         N = 10, the cross-section at every row count m, with W and T,
                             and at m_max both the hexagonal rows and the circle packing
                             (one scale)
  c-oblique30-N10.png        N = 10, 8 D long, flat and round, oblique 30 deg
  d-sections-N20.png         N = 20, as b
  e-gauges-round-oblique.png the provisional gauges N = 5, 10, 20, 30, round, oblique
                             (one camera: every provisional gauge is D = 2 mm across)
  window-N10.png             the interactive window as it opens
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundle as b  # noqa: E402
import view as v  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, ".build", "task075", "sheets")


def length_in(n: int, big_d: float) -> float:
    g = b.gauge_for(n)
    return big_d * b.round_ratio(n) * g.diameter


def shoot(pl: pv.Plotter, path: str) -> None:
    pl.screenshot(path)
    pl.close()
    print("wrote", os.path.relpath(path, REPO))


def side_sheet(n: int, out: str, length_d: float = 20.0, width_px: int = 2400) -> None:
    g = b.gauge_for(n)
    flat = b.build_thread(g, rows=1, length=length_in(n, length_d))
    round_ = b.build_thread(g, length=length_in(n, length_d))
    rows = [(flat, "top", "平ら（m = 1）上から: 幅 W が見える"),
            (flat, "side", "平ら（m = 1）横から: 厚み T が見える"),
            (round_, "top", f"丸（{round_.section.note}）上から"),
            (round_, "side", "丸 横から")]
    ppw = width_px * 0.95 / flat.length                      # pixels per mm
    heights = []
    for t, kind, _ in rows:
        across = t.width if kind == "top" else t.thickness
        heights.append(int(across * ppw + 90))
    pl = pv.Plotter(shape=(len(rows), 1), row_weights=heights, window_size=(width_px, sum(heights)),
                    border=False)
    for i, ((t, kind, title), h) in enumerate(zip(rows, heights)):
        pl.subplot(i, 0)
        pl.set_background(v.BACKGROUND)
        v.add_thread(pl, t)
        v.light_the_silk(pl)
        v.set_view(pl, kind, t, half_height=h / 2 / ppw)
        pl.camera.focal_point = (0.0, 0.0, 0.0)
        v.fixed_title(pl, f"N = {n}　{title}　長さ {length_d:g} D、カプセルの中心間 s = "
                      f"{t.spacing / g.diameter:.3f} d_f", name=f"title{i}")
    shoot(pl, os.path.join(out, f"a-side-N{n}.png"))


def section_sheet(n: int, out: str, ppd: float = 80.0, name: str | None = None) -> None:
    """Every row count of n side by side at one scale (ppd pixels per d_f)."""
    g = b.gauge_for(n)
    d = g.diameter
    top = b.max_rows(n)
    secs = [b.cross_section(n, m, d, round_at_max=False) for m in range(1, top + 1)]
    if b.known_packing(n) is not None:
        secs.append(b.cross_section(n, top, d, round_at_max=True))
    pad = (30, 150, 50, 130)
    bounds = [v.section_bounds(s) for s in secs]
    widths = [int((r - l) / d * ppd + pad[0] + pad[1]) for l, r, _, _ in bounds]
    height = int(max(tp - bt for _, _, bt, tp in bounds) / d * ppd + pad[2] + pad[3])
    widths = [max(w, 640) for w in widths]
    pl = pv.Plotter(shape=(1, len(secs)), col_weights=widths, window_size=(sum(widths), height),
                    border=True, border_color=(0.7, 0.7, 0.7))
    for i, (sec, bd) in enumerate(zip(secs, bounds)):
        pl.subplot(0, i)
        pl.set_background(v.BACKGROUND)
        v.add_section(pl, sec, label_size=18, name=f"section{i}")
        v.look_at_section(pl, bd, pad, scale=d / ppd)
        v.fixed_title(pl, v.section_title(sec, width=24), font_size=13, name=f"title{i}")
    shoot(pl, os.path.join(out, name or f"b-sections-N{n}.png"))


def oblique_sheet(n: int, out: str, length_d: float = 8.0) -> None:
    g = b.gauge_for(n)
    flat = b.build_thread(g, rows=1, length=length_in(n, length_d))
    round_ = b.build_thread(g, length=length_in(n, length_d))
    pl = pv.Plotter(shape=(1, 2), window_size=(2400, 1000), border=True,
                    border_color=(0.7, 0.7, 0.7))
    for i, (t, title) in enumerate([(flat, "平ら（m = 1）"), (round_, f"丸（{round_.section.note}）")]):
        pl.subplot(0, i)
        pl.set_background(v.BACKGROUND)
        v.add_thread(pl, t)
        v.light_the_silk(pl)
        v.set_view(pl, "oblique", t, zoom=1.0)
        v.fixed_title(pl, f"N = {n}　{title}\n斜め30°（水平から30°見下ろし、軸に直交する向きから端の側へ30°回す）"
                      f"　長さ {length_d:g} D\nW/d_f = {t.width / g.diameter:.3f}　T/d_f = "
                      f"{t.thickness / g.diameter:.3f}", name=f"title{i}")
    shoot(pl, os.path.join(out, f"c-oblique30-N{n}.png"))


def gauges_sheet(out: str, length_d: float = 6.0) -> None:
    gauges = list(b.GAUGES)
    threads = [b.build_thread(g, length=length_in(g.filaments, length_d)) for g in gauges]
    pl = pv.Plotter(shape=(2, 2), window_size=(2000, 1300), border=True,
                    border_color=(0.7, 0.7, 0.7))
    ref = threads[gauges.index(b.DEFAULT_GAUGE)]
    for i, (g, t) in enumerate(zip(gauges, threads)):
        pl.subplot(i // 2, i % 2)
        pl.set_background(v.BACKGROUND)
        v.add_thread(pl, t)
        v.light_the_silk(pl)
        v.set_view(pl, "oblique", ref, zoom=1.05)         # one camera for all four
        v.fixed_title(pl, f"ゲージ {g.name}（仮）: N = {g.filaments}、d_f = {g.diameter:.3f} mm\n"
                      f"丸 D = {t.round_diameter:.2f} mm、長さ {length_d:g} D\n"
                      f"{v.wrap(t.section.note, 34)}", font_size=14, name=f"title{i}")
    shoot(pl, os.path.join(out, "e-gauges-round-oblique.png"))


def window_shot(out: str) -> None:
    tv = v.ThreadView(b.DEFAULT_GAUGE.filaments, None, 1.0, 10.0, True)
    tv.pl.screenshot(os.path.join(out, "window-N10.png"))
    tv.pl.close()
    print("wrote", os.path.relpath(os.path.join(out, "window-N10.png"), REPO))


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    n = b.DEFAULT_GAUGE.filaments
    side_sheet(n, out)
    section_sheet(n, out)
    oblique_sheet(n, out)
    section_sheet(20, out, ppd=50.0, name="d-sections-N20.png")
    gauges_sheet(out)
    window_shot(out)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
