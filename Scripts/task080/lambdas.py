"""Task 080: how the 藤 runs in Task 078's solves, lambda by lambda, held against photo b (PDF).

    .build/task075/venv/bin/python Scripts/task080/lambdas.py

**Nothing is solved.** The untwisted N = 10 solves at lambda = 1.5, 2, 3, 4 D are read from Task
078's cache and turned the photo's way as Task 079 turns them (`handedness.load`, y -> -y). For each:

- the 079 reading: the horizontal pair's (藤) silks seen from the side (-y, parallel, 地 left,
  天 right), the angle of every seen segment in the middle two cycles, mean weighted by the seen
  length (`handedness.slope`); the same for the vertical pair (白);
- the 078 ratio: one cycle (from the yarns' turning) over the outline from the side
  (`Scripts/task079/sheets.side_width`, 11.08 d_f at lambda = 2 D);
- **the photo's own reading on a picture of the solve** (docs/measurement-procedures.md: a drawing
  is measured the way the photograph is): the solve drawn in colouring b from the side at photo b's
  width in the PDF (72 px; and four times that), its middle two cycles cut out, and `photo.fibres`
  over the 藤 in the centre strip and over all the 藤, in both readings (FINE, COARSE).

The period of the picture is not read the photo's way: two cycles are too few for the first
peak of an autocorrelation (`photo.first_peak` looks no further than a third of the signal).
"""
from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import photo as ph  # noqa: E402

sys.path.insert(0, os.path.join(_HERE, "..", "task079"))
import handedness as hd  # noqa: E402

br, st = hd.br, hd.st
LAMBDAS = (1.5, 2.0, 3.0, 4.0)
ZOOMS = (1, 4)                      # the picture at photo b's width, and four times that
PHOTO_RATIO_054 = 0.801             # photo b, Task 054's reading (the same on the PDF, photo.periods)


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_sheets079 = None


def sheets079():
    """Task 079's sheets.py (its off-screen drawing of a solve in a colouring), loaded once by its
    path: Task 078's braid.py puts its own folder, which also has a sheets.py, on sys.path."""
    global _sheets079
    if _sheets079 is None:
        _sheets079 = _load(os.path.join(_HERE, "..", "task079", "sheets.py"), "task080_task079_sheets")
    return _sheets079


def side_width(s: br.Solved) -> float:
    return sheets079().side_width(s)


def picture(s: br.Solved, zoom: int = 1, palette: str = "b", width_px: float = ph.PHOTO_B_WIDTH) -> np.ndarray:
    """The solve from the side (-y, parallel; x right = 天, z up = north) in a colouring, its outline
    from the side at width_px x zoom, cut to the middle two cycles (|x| <= lambda)."""
    sh = sheets079()
    px_per_df = width_px * zoom / side_width(s)
    half = int(np.ceil(s.braid.cycle * px_per_df))
    image_width = 2 * half + 2 * int(np.ceil(1.2 * s.braid.cycle * px_per_df))
    old = sh.MODEL_HEIGHT
    sh.MODEL_HEIGHT = int(round(2.0 * side_width(s) * px_per_df)) // 2 * 2
    try:
        image = np.asarray(sh.model_image(s, hd.PALETTES[palette], image_width, px_per_df).convert("RGB")).astype(float)
    finally:
        sh.MODEL_HEIGHT = old
    c = image.shape[1] // 2
    return image[:, c - half:c + half]


@dataclass(frozen=True)
class Row:
    lam: float
    orientation: str
    fuji_079: hd.Slope
    white_079: hd.Slope
    cycle_d: float                  # one cycle, in D
    side: float                     # the outline from the side, d_f
    ratio: float                    # one cycle over it
    pictures: tuple[tuple[int, ph.Reading], ...]


def read_picture(px: np.ndarray, zoom: int) -> ph.Reading:
    block = max(8, min(int(round(73 * zoom)), px.shape[1] // 3))
    return ph.read_braid(px, f"解の絵（{zoom} 倍）", ph.REGIONS_B, block=block)


def row(lam: float, orientation: str = hd.PHOTO, zooms=ZOOMS) -> Row:
    s = hd.load(br.TABLE_N, st.UNTWISTED, lam, orientation)
    m = br.measure(s)
    w = side_width(s)
    return Row(lam=lam, orientation=orientation,
               fuji_079=hd.slope(s, hd.horizontal_pair(), "-y"), white_079=hd.slope(s, hd.vertical_pair(), "-y"),
               cycle_d=m.cycle / s.braid.unit, side=w, ratio=m.cycle / w,
               pictures=tuple((z, read_picture(picture(s, z), z)) for z in zooms))


def table(rows: list[Row], photo: ph.Reading) -> str:
    def pic(r: Row, z: int, label: str, lengths: ph.Lengths) -> str:
        f = dict(r.pictures)[z].get(label, lengths)
        return f"{f.mean:+.1f}"
    centre, whole = "藤・中心の帯", "藤・見えている全部"
    lines = ["| 解（撚り無し N = 10、写真の向き） | 藤の絹糸（079、−y、見えている全部） | 白の絹糸（079） | 1サイクル / D | "
             "横から見た輪郭の幅 / d_f | 1サイクル ÷ 輪郭の幅 | 絵・藤・中心の帯（細かい / 粗い） | 絵・藤・全部（細かい / 粗い） | "
             "4倍の絵・藤・中心の帯（細かい / 粗い） |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        name = f"λ = {r.lam:g} D" + ("" if r.orientation == hd.PHOTO else "（本文の向き）")
        lines.append(f"| {name} | {r.fuji_079.mean:+.1f}° | {r.white_079.mean:+.1f}° | {r.cycle_d:.3f} | {r.side:.2f} | "
                     f"{r.ratio:.3f} | {pic(r, 1, centre, ph.FINE)} / {pic(r, 1, centre, ph.COARSE)}° | "
                     f"{pic(r, 1, whole, ph.FINE)} / {pic(r, 1, whole, ph.COARSE)}° | "
                     f"{pic(r, 4, centre, ph.FINE)} / {pic(r, 4, centre, ph.COARSE)}° |")
    pc, pw = photo.get(centre, ph.FINE), photo.get(whole, ph.FINE)
    lines.append(f"| **写真 b（PDF）** | — | — | — | 72 px | **{PHOTO_RATIO_054:.3f}** | "
                 f"**{pc.mean:+.1f} / {photo.get(centre, ph.COARSE).mean:+.1f}°** | "
                 f"{pw.mean:+.1f} / {photo.get(whole, ph.COARSE).mean:+.1f}° | — |")
    return "\n".join(lines)


def between(values: list[float], lams: list[float], target: float) -> str:
    """The lambda where the values (monotone in lambda) pass the target, by straight lines; or
    which side of the table the target lies on."""
    for (v0, l0), (v1, l1) in zip(zip(values, lams), zip(values[1:], lams[1:])):
        if (v0 - target) * (v1 - target) <= 0 and v0 != v1:
            return f"{l0 + (target - v0) * (l1 - l0) / (v1 - v0):.2f} D"
    nearer_last = abs(values[-1] - target) < abs(values[0] - target)
    return f"outside the table (beyond lambda = {lams[-1 if nearer_last else 0]:g} D)"


def main() -> None:
    np.seterr(all="ignore")
    photo = next(r for r in ph.read_recipe() if r.name.endswith("b"))
    rows = [row(lam) for lam in LAMBDAS] + [row(2.0, hd.TEXT, zooms=(1, 4))]
    print(table(rows, photo))
    for r in rows:
        for z, reading in r.pictures:
            print(f"\nλ = {r.lam:g} D {r.orientation}, picture x{z}:")
            ph.print_reading(reading)
    photo_rows = [r for r in rows if r.orientation == hd.PHOTO]
    lams = [r.lam for r in photo_rows]
    target = photo.get("藤・中心の帯", ph.FINE).mean
    print(f"\nwhere the lines through the table pass photo b (PDF): one cycle / width {PHOTO_RATIO_054} at λ ≈ "
          f"{between([r.ratio for r in photo_rows], lams, PHOTO_RATIO_054)}; "
          f"the 079 angle {target:+.1f}° at λ ≈ {between([r.fuji_079.mean for r in photo_rows], lams, target)}; "
          f"the picture's centre strip (fine) {target:+.1f}° at λ ≈ "
          f"{between([dict(r.pictures)[1].get('藤・中心の帯', ph.FINE).mean for r in photo_rows], lams, target)}")


if __name__ == "__main__":
    main()
