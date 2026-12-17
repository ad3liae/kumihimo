"""Task 114: how triangular a braid's cross-section is, how fast the triangle turns along the cord, its grooves, and which threads make its corners.

    .build/task075/venv/bin/python Scripts/task114/cut.py check      # the measures on shapes whose answer is known
    .build/task075/venv/bin/python Scripts/task114/cut.py others     # 八つ金剛 S and 角八つ as exported (the app's), by the same measures
    .build/task075/venv/bin/python Scripts/task114/cut.py tubes      # every lambda's shortest tube solve (stage one)
    .build/task075/venv/bin/python Scripts/task114/cut.py silks      # every lambda's shortest silk solve (stage two)

**The outline r(theta)** of one cut square to the axis is Task 101's (`square.py`): the farthest the silks reach from the axis in direction theta, every silk the balls of
its thickness along its line. The axis is x's: this braid turns, so the solve's repeat is a turn about it.

- **Triangular** (`wave(.., 3)`): the strength of the three-fold wave over the mean radius, |a3 + i b3| / r0, as Task 101's four-fold one. A circle 0, a sharp
  equilateral triangle 0.275, a Reuleaux triangle 0.129 (`check`). Given for the mean outline, the cuts turned back by the section's even turn psi x / L first (what is there all along the cord),
  and for single cuts (their median).
- **The triangle's turn**: the corner direction (the three-fold wave's phase / 3) cut after cut in the cord's own frame, unwrapped by less than 60 deg a step, over one
  section and on into the next: `turn`, deg a dan. It is psi plus or less whole thirds of a turn: which, only the cuts can say. **A whole turn** (360 deg) takes
  360 / turn dan; over the mean width seen from the side (`width`).
- **The grooves**: the three troughs of the mean outline. `depth`: the three-fold wave's top less its bottom, 2 r0 |c3| (D): the mean outline's own highest less lowest
  is the gaps between the yarns more than the grooves (a sharp triangle's true depth is half its corner's radius, this 0.35 of it; a Reuleaux triangle's 0.16). The groove runs round at the trough's radius as the
  triangle turns: from the axis at atan(r_trough x turn / lambda), seen from the side; **written as Task 031's angles** (the cord stood up, from the line across it,
  ＼ positive): a triangle turning anticlockwise seen from the top (天) going up is a right-handed screw, its grooves ／, negative.
- **Which threads are at the corners** (the book's 特徴): every yarn's middle in every cut (the mean of its silks' points within a quarter silk of the cut), its angle
  from the nearest corner: cos 3(theta - corner) is +1 at a corner, -1 in a groove. Its mean over the cuts, and the yarn's distance from the axis, group by group. And
  the outermost thread in the directions of the corners and of the troughs (within 5 deg): how often it is one of the threes, one of the pairs.
- **The width seen from the side**, every direction of the mean outline: its least and greatest (a sharp triangle 1.155, 2 / sqrt 3; a Reuleaux triangle 1).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hands as hd  # noqa: E402

fr = hd.fr
STEP = 0.05                             # silk thicknesses
CUTS = 64                               # a section
THETA = np.radians(np.arange(0.0, 360.0, 1.0))


def wave(r: np.ndarray, k: int) -> np.ndarray:
    """The k-fold wave of outlines (..., theta) over their mean radius (complex: its phase says where it is highest)."""
    return 2.0 * (r * np.exp(-1j * k * THETA)).mean(axis=-1) / r.mean(axis=-1)


def corner_of(c3: complex | np.ndarray) -> np.ndarray:
    """rad: the direction (one of the three) the three-fold wave is highest in."""
    return -np.angle(c3) / 3.0


def widths(r: np.ndarray) -> np.ndarray:
    """(180,) the width of an outline seen from the side, every degree: the extent across, r's support function both ways. r: (360,) by THETA."""
    u = np.stack([np.cos(THETA), np.sin(THETA)], axis=1)
    pts = r[:, None] * u
    out = []
    for t in np.radians(np.arange(0.0, 180.0, 1.0)):
        v = pts @ np.array([math.cos(t), math.sin(t)])
        out.append(float(v.max() - v.min()))
    return np.array(out)


@dataclass
class Measures:
    lam: float                          # D a section
    psi: float                          # deg a section
    r0: float                           # D: mean radius of the mean outline
    w3: float                           # the mean outline's three-fold wave
    w3_cuts: np.ndarray                 # each cut's
    w2: float
    w4: float
    turn: float                         # deg a section: the triangle's corner, followed
    depth: float                        # D
    trough: float                       # D: the radius at the troughs
    groove: float                       # deg, Task 031's sign
    width: tuple[float, float, float]   # D: least, mean, greatest seen from the side
    near: dict                          # group -> (mean cos 3(theta - corner), mean distance from the axis D, spread of cos)
    owners: dict                        # "corner"/"trough" -> (share of threes, share of pairs)

    @property
    def lead(self) -> float:
        """D: the length of one whole turn of the triangle."""
        return 360.0 / abs(self.turn) * self.lam if self.turn else math.inf

    def row(self) -> str:
        n3, n2 = self.near.get("3"), self.near.get("2")
        return (f"{self.w3:.4f} / {np.median(self.w3_cuts):.4f}（{self.w3_cuts.min():.3f}〜{self.w3_cuts.max():.3f}） | {self.w2:.4f}・{self.w4:.4f} | {self.turn:+.2f}°（ψ {self.psi:+.2f}°） | "
                f"{self.lead / self.width[1]:.2f} | {self.depth:.2f} D（谷の半径 {self.trough:.2f}、平均 {self.r0:.2f}） | {self.groove:+.1f}° | "
                f"{n3[0]:+.2f}・{n2[0]:+.2f}（{n3[1]:.2f}・{n2[1]:.2f} D） | {100 * self.owners['corner'][0]:.0f}%・{100 * self.owners['trough'][1]:.0f}% | "
                f"{self.width[2] / self.width[0]:.3f}（{self.width[0]:.2f}〜{self.width[2]:.2f} D） |")


HEADER = ("3倍の波: 平均の外形 / 切り口ごと（中央値、範囲） | 2倍・4倍の波（平均の外形） | 三角の回り（1 段） | 1 回転 ÷ 幅 | 溝の深さ | 溝の傾き | "
          "角からの向き cos 3Δ: 3 本の組・2 本の組（軸からの離れ） | 角の向きで一番外が 3 本の組・溝の向きで 2 本の組 | 横から見た幅 最大 ÷ 最小")


class Cord:
    def __init__(self, sh: fr.Shape, unit: float, yarn_of: np.ndarray, groups: np.ndarray | None = None, cuts: int = CUTS) -> None:
        """unit: D in the shape's lengths (1 is a silk's thickness). groups: (yarns,) "2"/"3" (the book's two kinds of group), by the yarn's number at the section's start."""
        self.sh, self.unit, self.yarn_of = sh, unit, np.asarray(yarn_of)
        self.groups = groups
        pts, silk = [], []
        for f in range(sh.silks):
            line = sh.followed(f, 3)
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
            at = np.linspace(0.0, u[-1], int(math.ceil(u[-1] / STEP)) + 1)
            p = np.stack([np.interp(at, u, line[:, k]) for k in range(3)], axis=1)
            p[:, 0] -= sh.L                                             # the middle one of the three sections from 0 to L
            pts.append(p)
            silk.append(np.full(len(p), f))
        self.lab, self.silk = np.concatenate(pts), np.concatenate(silk)
        a = -sh.psi * self.lab[:, 0] / sh.L                             # turned back by the even turn: the cord's own frame
        c, s = np.cos(a), np.sin(a)
        p = self.lab
        self.p = np.stack([p[:, 0], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]], axis=1)
        self.x = (np.arange(cuts) + 0.5) / cuts * sh.L
        got = [self.cut(x) for x in self.x]
        self.r = np.array([g[0] for g in got])                          # (cuts, theta), the cord's own frame
        for r in self.r:
            no = ~np.isfinite(r)
            if no.any():
                r[no] = np.interp(THETA[no], THETA[~no], r[~no], period=2 * math.pi)
        self.owner = np.array([g[1] for g in got])
        self.mean = self.r.mean(axis=0)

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

    def corners(self) -> np.ndarray:
        """rad, (cuts,): each cut's corner in the cord's own frame, unwrapped (by less than a sixth of a turn a cut) from the mean outline's."""
        own = corner_of(wave(self.r, 3))
        c0 = float(corner_of(wave(self.mean, 3)))
        third = 2 * math.pi / 3
        out = np.empty_like(own)
        prev = c0
        for k in range(len(own)):
            out[k] = own[k] + third * round((prev - own[k]) / third)
            prev = out[k]
        return out

    def turn(self) -> float:
        """deg a section: the corner followed through the section into the next (the section's first cut again, turned by psi), in the frame that stands still."""
        c = self.corners()
        lab = c + self.sh.psi * self.x / self.sh.L
        third = 2 * math.pi / 3
        nxt = c[0] + self.sh.psi * (self.x[0] / self.sh.L + 1.0)        # the next section's first cut is this one's, turned by psi
        nxt += third * round((lab[-1] + (lab[-1] - lab[-2]) - nxt) / third)
        return math.degrees(nxt - lab[0])

    def middles(self) -> tuple[np.ndarray, np.ndarray]:
        """((cuts, yarns, 2) every yarn's middle in every cut, own frame, D; (cuts, yarns) whether it was found)."""
        yarns = int(self.yarn_of.max()) + 1
        out, got = np.zeros((len(self.x), yarns, 2)), np.zeros((len(self.x), yarns), dtype=bool)
        ys = self.yarn_of[self.silk]
        for k, x0 in enumerate(self.x):
            on = np.abs(self.p[:, 0] - x0) < 0.25
            for y in range(yarns):
                m = on & (ys == y)
                if m.any():
                    out[k, y] = self.p[m, 1:].mean(axis=0) / self.unit
                    got[k, y] = True
        return out, got

    def measures(self) -> Measures:
        sh, u = self.sh, self.unit
        c3 = wave(self.mean, 3)
        r0 = float(self.mean.mean()) / u
        corner = float(corner_of(c3))
        trough_dirs = corner + math.pi / 3 + 2 * math.pi / 3 * np.arange(3)
        at = lambda t: float(np.interp(np.mod(t, 2 * math.pi), np.append(THETA, 2 * math.pi), np.append(self.mean, self.mean[0])))  # noqa: E731
        trough = float(np.mean([at(t) for t in trough_dirs])) / u
        turn = self.turn()
        lam = sh.L / u
        groove = 90.0 - math.degrees(math.atan(trough * math.radians(abs(turn)) / lam))
        groove = -groove if turn > 0 else groove
        w = widths(self.mean) / u
        near, owners = {}, {}
        if self.groups is not None:
            mid, got = self.middles()
            corners = self.corners()
            # the yarn's number at the start of the section: the silk's own yarn (yarn_of is by the section's start)
            th = np.arctan2(mid[..., 1], mid[..., 0])
            cos3 = np.cos(3.0 * (th - corners[:, None]))
            rad = np.hypot(mid[..., 0], mid[..., 1])
            for gname in ("3", "2"):
                sel = np.array([g == gname for g in self.groups])
                m = got & sel[None, :]
                near[gname] = (float(cos3[m].mean()), float(rad[m].mean()), float(cos3[m].std()))
            kind = np.array([self.groups[y] for y in self.yarn_of])
            for what, base in (("corner", 0.0), ("trough", math.pi / 3)):
                sh3, sh2, n = 0, 0, 0
                for k in range(len(self.x)):
                    for j in range(3):
                        t = corners[k] + base + 2 * math.pi / 3 * j
                        off = np.abs(np.angle(np.exp(1j * (THETA - t)))) < math.radians(5.5)
                        g = kind[self.owner[k, off]]
                        sh3, sh2, n = sh3 + int((g == "3").sum()), sh2 + int((g == "2").sum()), n + len(g)
                owners[what] = (sh3 / n, sh2 / n)
        return Measures(lam, math.degrees(sh.psi), r0, float(abs(c3)), np.abs(wave(self.r, 3)), float(abs(wave(self.mean, 2))), float(abs(wave(self.mean, 4))),
                        turn, 2.0 * r0 * float(abs(c3)), trough, groove, (float(w.min()), float(w.mean()), float(w.max())), near, owners)


def polygon(corners: int, turn: float = 0.0) -> np.ndarray:
    """r(theta) of a sharp regular polygon, its corners at radius 1, one of them in direction `turn`."""
    a = 2 * math.pi / corners
    return math.cos(a / 2) / np.cos(np.mod(THETA - turn, a) - a / 2)


def reuleaux() -> np.ndarray:
    """r(theta) of a Reuleaux triangle whose corners are at radius 1 (by its points, every corner direction 90 deg)."""
    pts = []
    corners = [np.array([math.cos(math.radians(90 + 120 * k)), math.sin(math.radians(90 + 120 * k))]) for k in range(3)]
    side = math.sqrt(3.0)
    for k in range(3):
        c = corners[k]
        a0 = math.atan2(*(corners[(k + 1) % 3] - c)[::-1])
        a1 = math.atan2(*(corners[(k + 2) % 3] - c)[::-1])
        if a1 < a0:
            a1 += 2 * math.pi
        for t in np.linspace(a0, a1, 400):
            pts.append(c + side * np.array([math.cos(t), math.sin(t)]))
    p = np.array(pts)
    t, r = np.arctan2(p[:, 1], p[:, 0]), np.hypot(p[:, 0], p[:, 1])
    k = np.argsort(t)
    return np.interp(THETA, np.mod(t[k], 2 * math.pi), r[k], period=2 * math.pi)


def triangle_cord(turn: float, lam: float, rows: int = 6, cuts: int = 16) -> Cord:
    """Silks standing in a triangle of `rows` rows (thickness 1, touching), turned by `turn` deg a section about the axis through its middle, a section lam long.
    Its threes are the silks at the corners, its pairs those in the middles of the sides."""
    pts = []
    for i in range(rows):
        for j in range(rows - i):
            pts.append((i + 0.5 * j, j * math.sqrt(3) / 2))
    p = np.array(pts)
    p -= p.mean(axis=0)
    rot = math.radians(90.0) - math.atan2(p[0, 1], p[0, 0])
    c, s = math.cos(rot), math.sin(rot)
    p = p @ np.array([[c, s], [-s, c]])
    x = np.linspace(0.0, lam, 41)
    a = math.radians(turn) * x / lam
    chains = [np.column_stack([x, np.cos(a) * u - np.sin(a) * v, np.sin(a) * u + np.cos(a) * v]) for u, v in p]
    sh = fr.from_chains(chains, np.arange(len(chains)), math.radians(turn), lam)
    r = np.hypot(p[:, 0], p[:, 1])
    th = np.arctan2(p[:, 1], p[:, 0])
    groups = np.where((r > 0.9 * r.max()), "3", np.where((r < 0.8 * r.max()) & (r > 0.4 * r.max()) & (np.cos(3 * (th - math.pi / 2)) < -0.5), "2", "-"))
    return Cord(sh, 1.0, np.arange(len(chains)), groups, cuts)


def check() -> None:
    for what, r in (("円", np.ones_like(THETA)), ("尖った正三角形（角 90°）", polygon(3, math.radians(90))), ("ルーローの三角形", reuleaux()),
                    ("正方形", polygon(4)), ("正六角形", polygon(6))):
        c3 = wave(r, 3)
        w = widths(r)
        print(f"{what}: 3倍の波 {abs(c3):.4f}（角の向き {math.degrees(float(corner_of(c3))) % 120:.1f}°、120° ごと）、4倍 {abs(wave(r, 4)):.4f}、横から見た幅 最大 ÷ 最小 {w.max() / w.min():.4f}")
    lam = 5.0
    for turn in (0.0, 20.0, -35.0, 100.0):
        t = triangle_cord(turn, lam)
        m = t.measures()
        r_tr = m.trough
        want = 90.0 - math.degrees(math.atan(r_tr * math.radians(abs(turn)) / lam)) if turn else 90.0
        print(f"絹糸 21 本の三角、1 区間 {lam:g} で {turn:+g}° 回す: 3倍の波 {m.w3:.4f}（切り口 {np.median(m.w3_cuts):.4f}）、三角の回り {m.turn:+.2f}°、"
              f"溝の傾き {m.groove:+.1f}°（答え {'-' if turn > 0 else ''}{want:.1f}°）、角の糸 cos 3Δ {m.near['3'][0]:+.2f}、辺の真ん中の糸 {m.near['2'][0]:+.2f}、"
              f"一番外: 角 {100 * m.owners['corner'][0]:.0f}% が角の糸、溝 {100 * m.owners['trough'][1]:.0f}% が辺の糸、幅 {m.width[2] / m.width[0]:.3f}")


def others() -> list[tuple[str, Measures]]:
    sys.path.insert(1, os.path.join(hd.fa._SCRIPTS, "task097"))
    import read as rd
    out = []
    print("| 組み | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 2))
    for nm, folder in (("yatsu-kongo-s-8", rd.EXPORT), ("kaku-yatsu-8", os.path.join(hd.fa._SCRIPTS, "task101", "export"))):
        sec = rd.load(nm, folder)
        thick = float(sec.head["silkDiameter"])
        sh = fr.from_chains([p / thick for p in sec.lines], sec.next, sec.turn, sec.length / thick)
        m = Cord(sh, 1.0 / thick, sec.yarn - 1).measures()
        m.near, m.owners = {"3": (math.nan,) * 3, "2": (math.nan,) * 3}, {"corner": (math.nan,) * 2, "trough": (math.nan,) * 2}
        out.append((nm, m))
        print(f"| {sec.head['name']}（{sec.head['pitch']:g} D） | {m.row()}")
    return out


GROUPS = np.array([hd.kind(y) for y in range(hd.YARNS)])


def of(sh: fr.Shape, g: dict, cuts: int = CUTS) -> Cord:
    """A solve of this task, its yarns' kinds by their numbers at the section's start."""
    return Cord(sh, float(g["unit"]), np.asarray(g["yarn_of"]), GROUPS, cuts)


def tubes() -> None:
    import one
    print("| λ / D | Σℓ ÷（15 L） | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 4))
    lams = sorted({float(g["lam"]) for _, _, g in one.solves() if str(g["done"]) == "settled" and str(g["turn"]) == "free"}, reverse=True)
    for lam in lams:
        _, sh, g = one.best(lam)
        print(f"| {lam:g} | {one.ratio(sh):.5f} | {of(sh, g).measures().row()}", flush=True)


def silks() -> None:
    """The shortest settled silk solve of every lambda (its nodes as they are)."""
    import one
    import two
    best = {}
    for nm, sh, g in two.settled(even=False):
        lam = float(g["lam"])
        if lam not in best or one.ratio(sh) < one.ratio(best[lam][1]):
            best[lam] = (nm, sh, g)
    print("| λ / D | 解 | Σℓ ÷（150 L） | " + HEADER + " |\n|" + "---|" * (HEADER.count("|") + 5))
    for lam in sorted(best, reverse=True):
        nm, sh, g = best[lam]
        print(f"| {lam:g} | {nm} | {one.ratio(sh):.5f} | {of(sh, g).measures().row()}", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    if what == "check":
        check()
    elif what == "tubes":
        tubes()
    elif what == "silks":
        silks()
    else:
        others()
