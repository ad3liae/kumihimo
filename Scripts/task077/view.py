"""Task 077 view: two bundles held at both ends, the grip at x = +L/2 turned T times.

    .build/task075/venv/bin/python Scripts/task077/view.py [--n 10] [--turns 1] [--length 8]
        [--at 0]

A PyVista (VTK) window. Left: the two bundles (P 生成り, Q 藍). Right, top: the yarn cut by
the plane x chosen with the slider, both bundles where they are (seen from the +x end:
y right, z up), with the circle through the two centroids. Right, bottom: P cut square to
its centroid's path at that x, with W (across) and T (toward Q); key b switches to Q. The
plane x is shown in the 3D view as a thin frame. Drag to turn, wheel to zoom. Keys: u from
above, y from the side, o oblique 30 deg, x along the axis (from the +x end), b P / Q.

The shapes come from yarn.py; nothing here changes them. Moving N or T solves again when
the slider is let go (the window waits; N = 10 takes about 40 s at T = 0.5, a minute at
T = 1 and much longer for more turns), unless .build/task077/cache holds that solve
(`yarn.py table` puts N = 10 at T = 0, 0.5, 1, 2, 3, 4 there); then it is read. The drawing (capsules with a shallow groove at
each joint, the silk sheen, the section drawing) is Task 075's and Task 076's.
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
import yarn as y  # noqa: E402


def _load_076_view():
    """Task 076's view.py (and through it Task 075's). All three files are called view.py,
    so it is loaded from its path under another name; the path it adds is taken out again
    so that this folder's files keep their names."""
    path = os.path.join(_HERE, "..", "task076", "view.py")
    saved = list(sys.path)
    spec = importlib.util.spec_from_file_location("task076_view", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.path[:] = saved
    return module


v076 = _load_076_view()
v075 = v076.v075
cr = y.cr
b = y.b
KINARI = v076.KINARI                   # 生成り: bundle P
AI = v076.AI                           # 藍: bundle Q
BACKGROUND = v076.BACKGROUND
INK = v076.INK
GUIDE = v076.GUIDE
FONT = v076.FONT
SILK = v076.SILK
COLOURS = {"P": KINARI, "Q": AI}
AS_076 = {"P": "A", "Q": "B"}          # 076's section drawing colours A 生成り, B 藍
N_RANGE = (1, 10)
TURN_STEP = 0.25


# ------------------------------------------------------------------------ drawing

def add_yarn(pl: pv.Plotter, yarn: y.Yarn, name: str = "yarn") -> None:
    for bd in yarn.bundles:
        caps = np.concatenate([ch.capsules for ch in bd.filaments])
        mesh = v075.capsules_mesh(caps, bd.filaments[0].radius)
        pl.add_mesh(mesh, color=COLOURS[bd.name], smooth_shading=True, name=f"{name}-{bd.name}", **SILK)


def add_cut(pl: pv.Plotter, yarn: y.Yarn, x: float, name: str = "cut") -> tuple[float, float, float, float]:
    """Both bundles in the plane x, drawn in the plane x = 0 (seen from +x: y right, z up),
    with the circle through the centroids and the centroids as dots. Returns the bounds."""
    d = yarn.setup.gauge.diameter
    rr = d / 2.0
    lo, hi = np.full(2, np.inf), np.full(2, -np.inf)
    cents = []
    for bd in yarn.bundles:
        pts = y.plane_cut(bd, x)
        discs, rims = [], []
        for yy, zz in pts:
            ring = v075._circle(yy, zz, rr)
            discs.append(pv.PolyData(ring, faces=np.array([len(ring)] + list(range(len(ring))))))
            rims.append(v075._polyline(ring, closed=True))
        pl.add_mesh(v075._merge(discs), color=COLOURS[bd.name], lighting=False, name=f"{name}-{bd.name}-discs")
        rim = (0.75, 0.78, 0.86) if bd.name == "Q" else INK
        pl.add_mesh(v075._merge(rims), color=rim, line_width=1.5, lighting=False, name=f"{name}-{bd.name}-rims")
        lo, hi = np.minimum(lo, pts.min(axis=0) - rr), np.maximum(hi, pts.max(axis=0) + rr)
        cents.append(pts.mean(axis=0))
    r = float(np.mean([np.linalg.norm(c) for c in cents]))
    guides = [v075._polyline(v075._circle(0.0, 0.0, r, 180), closed=True)] if r > 1e-9 * d else []
    tick = 0.25 * d
    guides += [v075._polyline(np.array([[0, -tick, 0], [0, tick, 0]])),
               v075._polyline(np.array([[0, 0, -tick], [0, 0, tick]]))]
    pl.add_mesh(v075._merge(guides), color=GUIDE, line_width=1.2, lighting=False, name=f"{name}-guides")
    dots = np.array([[0.0, c[0], c[1]] for c in cents])
    pl.add_points(dots, color=(0.85, 0.25, 0.15), point_size=9, render_points_as_spheres=True,
                  name=f"{name}-centroids")
    return (float(lo[0]), float(hi[0]), float(lo[1]), float(hi[1]))


def as_section(ply: y.PlySection) -> cr.Section:
    """The ply section in Task 076's form: across = W (right), z = toward the partner (up)."""
    return cr.Section(t=ply.x, centres=ply.centres, diameter=ply.diameter)


def add_ply(pl: pv.Plotter, ply: y.PlySection, which: str, name: str, label_size: int = 14) -> None:
    v076.add_section(pl, as_section(ply), AS_076[which], name, label_size=label_size)


def ply_bounds(ply: y.PlySection) -> tuple[float, float, float, float]:
    return v075.section_bounds(v076.as_075_section(as_section(ply)))


def cut_frame(x: float, size: float) -> pv.PolyData:
    """A square frame in the plane x around the axis."""
    h = size / 2
    pts = np.array([[x, -h, -h], [x, h, -h], [x, h, h], [x, -h, h]])
    return pv.PolyData(pts, lines=np.array([5, 0, 1, 2, 3, 0]))


def info_text(yarn: y.Yarn) -> str:
    s = yarn.setup
    g = s.gauge
    d = g.diameter
    big_d = s.round_diameter
    r = yarn.report
    m = y.measure(yarn)
    changes = "、".join(f"{q / d:+.1e}" for q in r.last_changes) or "—"
    pitch = f"{m.pitch / big_d:.3f} D" if math.isfinite(m.pitch) else "—"
    hand = {"Z": "Z 撚り（右ねじのらせん）", "S": "S 撚り（左ねじのらせん）", "-": "撚りなし"}[m.hand]
    return (f"ゲージ {g.name}（仮）: 束ごとに N = {g.filaments} 本、d_f = {d:.4f} mm、丸の D = {big_d / d:.3f} d_f\n"
            f"撚りの回数 T = {s.turns:g}（右端のつかみを x 軸のまわりに 2πT）　長さ L = {s.length / big_d:g} D"
            f"　カプセル 1 本あたり {s.capsules} 個\n"
            f"巻いた回数 {m.turns_wound:+.3f}（{hand}）　中央の 1/2 で: ピッチ {pitch}　r = {m.radius / big_d:.3f} D"
            f"　α = {m.alpha:.1f}°\n"
            f"P の断面（道に直交）: W/T = {m.ratio:.3f}（W {m.width / d:.3f}・T {m.thickness / d:.3f} d_f）"
            f"　Q {m.q_ratio:.3f}\n"
            f"Σℓ = {r.total_length / d:.3f} d_f（2NL の {m.total_over_2nl:.6f} 倍）"
            f"　最大めり込み {r.max_penetration / d:.1e} d_f\n"
            f"解くのにかかった時間 {r.seconds:.1f} 秒（{r.rounds} 回、L-BFGS-B {r.iterations} 反復）"
            f"　最後の Σℓ の変化 {changes} d_f\n"
            f"重さ・重力なし。全絹糸を同じ張力で引き、重ならない形のうち Σℓ が最も短いもの")


# ------------------------------------------------------------------------- cameras

def set_view(pl: pv.Plotter, kind: str, yarn: y.Yarn, zoom: float = 1.0) -> None:
    """Point the camera at the yarn. "top" and "side" are parallel views fitted to the
    length; "oblique" and "end" perspective."""
    span = yarn.setup.length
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

class YarnView:
    def __init__(self, n: int, turns: float, length_d: float, at_d: float) -> None:
        self.n, self.turns, self.length_d = n, turns, length_d
        self.at = at_d                  # the chosen plane x, in D from the middle
        self.which = "P"
        self.view = "oblique"
        self.yarn: y.Yarn | None = None
        self.cached = False
        self.pl = pv.Plotter(shape=(2, 2), groups=[(np.s_[:], 0)], col_weights=[2, 1],
                             window_size=(1700, 950), border=True, border_color=(0.7, 0.7, 0.7),
                             title="Task 077　束2本の撚り糸（絹糸のカプセルの鎖）")
        for r, col in ((0, 0), (0, 1), (1, 1)):
            self.pl.subplot(r, col)
            self.pl.set_background(BACKGROUND)
        self.pl.subplot(0, 0)
        self._build_widgets()
        self.solve(reset_camera=True)

    # ----------------------------------------------------------------- solving
    def setup(self) -> y.Setup:
        return y.make_setup(self.n, self.turns, self.length_d)

    def solve(self, reset_camera: bool = False) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        pl.add_text("解いています…", position=(20, 240), font_size=12, color=(0.7, 0.2, 0.1),
                    font_file=FONT, name="busy")
        pl.render()
        setup = self.setup()
        self.cached = os.path.exists(y.cache_path(setup))
        self.yarn = y.load_or_solve(setup)
        pl.remove_actor("busy")
        self.draw(reset_camera)

    def draw(self, reset_camera: bool = False) -> None:
        yarn = self.yarn
        pl = self.pl
        pl.subplot(0, 0)
        add_yarn(pl, yarn)
        v075.light_the_silk(pl)
        note = "\n（.build/task077/cache に残した解を読んだ。時間はそれを解いたときのもの）" if self.cached else ""
        pl.add_text(info_text(yarn) + note, position="upper_left", font_size=10, color=INK,
                    font_file=FONT, name="info")
        if reset_camera:
            set_view(pl, self.view, yarn, zoom=1.1 if self.view == "oblique" else 1.0)
        self.draw_sections()
        pl.subplot(0, 0)
        pl.render()

    def draw_sections(self) -> None:
        yarn = self.yarn
        pl = self.pl
        d = yarn.setup.gauge.diameter
        big_d = yarn.setup.round_diameter
        half = yarn.setup.length / 2
        x = float(np.clip(self.at * big_d, -half, half))
        # top: the plane x, both bundles
        pl.subplot(0, 1)
        for bd in ("P", "Q"):
            for part in ("discs", "rims"):
                pl.remove_actor(f"cut-{bd}-{part}")
        pl.remove_actor("cut-guides")
        pl.remove_actor("cut-centroids")
        bounds = add_cut(pl, yarn, x)
        r = float(np.mean([np.linalg.norm(y.centroid(bd, x)) for bd in yarn.bundles]))
        pl.add_text(f"面 x = {x / big_d:+.2f} D で切った撚り糸（+x の端から見る。y 右、z 上）\n"
                    f"赤い点は束の重心、青い円はその軌道（r = {r / big_d:.3f} D）",
                    position="upper_left", font_size=10, color=INK, font_file=FONT, name="cut-title")
        span = max(bounds[1] - bounds[0], bounds[3] - bounds[2]) * 1.1
        box = (-span / 2, span / 2, -span / 2, span / 2)
        v075.look_at_section(pl, box, (24, 24, 24, 70))
        # bottom: one bundle square to its path
        pl.subplot(1, 1)
        for part in ("discs", "rims", "guides", "dims", "label-w", "label-t", "label-d"):
            pl.remove_actor(f"ply-{part}")
        ply = y.ply_section(yarn, self.which, x)
        add_ply(pl, ply, self.which, "ply")
        other = "Q" if self.which == "P" else "P"
        pl.add_text(f"束 {self.which} の断面（重心の道に直交、x = {ply.x / big_d:+.2f} D）\n"
                    f"W = {ply.width / d:.3f} d_f（横）　T = {ply.thickness / d:.3f} d_f（{other} の向き、上）"
                    f"　W/T = {ply.ratio:.3f}",
                    position="upper_left", font_size=10, color=INK, font_file=FONT, name="ply-title")
        v075.look_at_section(pl, ply_bounds(ply), (24, 130, 46, 70))
        pl.subplot(0, 0)
        pl.add_mesh(cut_frame(x, 2.6 * big_d), color=(0.85, 0.25, 0.15), line_width=2.5,
                    lighting=False, name="frame")
        self.at = x / big_d

    # ---------------------------------------------------------------- widgets
    def _font_on(self, widget) -> None:
        rep = widget.GetRepresentation()
        if FONT:
            for prop in (rep.GetTitleProperty(), rep.GetLabelProperty()):
                prop.SetFontFamily(4)       # VTK_FONT_FILE
                prop.SetFontFile(FONT)

    def _build_widgets(self) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        common = dict(interaction_event="end", style="modern", title_height=0.022,
                      color=INK, title_color=INK)
        self.w_t = pl.add_slider_widget(self.on_turns, y.TURNS_RANGE, value=self.turns,
                                        title="撚りの回数 T（0.25 刻み）", pointa=(0.03, 0.08),
                                        pointb=(0.30, 0.08), fmt="%.2f", **common)
        self.w_n = pl.add_slider_widget(self.on_n, N_RANGE, value=self.n,
                                        title="束ごとの絹糸の本数 N", pointa=(0.36, 0.08),
                                        pointb=(0.60, 0.08), fmt="%.0f", **common)
        half = self.length_d / 2
        self.w_x = pl.add_slider_widget(self.on_at, (-half, half), value=self.at,
                                        title="右の断面の位置 x（中心から / D）",
                                        pointa=(0.66, 0.08), pointb=(0.97, 0.08), fmt="%.2f",
                                        **(common | dict(interaction_event="always")))
        for w in (self.w_t, self.w_n, self.w_x):
            self._font_on(w)
        pl.add_text("ドラッグで回転・ホイールで拡大　キー: u 上から / y 横から / o 斜め30° / "
                    "x 軸の向きから / b 右下の断面を P ⇄ Q\n"
                    "T・N のスライダは離したときに解き直す（そのあいだ窓は止まる。T が大きいほど長い）",
                    position=(20, 165), font_size=9, color=INK, font_file=FONT, name="keys")
        for key, kind in (("u", "top"), ("y", "side"), ("o", "oblique"), ("x", "end")):
            pl.add_key_event(key, lambda kind=kind: self.on_view(kind))
        pl.add_key_event("b", self.on_which)

    def _snap(self, name: str, value: float) -> None:
        widget = getattr(self, name, None)     # sliders call back once while being made
        if widget is not None:
            widget.GetRepresentation().SetValue(value)

    def on_turns(self, value: float) -> None:
        t = round(value / TURN_STEP) * TURN_STEP
        self._snap("w_t", t)
        if t != self.turns and self.yarn is not None:
            self.turns = t
            self.solve()

    def on_n(self, value: float) -> None:
        n = int(round(value))
        self._snap("w_n", n)
        if n != self.n and self.yarn is not None:
            self.n = n
            self.solve(reset_camera=True)

    def on_at(self, value: float) -> None:
        if self.yarn is not None and abs(value - self.at) > 1e-9:
            self.at = value
            self.draw_sections()
            self.pl.render()

    def on_which(self) -> None:
        self.which = "Q" if self.which == "P" else "P"
        self.draw_sections()
        self.pl.render()

    def on_view(self, kind: str) -> None:
        self.view = kind
        self.pl.subplot(0, 0)
        set_view(self.pl, kind, self.yarn, zoom=1.1 if kind == "oblique" else 1.0)
        self.pl.render()

    def show(self) -> None:
        self.pl.subplot(0, 0)
        self.pl.show()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=b.DEFAULT_GAUGE.filaments, help="filaments in each bundle N")
    ap.add_argument("--turns", type=float, default=y.DEFAULT_TURNS, help="turns of the grip T (0-4)")
    ap.add_argument("--length", type=float, default=y.DEFAULT_LENGTH_IN_D, help="length L, in D")
    ap.add_argument("--at", type=float, default=0.0, help="the chosen plane x, in D from the middle")
    a = ap.parse_args(argv)
    YarnView(a.n, a.turns, a.length, a.at).show()


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
