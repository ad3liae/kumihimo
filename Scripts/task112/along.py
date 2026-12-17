"""Task 112: what changes along the cord of 八つ金剛返し組: its thickness, its section, the colours' slope, how far from a hand-over it is the uniform 八つ金剛 again, the handed yarns.

    .build/task075/venv/bin/python Scripts/task112/along.py tubes [--lam 2.67]      # stage one
    .build/task075/venv/bin/python Scripts/task112/along.py silks [--way least]      # stage two
    both write .build/task112/peek/along-*.png and print the tables

Everything in D, x from the first S dan. All are read off the solved centrelines as strings of balls of the yarn's (or silk's) thickness; the axis is the mean of the whole section.

- `surface`: on a grid of (x, angle about the axis) the outermost surface along the ray and the yarn it belongs to.
- **Thickness**: the outline's width seen from 36 sides (extent across the sight, balls cut at x), their mean, largest and least. Over one dan's running mean the dans' own bumps go out:
  the uniform cord's curves are then flat to the numbers printed beside them.
- **The colours' slope**: からし and 桃 (p.38) lie with a two-fold symmetry, so the phase phi of the second harmonic of the surface's colour about the axis follows the stripe; its angle from
  straight across, falling to the right positive (the cord standing, the angle about the axis running to the right as it is seen), is atan2(1, -R phi') with R half the mean width. For the uniform S it is compared with Task 097's reading of a picture.
- **The uniform form again**: a window of one dan of the yarns' middles against the uniform cord solved at the same lambda, turned about the axis and slid along it to lie the nearest
  (root mean square of the distance to the nearest middle of the same colour pattern's yarn is not asked: any yarn's).
- **The handed yarns**: the turn of a yarn's direction over 1 D of its length, how far out its middle stands, and how long it stays the outermost.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one  # noqa: E402

hd, fr, fa = one.hd, one.fr, one.fa
PEEK = os.path.join(one.BUILD, "peek")
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
CELL = 0.04                             # D along x
TURNS = 360                             # rays round the axis
SIDES = 36
DARK = np.array([c == "からし" for c in hd.COLOURS] + [False])          # p.38's colours by yarn; the last is for no yarn
APP_S = os.path.join(fa.REPO, ".build", "task097", "runs", "yatsu2.75_n10_lam2.67_least.npz")
APP_Z = os.path.join(fa.REPO, ".build", "task097", "runs", "yatsuZ3_n10_lam2.67_least.npz")


@dataclass
class Cord:
    """Lines over sections -1, 0, 1 (D, the axis at y = z = 0), each a silk of `yarn`; `thick` a silk's diameter."""
    label: str
    lam: float
    L: float
    psi: float
    lines: list[np.ndarray]
    yarn: np.ndarray
    thick: float
    ratio: float

    @property
    def dan(self) -> float:
        return self.lam / 2.0


def cord(label: str, sh: fr.Shape, g: dict, copies: int = 3) -> Cord:
    unit = float(g.get("unit", 1.0))
    one_round = np.concatenate([sh.chain(f)[:-1] for f in range(sh.silks)])
    mid = one_round.mean(axis=0) * np.array([0.0, 1.0, 1.0])
    lines = [(sh.followed(f, copies) - mid) / unit - np.array([sh.L / unit, 0.0, 0.0]) for f in range(sh.silks)]
    if abs(sh.psi) > 1e-12 and copies > 1:           # the axis of a turned cord is x itself, not the mean of one section; section 0 stands as solved
        lines = [(fr.rotated(sh.followed(f, copies), -sh.psi)) / unit - np.array([sh.L / unit, 0.0, 0.0]) for f in range(sh.silks)]
    return Cord(label, float(g["lam"]), sh.L / unit, sh.psi, lines, np.asarray(g["yarn_of"]).astype(int), 1.0 / unit, one.ratio(sh))


def balls(c: Cord, step: float) -> tuple[np.ndarray, np.ndarray]:
    out, who = [], []
    for k, line in enumerate(c.lines):
        d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.arange(0.0, d[-1], step)
        out.append(np.stack([np.interp(at, d, line[:, j]) for j in range(3)], axis=1))
        who.append(np.full(len(at), c.yarn[k]))
    return np.concatenate(out), np.concatenate(who)


def surface(c: Cord) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(x of the cells over the section, the surface's distance from the axis on every ray, its yarn, the outline's width from every side)."""
    r = c.thick / 2.0
    n = int(round(c.L / CELL))
    cell = c.L / n
    xs = (np.arange(n) + 0.5) * cell
    p, who = balls(c, min(CELL, c.thick / 8.0))
    keep = (p[:, 0] > -r) & (p[:, 0] < c.L + r)
    p, who = p[keep], who[keep]
    rho, th = np.hypot(p[:, 1], p[:, 2]), np.arctan2(p[:, 2], p[:, 1])
    high, yarn = np.zeros((n, TURNS)), np.full((n, TURNS), -1)
    wide = np.full((n, 2 * SIDES), -np.inf)
    u = np.pi * np.arange(2 * SIDES) / SIDES
    across = p[:, 1:2] * np.cos(u) + p[:, 2:3] * np.sin(u)
    i0 = np.floor(p[:, 0] / cell).astype(int)
    j0 = np.round(th / (2.0 * np.pi) * TURNS).astype(int)
    reach = int(math.ceil(r / cell)) + 1
    for di in range(-reach, reach + 1):
        i = i0 + di
        d2 = r * r - ((i + 0.5) * cell - p[:, 0]) ** 2
        ok = (d2 > 0.0) & (i >= 0) & (i < n)
        if not ok.any():
            continue
        np.maximum.at(wide, i[ok], across[ok] + np.sqrt(d2[ok])[:, None])
        far = int(math.ceil(TURNS / (2.0 * np.pi) * math.asin(min(1.0, r / max(0.3, 1e-9 + r)))))
        for dj in range(-far, far + 1):
            a = 2.0 * np.pi * (j0 + dj) / TURNS - th
            e2 = d2 - (rho * np.sin(a)) ** 2
            good = ok & (e2 > 0.0) & (np.cos(a) > 0.0) & (rho > 0.3)
            if not good.any():
                continue
            hit = rho[good] * np.cos(a[good]) + np.sqrt(e2[good])
            ii, jj, ww = i[good], (j0[good] + dj) % TURNS, who[good]
            order = np.argsort(hit)                                  # the last written is the farthest out
            ii, jj, ww, hit = ii[order], jj[order], ww[order], hit[order]
            best = np.full(high.shape, -1.0)
            name = np.full(high.shape, -1)
            best[ii, jj], name[ii, jj] = hit, ww
            up = best > high
            high[up], yarn[up] = best[up], name[up]
    return xs, high, yarn, wide[:, :SIDES] + wide[:, SIDES:]


def running(v: np.ndarray, cells: float) -> np.ndarray:
    """The mean over `cells` cells round each one, the section closed on itself (along the first axis)."""
    n = len(v)
    f = np.fft.fft(v, axis=0)
    k = np.fft.fftfreq(n) * cells
    return np.real(np.fft.ifft(f * np.sinc(k).reshape((-1,) + (1,) * (v.ndim - 1)), axis=0))


@dataclass
class Along:
    xs: np.ndarray
    mean: np.ndarray                    # the outline's width, the mean of the sides, a dan's running mean
    most: np.ndarray
    least: np.ndarray
    round: np.ndarray                   # the diameter of the circle of the section's area, likewise
    phase: np.ndarray                   # of the colours' second harmonic, rad, unwrapped, a dan's running mean
    strong: np.ndarray                  # its size, 1 for half からし half 桃 cut straight
    slope: np.ndarray                   # deg
    high: np.ndarray
    yarn: np.ndarray
    raw: np.ndarray                     # the widths before the running mean, by side


def along(c: Cord) -> Along:
    xs, high, yarn, wide = surface(c)
    n, dan = len(xs), c.dan / (xs[1] - xs[0])
    if abs(c.psi) > 1e-9:
        """A turned section: the sides and the rays are carried round with the cord, so that it closes on itself."""
        back = -c.psi * xs / c.L
        ray = 2.0 * np.pi * np.arange(TURNS) / TURNS
        col = np.where(yarn < 0, 0.0, np.where(DARK[yarn], 1.0, -1.0))
        z = (col * np.exp(2j * ray)).mean(axis=1) * np.exp(2j * back)
    else:
        back = np.zeros(n)
        ray = 2.0 * np.pi * np.arange(TURNS) / TURNS
        col = np.where(yarn < 0, 0.0, np.where(DARK[yarn], 1.0, -1.0))
        z = (col * np.exp(2j * ray)).mean(axis=1)
    z = running(z.real, dan) + 1j * running(z.imag, dan)
    phase = np.unwrap(np.angle(z)) / 2.0
    mean = running(wide.mean(axis=1), dan)
    step = xs[1] - xs[0]
    closed = np.concatenate([phase[-1:] - _round(phase), phase, phase[:1] + _round(phase)])
    rate = (closed[2:] - closed[:-2]) / (2.0 * step) + c.psi / c.L
    return Along(xs, mean, running(wide.max(axis=1), dan), running(wide.min(axis=1), dan), running(2.0 * np.sqrt((high ** 2).mean(axis=1)), dan), phase - back,
                 np.abs(z) * np.pi / 2.0, np.degrees(np.arctan2(1.0, -mean / 2.0 * rate)), high, yarn, wide)


def _round(phase: np.ndarray) -> float:
    """What the phase gains over the closed section: the whole number of half turns nearest to going on as it goes."""
    return math.pi * round((phase[-1] - phase[0]) / math.pi)


# --------------------------------------------------------------------------------- the yarns' middles

def middles(c: Cord, step: float = 0.05) -> list[np.ndarray]:
    """Each yarn's middle every `step` D or so over the three sections: the mean of its silks where the plane across the middle's way cuts them."""
    out = []
    for y in range(c.yarn.max() + 1):
        silks = [c.lines[k] for k in np.flatnonzero(c.yarn == y)]
        n = int(np.linalg.norm(np.diff(silks[0], axis=0), axis=1).sum() / step)
        rows = []
        for s in silks:
            d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))])
            rows.append(np.stack([np.interp(np.linspace(0.0, d[-1], n + 1), d, s[:, j]) for j in range(3)], axis=1))
        q = np.stack(rows)
        m = q.mean(axis=0)
        if len(silks) > 1:
            look = int(2.0 / step)
            for _ in range(4):
                t = np.gradient(m, axis=0)
                t = np.stack([np.convolve(np.pad(t[:, j], 4, mode="edge"), np.ones(9) / 9.0, "valid") for j in range(3)], axis=1)
                t /= np.linalg.norm(t, axis=1)[:, None]
                hit = np.empty_like(q)
                for k in range(len(q)):
                    at = np.clip(np.arange(n + 1)[:, None] + np.arange(-look, look + 1), 0, n)
                    f = ((q[k][at] - m[:, None]) * t[:, None]).sum(axis=2)
                    cut = (f[:, :-1] <= 0.0) & (f[:, 1:] > 0.0)
                    away = np.where(cut, np.linalg.norm(q[k][at[:, :-1]] - m[:, None], axis=2), np.inf)
                    b = away.argmin(axis=1)
                    row = np.arange(n + 1)
                    f0, f1 = f[row, b], f[row, b + 1]
                    w = np.where(np.isfinite(away[row, b]), f0 / np.where(f0 == f1, 1.0, f0 - f1), 0.0)[:, None]
                    hit[k] = np.where(np.isfinite(away[row, b])[:, None], q[k][at[row, b]] * (1.0 - w) + q[k][at[row, b + 1]] * w, q[k])
                m = hit.mean(axis=0)
        out.append(m)
    return out


def within(ms: list[np.ndarray], a: float, b: float) -> np.ndarray:
    p = np.concatenate(ms)
    return p[(p[:, 0] >= a) & (p[:, 0] < b)]


def unlike(c: Cord, ms: list[np.ndarray], even: Cord, even_ms: list[np.ndarray], at: np.ndarray) -> np.ndarray:
    """(the root mean square of the distances to the uniform cord's middles with the dan round x = at laid on it the nearest, the largest of them) a row."""
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    tree = cKDTree(np.concatenate(even_ms))
    out = []
    for x in at:
        w = within(ms, x - c.dan / 2.0, x + c.dan / 2.0) - np.array([x, 0.0, 0.0])
        few = w[::4]

        def far(v, pts=few):
            q = fr.rotated(pts, v[0]) + np.array([v[1] + even.L / 2.0, v[2], v[3]])
            return float((tree.query(q)[0] ** 2).mean())
        starts = sorted(((far((a, s, 0.0, 0.0)), a, s) for a in np.arange(0.0, 2.0 * np.pi, np.pi / 24.0) for s in np.arange(0.0, c.dan, c.dan / 8.0)))[:4]
        v = min((minimize(far, (a, s, 0.0, 0.0), method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-8, maxiter=800, initial_simplex=np.array([[a, s, 0, 0], [a + 0.1, s, 0, 0], [a, s + 0.1, 0, 0],
                                                                                                                                                      [a, s, 0.05, 0], [a, s, 0, 0.05]]))) for _, a, s in starts), key=lambda r: r.fun).x
        d = tree.query(fr.rotated(w, v[0]) + np.array([v[1] + even.L / 2.0, v[2], v[3]]))[0]
        out.append((math.sqrt((d ** 2).mean()), d.max()))
    return np.array(out)


@dataclass
class Way:
    """A yarn's middle over one section: x, its distance from the axis, the turn of its direction over 1 D, whether it is the outermost there."""
    x: np.ndarray
    out: np.ndarray
    bend: np.ndarray
    seen: np.ndarray
    s: np.ndarray


def ways(c: Cord, ms: list[np.ndarray], al: Along) -> list[Way]:
    got = []
    cell = al.xs[1] - al.xs[0]
    for y, m in enumerate(ms):
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))])
        at = lambda v: np.stack([np.interp(v, s, m[:, j]) for j in range(3)], axis=1)  # noqa: E731,B023
        a, b = at(s) - at(s - 0.5), at(s + 0.5) - at(s)
        cos = (a * b).sum(axis=1) / np.maximum(1e-12, np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
        section = np.floor(m[:, 0] / c.L)
        th = np.arctan2(m[:, 2], m[:, 1]) - section * c.psi
        i = np.clip(((m[:, 0] - section * c.L) / cell).astype(int), 0, len(al.xs) - 1)
        j = np.round(th / (2.0 * np.pi) * TURNS).astype(int) % TURNS
        got.append(Way(m[:, 0], np.hypot(m[:, 1], m[:, 2]), np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))), al.yarn[i, j] == y, s))
    return got


def floats(ws: list[Way], a: float, b: float) -> list[tuple[int, float, float, float]]:
    """(yarn, the x a stretch begins at, the one it ends at, its length) of every stretch on the outside that has some of itself in [a, b)."""
    out = []
    for y, w in enumerate(ws):
        v = np.concatenate([[False], w.seen, [False]])
        up, down = np.flatnonzero(v[1:] & ~v[:-1]), np.flatnonzero(~v[1:] & v[:-1]) - 1
        for i, j in zip(up, down):
            if i == 0 or j == len(w.x) - 1:
                continue
            if min(w.x[i], w.x[j]) < b and max(w.x[i], w.x[j]) >= a:
                out.append((y, float(w.x[i]), float(w.x[j]), float(w.s[j] - w.s[i])))
    return out


# --------------------------------------------------------------------------------- the tables and the picture

INK, SOFT = (30, 30, 30), (150, 150, 150)
HUES = ((31, 90, 160), (196, 78, 42), (46, 125, 80), (130, 80, 160))


def axes(d: ImageDraw.ImageDraw, box, xlim, ylim, ticks, title: str, unit: str, font, small) -> None:
    x0, y0, x1, y1 = box
    d.rectangle(box, outline=SOFT)
    d.text((x0, y0 - 28), title, fill=INK, font=font)
    for t in ticks:
        y = y1 - (t - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0)
        d.line((x0, y, x1, y), fill=(225, 225, 225))
        d.text((x0 - 8, y), f"{t:g}{unit}", fill=INK, font=small, anchor="rm")


def curve(d, box, xlim, ylim, x, y, colour, width=3) -> None:
    x0, y0, x1, y1 = box
    pts = [(x0 + (a - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0), y1 - (min(max(b, ylim[0]), ylim[1]) - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0)) for a, b in zip(x, y)]
    d.line(pts, fill=colour, width=width, joint="curve")


def picture(path: str, c: Cord, al: Along, even: Along, at: np.ndarray, far: np.ndarray, base: float, title: str) -> None:
    """The curves over one round, the hand-overs marked; the surface unrolled above them."""
    font, small = ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT, 17)
    W, left, right = 1500, 110, 30
    im = Image.new("RGB", (W, 1480), "white")
    d = ImageDraw.Draw(im)
    d.text((left, 10), title, fill=INK, font=font)
    xlim, wide = (0.0, c.L), W - left - right
    y = 75
    d.text((left, y - 28), "表面の展開（縦は軸まわり 360°、色は p.38 の配色）", fill=INK, font=font)
    cols = np.array([(214, 160, 60), (226, 150, 160), (90, 90, 90)], dtype=np.uint8)
    pic = np.where(al.yarn < 0, 2, np.where(DARK[al.yarn], 0, 1))
    rgb = cols[pic].astype(float)
    hgt = al.high / np.percentile(al.high, 99)
    rgb *= np.clip(0.35 + 0.65 * ((hgt - 0.6) / 0.4), 0.3, 1.0)[..., None]
    un = Image.fromarray(rgb.astype(np.uint8).transpose(1, 0, 2)[::-1]).resize((wide, int(wide * math.pi * al.mean.mean() / c.L)), Image.Resampling.BILINEAR)
    un = un.resize((wide, 330))
    im.paste(un, (left, y))
    y += 330 + 60
    low, high = 0.2 * math.floor(al.least.min() / 0.2), 0.2 * math.ceil(al.most.max() / 0.2)
    rows = (("太さ ÷ D（1段の移動平均。青 36 方向の平均、橙 最も広い側、緑 最も狭い側。灰 一様な S の平均）", (low, high), np.arange(low, high + 0.01, 0.4), "", 260),
            ("色の帯の傾き（横切る向きから。右下がり＋。灰 一様な S と、その裏返し）", (0.0, 180.0), (0, 45, 90, 135, 180), "°", 260),
            ("一様な形との違い（1段ぶんの糸の芯を重ねた残り、D。灰 一様な形どうし）", (0.0, max(0.3, 1.1 * far[:, 0].max())), np.arange(0.0, max(0.3, 1.1 * far[:, 0].max()), 0.1), "", 220))
    boxes = []
    for text, ylim, ticks, unit, tall in rows:
        box = (left, y, W - right, y + tall)
        axes(d, box, xlim, ylim, ticks, text, unit, font, small)
        boxes.append((box, ylim))
        y += tall + 60
    for (box, _) in [((left, 75, W - right, 405), None)] + boxes:
        for x in (0.0, c.L / 2.0, c.L):
            a = left + x / c.L * wide
            d.line((a, box[1], a, box[3]), fill=(200, 40, 40), width=2)
    (b0, l0), (b1, l1), (b2, l2) = boxes
    curve(d, b0, xlim, l0, (0.0, c.L), (even.mean.mean(),) * 2, SOFT, 2)
    for v, h in ((al.mean, HUES[0]), (al.most, HUES[1]), (al.least, HUES[2])):
        curve(d, b0, xlim, l0, al.xs, v, h)
    for s in (float(np.median(even.slope)), 180.0 - float(np.median(even.slope))):
        curve(d, b1, xlim, l1, (0.0, c.L), (s, s), SOFT, 2)
    curve(d, b1, xlim, l1, al.xs, al.slope, HUES[0])
    curve(d, b2, xlim, l2, (0.0, c.L), (base, base), SOFT, 2)
    curve(d, b2, xlim, l2, at, far[:, 0], HUES[0])
    for k in range(int(round(c.L / c.dan)) + 1):
        a = left + k * c.dan / c.L * wide
        d.line((a, y - 60, a, y - 52), fill=INK)
        d.text((a, y - 48), str(k), fill=INK, font=small, anchor="ma")
    d.text((left, y - 24), "下の数は段（S の1段目が 0〜1）。赤い線が持ち替え（0・真ん中・右端）", fill=INK, font=small)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.crop((0, 0, W, y + 10)).save(path)


def turned(al: Along, x0: float) -> float:
    """How far from x0 the stripe turns back, nearest it: where its slope goes through 90 deg."""
    L = len(al.xs) * (al.xs[1] - al.xs[0])
    d = (al.xs - x0 + L / 2.0) % L - L / 2.0
    s = al.slope - 90.0
    best = []
    for i in range(len(s)):
        j = (i + 1) % len(s)
        if s[i] * s[j] <= 0.0 and abs(d[i]) < L / 4.0:
            best.append((abs(d[i]), float(d[i])))
    return min(best)[1] if best else math.nan


def report(c: Cord, even_s: Cord, even_z: Cord | None, stem: str, title: str) -> None:
    al, ev = along(c), along(even_s)
    ms, ems = middles(c), middles(even_s)
    wide = even_s
    dans = int(round(c.L / c.dan))
    at = np.arange(0.25, dans, 0.25) * c.dan
    half = c.L / 2.0
    mirrored = [m * np.array([1.0, 1.0, -1.0]) for m in ems]
    zms = middles(even_z) if even_z is not None else mirrored
    s_far, z_far = unlike(c, ms, wide, ems, at), unlike(c, ms, even_z or wide, zms, at)
    far = np.where((at < half)[:, None], s_far, z_far)
    own = unlike(even_s, ems, even_s, ems, np.linspace(0.3, 0.7, 5) * even_s.L)
    other = [m[:, [0, 1, 2]] for m in mirrored]
    cross = unlike(c, other, wide, ems, np.linspace(0.3, 0.7, 5) * even_s.L)
    print(f"\n### {title}\n\nΣℓ ÷（本数 × L） {c.ratio:.5f}（一様な S {even_s.ratio:.5f}）、区間のねじ {math.degrees(c.psi):+.2f}°。一様な S の値: 太さの平均 {ev.mean.mean():.3f} D（"
          f"{ev.mean.min():.3f}〜{ev.mean.max():.3f}）、最も広い側 {ev.most.mean():.3f}、最も狭い側 {ev.least.mean():.3f}、断面の面積の丸 {ev.round.mean():.3f}、色の帯 {np.median(ev.slope):.1f}°（"
          f"{ev.slope.min():.1f}〜{ev.slope.max():.1f}）。一様な形どうしを重ねた残り {own[:, 0].max():.3f} D、S と、それを鏡に映したものを重ねた残り {cross[:, 0].mean():.3f} D\n")
    print("| 場所（段。S が 0〜6、Z が 6〜12） | 太さ: 平均 | 最も広い側 | 最も狭い側 | 面積の丸 | 色の帯の傾き | 帯のはっきり（一様な S で " + f"{ev.strong.mean():.2f}" + "） | 一様な形との違い（二乗平均・最大、D） |\n|" + "---|" * 8)
    for k in np.arange(0.0, dans + 0.01, 0.5):
        i = int(min(len(al.xs) - 1, round(k * c.dan / (al.xs[1] - al.xs[0]))))
        j = int(np.abs(at - k * c.dan).argmin())
        print(f"| {k:g} | {al.mean[i]:.3f} | {al.most[i]:.3f} | {al.least[i]:.3f} | {al.round[i]:.3f} | {al.slope[i]:.0f}° | {al.strong[i]:.2f} | {far[j, 0]:.3f}・{far[j, 1]:.2f} |")
    for nm, x0 in (("持ち替え [4]（S → Z）", half), ("持ち替え [8]（Z → S）", 0.0)):
        x = turned(al, x0)
        d = np.abs((al.xs - x0 + half) % c.L - half)
        near = d < c.dan
        i = int(np.flatnonzero(near)[al.mean[near].argmax()])
        print(f"- {nm}: 帯が折り返すのは持ち替えの高さから {x / c.dan:+.2f} 段。±1 段の中の太さの平均の最大 {al.mean[i]:.3f} D（一様な S の {al.mean[i] / ev.mean.mean() - 1.0:+.1%}）、最小 {al.mean[near].min():.3f} D（"
              f"{al.mean[near].min() / ev.mean.mean() - 1.0:+.1%}）")
    ws, es = ways(c, ms, al), ways(even_s, ems, ev)
    inside = lambda w, a, b: (w.x >= a) & (w.x < b)  # noqa: E731
    e_bend = max(float(w.bend[inside(w, 0.0, even_s.L)].max()) for w in es)
    e_out = max(float(w.out[inside(w, 0.0, even_s.L)].max()) for w in es)
    e_float = [f[3] for f in floats(es, 0.0, even_s.L)]
    print(f"\n一様な S: 糸の向きの変わりの最大（1 D の間） {e_bend:.0f}°、芯の最も外 {e_out:.3f} D、表に出続ける長さの中央 {np.median(e_float):.2f} D・最大 {max(e_float):.2f} D\n")
    print("| 持ち替え | 糸 | 向きの変わりの最大（1 D の間） | 芯の最も外 | 返し目（±0.5 段）にかかる、表に出続ける最も長い所 |\n|---|---|---|---|---|")
    for nm, x0, a, b in (("[4]", half, half - c.dan, half + c.dan), ("[8]", c.L, c.L - c.dan, c.L + c.dan)):
        fl = floats(ws, x0 - 0.5 * c.dan, x0 + 0.5 * c.dan)
        for y, w in enumerate(ws):
            k = inside(w, a, b)
            mine = max((f for f in fl if f[0] == y), key=lambda f: f[3], default=None)
            print(f"| {nm} | {y + 1} | {w.bend[k].max():.0f}° | {w.out[k].max():.3f} D | " + (f"{mine[3]:.2f} D（持ち替えから {(mine[1] - x0) / c.dan:+.1f}〜{(mine[2] - x0) / c.dan:+.1f} 段）" if mine else "—") + " |")
    path = os.path.join(PEEK, f"along-{stem}.png")
    picture(path, c, al, ev, at, far, float(own[:, 0].max()), title)
    print(f"\n{path}", flush=True)


def tubes(lam: float, word: str = "gaeshi", turn: str = "free") -> None:
    nm, sh, g = one.best(word, lam, turn)
    _, es, eg = one.best("s", lam, "free")
    c, e = cord(nm, sh, g), cord("s", es, eg)
    report(c, e, None, f"tubes-{word}-{turn}-{lam:g}", f"管、{'6' if word == 'gaeshi' else '12'} 段ずつの返し、ねじ{'自由' if turn == 'free' else ' 0 に固定'}、λ {lam:g} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("tubes", "silks"))
    ap.add_argument("--lam", type=float, default=one.APP_LAM)
    ap.add_argument("--word", default="gaeshi")
    ap.add_argument("--turn", choices=("free", "zero"), default="free")
    ap.add_argument("--way", default="")
    a = ap.parse_args()
    if a.what == "tubes":
        tubes(a.lam, a.word, a.turn)
    else:
        import two
        two.along_of(a.way, a.lam)
