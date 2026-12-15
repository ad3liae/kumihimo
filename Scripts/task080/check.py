"""Task 080: self-check. Exits 0 when every check passes.

    .build/task075/venv/bin/python Scripts/task080/check.py

[0] Task 054's reading, as photo.periods has it, gives Task 054's numbers on the Kindle page.
[1] The Kindle page is the PDF page at 1575 / 1920 with no shift, and photo b reads the same on both
    (one cycle over the width within 0.005).
[2] photo.fibres returns the angle of drawn stripes (both signs, both readings) within 2 degrees.
[3] The sign: photo b turned left to right reads the negative of photo b; the solve the photo's way
    reads the 藤 up to the right (positive) in its picture and the text's way down (negative).
"""
from __future__ import annotations

import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import photo as ph  # noqa: E402

FAILED = []


def check(ok: bool, line: str) -> None:
    print(("ok    " if ok else "FAIL  ") + line, flush=True)
    if not ok:
        FAILED.append(line)


def stripes(angle: float, period: float = 3.0, shape=(80, 120)) -> tuple[np.ndarray, np.ndarray]:
    """Stripes running at `angle` (degrees, up to the right positive) inside an ellipse, with a
    shading across, as three channels."""
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    t = np.radians(angle)
    across = xx * np.sin(t) + yy * np.cos(t)            # y down: the stripes' normal is (sin t, cos t)
    grey = 128.0 + 40.0 * np.sin(2.0 * np.pi * across / period) + 50.0 * (yy - shape[0] / 2) / shape[0]
    region = ((xx - shape[1] / 2) / (0.4 * shape[1])) ** 2 + ((yy - shape[0] / 2) / (0.35 * shape[0])) ** 2 < 1.0
    return np.repeat(grey[..., None], 3, axis=2), region


def main() -> None:
    np.seterr(all="ignore")
    # [0]
    expected = {"a": (60.0, 45.99, 0.767), "b": (59.0, 47.28, 0.801), "c": (51.0, 50.24, 0.985)}
    for p in ph.periods(ph.KINDLE_P10, 1.0):
        w, period, ratio = expected[p.name]
        check(p.width == w and abs(p.period - period) < 0.01 and abs(p.ratio - ratio) < 0.0005,
              f"[0] Kindle {p.name}: width {p.width:.1f} px, period {p.period:.2f} px, {p.ratio:.3f} "
              f"(Task 054: {w:.1f}, {period:.2f}, {ratio:.3f})")
    # [1]
    dx, dy, best, none = ph.register()
    check((dx, dy) == (0, 0), f"[1] the Kindle page is the PDF page shrunk, shift ({dx}, {dy}) px, "
                              f"mean |difference| {best:.2f} grey levels")
    kindle_b = ph.periods(ph.KINDLE_P10, 1.0)[1]
    pdf_b = ph.periods(ph.page_png("recipe", 10, ph.RECIPE_DPI), ph.KINDLE_SCALE)[1]
    check(abs(pdf_b.ratio - kindle_b.ratio) < 0.005 and abs(pdf_b.width / kindle_b.width - ph.KINDLE_SCALE) < 0.02,
          f"[1] photo b: PDF {pdf_b.width:.0f} px / {pdf_b.period:.2f} px = {pdf_b.ratio:.3f}, "
          f"Kindle {kindle_b.width:.0f} px / {kindle_b.period:.2f} px = {kindle_b.ratio:.3f}")
    # [2]
    for lengths, period in ((ph.FINE, 3.0), (ph.COARSE, 7.0)):
        for angle in (-40.0, -15.0, 10.0, 25.0, 45.0):
            px, region = stripes(angle, period)
            f = ph.fibres(px, region, 1.0, 0.0, lengths)
            check(abs(f.mean - angle) < 2.0, f"[2] {lengths.name}: stripes at {angle:+.0f}° (period {period:g} px) "
                                             f"read {f.mean:+.1f}°")
    # [3]
    page = ph.recipe_p10()
    b = ph.crop(page, ph.RECIPE_P10["b"])
    one = ph.read_braid(b, "b", ph.REGIONS_B[:1]).get("藤・中心の帯")
    turned = ph.read_braid(b[:, ::-1], "b turned", ph.REGIONS_B[:1]).get("藤・中心の帯")
    check(one.mean > 0 and abs(one.mean + turned.mean) < 1.0,
          f"[3] photo b's 藤 {one.mean:+.1f}°, turned left to right {turned.mean:+.1f}°")
    import lambdas as lm
    for orientation, sign in ((lm.hd.PHOTO, +1), (lm.hd.TEXT, -1)):
        r = lm.row(2.0, orientation, zooms=(1,))
        f = dict(r.pictures)[1].get("藤・中心の帯")
        check(np.sign(f.mean) == sign and np.sign(r.fuji_079.mean) == sign,
              f"[3] λ = 2 D {orientation}: the picture's 藤 {f.mean:+.1f}°, Task 079's reading {r.fuji_079.mean:+.1f}°")
    print("すべて通った" if not FAILED else f"{len(FAILED)} 件 通らなかった")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
