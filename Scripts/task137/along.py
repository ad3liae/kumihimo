"""Task 137: what changes along the cord of 十六金剛返し組, beside the uniform 十六金剛組 S (Task 129's taken solve): thickness, section, hollow, the colours' slope, how far from a hand-over it is the uniform cord again.

    .build/task075/venv/bin/python Scripts/task137/along.py NAME ...       # the table by dan from the hand-over, for every solve; the sums
    .build/task075/venv/bin/python Scripts/task137/along.py apart NAME ...  # how far the threads' middles are from the first one's

Task 112's `along.py` (its surface, its running mean over a dan, its `unlike`), with what is different here: a dan is λ; four colours, whose turn round the axis is followed all at once (colour k of the
recipe book's four stands k x 45 deg clockwise of the first and again over against it); and the solve is half a round, so its S is read before the hand-over and, in the mirror, after it.
The sections' own numbers (axes, width / thickness, hollow) are Task 129's `shapes.py`'s, cut by cut.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base
import peek as pk

one, fr, hd, gl = base.one, base.fr, base.hd, base.gl
hd.COLOURS = [""] * hd.YARNS                                            # Task 112's module asks for its own
_path = list(sys.path)
al = base.by_path("along112", "task112", "along.py")
sys.path[:] = _path
sh129 = base.by_path("shapes129", "task129", "shapes.py")
LAM = 2.6
EVEN = os.path.join(base.JYU129, "silks_tight_least_lam2.6.npz")
AT = np.arange(-3.0, 3.01, 0.5)         # dan from the hand-over's height, the end of the last dan of S


class Cord(al.Cord):
    @property
    def dan(self) -> float:
        return self.lam


def as_cord(label: str, sh: fr.Shape, g: dict, mirrored: bool = False) -> Cord:
    """Sections -2 .. 2, D; the axis where the solve has it."""
    unit, back = float(g["unit"]), 2
    lines = [gl._turned(sh.followed(f, 2 * back + 1), -back * sh.psi) / unit - np.array([back * sh.L / unit, 0.0, 0.0]) for f in range(sh.silks)]
    if mirrored:
        lines = [p * np.array([1.0, 1.0, -1.0]) for p in lines]
    return Cord(label, float(g["lam"]), sh.L / unit, -sh.psi if mirrored else sh.psi, lines, np.asarray(g["yarn_of"]).astype(int), 1.0 / unit, one.ratio(sh))


def load(name: str) -> tuple[fr.Shape, dict]:
    sh, g = pk.load(name)
    return gl.whole(pk.centred(sh)), g


def slopes(c: Cord) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(x, the outline's mean width over a dan, its bands' slope from straight across (falling to the right +), the mean width by itself)."""
    xs, high, yarn, wide = al.surface(c)
    cells = c.dan / (xs[1] - xs[0])
    ray = 2.0 * np.pi * np.arange(al.TURNS) / al.TURNS
    k = np.where(yarn < 0, 0, yarn // 2 % 4)
    z = (np.where(yarn < 0, 0.0, np.exp(1j * (2.0 * ray + 0.5 * np.pi * k)))).mean(axis=1) * np.exp(-2j * c.psi * xs / c.L)
    z = al.running(z.real, cells) + 1j * al.running(z.imag, cells)
    phase = np.unwrap(np.angle(z)) / 2.0
    gain = math.pi * round((phase[-1] - phase[0]) / math.pi)
    closed = np.concatenate([phase[-1:] - gain, phase, phase[:1] + gain])
    rate = (closed[2:] - closed[:-2]) / (2.0 * (xs[1] - xs[0])) + c.psi / c.L
    mean = al.running(wide.mean(axis=1), cells)
    return xs, mean, np.degrees(np.arctan2(1.0, -mean / 2.0 * rate)), np.degrees(rate) * c.dan


def cuts(sh: fr.Shape, unit: float, xs: np.ndarray) -> dict[str, np.ndarray]:
    """Task 129's numbers of the section at the heights xs, d_f."""
    lines = [sh.followed(f, 3) for f in range(sh.silks)]
    from scipy.spatial import cKDTree
    out = {k: [] for k in ("ratio", "axes", "hole", "room", "wide")}
    grid = np.stack(np.meshgrid(np.linspace(-0.5, 0.5, 21), np.linspace(-0.5, 0.5, 21)), axis=-1).reshape(-1, 2) * unit
    for x in xs:
        q, _ = sh129.cut(lines, sh.L + x % sh.L)
        e = sh129.extents(q)
        ev = np.linalg.eigvalsh(np.cov(q.T))
        t = cKDTree(q)
        for k, v in (("ratio", e.max() / e.min()), ("axes", math.sqrt(ev[1] / ev[0])), ("hole", 2.0 * (t.query([0.0, 0.0])[0] - 0.5) / unit), ("room", 2.0 * (t.query(grid)[0].max() - 0.5) / unit),
                     ("wide", e.mean() / unit)):
            out[k].append(v)
    return {k: np.array(v) for k, v in out.items()}


def across(sh: fr.Shape, bins: int) -> tuple[float, float]:
    """(width, thickness) along the axes of the silks' spread over the whole section, d_f: Task 124's `across`, the measure of the line for roundness (Task 134)."""
    ps = []
    for f in range(sh.silks):
        p = sh.chain(f)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        ps.append(np.stack([np.interp(np.arange(0.0, u[-1], 0.25), u, p[:, k]) for k in range(3)], axis=1))
    q = np.concatenate(ps)
    q, k = q[:, 1:], np.minimum((q[:, 0] % sh.L / sh.L * bins).astype(int), bins - 1)
    v = np.linalg.eigh(np.cov(q.T))[1]
    wide = [float(np.median([np.ptp((q @ v[:, i])[k == b]) for b in range(bins)])) + 1.0 for i in (1, 0)]
    return wide[0], wide[1]


def _unlike(job: tuple) -> float:
    c, ms, even, even_ms, x = job
    return float(al.unlike(c, ms, even, even_ms, np.array([x]))[0, 0])


def main(names: list[str]) -> None:
    e_sh, e_g = fr.load(EVEN)
    evens = [as_cord("S", e_sh, e_g), as_cord("Z", e_sh, e_g, True)]
    e_ms = [al.middles(c) for c in evens]
    ex, ew, es, et = slopes(evens[0])
    ec = cuts(e_sh, float(e_g["unit"]), np.arange(24) / 24 * e_sh.L)
    print(f"一様な十六金剛 S（129、λ {LAM} D）: 幅 {ew.mean():.3f} D、帯の傾き {es.mean():.1f}°、1 段で回る角 {et.mean():+.2f}°、幅 ÷ 厚さ {np.median(ec['ratio']):.3f}（最大 {ec['ratio'].max():.3f}）、軸の比 {np.median(ec['axes']):.3f}（最大 "
          f"{ec['axes'].max():.3f}）、軸のまわりの空き {np.median(ec['hole']):.2f} D、入る丸の直径 {np.median(ec['room']):.2f} D")
    with ProcessPoolExecutor(2) as pool:
        for nm in names:
            sh, g = load(nm)
            c, unit = as_cord(nm, sh, g), float(g["unit"])
            ms = al.middles(c)
            x, w, s, t = slopes(c)
            turn = c.L / 2.0
            at = turn + AT * c.dan
            far = list(pool.map(_unlike, [(c, ms, evens[int(a > turn)], e_ms[int(a > turn)], a) for a in at]))
            fine = np.arange(288) / 288 * sh.L
            q = cuts(sh, unit, fine)
            read = lambda v, a, over=fine / unit: float(np.interp(a, over, v))  # noqa: E731
            a_dan = lambda v, a: float(np.mean([read(v, (a + d) % c.L) for d in np.linspace(-0.5, 0.5, 13) * c.dan]))  # noqa: E731
            print(f"\n**{nm}**（1 工程 ÷ 幅 {c.L / w.mean():.2f}、写真 6.03）\n\n| 持ち替えから（段） | 幅 ÷ 一様 | 帯の傾き | 1 段で回る角 | 幅 ÷ 厚さ | 軸の比 | 軸のまわりの空き | 入る丸 | 一様な形とのずれ |\n|" + "---|" * 9)
            for d, a, f in zip(AT, at, far):
                print(f"| {d:+.1f} | {read(w, a, x) / ew.mean():.3f} | {read(s, a, x):.0f}° | {read(t, a, x):+.1f}° | {a_dan(q['ratio'], a):.3f} | {a_dan(q['axes'], a):.3f} | {a_dan(q['hole'], a):.2f} | {a_dan(q['room'], a):.2f} | {f:.3f} D |")
            print(f"切り口ごと（1 工程を 288）: 幅 ÷ 厚さ 中央値 {np.median(q['ratio']):.3f}・最大 {q['ratio'].max():.3f}（持ち替えから {(fine[q['ratio'].argmax()] / unit - turn) / c.dan:+.1f} 段）、軸の比 中央値 {np.median(q['axes']):.3f}・最大 "
                  f"{q['axes'].max():.3f}、1.15 を越える切り口 {int((q['axes'] > 1.15).sum())} / 288、軸のまわりの空き {q['hole'].min():.2f}〜{q['hole'].max():.2f} D、入る丸 {q['room'].min():.2f}〜{q['room'].max():.2f} D")
            w2, t2 = across(sh, 160)
            print(f"外形の主軸（1 工程まるごと）: 幅 {w2 / unit:.3f} D、厚さ {t2 / unit:.3f} D、幅 ÷ 厚さ **{w2 / t2:.3f}**")
            back = [float(x[i]) for i in np.flatnonzero(np.sign(t[:-1]) != np.sign(t[1:]))]
            print("帯が折り返す高さ（持ち替えから、段）: " + "、".join(f"{((b - turn) / c.dan + 6) % 12 - 6:+.2f}" for b in back))


def apart(names: list[str]) -> None:
    from scipy.spatial import cKDTree
    first = None
    for nm in names:
        sh, g = load(nm)
        c = as_cord(nm, sh, g)
        ms = al.middles(c)
        if first is None:
            first = [cKDTree(m) for m in ms]
            base_w = slopes(c)[1].mean()
            continue
        best = None
        for shift in np.linspace(-0.4, 0.4, 33):
            for deg in np.linspace(-9.0, 9.0, 13):
                q = [gl._turned(m[(m[:, 0] > 0) & (m[:, 0] < c.L)][::5], math.radians(deg)) + [shift, 0, 0] for m in ms]
                d = np.concatenate([t.query(p)[0] for t, p in zip(first, q)])
                v = (math.sqrt((d ** 2).mean()), float(d.max()), shift, deg)
                best = min(best or v, v)
        print(f"{nm} と {names[0]}: 糸の芯のずれ 二乗平均 {best[0]:.3f} D、最大 {best[1]:.3f} D（{best[2]:+.2f} D・{best[3]:+.1f}° 動かして）、幅の差 {100 * (slopes(c)[1].mean() / base_w - 1):+.2f}%")


if __name__ == "__main__":
    np.seterr(all="ignore")
    apart(sys.argv[2:]) if sys.argv[1] == "apart" else main(sys.argv[1:])
