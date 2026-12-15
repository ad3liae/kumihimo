"""Task 097: 丸四つ組's two readings (the carried threads inside, or outside) beside the textbook's photo, p.52, from every side.

    .build/task075/venv/bin/python Scripts/task097/yotsu_photo.py            # the table
    .build/task075/venv/bin/python Scripts/task097/yotsu_photo.py masks      # does the order of the four stand when the photo's colours are cut otherwise

How the photo's cord is rolled is not known, so a drawing is held against it from all sides (docs/measurement-procedures.md 6, "描いた面は、紐の軸の周りの全ての
向きで測る"); **only the roll and the shift along the cord are free**, never a mirror.

- **The photo's layout**: purple or green by Task 080's masks, inside Task 080's outline, every px at its place across (in widths) and along (in the photo's own
  period, Task 081's), the periods laid on one another. A cell (1/24 of the width, 1/24 of a period) says the share of purple among its coloured px; cells with less than
  half their px coloured (shadows, the paper) say nothing. The photo's period is not quite even, so the far periods are placed by the nearest purple 目, not by counting.
- **The drawing's**: the yarn in front, the pairs' two colours, no light, on the same cells.
- `like`: 1 - the mean difference of the two shares; a drawing all purple would have what is printed as 全部紫.
- At the side that is most alike, Task 081's own measures of that view.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import values as va  # noqa: E402

rv, fa, fr = va.rv, va.fa, va.fr
dw = va.ss.by_path("draw097", "task097", "draw.py")    # by its file: Task 096 has a `draw` too
CELLS = 24
ROLLS = np.arange(0, 360, 5)


def photo_layout(ms, purple_over: float = 20.0, green_over: float = 4.0, say: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """((CELLS across from the top, CELLS along) share of purple, nan where the photo says nothing; the same with the photo's halves apart: (2, ...))."""
    ph, px = ms.ph, ms._textbook_px()
    o = ph.outline(px, 73, ph.TEXTBOOK_THRESHOLD)
    purple, green = ph.hue_mask(px, rg=purple_over, bg=purple_over), ph.green_mask(px, margin=green_over)
    green &= ~purple
    per = ms.textbook_period().period
    rows = np.arange(px.shape[0])[:, None]
    across = (rows - o.middle[None, :]) / o.width + 0.5                     # 0 the top, 1 the bottom
    # the 目's middles: the purple's amount in the centre strip, its highest place in every period, each looked for near the last one's next
    amount = (purple & (np.abs(across - 0.5) < ph.CENTRE_FRACTION)).sum(axis=0).astype(float)
    k = np.exp(-0.5 * (np.arange(-40, 41) / (0.12 * per)) ** 2)
    amount = np.convolve(amount, k / k.sum(), "same")
    at = [int(amount[: int(per)].argmax())]
    while at[-1] + 1.3 * per < len(amount):
        a = int(at[-1] + 0.7 * per)
        at.append(a + int(amount[a: int(at[-1] + 1.3 * per)].argmax()))
    at = np.array(at)
    along = np.interp(np.arange(px.shape[1]), at, np.arange(len(at)), left=np.nan, right=np.nan)
    if say:
        print(f"写真: 紫の目 {len(at)} 個、間隔 {np.diff(at).mean():.1f} ± {np.diff(at).std():.1f} px（081 の周期 {per:.1f} px、紐幅 {o.width:.0f} px）")
    i = np.floor(across * CELLS)
    on = (i >= 0) & (i < CELLS) & np.isfinite(along)[None, :]

    def folded(cols: np.ndarray) -> np.ndarray:
        s = on & cols[None, :]
        j = np.broadcast_to(np.floor((along % 1.0) * CELLS), s.shape)
        cell = (i[s] * CELLS + j[s]).astype(int)
        p, g, n = (np.bincount(cell, weights=w, minlength=CELLS ** 2).reshape(CELLS, CELLS) for w in (purple[s].astype(float), green[s].astype(float), np.ones(int(s.sum()))))
        return np.where(p + g >= 0.5 * np.maximum(n, 1), p / np.maximum(p + g, 1), np.nan)
    all_ = np.ones(px.shape[1], bool)
    half = along < along[np.isfinite(along)].max() / 2.0
    return folded(all_), np.stack([folded(half), folded(~half & np.isfinite(along))])


def drawn_layout(lines: list[np.ndarray], purple: np.ndarray, L: float, deg: float, across: int = 120) -> np.ndarray:
    """(CELLS from the top, CELLS along one section) the share of purple among what is in front, from the side deg; thickness 1."""
    q = [dw.seen(p, deg) for p in lines]
    x = np.concatenate(q)
    mid = x[(x[:, 0] > L) & (x[:, 0] < 2 * L), 1]
    lo, hi = mid.min() - 0.5, mid.max() + 0.5
    cell = (hi - lo) / across
    _, ys, _, g = fa.relief(dw._Uneven(q), 1, L, 2 * L, cell)
    i = np.floor((hi - ys) / (hi - lo) * CELLS).astype(int)
    j = np.minimum(np.arange(g.shape[0]) * CELLS // g.shape[0], CELLS - 1)
    jj, ii = np.meshgrid(j, i, indexing="ij")
    on = (g >= 0) & (ii >= 0) & (ii < CELLS)
    at = ii[on] * CELLS + jj[on]
    n = np.bincount(at, minlength=CELLS ** 2)
    with np.errstate(invalid="ignore"):
        return (np.bincount(at, weights=purple[g[on]].astype(float), minlength=CELLS ** 2) / n).reshape(CELLS, CELLS)


def likeness(photo: np.ndarray, drawn: np.ndarray) -> tuple[float, int]:
    """(the most alike over the shifts along the cord, that shift)."""
    best = (-1.0, 0)
    for s in range(CELLS):
        d = np.abs(photo - np.roll(drawn, s, axis=1))
        best = max(best, (1.0 - float(np.nanmean(d)), s))
    return best


def rolled(s, deg: float):
    """The solve turned so that what is seen from deg is seen from 180, where Task 081's pictures look from."""
    a = math.radians(180.0 - deg)
    n = s.nodes.copy()
    n[..., 1], n[..., 2] = math.cos(a) * s.nodes[..., 1] - math.sin(a) * s.nodes[..., 2], math.sin(a) * s.nodes[..., 1] + math.cos(a) * s.nodes[..., 2]
    return replace(s, nodes=n, first=n)


def solves():
    for key, what in (("yotsuOut", "外"), ("yotsu", "内")):
        for way, how in (("least", "ねじらない"), ("own", "出発と同じ回り方")):
            sh, g = fr.load(os.path.join(rv.RUNS, rv.stem(key, way) + ".npz"))
            # yarns 0 north, 1 east, 2 south, 3 west; followed, a silk keeps its colour
            lines, purple = [sh.followed(f, 3) for f in range(sh.silks)], np.asarray(g["yarn_of"]) % 2 == 1
            yield what, how, sh, g, [drawn_layout(lines, purple, sh.L, d) for d in ROLLS]


def masks(ms) -> None:
    """The most alike of each, the photo's purple and green cut at other differences of colour, the drawings sharp or blurred by a cell."""
    from scipy.ndimage import gaussian_filter
    four = list(solves())
    print("| 紫とみなす色の差 | 緑とみなす色の差 | 絵のぼかし（升） | 色を言う升 | " + " | ".join(f"{a}、{b}" for a, b, *_ in four) + " |\n|" + "---|" * 8)
    for p in (6.0, 12.0, 20.0, 30.0):
        for g in (4.0, 10.0):
            photo = photo_layout(ms, p, g, say=False)[0]
            for blur in (0.0, 1.0):
                v = [max(likeness(photo, gaussian_filter(np.nan_to_num(m, nan=0.5), blur, mode=("nearest", "wrap")) if blur else m)[0] for m in maps) for *_, maps in four]
                print(f"| {p:g} | {g:g} | {blur:g} | {np.isfinite(photo).mean():.0%} | " + " | ".join(f"{a:.3f}" for a in v) + " |")


def main() -> None:
    sys.path.insert(0, os.path.join(fa._SCRIPTS, "task081"))
    import measure as ms
    if sys.argv[1:] == ["masks"]:
        return masks(ms)
    photo, halves = photo_layout(ms)
    said = np.isfinite(photo)
    print(f"写真が色を言う升 {said.mean():.0%}、紫の割合 {np.nanmean(photo):.2f}。写真の左半分と右半分の似かた {1 - np.nanmean(np.abs(halves[0] - halves[1])):.3f}、全部紫なら {np.nanmean(photo):.3f}")
    tb = ms.textbook_period()
    print(f"写真: 1 サイクル ÷ 幅 {tb.ratio:.3f}、紫 {ms.textbook_reading().get('紫・中心の帯', ms.ph.COARSE).mean:+.1f}°、緑・下の縁 {ms.textbook_reading().get('緑・下の縁', ms.ph.COARSE).mean:+.1f}°（粗い読み）\n")
    print("| 読み、敷き方 | Σℓ 比 | 写真との似かた（一番合う向き） | 見る側 | 0.01 以内の向き | 紐を逆に置いたとき | 写真の左・右半分とそれぞれ | λ ÷ 幅 | 紫の傾き（細かい / 粗い） | 緑・下の縁 |\n|" + "---|" * 10)
    for what, how, sh, g, maps in solves():
        v = np.array([likeness(photo, m)[0] for m in maps])
        back = max(likeness(photo, m[::-1, ::-1])[0] for m in maps)
        b = int(v.argmax())
        apart = [max(likeness(h, m)[0] for m in maps) for h in halves]
        near = ROLLS[v > v.max() - 0.01]
        s = rolled(va.yotsu_as_081(sh, g, ms)[1], float(ROLLS[b]))
        r = ms.read(s)
        print(f"| {what}、{how} | {float(sh.lengths().sum() / (sh.silks * sh.L)):.4f} | {v[b]:.3f} | {ROLLS[b]}° | {' '.join(str(d) for d in near)} | {back:.3f} | {apart[0]:.3f}・{apart[1]:.3f} | "
              f"{s.braid.cycle / ms.lm.side_width(s):.3f} | {r['fuji_fine']:+.1f}° / {r['fuji_coarse']:+.1f}° | {r['white_lower_coarse']:+.1f}° |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
