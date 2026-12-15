"""Task 076 view: two taut threads crossing, each N silk filaments (chains of capsules).

    .build/task075/venv/bin/python Scripts/task076/view.py [--n 10] [--angle 90] [--h 0]
        [--length 8] [--at 1]

A PyVista (VTK) window. Left: the two threads (A along x, 生成り; B at theta to it, 藍).
Right, top: A's cross-section at the middle of the crossing. Right, bottom: the section at
the position chosen with the slider (A's; key b switches to B's). The cut is shown in the
3D view as a thin frame. Drag to turn, wheel to zoom. Keys: u from above, y from the side,
o oblique 30 deg, x along A, b section of A / B.

The shapes come from crossing.py; nothing here changes them. Moving N, theta or h solves
again when the slider is let go (a few seconds for N = 10; the window waits). The drawing
(capsules with a shallow groove at each joint, the silk sheen) is Task 075's.
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys

import numpy as np
import pyvista as pv

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import crossing as cr  # noqa: E402


def _load_075_view():
    """Task 075's view.py (capsules, fonts, colours, the section drawing). Both files are
    called view.py, so it is loaded from its path under another name."""
    path = os.path.join(_HERE, "..", "task075", "view.py")
    spec = importlib.util.spec_from_file_location("task075_view", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v075 = _load_075_view()

b = cr.b
KINARI = v075.KINARI                   # 生成り: thread A
AI = (0.12, 0.21, 0.42)                # 藍 (a deep indigo): thread B
BACKGROUND = v075.BACKGROUND
INK = v075.INK
GUIDE = v075.GUIDE
FONT = v075.FONT
SILK = v075.SILK
KEY_LIGHT = v075.KEY_LIGHT
SHEEN_LIGHT = v075.SHEEN_LIGHT
SHEEN_TILT = v075.SHEEN_TILT
N_RANGE = (1, 20)                      # N = 30 takes about 3 minutes to solve
H_RANGE = (0.0, 1.25)                  # h / D
COLOURS = {"A": KINARI, "B": AI}


# ------------------------------------------------------------------------ drawing

def add_threads(pl: pv.Plotter, c: cr.Crossing, name: str = "thread") -> None:
    for th in c.threads:
        caps = np.concatenate([ch.capsules for ch in th.filaments])
        mesh = v075.capsules_mesh(caps, th.filaments[0].radius)
        pl.add_mesh(mesh, color=COLOURS[th.name], smooth_shading=True, name=f"{name}-{th.name}", **SILK)


def light_the_silk(pl: pv.Plotter, axes: list[np.ndarray]) -> None:
    """Task 075's silk light, once for each thread's axis.

    Task 075 keeps a sheen light at the camera's direction mirrored across the plane
    square to the threads, so that the half vector is square to them and a streak runs
    along every filament. With two threads at an angle there are two such planes, so there
    is one sheen light for each, at half of Task 075's strength.
    """
    pl.remove_all_lights()
    pl.add_light(pv.Light(position=(-0.6, 0.8, 1.0), focal_point=(0.0, 0.0, 0.0),
                          light_type="camera light", intensity=KEY_LIGHT))
    lights = []
    for _ in axes:
        sheen = pv.Light(light_type="scene light", intensity=SHEEN_LIGHT / len(axes) * 1.4)
        sheen.positional = False
        pl.add_light(sheen)
        lights.append(sheen)
    ren = pl.renderer

    def follow(*_):
        cam = ren.GetActiveCamera()
        f = np.array(cam.GetFocalPoint())
        to_eye = np.array(cam.GetPosition()) - f
        to_eye /= np.linalg.norm(to_eye)
        up = np.array(cam.GetViewUp())
        for axis, sheen in zip(axes, lights):
            m = to_eye - 2.0 * (to_eye @ axis) * axis + SHEEN_TILT * up
            sheen.focal_point = tuple(f)
            sheen.position = tuple(f + m / np.linalg.norm(m))

    ren.AddObserver("StartEvent", follow)


def as_075_section(sec: cr.Section) -> b.CrossSection:
    """The section in Task 075's form (centred on its outline), for 075's drawing."""
    cy, cz = sec.centre
    return b.CrossSection(centres=sec.centres - np.array([cy, cz]), diameter=sec.diameter,
                          rows=0, max_rows=0, layout="", row_counts=(), note="")


def add_section(pl: pv.Plotter, sec: cr.Section, thread: str, name: str,
                label_size: int = 14) -> None:
    v075.add_section(pl, as_075_section(sec), label_size=label_size, name=name)
    pl.actors[name + "-discs"].prop.color = COLOURS[thread]
    if thread == "B":
        pl.actors[name + "-rims"].prop.color = (0.75, 0.78, 0.86)


def section_text(c: cr.Crossing, th: cr.CrossedThread, sec: cr.Section, where: str) -> str:
    d = sec.diameter
    big_d = c.setup.round_diameter
    return (f"糸 {th.name} の断面（{where}、中心から {sec.t / big_d:+.2f} D）\n"
            f"W = {sec.width / d:.3f} d_f　T = {sec.thickness / d:.3f} d_f　W/T = {sec.ratio:.3f}")


def cut_frame(th: cr.CrossedThread, t: float, size: float) -> pv.PolyData:
    """A square frame in the plane square to the thread's axis at t, around its centre line."""
    centre = t * th.axis + th.end_height * cr.ZUP
    a, z = th.across * size / 2, cr.ZUP * size / 2
    pts = np.array([centre - a - z, centre + a - z, centre + a + z, centre - a + z])
    return pv.PolyData(pts, lines=np.array([5, 0, 1, 2, 3, 0]))


def info_text(c: cr.Crossing) -> str:
    s = c.setup
    g = s.gauge
    d = g.diameter
    big_d = s.round_diameter
    r = c.report
    sec = cr.section_at(c.a, 0.0)
    back = cr.round_again_at(c.a)
    caps = sum(ch.count for th in c.threads for ch in th.filaments)
    changes = "、".join(f"{q / d:+.1e}" for q in r.last_changes) or "—"
    return (f"ゲージ {g.name}（仮）: N = {g.filaments} 本、d_f = {d:.4f} mm、丸の D = {big_d / d:.3f} d_f\n"
            f"角 θ = {s.angle:g}°　押し込み h = {s.push / big_d:.2f} D　長さ L = {s.length / big_d:g} D"
            f"　カプセル {caps} 個\n"
            f"交差の中心の A: W/T = {sec.ratio:.3f}（W {sec.width / d:.3f}・T {sec.thickness / d:.3f} d_f）"
            f"　W/T ≤ {cr.ROUND_AGAIN} に戻るのは中心から {back / big_d:.2f} D\n"
            f"Σℓ = {r.total_length / d:.3f} d_f（2NL の {r.total_length / (2 * g.filaments * s.length):.6f} 倍）"
            f"　最大めり込み {r.max_penetration / d:.1e} d_f\n"
            f"解くのにかかった時間 {r.seconds:.1f} 秒（{r.rounds} 回、L-BFGS-B {r.iterations} 反復）"
            f"　最後の Σℓ の変化 {changes} d_f\n"
            f"重さ・重力なし。全絹糸を同じ張力で引き、重ならない形のうち Σℓ が最も短いもの")


# ------------------------------------------------------------------------- cameras

def set_view(pl: pv.Plotter, kind: str, c: cr.Crossing, zoom: float = 1.0) -> None:
    """Point the camera at the crossing. "top" is parallel; the others perspective."""
    s = c.setup
    span = s.length
    if kind == "end":
        v, up = np.array([1.0, 0.0, 0.0]), (0.0, 0.0, 1.0)
    elif kind == "side":
        v, up = np.array([0.0, -1.0, 0.0]), (0.0, 0.0, 1.0)
    else:
        v, up = v075.view_direction(kind)
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(v * span * 3.0)
    pl.camera.up = up
    if kind == "top":
        pl.enable_parallel_projection()
        pl.reset_camera()
        pl.camera.parallel_scale = span / 2 * 1.05 / min(1.0, v075.viewport_aspect(pl))
    else:
        pl.disable_parallel_projection()
        pl.reset_camera()
        pl.camera.zoom(zoom)


# --------------------------------------------------------------------- the window

class CrossingView:
    def __init__(self, n: int, angle: float, h: float, length_d: float, at_d: float) -> None:
        self.n, self.angle, self.h, self.length_d = n, angle, h, length_d
        self.at = at_d                  # position of the chosen section, in D from the middle
        self.which = "A"
        self.view = "oblique"
        self.crossing: cr.Crossing | None = None
        self.pl = pv.Plotter(shape=(2, 2), groups=[(np.s_[:], 0)], col_weights=[2, 1],
                             window_size=(1700, 950), border=True, border_color=(0.7, 0.7, 0.7),
                             title="Task 076　張った糸2本の交差（絹糸のカプセルの鎖）")
        for r, col in ((0, 0), (0, 1), (1, 1)):
            self.pl.subplot(r, col)
            self.pl.set_background(BACKGROUND)
        self.pl.subplot(0, 0)
        self._build_widgets()
        self.solve(reset_camera=True)

    # ----------------------------------------------------------------- solving
    def setup(self) -> cr.Setup:
        return cr.make_setup(self.n, self.angle, self.h, self.length_d)

    def solve(self, reset_camera: bool = False) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        pl.add_text("解いています…", position=(20, 240), font_size=12, color=(0.7, 0.2, 0.1),
                    font_file=FONT, name="busy")
        pl.render()
        self.crossing = cr.solve(self.setup())
        pl.remove_actor("busy")
        self.draw(reset_camera)

    def draw(self, reset_camera: bool = False) -> None:
        c = self.crossing
        pl = self.pl
        pl.subplot(0, 0)
        add_threads(pl, c)
        light_the_silk(pl, [th.axis for th in c.threads])
        pl.add_text(info_text(c), position="upper_left", font_size=10, color=INK,
                    font_file=FONT, name="info")
        if reset_camera:
            set_view(pl, self.view, c, zoom=1.25 if self.view == "oblique" else 1.0)
        self.draw_sections()
        pl.subplot(0, 0)
        pl.render()

    def draw_sections(self) -> None:
        c = self.crossing
        pl = self.pl
        d = c.setup.gauge.diameter
        big_d = c.setup.round_diameter
        th = c.a if self.which == "A" else c.b
        half = th.stations[-1]
        t = float(np.clip(self.at * big_d, -half, half))
        secs = [(c.a, cr.section_at(c.a, 0.0), "交差の中心", "sec-mid"),
                (th, cr.section_at(th, t), "スライダの位置", "sec-at")]
        bounds = [v075.section_bounds(as_075_section(s)) for _, s, _, _ in secs]
        span = max(max(r - l, tp - bt) for l, r, bt, tp in bounds)
        q = None
        for (thr, sec, where, name), (row, col) in zip(secs, ((0, 1), (1, 1))):
            pl.subplot(row, col)
            for part in ("discs", "rims", "guides", "dims", "label-w", "label-t", "label-d"):
                pl.remove_actor(f"{name}-{part}")
            add_section(pl, sec, thr.name, name)
            pl.add_text(section_text(c, thr, sec, where), position="upper_left", font_size=10,
                        color=INK, font_file=FONT, name=name + "-title")
            l_, r_, bt, tp = v075.section_bounds(as_075_section(sec))
            mid_y, mid_z = (l_ + r_) / 2, (bt + tp) / 2
            box = (mid_y - span / 2, mid_y + span / 2, mid_z - span / 2, mid_z + span / 2)
            q = v075.look_at_section(pl, box, (24, 130, 46, 70), scale=q)
        pl.subplot(0, 0)
        pl.add_mesh(cut_frame(th, t, 1.3 * big_d), color=(0.85, 0.25, 0.15), line_width=2.5,
                    lighting=False, name="cut")
        self.at = t / big_d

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
        self.w_n = pl.add_slider_widget(self.on_n, N_RANGE, value=self.n,
                                        title="絹糸の本数 N（ゲージ）", pointa=(0.03, 0.08),
                                        pointb=(0.23, 0.08), fmt="%.0f", **common)
        self.w_a = pl.add_slider_widget(self.on_angle, cr.ANGLE_RANGE, value=self.angle,
                                        title="角 θ（度）", pointa=(0.27, 0.08),
                                        pointb=(0.47, 0.08), fmt="%.0f", **common)
        self.w_h = pl.add_slider_widget(self.on_h, H_RANGE, value=self.h,
                                        title="押し込み h / D", pointa=(0.51, 0.08),
                                        pointb=(0.71, 0.08), fmt="%.2f", **common)
        half = self.length_d / 2
        self.w_t = pl.add_slider_widget(self.on_at, (-half, half), value=self.at,
                                        title="右下の断面の位置（中心から / D）",
                                        pointa=(0.75, 0.08), pointb=(0.97, 0.08), fmt="%.2f",
                                        **(common | dict(interaction_event="always")))
        for w in (self.w_n, self.w_a, self.w_h, self.w_t):
            self._font_on(w)
        pl.add_text("ドラッグで回転・ホイールで拡大　キー: u 上から / y 横から / o 斜め30° / "
                    "x A の軸の向きから / b 右下の断面を A ⇄ B\n"
                    "N・θ・h のスライダは離したときに解き直す（N = 10 で数秒、そのあいだ窓は止まる）",
                    position=(20, 165), font_size=9, color=INK, font_file=FONT, name="keys")
        for key, kind in (("u", "top"), ("y", "side"), ("o", "oblique"), ("x", "end")):
            pl.add_key_event(key, lambda kind=kind: self.on_view(kind))
        pl.add_key_event("b", self.on_which)

    def _snap(self, name: str, value: float) -> None:
        widget = getattr(self, name, None)     # sliders call back once while being made
        if widget is not None:
            widget.GetRepresentation().SetValue(value)

    def on_n(self, value: float) -> None:
        n = int(round(value))
        self._snap("w_n", n)
        if n != self.n and self.crossing is not None:
            self.n = n
            self.solve(reset_camera=True)

    def on_angle(self, value: float) -> None:
        a = float(round(value))
        self._snap("w_a", a)
        if a != self.angle and self.crossing is not None:
            self.angle = a
            self.solve()

    def on_h(self, value: float) -> None:
        h = round(value, 2)
        self._snap("w_h", h)
        if h != self.h and self.crossing is not None:
            self.h = h
            self.solve()

    def on_at(self, value: float) -> None:
        if self.crossing is not None and abs(value - self.at) > 1e-9:
            self.at = value
            self.draw_sections()
            self.pl.render()

    def on_which(self) -> None:
        self.which = "B" if self.which == "A" else "A"
        self.draw_sections()
        self.pl.render()

    def on_view(self, kind: str) -> None:
        self.view = kind
        self.pl.subplot(0, 0)
        set_view(self.pl, kind, self.crossing, zoom=1.25 if kind == "oblique" else 1.0)
        self.pl.render()

    def show(self) -> None:
        self.pl.subplot(0, 0)
        self.pl.show()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=b.DEFAULT_GAUGE.filaments, help="filaments N")
    ap.add_argument("--angle", type=float, default=cr.DEFAULT_ANGLE, help="theta, degrees (30-90)")
    ap.add_argument("--h", type=float, default=0.0, help="push h, in D")
    ap.add_argument("--length", type=float, default=cr.DEFAULT_LENGTH_IN_D, help="length L, in D")
    ap.add_argument("--at", type=float, default=1.0, help="the chosen section, in D from the middle")
    a = ap.parse_args(argv)
    CrossingView(a.n, a.angle, a.h, a.length, a.at).show()


if __name__ == "__main__":
    main()
