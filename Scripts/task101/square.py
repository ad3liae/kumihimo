"""Task 101: how square a braid's cross-section is, in numbers, and which threads its corners are made of.

    .build/task075/venv/bin/python Scripts/task101/square.py check     # the measures on sections whose answer is known
    .build/task075/venv/bin/python Scripts/task101/square.py solves    # every settled solve of stage two
    .build/task075/venv/bin/python Scripts/task101/square.py kongo     # 八つ金剛 S as Task 097 exported it, by the same measures

**The outline r(theta)** of one cut square to the axis: the farthest the silks reach from the middle in direction theta. A silk is the balls of its thickness along
its line, so the cut at x0 is the union of discs of radius sqrt(1/4 - (x - x0)^2): exact but for the step the line is walked in (STEP silk thicknesses). The middle
is the mean of all the silks' length over the section (a section with no turn may stand anywhere beside x's axis), and for a braid that turns, its axis; its
slow turn is taken off before the cuts are compared.

**Two numbers** of it:
- `wave`: the strength of its four-fold wave over its mean radius, sqrt(a4^2 + b4^2) / r0. A circle 0, a square with sharp corners 0.140 (`check`).
- `corner / side`: the width through the corners over the width through the sides, the widths r(t) + r(t + 180 deg), the corners where the wave is highest. A circle 1, a
  sharp square 1.414.

Each is given twice. **Of the mean outline** (the cuts' r(theta) averaged, then measured): what is there all along the cord in one direction. **Of single cuts**
(each with its own corners, the median): more, since any bumpy outline has some four-fold wave.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaku as kk  # noqa: E402

fr = kk.fr
STEP = 0.05                             # silk thicknesses
CUTS = 64                               # a section
THETA = np.radians(np.arange(0.0, 360.0, 1.0))
HALF = len(THETA) // 2
CORNER_GROUP = np.array([p + 1 in kk.CORNER_YARNS for p in range(kk.YARNS)])
HEADER = ("角の向き（東から反時計回り） | 4倍の波: 平均の外形 / 切り口ごと（中央値、範囲） | 角 ÷ 辺: 平均の外形 / 切り口ごと | 2倍の波（平均の外形） | 「特徴」の4本が一番外に居る割合 "
          "北東・北西・南西・南東の角 | 横から見た幅 最小 / 最大（D、その向き）")


def wave(r: np.ndarray, k: int) -> complex:
    """The k-fold wave of outlines (..., theta) over their mean radius."""
    return 2.0 * (r * np.exp(-1j * k * THETA)).mean(axis=-1) / r.mean(axis=-1)


def corner_of(r: np.ndarray) -> np.ndarray:
    """rad, 0 to 90 deg: the direction the four-fold wave is highest in."""
    return np.mod(-np.angle(wave(r, 4)) / 4.0, math.pi / 2.0)


def ratio(r: np.ndarray, corner: float) -> float:
    """The mean of the two widths through the corners over the mean of the two through the sides."""
    at = lambda t: float(np.interp(np.mod(t, 2 * math.pi), np.append(THETA, 2 * math.pi), np.append(r, r[0])))  # noqa: E731
    wide = lambda t: at(t) + at(t + math.pi)  # noqa: E731
    return (wide(corner) + wide(corner + math.pi / 2)) / (wide(corner + math.pi / 4) + wide(corner + 3 * math.pi / 4))


class Section:
    def __init__(self, sh: fr.Shape, unit: float, yarn_of: np.ndarray, cuts: int = CUTS, centred: bool | None = None) -> None:
        """unit: D in the shape's lengths (whose 1 is the silk's thickness)."""
        self.sh, self.unit, self.yarn_of = sh, unit, np.asarray(yarn_of)
        centred = abs(sh.psi) < 1e-6 if centred is None else centred
        pts, silk = [], []
        for f in range(sh.silks):
            line = sh.followed(f, 3)
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            at = np.linspace(0.0, u[-1], int(math.ceil(u[-1] / STEP)) + 1)
            p = np.stack([np.interp(at, u, line[:, k]) for k in range(3)], axis=1)
            p[:, 0] -= sh.L                                             # the middle one of the three sections from 0 to L
            own = np.empty(len(p), dtype=int)                           # the yarn (at the middle section's start) these points are of does not matter: the group does
            own[:] = f
            pts.append(p)
            silk.append(own)
        p, self.silk = np.concatenate(pts), np.concatenate(silk)
        on = (p[:, 0] >= 0.0) & (p[:, 0] < sh.L)
        self.middle = p[on, 1:].mean(axis=0) if centred else np.zeros(2)
        p[:, 1:] -= self.middle
        a = -sh.psi * p[:, 0] / sh.L
        c, s = np.cos(a), np.sin(a)
        self.p = np.stack([p[:, 0], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]], axis=1)
        self.x = (np.arange(cuts) + 0.5) / cuts * sh.L
        got = [self.cut(x) for x in self.x]
        self.r = np.array([g[0] for g in got])                          # (cuts, theta)
        # a direction that meets no silk (only stage one's tubes leave any): the outline goes straight from the one side of it to the other
        self.missed = float((~np.isfinite(self.r)).mean())
        for r in self.r:
            no = ~np.isfinite(r)
            r[no] = np.interp(THETA[no], THETA[~no], r[~no], period=2 * math.pi)
        self.owner = np.array([g[1] for g in got])                      # the silk that is outermost there
        self.mean = self.r.mean(axis=0)
        self.corner = float(corner_of(self.mean))

    def cut(self, x0: float) -> tuple[np.ndarray, np.ndarray]:
        on = np.abs(self.p[:, 0] - x0) < 0.5
        q, f = self.p[on], self.silk[on]
        rho2 = 0.25 - (q[:, 0] - x0) ** 2
        u = np.stack([np.cos(THETA), np.sin(THETA)])
        along, across = q[:, 1:] @ u, q[:, 1:] @ np.stack([-u[1], u[0]])
        left = rho2[:, None] - across ** 2
        r = np.where(left > 0.0, along + np.sqrt(np.maximum(left, 0.0)), -np.inf)
        k = r.argmax(axis=0)
        return r[k, np.arange(len(THETA))], f[k]

    def waves(self) -> tuple[float, np.ndarray]:
        return float(abs(wave(self.mean, 4))), np.abs(wave(self.r, 4))

    def straight(self, sections: int = 200) -> float:
        """The four-fold wave of the mean outline of a long cord as it is, its turn not taken off."""
        c = wave(self.r, 4) * self.r.mean(axis=1)
        a = self.sh.psi * (self.x / self.sh.L + np.arange(sections)[:, None])
        return float(abs((c * np.exp(-4j * a)).mean()) / self.r.mean())

    def ratios(self) -> tuple[float, np.ndarray]:
        return ratio(self.mean, self.corner), np.array([ratio(r, float(corner_of(r))) for r in self.r])

    def at_corners(self) -> np.ndarray:
        """(4,): how much of the section's length the outermost thread at each corner (its direction within 5 deg) is one of the four of the 特徴: the corners
        nearest north-east, north-west, south-west, south-east."""
        ours = CORNER_GROUP[self.yarn_of[self.owner]]
        out = []
        for k in range(4):
            want = math.pi / 4 + k * math.pi / 2
            t = self.corner + math.pi / 2 * round((want - self.corner) / (math.pi / 2))
            off = np.abs(np.angle(np.exp(1j * (THETA - t))))
            out.append(float(ours[:, off < math.radians(5.5)].mean()))
        return np.array(out)

    def widths(self, step: float = 5.0) -> tuple[np.ndarray, np.ndarray]:
        """(deg, the extent across seen from the side at each of them, D): the direction is the one the width lies in. The outline's middle over the length: the extent of
        every stretch of 1/4 silk along the axis, its median (as the pictures' outline is read)."""
        degs = np.arange(0.0, 180.0, step)
        on = (self.p[:, 0] >= 0.0) & (self.p[:, 0] < self.sh.L)
        q = self.p[on]
        bins = np.minimum((q[:, 0] / self.sh.L * max(8, int(4 * self.sh.L))).astype(int), max(8, int(4 * self.sh.L)) - 1)
        out = []
        for t in np.radians(degs):
            v = q[:, 1] * math.cos(t) + q[:, 2] * math.sin(t)
            hi, lo = np.full(bins.max() + 1, -np.inf), np.full(bins.max() + 1, np.inf)
            np.maximum.at(hi, bins, v)
            np.minimum.at(lo, bins, v)
            out.append((float(np.median(hi - lo)) + 1.0) / self.unit)
        return degs, np.array(out)

    def row(self) -> str:
        w0, w = self.waves()
        q0, q = self.ratios()
        c = self.at_corners()
        degs, wide = self.widths()
        return (f"{math.degrees(self.corner):.1f}° | {w0:.4f} / {np.median(w):.4f}（{w.min():.3f}〜{w.max():.3f}） | {q0:.3f} / {np.median(q):.3f} | {abs(wave(self.mean, 2)):.4f} | "
                + "・".join(f"{v:.2f}" for v in c) + f" | {wide.min():.2f}（{degs[wide.argmin()]:.0f}°） / {wide.max():.2f}（{degs[wide.argmax()]:.0f}°）")


def polygon(corners: int, turn: float = 0.0) -> np.ndarray:
    """r(theta) of a sharp regular polygon."""
    a = 2 * math.pi / corners
    return 1.0 / np.cos(np.mod(THETA - turn, a) - a / 2)


def check() -> None:
    for what, r in (("円", np.ones_like(THETA)), ("尖った正方形、角が 30°", polygon(4, math.radians(30))), ("正八角形", polygon(8)), ("楕円 1.2", 1 / np.sqrt(np.cos(THETA) ** 2 / 1.44 + np.sin(THETA) ** 2))):
        c = float(corner_of(r))
        print(f"{what}: 4倍の波 {abs(wave(r, 4)):.4f}、角 ÷ 辺 {ratio(r, c):.4f}、角の向き {math.degrees(c):.1f}°、2倍の波 {abs(wave(r, 2)):.4f}")
    # the cuts: silks standing straight along the axis, in a filled square and in a filled circle, beside the axis
    for what, pts in (("まっすぐな絹糸を 9 × 9 の正方形に並べたもの", [(i, j) for i in range(-4, 5) for j in range(-4, 5)]), ("半径 4 の円周に 24 本並べたもの", [(4 * math.cos(k * math.pi / 12), 4 * math.sin(k * math.pi / 12)) for k in range(24)])):
        t = math.radians(20)
        x = np.linspace(0.0, 5.0, 11)
        chains = [np.column_stack([x, np.full(11, 3.0 + math.cos(t) * i - math.sin(t) * j), np.full(11, math.sin(t) * i + math.cos(t) * j)]) for i, j in pts]
        s = Section(fr.from_chains(chains, np.arange(len(chains)), 0.0, 5.0), 1.0, np.zeros(len(chains), dtype=int), cuts=4)
        degs, wide = s.widths()
        print(f"{what}（20° 回し、軸から 3 ずらす）: 4倍の波 {s.waves()[0]:.4f}、角 ÷ 辺 {s.ratios()[0]:.4f}、角の向き {math.degrees(s.corner):.1f}°、中心 {s.middle.round(3)}、幅 {wide.min():.2f}（{degs[wide.argmin()]:.0f}°）〜 {wide.max():.2f}（{degs[wide.argmax()]:.0f}°）")
    # a braid that turns: the same square turned slowly along the axis comes out the same
    x = np.linspace(0.0, 6.0, 61)
    a = math.radians(40) * x / 6.0
    pts = [(i, j) for i in range(-4, 5) for j in range(-4, 5)]
    chains = [np.column_stack([x, np.cos(a) * i - np.sin(a) * j, np.sin(a) * i + np.cos(a) * j]) for i, j in pts]
    s = Section(fr.from_chains(chains, np.arange(len(chains)), math.radians(40), 6.0), 1.0, np.zeros(len(chains), dtype=int), cuts=8)
    print(f"ねじれた正方形（1 区間 40°）: 4倍の波 {s.waves()[0]:.4f}、角 ÷ 辺 {s.ratios()[0]:.4f}")


def kongo() -> Section:
    sys.path.insert(0, os.path.join(kk.fa._SCRIPTS, "task097"))
    import read as rd
    sec = rd.load("yatsu-kongo-s-8")
    thick = float(sec.head["silkDiameter"])
    sh = fr.from_chains([p / thick for p in sec.lines], sec.next, sec.turn, sec.length / thick)
    return Section(sh, 1.0 / thick, sec.yarn - 1, cuts=2 * CUTS)


def solves() -> None:
    """Every settled solve of stage two."""
    import silks as sk
    print("| λ / D | 敷き方・ねじ | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 3))
    for _, sh, g in sk.solves(None):
        if g["done"] == "settled":
            s = Section(sh, float(g["unit"]), g["yarn_of"])
            print(f"| {g['lam']:g} | {dict(own='ねじる', least='ねじらない')[g['way']]}・{'0' if g['turn'] == 'zero' else '自由'} | {s.row()} |", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["solves"]:
        np.seterr(all="ignore")
        solves()
    elif sys.argv[1:] == ["kongo"]:
        s = kongo()
        print("| 組み | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
        print(f"| 八つ金剛 S、2.67 D（097 の書き出し） | {s.row()} |")
    else:
        check()
