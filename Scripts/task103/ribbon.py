"""Task 103: what is measured of a solve: how flat, how tight a helix, who is at the edges, how long the threads are.

    .build/task075/venv/bin/python Scripts/task103/ribbon.py      # the measures on a strip whose answer is known

- **Width and thickness**: the section's slow turn taken off (every point turned back by psi x / L), the braid is a straight strip; the widest and the narrowest of
  its widths seen from all round, the threads' thickness counted (`FORMAT.md`'s `outline`). Bumps of the whole section count: the cuts' own values stand beside them.
- **The helix**: one whole turn is 2 pi / |psi| cycles of L.
- **Who is at the edge**: at every cut, whose thread reaches farthest to either side along the width; and how far from the middle a group's threads are on the average
  along their length, in half widths (0 the middle, 1 the outline).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nejiri as nj  # noqa: E402

fr = nj.fr
DEGS = np.radians(np.arange(0.0, 180.0, 1.0))
CUTS = 48


def untwisted(p: np.ndarray, psi: float, L: float) -> np.ndarray:
    a = -psi * p[:, 0] / L
    c, s = np.cos(a), np.sin(a)
    return np.column_stack([p[:, 0], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]])


@dataclass
class Ribbon:
    wide: float                         # D, of the whole section
    thin: float
    wide_cut: float                     # D, the median cut's
    thin_cut: float
    angle: float                        # rad: the direction of the width at x = 0
    cycles: float                       # a whole turn, cycles (+ anticlockwise going up)
    pitch: float                        # a whole turn, D
    length: dict                        # group -> mean length of its threads / L
    edge: dict                          # group -> share of the cuts' two ends it is at
    out: dict                           # group -> mean distance from the middle along the width / half the width
    face: dict                          # group -> the same across, along the thickness / half the thickness

    @property
    def flat(self) -> float:
        return self.wide / self.thin

    @property
    def helix(self) -> float:
        return self.pitch / self.wide


def measured(sh: fr.Shape, unit: float, yarn_of: np.ndarray) -> Ribbon:
    """unit: D in the shape's lengths."""
    yarn_of = np.asarray(yarn_of)
    thick = 1.0                                                         # the solver's threads are 1 thick
    lines = [untwisted(sh.followed(f, 3), sh.psi, sh.L) for f in range(sh.silks)]
    pts, who = [], []
    for f, line in enumerate(lines):
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.linspace(0.0, u[-1], int(math.ceil(u[-1] / 0.1)) + 1)
        p = np.stack([np.interp(at, u, line[:, k]) for k in range(3)], axis=1)
        p[:, 0] -= sh.L
        pts.append(p)
        who.append(np.full(len(p), yarn_of[f]))                         # a thread keeps its colour; its group is closed under `src`
    p, who = np.concatenate(pts), np.concatenate(who)
    on = (p[:, 0] >= 0.0) & (p[:, 0] < sh.L)
    along = lambda q, t: q[:, 1] * math.cos(t) + q[:, 2] * math.sin(t)  # noqa: E731
    ext = np.array([np.ptp(along(p[on], t)) for t in DEGS]) + thick
    k = int(ext.argmax())
    t = float(DEGS[k])
    u, v = along(p, t), along(p, t + math.pi / 2)
    mid = 0.5 * (u[on].max() + u[on].min())
    wides, thins, ends = [], [], []
    for x in (np.arange(CUTS) + 0.5) / CUTS * sh.L:
        d = p[:, 0] - x
        near = np.abs(d) < thick / 2
        r = np.sqrt((thick / 2) ** 2 - d[near] ** 2)
        cut = [float((along(p[near], s) + r).max() - (along(p[near], s) - r).min()) for s in DEGS[::3]]
        wides.append(max(cut))
        thins.append(min(cut))
        w = who[near]
        ends += [w[np.argmax(u[near] + r)], w[np.argmin(u[near] - r)]]
    ends = np.array(ends)
    ell = sh.lengths()
    ours = {g: on_[yarn_of] for g, on_ in nj.GROUPS.items()}
    hit = {g: nj.GROUPS[g][who] & on for g in nj.GROUPS}
    cycles = 2 * math.pi / sh.psi if sh.psi else math.inf
    return Ribbon(float(ext.max()) / unit, float(ext.min()) / unit, float(np.median(wides)) / unit, float(np.median(thins)) / unit, t, cycles, abs(cycles) * sh.L / unit,
                  {g: float(ell[m].mean() / sh.L) for g, m in ours.items()}, {g: float(nj.GROUPS[g][ends].mean()) for g in nj.GROUPS},
                  {g: float(np.abs(u[m] - mid).mean() / (ext.max() / 2)) for g, m in hit.items()}, {g: float(np.abs(v[m] - v[on].mean()).mean() / (ext.min() / 2)) for g, m in hit.items()})


HEADER = ("幅・厚さ（D） | 幅 ÷ 厚さ（切り口の中央値） | 1 回の回り | 1 回転 | 1 回転 ÷ 幅 | 糸の長さ ÷ 区間: 横（黄）・縦（桃）・斜め（水色） | 横 ÷ ほかの平均 | 縁に居る割合: 黄・桃・水色 | "
          "黄の、幅の真ん中からの離れ（縁 = 1）")


def others(r: Ribbon) -> float:
    """The length of a thread of 横方向 over the mean of the rest (four pink, eight blue)."""
    return r.length["横（黄）"] / ((4 * r.length["縦（桃）"] + 8 * r.length["斜め（水色）"]) / 12)


def row(r: Ribbon) -> str:
    ell, e = list(r.length.values()), list(r.edge.values())
    return (f"{r.wide:.2f}・{r.thin:.2f} | {r.flat:.2f}（{r.wide_cut / r.thin_cut:.2f}） | {360 / r.cycles:+.2f}° | {abs(r.cycles):.1f} 回・{r.pitch:.1f} D | {r.helix:.2f} | "
            + "・".join(f"{v:.3f}" for v in ell) + f" | {others(r):.3f} | " + "・".join(f"{v:.0%}" for v in e) + f" | {r.out['横（黄）']:.2f}")


def main() -> None:
    """Sixteen straight threads in two layers of eight, the whole turned by 18 deg a section: 8 x 2 threads, the yellow ones at the two ends."""
    psi, L = math.radians(18.0), 3.0
    place = [(y - 3.5, z) for y in range(8) for z in (-0.5, 0.5)]
    order = sorted(range(16), key=lambda i: -abs(place[i][0]))          # the ends first
    to = [int(i) for i in np.nonzero(nj.ACROSS)[0]] + [int(i) for i in np.nonzero(~nj.ACROSS)[0]]
    chains = [None] * 16
    for i, yarn in zip(order, to):
        x = np.linspace(0.0, L, 61)
        a = psi * x / L
        y, z = place[i]
        chains[yarn] = np.column_stack([x, y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)])
    r = measured(fr.from_chains(chains, np.arange(16), psi, L), 1.0, np.arange(16))
    print("| " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 1) + "\n| " + row(r) + " |")
    print(f"答え: 幅 8・厚さ 2、1 回転 20 回・60 D、÷ 幅 7.5、黄が縁に 100%、長さ（黄、縁に居る）{np.mean([math.hypot(1, psi / L * math.hypot(y, z)) for y, z in place if abs(y) > 3]):.3f}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
