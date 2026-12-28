"""Task 136, 0.2: is the recipe book's photo of 唐八つ組 (p.5) the braid of its own hands (p.50), or its mirror, as its photo of 平唐組 (p.21) reads? One reading for both.

    .build/task075/venv/bin/python Scripts/task136/photo_hand.py kara       # 唐八つ組: the recipe book's p.5, the textbook's p.60, Task 125's solve, and the solve in the mirror
    .build/task075/venv/bin/python Scripts/task136/photo_hand.py hira       # 平唐組: the recipe book's p.21 a and b, Task 135's solve, and the solve in the mirror
    .build/task075/venv/bin/python Scripts/task136/photo_hand.py maru       # 丸唐組: the recipe book's p.21 a: which way each colour leans, on the photo and on Task 135's two solves

**What is read.** Both braids show four columns of 目 on a broad face, leaning in turn "/", "\\", "/", "\\" (or the other way about on the other face), and of the two down the middle one is wide and one
narrow. Along the width the lean of the silks (the light's structure tensor, all along the cord) changes its sign at the columns' borders: so the widths of the two are read by where it does.
**Turned half round in the page, or seen from its other face, a braid keeps the lean of its wide column; in the mirror it leans the other way.** So neither the tassel's end nor the face matters.

**丸唐組 is its own mirror, but its colouring a is not**: 105 (yellow) is on the threads that go clockwise and 120 (green) on those that go the other way (p.66: the two on the left of every side are 105,
and figures 1 and 2 carry them clockwise). A thread that goes clockwise, seen from above the stand, leans "/" on a cord laid level, whichever end is at the right.
"""
from __future__ import annotations

import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d

WHAT = sys.argv[1] if len(sys.argv) > 1 else "kara"
_HERE = os.path.dirname(os.path.abspath(__file__))
if WHAT != "kara":
    os.environ["TASK135"] = WHAT
sys.path.insert(0, os.path.join(_HERE, "..", "task125" if WHAT == "kara" else "task135"))
import read_photos as rp  # noqa: E402
import peek as pk  # noqa: E402

lk, fr, one = rp.lk, rp.fr, rp.one


def leans(rgb: np.ndarray, soft: float = 1.0) -> np.ndarray:
    """(rows,): -1 to 1, how the silks lean at each place across the cord: + "/", - "\\" (the row 0 at the top, x to the right)."""
    v = gaussian_filter(np.log(np.maximum(np.asarray(rgb, float).mean(axis=-1), 4.0)), soft)
    gy, gx = np.gradient(v)
    k = max(2.0, 0.02 * len(v))
    xy, xx, yy = (gaussian_filter1d(np.mean(a, axis=1), k) for a in (gx * gy, gx * gx, gy * gy))
    return 2.0 * xy / np.maximum(xx + yy, 1e-12)                         # a line "/" (up to the right) has its gradient down and to the right (or up and to the left)


def middles(rgb: np.ndarray) -> tuple[str, float, float, float] | None:
    """(the leans of the columns from the top down; the widths of the two down the middle over the cord's; the border between them), or None where four are not found."""
    s = leans(rgb)
    n = len(s)
    a, b = int(0.06 * n), int(0.94 * n)
    cut = [i + 0.5 for i in range(a, b) if s[i] * s[i + 1] <= 0.0]
    while len(cut) > 3:                                                  # the thinnest sliver joined to its neighbours
        gaps = np.diff(cut)
        k = int(np.argmin(gaps))
        del cut[k:k + 2]
    if len(cut) != 3:
        return None
    at = [0, *[int(c) for c in cut], n]
    said = "".join("／" if s[p:q].mean() > 0 else "＼" for p, q in zip(at, at[1:]))
    return said, (cut[1] - cut[0]) / n, (cut[2] - cut[1]) / n, cut[1] / n


def by_colour(rgb: np.ndarray, soft: float = 1.0) -> tuple[float, float]:
    """(the lean of the yellow; of the green): `leans`' measure over the middle six tenths of the width, each pixel by its own colour, a pixel's own colour's neighbours only."""
    v = np.asarray(rgb, float)
    n = len(v)
    v = v[int(0.2 * n):int(0.8 * n)]
    tone = gaussian_filter(v[..., 1] - v[..., 0], 2.0) / np.maximum(gaussian_filter(v.max(axis=-1), 2.0), 1.0)
    mid = 0.5 * (np.quantile(tone, 0.15) + np.quantile(tone, 0.85))
    w = gaussian_filter(np.log(np.maximum(v.mean(axis=-1), 4.0)), soft)
    gy, gx = np.gradient(w)
    out = []
    for on in (tone < mid, tone > mid):
        on = gaussian_filter(on.astype(float), 3.0) > 0.9                            # inside a 目, not its border
        out.append(float(2.0 * (gx * gy)[on].sum() / ((gx * gx)[on].sum() + (gy * gy)[on].sum())))
    return out[0], out[1]


def maru() -> None:
    st = rp.photo("a")
    n = st.rgb.shape[1] // 2
    said = [("レシピ本 p.21 の 19 a", st.rgb), ("　その左半分", st.rgb[:, :n]), ("　右半分", st.rgb[:, n:])]
    for nm in ("silks_tight_least_lam1.8", os.path.join(rp.base.HOME, "maru-full", "runs", "silks_tight_least_lam1.8")):
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        for deg in (0.0, 45.0):
            said.append((f"135 の{'三つ葉の形' if 'full' in nm else '平たい形'}、広い面から {deg:.0f}°", rp.picture(sh, g, "a", pk.broad(sh) + deg).rgb))
    print("| | 黄（105）の傾き | 黄緑（120）の傾き |\n|---|---|---|")
    for t, rgb in said:
        y, g = by_colour(rgb)
        print(f"| {t} | {y:+.2f} {'／' if y > 0 else '＼'} | {g:+.2f} {'／' if g > 0 else '＼'} |", flush=True)


def cords() -> list[tuple[str, np.ndarray]]:
    out = []
    if WHAT == "kara":
        for w, s in rp.SHOTS.items():
            out.append((s.title, rp.photo(w).rgb))
        nm = "silks_least_zero_lam2.35"
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        for off, face in ((180.0, "裏"), (0.0, "表")):
            for c in ("pairs", "figure"):
                m = rp.drawn(sh, g, c, off).rgb
                out += [(f"125 の解、{face}、配色 {c}", m), ("　それを鏡に映したもの", m[::-1])]
    else:
        for w, s in rp.SHOTS.items():
            st = rp.photo(w)
            out.append((s.title, (st if rp.TASSEL_AT_TOP[w] else rp.turned(st)).rgb))
        nm = "silks_loose_least_lam1.95"
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        for off, face in ((0.0, "裏"), (180.0, "表")):
            for c in ("a", "b"):
                m = rp.picture(sh, g, c, rp.facing(sh) + off).rgb
                out += [(f"135 の解、{face}、配色 {c}", m), ("　それを鏡に映したもの", m[::-1])]
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    if WHAT == "maru":
        maru()
        raise SystemExit
    print("| | 列の傾き（上から） | 真ん中の2列の幅、上・下（紐の幅を 1 として） | 広い列の傾き | 広い ÷ 狭い |\n|---|---|---|---|---|")
    for title, rgb in cords():
        for part, q in ((title, rgb), ("　左半分", rgb[:, : rgb.shape[1] // 2]), ("　右半分", rgb[:, rgb.shape[1] // 2:])) if title.startswith(("レシピ", "教科書")) else ((title, rgb),):
            m = middles(q)
            if m is None:
                print(f"| {part} | 4 列に分かれない | | | |")
                continue
            said, up, low, _ = m
            print(f"| {part} | {said} | {up:.3f}・{low:.3f} | {said[1] if up > low else said[2]} | {max(up, low) / min(up, low):.2f} |", flush=True)
