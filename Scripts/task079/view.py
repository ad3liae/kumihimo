"""Task 079 view: Task 078's view with two more switches, the orientation and the colouring.

    .build/task075/venv/bin/python Scripts/task079/view.py [--n 10] [--lam 2] [--kind untwisted]
                                                           [--orientation photo] [--palette b]

Sliders: lambda and the kind of yarn (Task 078's; they solve again when let go unless Task
078's cache, or .build/task079/cache, holds that solve), the orientation (0 the photo's way,
the default; 1 the text's way, Task 078 as it is) and the colouring (0 a, 1 b, 2 c of the recipe
book p.56; the default b). Neither of the last two solves anything: the photo's way is the text's
solve mirrored (handedness.py), and a colouring only paints.

Task 078's drawing takes its colours from its module's silk_colours and yarn_colour. This view
loads its own copy of that module (Task 078's file is not changed) and points those two at
the colouring in use (paint).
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
import handedness as hd  # noqa: E402

br, st = hd.br, hd.st


def _load(path: str, name: str):
    saved = list(sys.path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.path[:] = saved
    return module


v078 = _load(os.path.join(_HERE, "..", "task078", "view.py"), "task079_task078_view")
v075 = v078.v075
INK, FONT, BACKGROUND = v078.INK, v078.FONT, v078.BACKGROUND
TITLE = "Task 079　丸四つ組の巻きの向き（写真 b に合わせる）"


def paint(palette: hd.Palette) -> None:
    """Task 078's drawing (this copy of it) in this colouring."""
    v078.silk_colours = lambda s: hd.silk_colours(s, palette)
    v078.yarn_colour = lambda i: palette.colours[int(i)]


def info_text(s: br.Solved, palette: hd.Palette, where: str | None) -> str:
    fuji = hd.slope(s, hd.horizontal_pair(), "-y")
    text = v078.info_text(s, cached=where is not None)
    if where is not None:
        text = text.replace(".build/task078/cache", os.path.relpath(where, br.REPO))
    text = text.replace(st.MARU_YOTSU.source, hd.TEXT_SOURCE)
    return (f"向き: {hd.ORIENTATION_NAMES[hd.orientation_of(s)]}\n"
            f"配色 {palette.key}（レシピ本 p.56）: {palette.label()}\n"
            f"{text}\n"
            f"横の対の絹糸、横から（-y、左＝地・右＝天）: 平均 {fuji.mean:+.1f}°"
            f"（{'右上がり /' if fuji.mean > 0 else '右下がり \\'}、見えている長さのうち右上がり {100 * fuji.up:.0f}%）")


class View(v078.BraidView):
    def __init__(self, n: int, lam: float, kind: str, orientation: str = hd.PHOTO, palette: str = "b") -> None:
        self.orientation = orientation
        self.palette = hd.PALETTES[palette]
        self.text: br.Solved | None = None
        self.where: str | None = None
        super().__init__(n, lam, kind)

    def solve(self, reset_camera: bool = False) -> None:
        """Task 078's solve of the braid (read when a cache holds it), then this orientation."""
        pl = self.pl
        pl.subplot(0, 0)
        pl.add_text("解いています…", position=(20, 240), font_size=12, color=(0.7, 0.2, 0.1),
                    font_file=FONT, name="busy")
        pl.render()
        b = st.make_braid(self.n, self.kind, self.lam)
        self.where = hd.text_cache_of(b)
        self.cached = self.where is not None
        try:
            text = br.load_or_solve(b, cache=self.where or hd.CACHE)
        except br.Jammed as e:
            if self.solved is None:
                raise SystemExit(f"λ = {self.lam:g} D: {e}")
            pl.remove_actor("busy")
            pl.add_text(f"λ = {self.lam:g} D は解けなかった。前の解のまま。\n{e}", position=(20, 240),
                        font_size=12, color=(0.7, 0.2, 0.1), font_file=FONT, name="busy")
            b = self.solved.braid
            self.lam, self.kind = b.cycle / b.unit, b.yarn_kind
            self._snap("w_lam", self.lam)
            self._snap("w_kind", st.KINDS.index(self.kind))
            pl.render()
            return
        if self.where is None:
            self.where = hd.CACHE
        self.text = text
        pl.remove_actor("busy")
        self.turn(reset_camera)

    def turn(self, reset_camera: bool = False) -> None:
        self.solved = hd.mirror(self.text) if self.orientation == hd.PHOTO else self.text
        self.draw(reset_camera)

    def draw(self, reset_camera: bool = False) -> None:
        paint(self.palette)
        super().draw(reset_camera)
        pl = self.pl
        pl.subplot(0, 0)
        pl.add_text(info_text(self.solved, self.palette, self.where if self.cached else None),
                    position="upper_left", font_size=10, color=INK, font_file=FONT, name="info")
        pl.render()

    def _build_widgets(self) -> None:
        pl = self.pl
        pl.subplot(0, 0)
        common = dict(interaction_event="end", style="modern", title_height=0.022, color=INK, title_color=INK)
        self.w_lam = pl.add_slider_widget(self.on_lam, (v078.LAMBDAS[0], v078.LAMBDAS[-1]), value=self.lam,
                                          title="1サイクル λ / D", pointa=(0.03, 0.08),
                                          pointb=(0.20, 0.08), fmt="%.1f", **common)
        self.w_kind = pl.add_slider_widget(self.on_kind, (0, 1), value=st.KINDS.index(self.kind),
                                           title="糸（0 撚り無し、1 2本撚り）", pointa=(0.27, 0.08),
                                           pointb=(0.45, 0.08), fmt="%.0f", **common)
        self.w_orientation = pl.add_slider_widget(
            self.on_orientation, (0, 1), value=hd.ORIENTATIONS.index(self.orientation),
            title="向き（0 写真 b、1 本文）", pointa=(0.55, 0.08), pointb=(0.70, 0.08), fmt="%.0f", **common)
        self.w_palette = pl.add_slider_widget(
            self.on_palette, (0, len(hd.PALETTE_KEYS) - 1), value=hd.PALETTE_KEYS.index(self.palette.key),
            title="配色（0 a、1 b、2 c）", pointa=(0.79, 0.08), pointb=(0.95, 0.08), fmt="%.0f", **common)
        for w in (self.w_lam, self.w_kind, self.w_orientation, self.w_palette):
            self._font_on(w)
        pl.add_text("ドラッグで回転・ホイールで拡大\n"
                    "キー: u 北から（+z）/ y 横から（-y、西から。左＝地・右＝天）/ o 斜め30° / x 軸の向きから（台の上から）"
                    "/ b 右下の糸を次へ\n"
                    "λ と糸のスライダは離したときに解き直す（キャッシュに無ければ何分もかかり、そのあいだ窓は止まる）。"
                    "向きと配色は解き直さない\n"
                    "2本撚りを写真の向きにすると、撚りも鏡になる（Z ではなく S）",
                    position=(20, 160), font_size=9, color=INK, font_file=FONT, name="keys")
        for key, kind in (("u", "top"), ("y", "side"), ("o", "oblique"), ("x", "end")):
            pl.add_key_event(key, lambda kind=kind: self.on_view(kind))
        pl.add_key_event("b", self.on_which)

    def on_orientation(self, value: float) -> None:
        o = hd.ORIENTATIONS[int(round(value))]
        self._snap("w_orientation", hd.ORIENTATIONS.index(o))
        if o != self.orientation and self.text is not None:
            self.orientation = o
            self.turn()

    def on_palette(self, value: float) -> None:
        key = hd.PALETTE_KEYS[int(round(value))]
        self._snap("w_palette", hd.PALETTE_KEYS.index(key))
        if key != self.palette.key and self.solved is not None:
            self.palette = hd.PALETTES[key]
            self.draw()

    def show(self) -> None:
        self.pl.subplot(0, 0)
        self.pl.show(title=TITLE)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=br.TABLE_N, help="silks in each yarn N")
    ap.add_argument("--lam", type=float, default=2.0, help="one cycle lambda, in D")
    ap.add_argument("--kind", default=st.UNTWISTED, choices=st.KINDS)
    ap.add_argument("--orientation", default=hd.PHOTO, choices=hd.ORIENTATIONS)
    ap.add_argument("--palette", default="b", choices=hd.PALETTE_KEYS)
    a = ap.parse_args(argv)
    View(a.n, a.lam, a.kind, a.orientation, a.palette).show()


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
