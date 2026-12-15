"""Task 076: the sheets, shot off screen with the view's own drawing.

    .build/task075/venv/bin/python Scripts/task076/sheets.py [out_dir]

Writes to .build/task076/sheets/ (default), all N = 10, L = 8 D:
  a-oblique30.png      theta = 90, h = 0, oblique 30 deg (Task 075's oblique)
  b-top.png            the same crossing from above (parallel view)
  c-along-a.png        the same crossing seen along A's axis (from its +x end)
  d-sections-a.png     A's cross-section from the middle of the crossing to the end
                       (0, 1, 2, 3, 4 D from the middle; one scale), and W/T along A
  e-push.png           h = 0, 0.5 D, 1.0 D, oblique (one camera)
  f-theta30.png        theta = 30, h = 0, oblique and from above
  window.png           the interactive window as it opens
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crossing as cr  # noqa: E402
import view as v  # noqa: E402

v075 = v.v075
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, ".build", "task076", "sheets")


def shoot(pl: pv.Plotter, path: str) -> None:
    pl.screenshot(path)
    pl.close()
    print("wrote", os.path.relpath(path, REPO), flush=True)


def summary(c: cr.Crossing) -> str:
    s = c.setup
    d = s.gauge.diameter
    big_d = s.round_diameter
    sec = cr.section_at(c.a, 0.0)
    r = c.report
    return (f"N = {s.gauge.filaments}、θ = {s.angle:g}°、h = {s.push / big_d:g} D、L = {s.length / big_d:g} D"
            f"（A 生成り、B 藍）\n交差の中心の A: W = {sec.width / d:.3f}・T = {sec.thickness / d:.3f} d_f、"
            f"W/T = {sec.ratio:.3f}　Σℓ / 2NL = {r.total_length / (2 * s.gauge.filaments * s.length):.6f}"
            f"　最大めり込み {r.max_penetration / d:.1e} d_f")


def panel(pl: pv.Plotter, c: cr.Crossing, kind: str, title: str, zoom: float = 1.0) -> None:
    pl.set_background(v.BACKGROUND)
    v.add_threads(pl, c)
    v.light_the_silk(pl, [th.axis for th in c.threads])
    v.set_view(pl, kind, c, zoom=zoom)
    v075.fixed_title(pl, title, font_size=14)


def single(c: cr.Crossing, kind: str, what: str, path: str, zoom: float,
           size: tuple[int, int] = (2000, 1300)) -> None:
    pl = pv.Plotter(window_size=size)
    panel(pl, c, kind, f"{what}\n{summary(c)}", zoom)
    shoot(pl, path)


def sections_sheet(c: cr.Crossing, path: str, ppd: float = 90.0) -> None:
    """A's sections at 0..4 D from the middle side by side at one scale, and W/T along A."""
    d = c.setup.gauge.diameter
    big_d = c.setup.round_diameter
    ts = [0.0, 1.0, 2.0, 3.0, 4.0]
    secs = [cr.section_at(c.a, t * big_d) for t in ts]
    pad = (30, 150, 50, 110)
    bounds = [v075.section_bounds(v.as_075_section(s)) for s in secs]
    widths = [max(int((r - l) / d * ppd + pad[0] + pad[1]), 560) for l, r, _, _ in bounds]
    sec_h = int(max(tp - bt for _, _, bt, tp in bounds) / d * ppd + pad[2] + pad[3])
    chart_h = 520
    total_w = sum(widths)
    pl = pv.Plotter(shape=(2, len(secs)), groups=[(1, np.s_[:])], window_size=(total_w, sec_h + chart_h),
                    row_weights=[sec_h, chart_h], col_weights=widths, border=True,
                    border_color=(0.7, 0.7, 0.7))
    for i, (sec, bd, t) in enumerate(zip(secs, bounds, ts)):
        pl.subplot(0, i)
        pl.set_background(v.BACKGROUND)
        v.add_section(pl, sec, "A", f"s{i}", label_size=16)
        v075.look_at_section(pl, bd, pad, scale=d / ppd)
        where = "交差の中心" if t == 0 else ("端" if t == ts[-1] else f"中心から {t:g} D")
        v075.fixed_title(pl, f"糸 A、{where}\nW/T = {sec.ratio:.3f}", font_size=15, name=f"t{i}")
    pl.subplot(1, 0)
    pl.set_background(v.BACKGROUND)
    xs, ratio = cr.ratio_profile(c.a)
    chart = pv.Chart2D(size=(1.0, 0.8), loc=(0.0, 0.0))
    chart.line(xs / big_d, ratio, color=(0.15, 0.25, 0.45), width=3.0)
    chart.line([xs[0] / big_d, xs[-1] / big_d], [cr.ROUND_AGAIN] * 2, color=(0.8, 0.3, 0.2), width=1.5,
               style="--")
    chart.x_label = "x / D（A の軸に沿って、交差の中心が 0）"
    chart.y_label = "W / T"
    chart.x_range = [xs[0] / big_d, xs[-1] / big_d]
    chart.y_range = [0.9, max(2.3, float(ratio.max()) + 0.1)]
    chart.background_color = v.BACKGROUND
    for axis in (chart.x_axis, chart.y_axis):
        axis.label_size = 18
        axis.tick_label_size = 16
        if v.FONT:
            for prop in (axis.GetTitleProperties(), axis.GetLabelProperties()):
                prop.SetFontFamily(4)
                prop.SetFontFile(v.FONT)
    pl.add_chart(chart)
    back = cr.round_again_at(c.a) / big_d
    v075.fixed_title(pl, f"A の W/T（赤の破線 = {cr.ROUND_AGAIN}）。W/T ≤ {cr.ROUND_AGAIN} に戻るのは中心から "
                     f"{back:.2f} D（端は ±{c.setup.length / big_d / 2:g} D）\n{summary(c)}", font_size=14,
                     name="chart-title")
    shoot(pl, path)


def row_sheet(cs: list[cr.Crossing], titles: list[str], kind: str, path: str, zoom: float) -> None:
    pl = pv.Plotter(shape=(1, len(cs)), window_size=(1000 * len(cs), 1000), border=True,
                    border_color=(0.7, 0.7, 0.7))
    for i, (c, title) in enumerate(zip(cs, titles)):
        pl.subplot(0, i)
        s = c.setup
        d = s.gauge.diameter
        sec = cr.section_at(c.a, 0.0)
        panel(pl, c, kind, f"{title}\n交差の中心の A: W/T = {sec.ratio:.3f}"
                           f"（W {sec.width / d:.3f}・T {sec.thickness / d:.3f} d_f）\n"
                           f"最大めり込み {c.report.max_penetration / d:.1e} d_f", zoom)
    shoot(pl, path)


def window_shot(out: str) -> None:
    cv = v.CrossingView(10, 90.0, 0.0, cr.DEFAULT_LENGTH_IN_D, 1.0)
    cv.pl.screenshot(os.path.join(out, "window.png"))
    cv.pl.close()
    print("wrote", os.path.relpath(os.path.join(out, "window.png"), REPO), flush=True)


def main() -> None:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    base = cr.solve(cr.make_setup(10, 90.0, 0.0))
    single(base, "oblique", "(a) 斜め 30°（水平から 30° 見下ろし、A に直交する向きから A の +x 端の側へ 30° 回す）",
           os.path.join(out, "a-oblique30.png"), zoom=1.6)
    single(base, "top", "(b) 真上から（平行投影）", os.path.join(out, "b-top.png"), zoom=1.0)
    single(base, "end", "(c) A の軸の向きから（A の +x 端の側から見る）", os.path.join(out, "c-along-a.png"),
           zoom=1.8)
    sections_sheet(base, os.path.join(out, "d-sections-a.png"))
    pushes = [base] + [cr.solve(cr.make_setup(10, 90.0, h)) for h in (0.5, 1.0)]
    row_sheet(pushes, [f"(e) h = {h:g} D" for h in (0.0, 0.5, 1.0)], "oblique",
              os.path.join(out, "e-push.png"), zoom=1.3)
    t30 = cr.solve(cr.make_setup(10, 30.0, 0.0))
    pl = pv.Plotter(shape=(1, 2), window_size=(2400, 1100), border=True, border_color=(0.7, 0.7, 0.7))
    pl.subplot(0, 0)
    panel(pl, t30, "oblique", f"(f) θ = 30°、斜め 30°\n{summary(t30)}", zoom=1.4)
    pl.subplot(0, 1)
    panel(pl, t30, "top", "(f) θ = 30°、真上から", zoom=1.0)
    shoot(pl, os.path.join(out, "f-theta30.png"))
    window_shot(out)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
