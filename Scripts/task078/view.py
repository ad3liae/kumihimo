"""Task 078 view: the maru-yotsu braid built from silks.

    .build/task075/venv/bin/python Scripts/task078/view.py [--n 10] [--lam 2] [--kind untwisted]

A PyVista (VTK) window, on Task 077's. Left: the braid (the vertical pair 生成り, the
horizontal pair 藤色, as bookA p.56 b; the second ply of a two-ply yarn a little darker).
Right, top: the braid cut by the plane x = 0 (seen from +x, i.e. from above the stand:
y east right, z north up), every silk a disc, every yarn's centroid a dot. Right, bottom:
one yarn cut square to its path at x = 0, with W (across) and T (outward from the axis);
key b steps through the yarns. Drag to turn, wheel to zoom. Keys: u from the north (+z), y from
the side (-y, the west), o oblique 30 deg, x along the axis (from +x, from above the stand), b the yarn.

Sliders: lambda (one cycle, in D) and the kind of yarn (0 untwisted, 1 two-ply). They
solve again when let go (the window waits; N = 10 takes about 7 minutes), unless
.build/task078/cache holds that solve (`braid.py table` puts the table's there); then it
is read. The shapes come from braid.py; nothing here changes them.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import sys

import numpy as np
import pyvista as pv

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import braid as br  # noqa: E402
import strands as st  # noqa: E402


def _load(path: str, name: str):
    """A view.py of an earlier task, loaded from its path under another name (all are
    called view.py); the path it adds is taken out again."""
    saved = list(sys.path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.path[:] = saved
    return module


v077 = _load(os.path.join(_HERE, "..", "task077", "view.py"), "task077_view")
v076 = v077.v076
v075 = v077.v075
KINARI = v075.KINARI                       # 生成り: the vertical pair (north, south)
FUJI = (0.62, 0.55, 0.76)                  # 藤色: the horizontal pair (east, west)
BACKGROUND = v075.BACKGROUND
INK = v075.INK
GUIDE = v075.GUIDE
FONT = v075.FONT
SILK = v075.SILK
LAMBDAS = (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)
SECOND_PLY = 0.86                          # the second ply of a two-ply yarn, this much darker


def yarn_colour(i: int) -> tuple[float, float, float]:
    """bookA p.56 b: the yarns that start north and south 生成り, east and west 藤色."""
    return KINARI if i in (st.NORTH, st.SOUTH) else FUJI


def silk_colours(s: br.Solved) -> list[tuple[float, float, float]]:
    out = []
    for i, ply in zip(s.yarn_of, s.ply_of):
        c = np.array(yarn_colour(int(i)))
        out.append(tuple(c * (SECOND_PLY if ply == 1 else 1.0)))
    return out


# ------------------------------------------------------------------------ drawing

def add_braid(pl: pv.Plotter, s: br.Solved, name: str = "braid", offset=(0.0, 0.0, 0.0)) -> None:
    """Every silk as its chain of capsules, one mesh for each colour."""
    groups: dict[tuple, list] = {}
    for f, colour in enumerate(silk_colours(s)):
        groups.setdefault(colour, []).append(np.stack([s.nodes[f, :-1], s.nodes[f, 1:]], axis=1))
    for g, (colour, caps) in enumerate(groups.items()):
        mesh = v075.capsules_mesh(np.concatenate(caps) + np.array(offset), 0.5)
        pl.add_mesh(mesh, color=colour, smooth_shading=True, name=f"{name}-{g}", **SILK)


def plane_cut(s: br.Solved, x: float) -> np.ndarray:
    """(F, 2): (y, z) of every silk's centre line in the plane x."""
    t = s.stations
    k = int(np.clip(np.searchsorted(t, x) - 1, 0, len(t) - 2))
    w = (x - t[k]) / (t[k + 1] - t[k])
    return ((1.0 - w) * s.nodes[:, k] + w * s.nodes[:, k + 1])[:, 1:]


def add_cut(pl: pv.Plotter, s: br.Solved, x: float, name: str = "cut") -> tuple[float, float, float, float]:
    """The braid in the plane x, drawn in the plane x = 0 (seen from +x: y right, z up),
    with the yarns' centroids as dots and the circle of the ends' ring. Returns the bounds."""
    pts = plane_cut(s, x)
    colours = silk_colours(s)
    for g, colour in enumerate(sorted(set(colours))):
        discs, rims = [], []
        for (yy, zz), c in zip(pts, colours):
            if c != colour:
                continue
            ring = v075._circle(yy, zz, 0.5)
            discs.append(pv.PolyData(ring, faces=np.array([len(ring)] + list(range(len(ring))))))
            rims.append(v075._polyline(ring, closed=True))
        pl.add_mesh(v075._merge(discs), color=colour, lighting=False, name=f"{name}-discs-{g}")
        pl.add_mesh(v075._merge(rims), color=INK, line_width=1.2, lighting=False, name=f"{name}-rims-{g}")
    r_end = s.plan.r0 + max(y.diameter for y in s.braid.yarns) / 2.0
    guides = [v075._polyline(v075._circle(0.0, 0.0, r_end, 180), closed=True),
              v075._polyline(np.array([[0, -0.4, 0], [0, 0.4, 0]])),
              v075._polyline(np.array([[0, 0, -0.4], [0, 0, 0.4]]))]
    pl.add_mesh(v075._merge(guides), color=GUIDE, line_width=1.2, lighting=False, name=f"{name}-guides")
    cents = [pts[s.yarn_of == i].mean(axis=0) for i in range(len(s.braid.yarns))]
    pl.add_points(np.array([[0.0, c[0], c[1]] for c in cents]), color=(0.85, 0.25, 0.15), point_size=9,
                  render_points_as_spheres=True, name=f"{name}-centroids")
    lo = np.minimum(pts.min(axis=0) - 0.5, -r_end)
    hi = np.maximum(pts.max(axis=0) + 0.5, r_end)
    return (float(lo[0]), float(hi[0]), float(lo[1]), float(hi[1]))


def add_yarn_section(pl: pv.Plotter, sec: br.YarnSection, colour, name: str) -> None:
    """One yarn square to its path, drawn with Task 075's section drawing (W right, T up)."""
    c = sec.centres
    mid = (c.min(axis=0) + c.max(axis=0)) / 2.0
    s075 = v075.b.CrossSection(centres=c - mid, diameter=1.0, rows=0, max_rows=0, layout="",
                               row_counts=(), note="")
    v075.add_section(pl, s075, label_size=14, name=name)
    pl.actors[name + "-discs"].prop.color = colour


def yarn_section_bounds(sec: br.YarnSection):
    c = sec.centres
    mid = (c.min(axis=0) + c.max(axis=0)) / 2.0
    return v075.section_bounds(v075.b.CrossSection(centres=c - mid, diameter=1.0, rows=0, max_rows=0,
                                                   layout="", row_counts=(), note=""))


def info_text(s: br.Solved, cached: bool = False) -> str:
    b = s.braid
    big_d = b.unit
    m = br.measure(s)
    checks = br.crossing_checks(s)
    ok = sum(c.ok for c in checks)
    turns = "・".join(f"{n} {v:+.2f}" for n, v in zip(b.method.slot_names, m.turns))
    note = "（.build/task078/cache の解を読んだ。時間は解いたときのもの）" if cached else ""
    return (f"{b.method.name}（{b.method.source}）　糸 {b.yarns[0].label}\n"
            f"ゲージ {b.silk.gauge_name}（仮）: d_f = {b.silk.diameter_mm:.4f} mm、撚り無しの糸の D = {big_d:.3f} d_f\n"
            f"λ = {b.cycle / big_d:g} D、c = {b.cycles}、L = {b.length / big_d:g} D、カプセル {len(s.stations) - 1} 個/本\n"
            f"中央の2サイクル: 外径 {m.outer / big_d:.3f} D、1サイクル {m.cycle / big_d:.3f} D、"
            f"1サイクル ÷ 外径 {m.cycle / m.outer:.3f}\n"
            f"糸の撚りの角 {m.alpha:.1f}°、糸の断面 W/T {m.ratio:.3f}、Σℓ / (4NL) {m.total_over_fl:.4f}\n"
            f"糸の重心の回り（中央2サイクル、回、負は上から見て時計回り）: {turns}\n"
            f"交差で上の糸が外側: {ok} / {len(checks)}　最大めり込み {s.report.max_penetration:.1e} d_f\n"
            f"解くのにかかった時間 {s.seconds:.0f} 秒（一段目 {s.yarns.report.seconds:.0f} 秒）{note}\n"
            f"重さ・重力なし。全絹糸を同じ張力で引き、重ならない形のうち Σℓ が最も短いもの")


# ------------------------------------------------------------------------- cameras

def set_view(pl: pv.Plotter, kind: str, s: br.Solved, zoom: float = 1.0) -> None:
    span = s.braid.length
    v, up = v075.view_direction(kind)
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(v * span * 3.0)
    pl.camera.up = up
    if kind in ("top", "side"):
        pl.enable_parallel_projection()
        pl.reset_camera()
        pl.camera.parallel_scale = span / 2 * 1.05 / max(1e-9, v075.viewport_aspect(pl))
    else:
        pl.disable_parallel_projection()
        pl.reset_camera()
        pl.camera.zoom(zoom)


# --------------------------------------------------------------------- the window

class BraidView:
    def __init__(self, n: int, lam: float, kind: str) -> None:
        self.n, self.lam, self.kind = n, lam, kind
        self.which = 0
        self.view = "oblique"
        self.solved: br.Solved | None = None
        self.cached = False
        self.pl = pv.Plotter(shape=(2, 2), groups=[(np.s_[:], 0)], col_weights=[2, 1],
                             window_size=(1700, 950), border=True, border_color=(0.7, 0.7, 0.7),
                             title="Task 078　丸四つ組を絹糸の束から")
        for r, col in ((0, 0), (0, 1), (1, 1)):
            self.pl.subplot(r, col)
            self.pl.set_background(BACKGROUND)
        self.pl.subplot(0, 0)
        self._build_widgets()
        self.solve(reset_camera=True)

    def braid(self) -> st.Braid:
        return st.make_braid(self.n, self.kind, self.lam)

    def solve(self, reset_camera: bool = False) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        pl.add_text("解いています…", position=(20, 240), font_size=12, color=(0.7, 0.2, 0.1),
                    font_file=FONT, name="busy")
        pl.render()
        b = self.braid()
        self.cached = os.path.exists(os.path.join(br.CACHE, br.cache_name(b)))
        try:
            solved = br.load_or_solve(b)
        except br.Jammed as e:
            if self.solved is None:
                raise SystemExit(f"λ = {self.lam:g} D: {e}")
            pl.remove_actor("busy")
            pl.add_text(f"λ = {self.lam:g} D は解けなかった。前の解のまま。\n{e}", position=(20, 240),
                        font_size=12, color=(0.7, 0.2, 0.1), font_file=FONT, name="busy")
            b = self.solved.braid                       # the sliders go back to what is shown
            self.lam, self.kind = b.cycle / b.unit, b.yarn_kind
            self._snap("w_lam", self.lam)
            self._snap("w_kind", st.KINDS.index(self.kind))
            pl.render()
            return
        self.solved = solved
        pl.remove_actor("busy")
        self.draw(reset_camera)

    def draw(self, reset_camera: bool = False) -> None:
        s, pl = self.solved, self.pl
        pl.subplot(0, 0)
        for g in range(4):
            pl.remove_actor(f"braid-{g}")
        add_braid(pl, s)
        v075.light_the_silk(pl)
        pl.add_text(info_text(s, self.cached), position="upper_left", font_size=10, color=INK,
                    font_file=FONT, name="info")
        if reset_camera:
            set_view(pl, self.view, s, zoom=1.2 if self.view == "oblique" else 1.0)
        self.draw_sections()
        pl.subplot(0, 0)
        pl.render()

    def draw_sections(self) -> None:
        s, pl = self.solved, self.pl
        big_d = s.braid.unit
        pl.subplot(0, 1)
        for name in list(pl.actors):
            if name.startswith("cut-"):
                pl.remove_actor(name)
        bounds = add_cut(pl, s, 0.0)
        pl.add_text("面 x = 0（中央）で切った組み（上から見る: 東が右、北が上）\n"
                    "赤い点は糸の重心、青い円は端の4つの円を囲む円",
                    position="upper_left", font_size=10, color=INK, font_file=FONT, name="cut-title")
        span = max(bounds[1] - bounds[0], bounds[3] - bounds[2]) * 1.05
        v075.look_at_section(pl, (-span / 2, span / 2, -span / 2, span / 2), (24, 24, 24, 70))
        pl.subplot(1, 1)
        for name in list(pl.actors):
            if name.startswith("ysec"):
                pl.remove_actor(name)
        sec = br.yarn_section(s, self.which, 0.0)
        add_yarn_section(pl, sec, yarn_colour(self.which), "ysec")
        slot = s.braid.method.slot_names[self.which]
        pl.add_text(f"{slot}から出た糸の断面（重心の道に直交、x = {sec.x / big_d:+.2f} D）\n"
                    f"W = {sec.width:.3f} d_f（横）　T = {sec.thickness:.3f} d_f（軸から外へ、上）　W/T = {sec.ratio:.3f}",
                    position="upper_left", font_size=10, color=INK, font_file=FONT, name="ysec-title")
        v075.look_at_section(pl, yarn_section_bounds(sec), (24, 130, 46, 70))
        pl.subplot(0, 0)

    def _font_on(self, widget) -> None:
        rep = widget.GetRepresentation()
        if FONT:
            for prop in (rep.GetTitleProperty(), rep.GetLabelProperty()):
                prop.SetFontFamily(4)
                prop.SetFontFile(FONT)

    def _build_widgets(self) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        common = dict(interaction_event="end", style="modern", title_height=0.022, color=INK,
                      title_color=INK)
        self.w_lam = pl.add_slider_widget(self.on_lam, (LAMBDAS[0], LAMBDAS[-1]), value=self.lam,
                                          title="1サイクルの長さ λ / D", pointa=(0.05, 0.08),
                                          pointb=(0.45, 0.08), fmt="%.1f", **common)
        self.w_kind = pl.add_slider_widget(self.on_kind, (0, 1), value=st.KINDS.index(self.kind),
                                           title="糸の種類（0 撚り無し、1 2本撚り）", pointa=(0.55, 0.08),
                                           pointb=(0.75, 0.08), fmt="%.0f", **common)
        for w in (self.w_lam, self.w_kind):
            self._font_on(w)
        pl.add_text("ドラッグで回転・ホイールで拡大\n"
                    "キー: u 北から（+z）/ y 横から（-y、西から）/ o 斜め30° / x 軸の向きから（台の上から）/ b 右下の糸を次へ\n"
                    "スライダは離したときに解き直す（.build/task078/cache に無ければ何分もかかり、そのあいだ窓は止まる）",
                    position=(20, 160), font_size=9, color=INK, font_file=FONT, name="keys")
        for key, kind in (("u", "top"), ("y", "side"), ("o", "oblique"), ("x", "end")):
            pl.add_key_event(key, lambda kind=kind: self.on_view(kind))
        pl.add_key_event("b", self.on_which)

    def _snap(self, name: str, value: float) -> None:
        widget = getattr(self, name, None)
        if widget is not None:
            widget.GetRepresentation().SetValue(value)

    def on_lam(self, value: float) -> None:
        lam = min(LAMBDAS, key=lambda v: abs(v - value))
        self._snap("w_lam", lam)
        if lam != self.lam and self.solved is not None:
            self.lam = lam
            self.solve(reset_camera=True)

    def on_kind(self, value: float) -> None:
        kind = st.KINDS[int(round(value))]
        if kind == st.TWO_PLY and self.n % 2:
            kind = st.UNTWISTED
        self._snap("w_kind", st.KINDS.index(kind))
        if kind != self.kind and self.solved is not None:
            self.kind = kind
            self.solve()

    def on_which(self) -> None:
        self.which = (self.which + 1) % len(self.solved.braid.yarns)
        self.draw_sections()
        self.pl.render()

    def on_view(self, kind: str) -> None:
        self.view = kind
        self.pl.subplot(0, 0)
        set_view(self.pl, kind, self.solved, zoom=1.2 if kind == "oblique" else 1.0)
        self.pl.render()

    def show(self) -> None:
        self.pl.subplot(0, 0)
        self.pl.show()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=br.TABLE_N, help="silks in each yarn N")
    ap.add_argument("--lam", type=float, default=2.0, help="one cycle lambda, in D")
    ap.add_argument("--kind", default=st.UNTWISTED, choices=st.KINDS)
    a = ap.parse_args(argv)
    BraidView(a.n, a.lam, a.kind).show()


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
