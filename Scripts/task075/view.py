"""Task 075 view: one braiding thread of N silk filaments, each a chain of capsules.

    .build/task075/venv/bin/python Scripts/task075/view.py [--n 10] [--rows M]
        [--spacing 1.0] [--length 10] [--hex-at-max]

A PyVista (VTK) window. Left: the thread, pulled taut from both ends. Right: its
cross-section with the outline's width W and thickness T. Drag to turn, wheel to zoom.
Sliders: filaments N (the gauge), row count m (1 = flat ribbon ... m_max = round) and the
capsule centre spacing s. The check box switches the round end (m = m_max) between the
best known circle packing and the hexagonal rows. Keys: u from above, y from the side,
o oblique 30 deg, x along the axis.

The shapes come from bundle.py; nothing here changes them. The only liberty taken in
drawing is a shallow groove at each capsule joint (SEAM), so that the capsules of a
straight chain can be told apart.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
import pyvista as pv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundle as b  # noqa: E402

KINARI = (0.94, 0.91, 0.83)            # 生成り
BACKGROUND = (0.87, 0.87, 0.86)        # light grey
INK = (0.22, 0.22, 0.24)
GUIDE = (0.45, 0.55, 0.70)             # outline box and the enclosing circle
SEAM = 0.18                            # groove at each joint: capsule axis shortened by
                                       # SEAM * radius at each end (depth ~1.6% of radius)
SILK = dict(ambient=0.30, diffuse=0.68, specular=1.0, specular_power=100.0)
KEY_LIGHT = 0.6                        # from the camera's upper left: the form
SHEEN_LIGHT = 0.4                      # the camera mirrored across the plane square to the
SHEEN_TILT = 0.5                       # threads, tipped up: the streak along each filament


def japanese_font() -> str | None:
    """A font file with Japanese glyphs (VTK's own fonts have none).

    VTK draws nothing with the system's Hiragino (.ttc, a font collection), so a single
    .ttf is used.
    """
    for path in ("/Library/Fonts/Arial Unicode.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"):
        if os.path.exists(path):
            return path
    return None


FONT = japanese_font()


# ------------------------------------------------------------------------ capsules

def capsule_template(segments: int = 16, cap_rings: int = 5):
    """Unit capsule along +x: (unit offsets (P, 3), end flag (P,), quad faces (F, 4)).

    A point sits at  start + radius * offset + flag * axis_length * x.  The offsets are
    also the surface normals.
    """
    beta = np.linspace(0.0, 2.0 * math.pi, segments, endpoint=False)
    rings = [(a, 0.0) for a in np.linspace(0.0, math.pi / 2, cap_rings + 1)]
    rings += [(a, 1.0) for a in np.linspace(math.pi / 2, math.pi, cap_rings + 1)]
    offsets, flags = [], []
    for a, t in rings:
        for bt in beta:
            offsets.append((-math.cos(a), math.sin(a) * math.cos(bt), math.sin(a) * math.sin(bt)))
            flags.append(t)
    faces = []
    for q in range(len(rings) - 1):
        for k in range(segments):
            k2 = (k + 1) % segments
            faces.append((q * segments + k, q * segments + k2,
                          (q + 1) * segments + k2, (q + 1) * segments + k))
    return np.array(offsets), np.array(flags), np.array(faces)


def _rotations(u: np.ndarray) -> np.ndarray:
    """(M, 3, 3) rotations taking +x to each unit vector u (Rodrigues)."""
    x = np.array([1.0, 0.0, 0.0])
    v = np.cross(np.broadcast_to(x, u.shape), u)
    c = u @ x
    vx = np.zeros((len(u), 3, 3))
    vx[:, 0, 1], vx[:, 0, 2] = -v[:, 2], v[:, 1]
    vx[:, 1, 0], vx[:, 1, 2] = v[:, 2], -v[:, 0]
    vx[:, 2, 0], vx[:, 2, 1] = -v[:, 1], v[:, 0]
    k = np.where(c > -1 + 1e-12, 1.0 / (1.0 + c), 0.0)
    rot = np.eye(3)[None] + vx + vx @ vx * k[:, None, None]
    flip = c <= -1 + 1e-12
    rot[flip] = np.diag([-1.0, -1.0, 1.0])
    return rot


def capsules_mesh(capsules: np.ndarray, radius: float, seam: float = SEAM,
                  segments: int = 16, cap_rings: int = 5) -> pv.PolyData:
    """One mesh of capsules (M, 2, 3) of this radius, each its own closed surface."""
    off, flag, faces = capsule_template(segments, cap_rings)
    a, bb = capsules[:, 0], capsules[:, 1]
    axis = bb - a
    length = np.linalg.norm(axis, axis=1)
    u = axis / length[:, None]
    rot = _rotations(u)
    trim = np.minimum(seam * radius, length / 2.0 * 0.9)
    start = a + u * trim[:, None]
    run = length - 2.0 * trim
    normals = np.einsum("mij,pj->mpi", rot, off)
    pts = start[:, None, :] + radius * normals + (flag[None, :, None] * run[:, None, None]) * u[:, None, :]
    m, p = len(capsules), len(off)
    f = faces[None, :, :] + (np.arange(m) * p)[:, None, None]
    cells = np.concatenate([np.full((m, len(faces), 1), 4), f], axis=2).ravel()
    mesh = pv.PolyData(pts.reshape(-1, 3), cells)
    mesh.point_data["Normals"] = normals.reshape(-1, 3)
    mesh.point_data.active_normals_name = "Normals"
    return mesh


def thread_mesh(thread: b.Thread, seam: float = SEAM, segments: int = 16,
                cap_rings: int = 5) -> pv.PolyData:
    caps = np.concatenate([ch.capsules for ch in thread.filaments])
    return capsules_mesh(caps, thread.filaments[0].radius, seam, segments, cap_rings)


def add_thread(pl: pv.Plotter, thread: b.Thread, name: str = "thread", **kw) -> None:
    pl.add_mesh(thread_mesh(thread, **kw), color=KINARI, smooth_shading=True, name=name,
                **SILK)


def light_the_silk(pl: pv.Plotter) -> None:
    """Light the current renderer for silk: a key light for the form, and a sheen light.

    Silk shines in a sharp streak along each filament. With plain Phong shading a
    cylinder shows that streak only when the half vector between light and eye is square
    to its axis, so the sheen light is kept, at every render, at the camera's direction
    mirrored across the plane square to the threads (x), tipped toward the camera's up.
    Then the half vector is always square to the threads, and the streak sits a little
    above the middle of every filament from any view. The threads run along x.
    """
    pl.remove_all_lights()
    pl.add_light(pv.Light(position=(-0.6, 0.8, 1.0), focal_point=(0.0, 0.0, 0.0),
                          light_type="camera light", intensity=KEY_LIGHT))
    sheen = pv.Light(light_type="scene light", intensity=SHEEN_LIGHT)
    sheen.positional = False
    pl.add_light(sheen)
    ren = pl.renderer

    def follow(*_):
        cam = ren.GetActiveCamera()
        f = np.array(cam.GetFocalPoint())
        to_eye = np.array(cam.GetPosition()) - f
        to_eye /= np.linalg.norm(to_eye)
        m = np.array([-to_eye[0], to_eye[1], to_eye[2]]) + SHEEN_TILT * np.array(cam.GetViewUp())
        sheen.focal_point = tuple(f)
        sheen.position = tuple(f + m / np.linalg.norm(m))

    ren.AddObserver("StartEvent", follow)


# ------------------------------------------------------------------- cross-section

def _circle(cy: float, cz: float, r: float, res: int = 72) -> np.ndarray:
    t = np.linspace(0.0, 2.0 * math.pi, res, endpoint=False)
    return np.column_stack([np.zeros(res), cy + r * np.cos(t), cz + r * np.sin(t)])


def _polyline(points: np.ndarray, closed: bool = False) -> pv.PolyData:
    n = len(points)
    ids = list(range(n)) + ([0] if closed else [])
    return pv.PolyData(points, lines=np.array([len(ids)] + ids))


def _merge(meshes: list[pv.PolyData]) -> pv.PolyData:
    out = meshes[0]
    for m in meshes[1:]:
        out = out.merge(m)
    return out


def add_section(pl: pv.Plotter, sec: b.CrossSection, label_size: int = 16,
                name: str = "section") -> None:
    """Draw the cross-section in the plane x = 0 (seen from +x: y right, z up)."""
    d = sec.diameter
    r = d / 2.0
    discs, rims = [], []
    for y, z in sec.centres:
        ring = _circle(y, z, r)
        discs.append(pv.PolyData(ring, faces=np.array([len(ring)] + list(range(len(ring))))))
        rims.append(_polyline(ring, closed=True))
    pl.add_mesh(_merge(discs), color=KINARI, lighting=False, name=name + "-discs")
    pl.add_mesh(_merge(rims), color=INK, line_width=1.5, lighting=False, name=name + "-rims")
    w, t = sec.width, sec.thickness
    y0, z0 = -w / 2, -t / 2
    box = np.array([[0, y0, z0], [0, -y0, z0], [0, -y0, -z0], [0, y0, -z0]], dtype=float)
    guides = [_polyline(box, closed=True)]
    if sec.enclosing_diameter is not None:
        cy, cz = sec.enclosing_centre
        guides.append(_polyline(_circle(cy, cz, sec.enclosing_diameter / 2, 180), closed=True))
    pl.add_mesh(_merge(guides), color=GUIDE, line_width=1.2, lighting=False, name=name + "-guides")
    size = max(w, t)
    gap, tick = 0.08 * size + 0.15 * d, 0.03 * size + 0.05 * d
    wy = z0 - gap
    tx = -y0 + gap
    dims = [
        _polyline(np.array([[0, y0, wy], [0, -y0, wy]])),
        _polyline(np.array([[0, y0, wy - tick], [0, y0, wy + tick]])),
        _polyline(np.array([[0, -y0, wy - tick], [0, -y0, wy + tick]])),
        _polyline(np.array([[0, tx, z0], [0, tx, -z0]])),
        _polyline(np.array([[0, tx - tick, z0], [0, tx + tick, z0]])),
        _polyline(np.array([[0, tx - tick, -z0], [0, tx + tick, -z0]])),
    ]
    pl.add_mesh(_merge(dims), color=INK, line_width=1.5, lighting=False, name=name + "-dims")
    common = dict(font_size=label_size, text_color=INK, shape_opacity=0.0, show_points=False,
                  always_visible=True, font_file=FONT)
    pl.add_point_labels(np.array([[0.0, 0.0, wy - 1.6 * tick]]), [f"W = {w / d:.3f} d_f"],
                        justification_horizontal="center", justification_vertical="top",
                        name=name + "-label-w", **common)
    pl.add_point_labels(np.array([[0.0, tx + 1.6 * tick, 0.0]]), [f"T = {t / d:.3f} d_f"],
                        justification_horizontal="left", justification_vertical="center",
                        name=name + "-label-t", **common)
    if sec.enclosing_diameter is not None:
        cy, cz = sec.enclosing_centre
        rr = sec.enclosing_diameter / 2
        spot = np.array([[0.0, cy, cz + rr + 0.6 * tick]])
        pl.add_point_labels(spot, [f"D = {sec.enclosing_diameter / d:.3f} d_f"],
                            justification_horizontal="center", justification_vertical="bottom",
                            name=name + "-label-d", **common)


def fixed_title(pl: pv.Plotter, text: str, font_size: int = 15, name: str | None = None) -> None:
    """Text at the top left of the current viewport at a fixed size (the corner annotation
    that add_text uses for "upper_left" scales its font with the viewport)."""
    _, h = viewport_pixels(pl)
    actor = pl.add_text(text, position=(10, h - 8), font_size=font_size, color=INK,
                        font_file=FONT, name=name)
    actor.GetTextProperty().SetVerticalJustificationToTop()


def wrap(text: str, width: int = 26) -> str:
    """Break a note at its 「、」 so that no line is much longer than width characters."""
    lines, line = [], ""
    for i, part in enumerate(text.split("、")):
        piece = part if i == 0 else "、" + part
        if line and len(line) + len(piece) > width:
            lines.append(line)
            piece = piece.lstrip("、")
            line = "　" + piece
        else:
            line += piece
    return "\n".join(lines + [line])


def section_title(sec: b.CrossSection, width: int | None = None) -> str:
    note = sec.note if width is None else wrap(sec.note, width)
    return (f"N = {sec.filaments}　段数 m = {sec.rows} / {sec.max_rows}\n{note}\n"
            f"W/d_f = {sec.width / sec.diameter:.3f}　T/d_f = {sec.thickness / sec.diameter:.3f}"
            f"　W/T = {sec.width / sec.thickness:.3f}")


def section_bounds(sec: b.CrossSection) -> tuple[float, float, float, float]:
    """(left, right, bottom, top) in (y, z) of the circles, the guides and the dimension lines."""
    d = sec.diameter
    left, right = -sec.width / 2, sec.width / 2
    bottom, top = -sec.thickness / 2, sec.thickness / 2
    if sec.enclosing_diameter is not None:
        cy, cz = sec.enclosing_centre
        rr = sec.enclosing_diameter / 2
        left, right = min(left, cy - rr), max(right, cy + rr)
        bottom, top = min(bottom, cz - rr), max(top, cz + rr + 0.12 * sec.enclosing_diameter)
    size = max(sec.width, sec.thickness)
    reach = 0.11 * size + 0.2 * d       # the dimension lines (see add_section)
    return (left, max(right, sec.width / 2 + reach), min(bottom, -sec.thickness / 2 - reach), top)


# room in pixels around the section for the labels (left, right, bottom, top)
SECTION_PADDING = (24, 130, 46, 40)


def look_at_section(pl: pv.Plotter, bounds: tuple[float, float, float, float],
                    padding: tuple[int, int, int, int] = SECTION_PADDING,
                    scale: float | None = None) -> float:
    """Parallel view from +x (y right, z up) that fits bounds with this many pixels to
    spare on each side. Returns the world size of one pixel (pass it back as scale to
    draw other sections at the same scale)."""
    left, right, bottom, top = bounds
    vw, vh = viewport_pixels(pl)
    pl_, pr, pb, pt = padding
    q = max((right - left) / max(1.0, vw - pl_ - pr), (top - bottom) / max(1.0, vh - pb - pt))
    q = q if scale is None else max(q, scale)
    cy = (left + right) / 2 - (pl_ - pr) / 2 * q      # centre the content in the padded area
    cz = (bottom + top) / 2 - (pb - pt) / 2 * q
    half = q * vh / 2
    pl.enable_parallel_projection()
    pl.camera.focal_point = (0.0, cy, cz)
    pl.camera.position = (1000.0 * half, cy, cz)
    pl.camera.up = (0.0, 0.0, 1.0)
    pl.camera.parallel_scale = half
    pl.camera.clipping_range = (100.0 * half, 10000.0 * half)
    return q


def viewport_pixels(pl: pv.Plotter) -> tuple[float, float]:
    x0, y0, x1, y1 = pl.renderer.GetViewport()
    w, h = pl.window_size
    return (x1 - x0) * w, (y1 - y0) * h


def viewport_aspect(pl: pv.Plotter) -> float:
    x0, y0, x1, y1 = pl.renderer.GetViewport()
    w, h = pl.window_size
    return (x1 - x0) * w / max(1e-9, (y1 - y0) * h)


# ------------------------------------------------------------------------- cameras

OBLIQUE_DEG = 30.0


def view_direction(kind: str) -> tuple[np.ndarray, tuple[float, float, float]]:
    """Unit vector from the thread toward the camera, and the camera's up."""
    if kind == "top":
        return np.array([0.0, 0.0, 1.0]), (0.0, 1.0, 0.0)
    if kind == "side":
        return np.array([0.0, -1.0, 0.0]), (0.0, 0.0, 1.0)
    if kind == "end":
        return np.array([1.0, 0.0, 0.0]), (0.0, 0.0, 1.0)
    # oblique: look down 30 deg from the horizontal, turned 30 deg from square-on
    # toward the +x end, so the top, the side and the cut end all show
    a = math.radians(OBLIQUE_DEG)
    h = np.array([math.sin(a), -math.cos(a), 0.0])
    return h * math.cos(a) + np.array([0.0, 0.0, math.sin(a)]), (0.0, 0.0, 1.0)


def set_view(pl: pv.Plotter, kind: str, thread: b.Thread, parallel: bool | None = None,
             half_height: float | None = None, zoom: float = 1.0) -> None:
    """Point the camera. "top" and "side" are parallel views fitted to the whole length
    (or to half_height); "oblique" and "end" are perspective views."""
    v, up = view_direction(kind)
    flat = kind in ("top", "side") if parallel is None else parallel
    span = max(thread.length, thread.width, thread.thickness)
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(v * span * 3.0)
    pl.camera.up = up
    if flat:
        pl.enable_parallel_projection()
        pl.reset_camera()
        across = thread.width if kind == "top" else thread.thickness
        fit = max(thread.length / 2 * 1.06 / viewport_aspect(pl), across * 0.8)
        pl.camera.parallel_scale = fit if half_height is None else half_height
    else:
        pl.disable_parallel_projection()
        pl.reset_camera()
        pl.camera.zoom(zoom)


# --------------------------------------------------------------------- the window

class ThreadView:
    def __init__(self, n: int, rows: int | None, spacing: float, length_d: float,
                 round_at_max: bool) -> None:
        self.n = n
        self.m = b.max_rows(n) if rows is None else rows
        self.s = spacing            # in d_f
        self.length_d = length_d    # in D
        self.round_at_max = round_at_max
        self.view = "oblique"
        self.pl = pv.Plotter(shape=(1, 2), col_weights=[2, 1], window_size=(1600, 900),
                             title="Task 075　組紐の糸1本＝絹糸のカプセルの鎖")
        self.pl.set_background(BACKGROUND)
        self.pl.subplot(0, 0)
        light_the_silk(self.pl)
        self._build_widgets()
        self.rebuild(reset_camera=True)

    # ----------------------------------------------------------------- thread
    def thread(self) -> b.Thread:
        g = b.gauge_for(self.n)
        big_d = b.round_ratio(self.n) * g.diameter
        return b.build_thread(g, rows=self.m, spacing=self.s * g.diameter,
                              length=self.length_d * big_d, round_at_max=self.round_at_max)

    def info(self, t: b.Thread) -> str:
        g = t.gauge
        sec = t.section
        caps = sum(ch.count for ch in t.filaments)
        return (f"ゲージ {g.name}（仮）: N = {g.filaments} 本、d_f = {g.diameter:.4f} mm"
                f"（丸の D = {t.round_diameter:.2f} mm になる仮の値）\n"
                f"並び: {sec.note}\n"
                f"W = {sec.width:.3f} mm（{sec.width / g.diameter:.3f} d_f）　"
                f"T = {sec.thickness:.3f} mm（{sec.thickness / g.diameter:.3f} d_f）　"
                f"W/T = {sec.width / sec.thickness:.3f}\n"
                f"長さ L = {t.length:.1f} mm（{self.length_d:g} D）　"
                f"カプセルの中心間 s = {t.spacing / g.diameter:.3f} d_f"
                f"（{t.filaments[0].count} 個 × {g.filaments} 本 = {caps} 個）\n"
                f"撚りなし。両端を左右から引いて張っただけ（中心線は直線）")

    def rebuild(self, reset_camera: bool = False) -> None:
        t = self.thread()
        pl = self.pl
        pl.subplot(0, 0)
        add_thread(pl, t)
        pl.add_text(self.info(t), position="upper_left", font_size=11, color=INK,
                    font_file=FONT, name="info")
        if reset_camera:
            set_view(pl, self.view, t)
        pl.subplot(0, 1)
        for part in ("discs", "rims", "guides", "dims", "label-w", "label-t", "label-d"):
            pl.remove_actor(f"section-{part}")
        add_section(pl, t.section, label_size=14)
        pl.add_text(section_title(t.section), position="upper_left", font_size=10, color=INK,
                    font_file=FONT, name="section-title")
        look_at_section(pl, section_bounds(t.section), (24, 130, 46, 70))
        pl.subplot(0, 0)
        self.thread_now = t
        pl.render()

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
        self.w_n = pl.add_slider_widget(self.on_n, (b.FILAMENT_RANGE[0], b.FILAMENT_RANGE[1]),
                                        value=self.n, title="絹糸の本数 N（ゲージ）",
                                        pointa=(0.03, 0.09), pointb=(0.21, 0.09), fmt="%.0f",
                                        **common)
        self.w_m = pl.add_slider_widget(self.on_m, (1, max(2, b.max_rows(self.n))),
                                        value=self.m, title="段数 m（1 = 平ら）",
                                        pointa=(0.25, 0.09), pointb=(0.43, 0.09), fmt="%.0f",
                                        **common)
        self.w_s = pl.add_slider_widget(self.on_s, (0.25, 4.0), value=self.s,
                                        title="カプセルの中心間 s / d_f",
                                        pointa=(0.47, 0.09), pointb=(0.65, 0.09), fmt="%.2f",
                                        **common)
        for w in (self.w_n, self.w_m, self.w_s):
            self._font_on(w)
        pl.add_checkbox_button_widget(self.on_round, value=self.round_at_max,
                                      position=(20, 150), size=26, color_on=GUIDE,
                                      color_off=(0.7, 0.7, 0.7), background_color=INK)
        pl.add_text("最大の段数で最密円充填に切り替える", position=(56, 153), font_size=10,
                    color=INK, font_file=FONT, name="round-label")
        pl.add_text("ドラッグで回転・ホイールで拡大　キー: u 上から / y 横から / o 斜め30° / x 端から",
                    position=(20, 195), font_size=9, color=INK, font_file=FONT, name="keys")
        for key, kind in (("u", "top"), ("y", "side"), ("o", "oblique"), ("x", "end")):
            pl.add_key_event(key, lambda kind=kind: self.on_view(kind))

    def _snap(self, name: str, value: int) -> None:
        widget = getattr(self, name, None)     # sliders call back once while being made
        if widget is not None:
            widget.GetRepresentation().SetValue(value)

    def on_n(self, value: float) -> None:
        n = int(round(value))
        self._snap("w_n", n)
        if n == self.n:
            return
        old_top = b.max_rows(self.n)
        self.n = n
        top = b.max_rows(n)
        # keep "round" round and "flat" flat; otherwise keep the same row count if it fits
        self.m = top if self.m == old_top else min(self.m, top)
        if getattr(self, "w_m", None) is not None:
            self.w_m.GetRepresentation().SetMaximumValue(max(2, top))
        self._snap("w_m", self.m)
        self.rebuild(reset_camera=True)

    def on_m(self, value: float) -> None:
        m = min(int(round(value)), b.max_rows(self.n))
        self._snap("w_m", m)
        if m != self.m:
            self.m = m
            self.rebuild()

    def on_s(self, value: float) -> None:
        if abs(value - self.s) > 1e-9:
            self.s = value
            self.rebuild()

    def on_round(self, state: bool) -> None:
        if bool(state) != self.round_at_max:
            self.round_at_max = bool(state)
            self.rebuild()

    def on_view(self, kind: str) -> None:
        self.view = kind
        self.pl.subplot(0, 0)
        set_view(self.pl, kind, self.thread_now)
        self.pl.render()

    def show(self) -> None:
        self.pl.subplot(0, 0)
        self.pl.show()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=b.DEFAULT_GAUGE.filaments, help="filaments N (1-30)")
    ap.add_argument("--rows", type=int, default=None, help="row count m (default m_max)")
    ap.add_argument("--spacing", type=float, default=1.0, help="capsule centre spacing s, in d_f")
    ap.add_argument("--length", type=float, default=10.0, help="thread length L, in D")
    ap.add_argument("--hex-at-max", action="store_true",
                    help="keep the hexagonal rows at m_max instead of the circle packing")
    a = ap.parse_args(argv)
    ThreadView(a.n, a.rows, a.spacing, a.length, not a.hex_at_max).show()


if __name__ == "__main__":
    main()
