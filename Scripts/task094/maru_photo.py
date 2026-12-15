"""Task 094: the recipe book's two photos of 丸源氏組 (p.23, 24 a and b) read, and the same reading for the solves' pictures.

    .build/task075/venv/bin/python Scripts/task094/maru_photo.py

**The photos** (outside git): a is the Kindle screenshot `.build/bookA-genji-photos/bookA-maru-genji-finished.png`; b is in
the page's own JPEG (PDF page 25, 1920 x 1836, `.build/task094/pages/p23-000.jpg`, taken out by pdfimages). Both tassels
are at the left.

**Straightened** (`straight`): at every column the braid's two edges (the first and last rows that are white, or blue, or
red against the grey ground: `on_braid`), each edge fitted with a parabola along the braid; the rows between them
resampled to ROWS across the width. So a place across the braid is a fraction v of the width, 0 at the top.
**The period** (`period`): the autocorrelation peak (parabola) of a signal averaged over a band of v.
**The slope of the V** (`arms`): at each v the phase of the signal's wave at the period gives how far along the braid the
pattern is moved there; the V's apex is where it is furthest to one side, and a straight line through each arm
(ARM of the width from the apex, leaving out the first 0.02) gives its angle from the braid's axis.
**The signals**: a the blueness (blue less red), b the brightness: in b the colours run along the braid, only the furrows
between the stitches have a period (one dan).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass

import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PHOTO_A = os.path.join(REPO, ".build", "bookA-genji-photos", "bookA-maru-genji-finished.png")
PHOTO_P23 = os.path.join(REPO, ".build", "task094", "pages", "p23-000.jpg")
ROWS = 200
BOX = {"a": (PHOTO_A, 900, 3360, 800, 1160), "b": (PHOTO_P23, 720, 1915, 1385, 1515),
       "a-page": (PHOTO_P23, 710, 1915, 985, 1095),
       "hira-page": (PHOTO_P23, 10, 1200, 280, 410)}     # (file, x0, x1, y0, y1)
ARM = 0.17
APEX = (0.40, 0.62)                      # where across the V's apex is looked for: nearer an edge the next column's colours,
                                         # half a period out, look like a V the other way (seen on the solves)


def on_braid(im: np.ndarray) -> np.ndarray:
    lum = im.mean(axis=-1)
    br = im[..., 2] - im[..., 0]
    return (br > 9.0) | (br < -22.0) | (lum > 218.0)


@dataclass
class Straight:
    rgb: np.ndarray              # (ROWS, X, 3)
    width: float                 # px, the median over columns
    width_q: tuple
    tilt: float                  # deg, the braid's axis against the picture's


def straight(which: str) -> Straight:
    path, x0, x1, y0, y1 = BOX[which]
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)[y0:y1, x0:x1]
    k = 3
    pad = np.pad(im, ((0, 0), (k, k), (0, 0)), mode="edge")
    soft = np.mean([pad[:, i:i + im.shape[1]] for i in range(2 * k + 1)], axis=0)
    on = on_braid(soft)
    need = max(3, im.shape[0] // 60)
    run = np.array([on[i:im.shape[0] - need + 1 + i] for i in range(need)]).all(axis=0)     # rows that start a run
    xs = np.arange(im.shape[1])
    top = np.array([np.argmax(run[:, x]) for x in xs]).astype(float)
    bot = np.array([run.shape[0] - 1 - np.argmax(run[::-1, x]) + need for x in xs]).astype(float)
    fits = []
    for e in (top, bot):
        keep = np.ones(len(xs), bool)
        for _ in range(6):
            f = np.polyfit(xs[keep], e[keep], 2)
            r = e - np.polyval(f, xs)
            keep = np.abs(r - np.median(r[keep])) < max(1.5, 2.5 * np.median(np.abs(r[keep])) * 1.4826)
        fits.append(np.polyval(f, xs))
    t, b = fits
    v = (np.arange(ROWS) + 0.5) / ROWS
    rows = t[None, :] + v[:, None] * (b - t)[None, :]
    lo = np.clip(np.floor(rows).astype(int), 0, im.shape[0] - 2)
    w = (rows - lo)[..., None]
    rgb = im[lo, xs[None, :]] * (1 - w) + im[lo + 1, xs[None, :]] * w
    wid = b - t
    mid = np.polyfit(xs, (t + b) / 2.0, 1)
    return Straight(rgb=rgb, width=float(np.median(wid)), width_q=(float(wid.min()), float(wid.max())),
                    tilt=math.degrees(math.atan(mid[0])))


def signal(rgb: np.ndarray, kind: str) -> np.ndarray:
    """(ROWS, X): 'blue' how blue against white, whatever the light on it (blue - red over the brightness); 'lum'."""
    if kind == "lum":
        return rgb.mean(axis=-1)
    return np.clip((rgb[..., 2] - rgb[..., 0]) / np.maximum(rgb.mean(axis=-1), 8.0), -1.0, 1.5)


def period(profile: np.ndarray, least: float, most: float) -> float:
    """The lag (px) of the highest autocorrelation peak in [least, most], the slow drift (longer than `most`) taken out."""
    n = int(most) | 1
    slow = np.convolve(np.pad(profile, n // 2, mode="edge"), np.ones(n) / n, "valid")
    pr = profile - slow
    ac = np.correlate(pr, pr, "full")[len(pr) - 1:] / np.arange(len(pr), 0, -1)
    ks = [k for k in range(max(2, int(least)), min(int(most), len(ac) - 2)) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1]]
    if not ks:
        return math.nan
    k = max(ks, key=lambda q: ac[q])
    a, b, c = ac[k - 1], ac[k], ac[k + 1]
    return k + 0.5 * (a - c) / (a - 2 * b + c)


def shifts(sig: np.ndarray, per: float) -> tuple[np.ndarray, np.ndarray]:
    """((ROWS,) how far along (px, + to the right) the wave at the period is moved at each row, unwrapped down the rows;
    (ROWS,) the wave's size), over a whole number of periods."""
    n = int(round(math.floor(sig.shape[1] / per) * per))
    s = sig[:, :n] - sig[:, :n].mean(axis=1, keepdims=True)
    c = (s * np.exp(-2j * math.pi * np.arange(n) / per)[None, :]).sum(axis=1) * 2.0 / n
    return -np.unwrap(np.angle(c)) * per / (2.0 * math.pi), np.abs(c)


@dataclass
class Vee:
    apex: float                  # v
    points: str                  # which way the V points: 'left' / 'right'
    upper: float                 # deg from the axis
    lower: float


def vee(sig: np.ndarray, per: float, width: float, near: tuple[float, float] = APEX, arm: float = ARM) -> Vee:
    sh, _ = shifts(sig, per)
    v = (np.arange(ROWS) + 0.5) / ROWS
    mid = np.nonzero((v >= near[0]) & (v <= near[1]))[0]
    k = int(round(0.03 * ROWS))
    best = None
    for sign, points in ((1.0, "left"), (-1.0, "right")):          # the V points left: its apex moved furthest left
        for i in mid:
            up = np.arange(max(0, i - int(arm * ROWS)), i - k // 2)
            dn = np.arange(i + k // 2 + 1, min(ROWS, i + int(arm * ROWS) + 1))
            if len(up) < 5 or len(dn) < 5:
                continue
            fu = np.polyfit(v[up] * width, sh[up], 1)
            fd = np.polyfit(v[dn] * width, sh[dn], 1)
            rise = min(-sign * fu[0], sign * fd[0])                # both arms run back from the apex
            if best is None or rise > best[0]:
                best = (rise, i, points, fu[0], fd[0])
    _, i, points, su, sd = best
    ang = lambda s: math.degrees(math.atan2(1.0, abs(s)))  # noqa: E731   (dx / dv): the angle from the axis
    return Vee(apex=float(v[i]), points=points, upper=ang(su), lower=ang(sd))


def lean(sig: np.ndarray, width: float, per: float, deg: np.ndarray = np.arange(4.0, 80.0, 0.5)) -> tuple[float, float]:
    """The stripes' angle from the braid's axis in a patch (rows ROWS a width, columns px): the rows moved along so that
    stripes leaning by each angle would line up, the angle whose mean over the rows varies most at the period: a second
    reading of the V's arms beside `vee`. (deg, + down to the right; the share of the
    rows' own waves that lines up, 1 = all)."""
    n = int(round(math.floor(sig.shape[1] / per) * per))
    s = sig[:, :n] - sig[:, :n].mean(axis=1, keepdims=True)
    c = (s * np.exp(-2j * math.pi * np.arange(n) / per)[None, :]).sum(axis=1)
    y = np.arange(len(sig)) / ROWS * width
    best = max(((abs((c * np.exp(2j * math.pi * sg * y / math.tan(math.radians(d)) / per)).sum()), sg * d)
                for d in deg for sg in (1.0, -1.0)))
    return float(best[1]), float(best[0] / np.abs(c).sum())


def bands_b(rgb: np.ndarray) -> list[tuple[str, float]]:
    """b's colours across the width: at each v the colour most columns have (white / blue / red)."""
    lum = rgb.mean(axis=-1)
    rel = (rgb[..., 2] - rgb[..., 0]) / np.maximum(lum, 8.0)
    who = np.where(rel > 0.32, 0, np.where(rel < -0.25, 1, 2))
    names = ("青", "赤", "白")
    best = [names[int(np.bincount(r, minlength=3).argmax())] for r in who]
    out: list[list] = []
    for b in best:
        if out and out[-1][0] == b:
            out[-1][1] += 1
        else:
            out.append([b, 1])
    merged: list[list] = []
    for nm, n in out:
        if merged and (n / ROWS < 0.02 or merged[-1][0] == nm):
            merged[-1][1] += n
        else:
            merged.append([nm, n])
    return [(nm, n / ROWS) for nm, n in merged]


def blue_share(rgb: np.ndarray) -> float:
    return float((signal(rgb, "blue") > 0.35).mean())


def read_a(rgb: np.ndarray, width: float, lo: float = 0.9, hi: float = 3.5) -> dict:
    """a's reading on a straightened picture: the colour's period (the middle half in four bands, the median) and the V."""
    s = signal(rgb, "blue")
    per = [period(s[int(a * ROWS):int(b * ROWS)].mean(axis=0), lo * width, hi * width)
           for a, b in ((0.30, 0.40), (0.40, 0.50), (0.50, 0.60), (0.60, 0.70))]
    p = float(np.median(per))
    v = vee(s, p, width)
    i = int(v.apex * ROWS)
    leans = [lean(s[a:b], width, p) for a, b in ((max(0, i - int(ARM * ROWS)), i - 2), (i + 3, i + int(ARM * ROWS) + 1))]
    return dict(period=p, periods=per, over_width=p / width, vee=v, leans=leans, blue=blue_share(rgb))


def read_b(rgb: np.ndarray, width: float, lo: float = 0.25, hi: float = 0.9) -> dict:
    """b's: the colours across, the stitches' period (one dan) in the blue and the red rows. (The stitches' slope is not
    read: the photo's b is 58 px wide, and lining its rows up (`lean`) puts the blue and the red 47 deg apart.)"""
    bands = bands_b(rgb)
    s = signal(rgb, "lum")
    s = s / s.mean(axis=1, keepdims=True)
    edges = np.concatenate([[0.0], np.cumsum([w for _, w in bands])])
    per = {}
    for (nm, w), a, b in zip(bands, edges[:-1], edges[1:]):
        if nm == "白":
            continue
        i0, i1 = int((a + 0.2 * w) * ROWS), int((b - 0.2 * w) * ROWS)
        q = []
        for i in range(i0, i1, 4):
            q.append(period(s[i:i + 4].mean(axis=0), lo * width, hi * width))
        per[nm] = float(np.nanmedian(q))
    p = float(np.median(list(per.values()))) if per else math.nan
    return dict(bands=bands, periods=per, period=p, over_width=p / width)


def main() -> None:
    for which in ("a", "a-page"):
        s = straight(which)
        r = read_a(s.rgb, s.width)
        v = r["vee"]
        print(f"{which}: width {s.width:.1f} px ({s.width_q[0]:.1f}-{s.width_q[1]:.1f}), tilt {s.tilt:+.2f} deg; colour period by band "
              + " ".join(f"{q:.1f}" for q in r["periods"]) + f" px -> {r['period']:.1f} px, / width {r['over_width']:.3f}; V points "
              f"{v.points}, apex at v {v.apex:.2f}, arms {v.upper:.1f} / {v.lower:.1f} deg from the axis; by lining up "
              + " / ".join(f"{d:+.1f} ({q:.2f})" for d, q in r["leans"]) + f"; blue {r['blue']:.2f}")
    s = straight("b")
    r = read_b(s.rgb, s.width)
    print(f"b: width {s.width:.1f} px ({s.width_q[0]:.1f}-{s.width_q[1]:.1f}), tilt {s.tilt:+.2f} deg; across: "
          + "｜".join(f"{c} {w:.2f}" for c, w in r["bands"]) + f"; stitches' period {r['periods']} px -> / width {r['over_width']:.3f}")
    h = straight("hira-page")
    sg = signal(h.rgb, "lum")
    q = [period(sg[int(a * ROWS):int((a + 0.1) * ROWS)].mean(axis=0), 0.2 * h.width, 0.6 * h.width) for a in (0.3, 0.4, 0.5, 0.6)]
    print(f"hira on the same page: width {h.width:.1f} px, period by band " + " ".join(f"{x:.1f}" for x in q)
          + f" -> {np.median(q):.1f} px (a dan), / width {np.median(q) / h.width:.3f}")


if __name__ == "__main__":
    main()
