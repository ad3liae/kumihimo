"""Task 139: half a round of 十六金剛返し組 with **the turn of a dan in its plain part held**, nothing else.

    .build/task075/venv/bin/python Scripts/task139/turned.py      # the reading on uniform cords and on Task 137's solve; the gradient

In Task 137's section the mirror makes a round's own turn 0, but how much S turns on its way (and Z turns back) is free: the solve settles it by the length alone, which hardly says (Task 138: 6.6 deg
a dan, 0.42%). The author has it from the photos: 19.0 deg a dan.

**What is read** (`turn_at`). The middles of the sixteen yarns at a height and a dan further on: in a uniform cord the second are the first, other yarns in the places, turned by psi. The turning that
lays them on each other best (their own middle put on their own middle) is the turn of that dan. Read at heights 2 .. 3 dan it is of the two dan in the middle of S, more than two from either hand-over.
(The silks' angles round the axis, summed, would be the same and a plain function of the nodes; but silks run by the axis on either side of it, and each jump is 2.25 deg.)

**What pulls** (`Turned`). A twisting moment: the silks within a dan of either hand-over are pushed round the axis, those at one end of S one way and those at the other the other (Z: the mirror's), as a
stiff section would be, across each silk, most half a dan off the hand-over and not at all at it. So no one place is gripped, nothing outside touches a silk in the four dan between, and there the cord
carries the one moment from end to end, as a uniform cord held at a turn does (Task 099, 138). In a round the pushes stand still, so it is a plain linear sum, `theta`: how far the one zone has turned
against the other. An augmented Lagrangian brings `theta` to what the reading still lacks; the pushes are laid out afresh, and the turn read again, each time the nodes are respaced. Within `NEAR` of the
goal `theta` is left where it is, so that the length can settle; `FAR` from it, it moves again, and no solve is settled there.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base139 as b9  # noqa: E402

fr, gl, one = b9.fr, b9.gl, b9.one
NEAR, FAR = math.radians(0.1), math.radians(0.3)                        # of a dan's turn


def middles(q: np.ndarray, yarn: np.ndarray, at: np.ndarray, wide: float) -> np.ndarray:
    """(heights, yarns): y + iz of every yarn's middle, a mean over its nodes within `wide` of the height."""
    n = int(yarn.max()) + 1
    out = np.empty((len(at), n), dtype=complex)
    z = q[:, 1] + 1j * q[:, 2]
    for k, x in enumerate(at):
        u = (q[:, 0] - x) / wide
        w = np.where(np.abs(u) < 1.0, (1.0 - u * u) ** 2, 0.0)
        s = np.bincount(yarn, w, n)
        out[k] = (np.bincount(yarn, w * z.real, n) + 1j * np.bincount(yarn, w * z.imag, n)) / s
    return out


def three(sh: fr.Shape, yarn_of: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(the nodes of the sections -1, 0 and 1, which yarn's each is)."""
    own = np.repeat(yarn_of, sh.count)
    return np.concatenate([sh.image(sh.p, k) if k else sh.p for k in (-1, 0, 1)]), np.tile(own, 3)


def turn_at(q: np.ndarray, yarn: np.ndarray, dan: float, at: np.ndarray, guess: float = math.radians(b9.TURN), fits: list | None = None) -> np.ndarray:
    """rad: the turn from each height `at` to the one a dan on. The guess only says which yarn takes whose place."""
    a, b = middles(q, yarn, at, 0.15 * dan), middles(q, yarn, at + dan, 0.15 * dan)
    a, b = a - a.mean(axis=1, keepdims=True), b - b.mean(axis=1, keepdims=True)
    out = np.empty(len(at))
    for k in range(len(at)):
        i, j = linear_sum_assignment(np.abs(a[k][:, None] - b[k][None] * np.exp(-1j * guess)))
        c = (b[k][j] * a[k][i].conj()).sum()
        out[k] = np.angle(c)
        if fits is not None:
            fits.append(float(np.sqrt((np.abs(b[k][j] * np.exp(-1j * out[k]) - a[k][i]) ** 2).mean())))
    return out


def reading(sh: fr.Shape, yarn_of: np.ndarray, dans: int = b9.DANS) -> float:
    """rad a dan, in the two dan in the middle of S."""
    dan = sh.L / dans
    return float(turn_at(*three(sh, yarn_of), dan, dan * (0.5 * dans - 1.0 + (np.arange(12) + 0.5) / 12)).mean())


def along(sh: fr.Shape, yarn_of: np.ndarray, dans: int = b9.DANS, step: float = 0.5) -> list[tuple[float, float, float]]:
    """(the middle of a dan, in dan from the hand-over Z -> S; its turn, deg; what the places are off by, rms, in the solve's units), up and down S."""
    dan, out = sh.L / dans, []
    q, y = three(sh, yarn_of)
    for c in np.arange(0.5, dans - 0.4, step):
        fits: list = []
        v = turn_at(q, y, dan, dan * (c - 0.5 + np.array([-0.08, 0.0, 0.08])), fits=fits)
        out.append((float(c), math.degrees(v.mean()), float(np.mean(fits))))
    return out


def untwisted(sh: fr.Shape, by: float, dans: int = b9.DANS) -> fr.Shape:
    """S turned by `by` (rad) more a dan, evenly, and Z back: as much either way from the middle of each, so the mirror holds. No silk goes through another by that."""
    u = sh.p[:, 0] / sh.L
    k = np.floor(u)
    a = by * dans * (u - k - 0.5) * np.where(k % 2 == 0, 1.0, -1.0)
    c, s, y0 = np.cos(a), np.sin(a), float(sh.p[:, 1].mean())
    y, z = sh.p[:, 1] - y0, sh.p[:, 2]
    return fr.Shape(np.stack([sh.p[:, 0], y0 + c * y - s * z, s * y + c * z], axis=1), sh.off, sh.src, sh.psi, sh.L)


class Turned(gl.Glide):
    """`Glide` with S held at `goal`, rad a dan (None: Task 137's problem as it is)."""
    goal: float | None = None
    yarn_of: np.ndarray | None = None
    dans = b9.DANS
    stiff = 1.0e5                                                       # d_f a rad^2, on theta; the cord's own over five dan is about 230
    begin = 0.0                                                         # the moment a solve starts with, d_f
    last: "Turned | None" = None

    def __init__(self, *a, **k) -> None:
        self.pull, self.still, self.only = type(self).begin, False, [math.inf, math.inf]
        super().__init__(*a, **k)
        Turned.last = self

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        self.lay = None                                                 # the pushes, for the nodes as they are now

    def laid(self, q: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
        """((n, 3): theta's gradient; where the nodes stand now; the theta to go to)."""
        if self.lay is None:
            p, n, L = q[:self.n].copy(), self.n, self.sh.L
            k = np.floor(p[:, 0] / L)
            d = (p[:, 0] / L - k) * self.dans
            way = np.where(k % 2 == 0, 1.0, -1.0) * np.where(d > 0.5 * self.dans, 1.0, -1.0)
            u = np.minimum(d, self.dans - d)
            w = np.where(u < 1.0, 6.0 * u * (1.0 - u), 0.0)
            r = np.stack([np.zeros(n), -p[:, 2], p[:, 1] - p[:, 1].mean()], axis=1)
            after = self.sh.off[self.silk] + self.k + 1
            to = np.where(self.k + 1 < self.sh.count[self.silk], np.minimum(after, n - 1), 0)
            fro = np.maximum(self.sh.off[self.silk] + self.k - 1, self.sh.off[self.silk])
            t = np.where((self.k + 1 < self.sh.count[self.silk])[:, None], p[to], q[self.b][np.arange(n)]) - p[fro]
            t /= np.linalg.norm(t, axis=1)[:, None]
            across = r - (r * t).sum(axis=1)[:, None] * t               # what runs along a silk only slides its nodes
            g = (way * w)[:, None] * across
            for end in (way > 0, way < 0):
                g[end] /= max(1e-12, float((np.abs(g[end]) * np.abs(across[end])).sum()))          # a stiff turn of the zone by 1 rad is theta 1
            lacks = self.goal - reading(self.sh, self.yarn_of, self.dans)
            self.still = abs(lacks) < (FAR if self.still else NEAR)
            self.lay = (g, p, 0.0 if self.still else lacks * (self.dans - 1.0))
        return self.lay

    def contacts(self, q: np.ndarray):
        out = super().contacts(q)
        if self.goal is None:
            return out
        g, p, aim = self.laid(q)
        off = float((g * (q[:self.n] - p)).sum()) - aim
        full = np.zeros_like(q)
        full[:self.n] = (self.pull + self.stiff * off) * g
        return out + [(self.pull * off + 0.5 * self.stiff * off * off, full, math.inf, None)]

    def overlap(self, v: np.ndarray) -> float:
        """With the turn `FAR` from its goal the solve is not done: just over what `free.solve` asks. It is not the silks' overlap, and does not make them stiffer (`mu`)."""
        pen = super().overlap(v)
        self.only = [self.only[1], pen]
        off = 0.0 if self.goal is None else abs(self.goal - reading(self.shape_of(v), self.yarn_of, self.dans))
        return max(pen, 1.001 * fr.TARGET / 2.0) if off > FAR else pen

    @property
    def mu(self) -> float:
        return self._mu

    @mu.setter
    def mu(self, v: float) -> None:
        if v > getattr(self, "_mu", v) and self.only[0] <= fr.TARGET / 2.0:            # `free.solve` asks twice a round: as solved, and laid out afresh
            return
        self._mu = v

    def update(self, v: np.ndarray) -> None:
        if self.goal is not None:
            g, p, aim = self.laid(self.points(v))
            self.pull += self.stiff * (float((g * (self.points(v)[:self.n] - p)).sum()) - aim)
        super().update(v)


def use(yarn_of: np.ndarray, goal: float | None, begin: float = 0.0) -> None:
    """Every solve from here on: S held at `goal`, deg a dan (None: free)."""
    gl.use(len(yarn_of), "glide")
    Turned.goal, Turned.begin, Turned.yarn_of = None if goal is None else math.radians(goal), begin, np.asarray(yarn_of).astype(int)
    fr.Free = b9.fa.Fast = Turned


def main() -> None:
    for name, path in (("138 の B（19.0° に固定）", b9.EVEN), ("138 の A（自由）", os.path.join(b9.SOLVES138, "16A", "runs", "silks_tight_least_lam2.13.npz")),
                       ("129 の採った解", b9.b137.JYU129 + "/silks_tight_least_lam2.6.npz")):
        sh, g = fr.load(path)
        ys = np.asarray(g["yarn_of"]).astype(int)
        q, y = np.concatenate([sh.image(sh.p, k) if k else sh.p for k in range(-2, 4)]), None
        own, tag = [], ys
        back = np.argsort(sh.src)
        for k in range(-2, 4):                                          # a section on, the silk is another's
            t = ys.copy()
            for _ in range(abs(k)):
                t = t[back] if k > 0 else t[sh.src]
            own.append(np.repeat(t, sh.count))
        v = turn_at(q, np.concatenate(own), sh.L, sh.L * (np.arange(12) + 0.5) / 12)
        print(f"{name}: 解の角 {math.degrees(sh.psi):+.3f}°、読み {math.degrees(v.mean()):+.3f}°（高さごとの幅 {math.degrees(np.ptp(v)):.3f}°）")
    sh, g = fr.load(os.path.join(b9.THEIRS, "silks_textbook6_tight_lam2.6.npz"))
    ys, unit = np.asarray(g["yarn_of"]).astype(int), float(g["unit"])
    print(f"137 の採った解: 中ほど 2 段の 1 段の角 {math.degrees(reading(sh, ys)):+.2f}°。返し目（Z → S）からの高さごと（かっこは並びのずれ、D）: "
          + "、".join(f"{c:g} 段 {v:+.1f}°（{f / unit:.2f}）" for c, v, f in along(sh, ys)))
    t = untwisted(sh, math.radians(5.0))
    print(f"それを 1 段に 5° ねじり戻した形: {math.degrees(reading(t, ys)):+.2f}°、巻き方の違う組 {fr.twist(t, sh)[1]}、Σℓ {100 * (one.ratio(t) / one.ratio(sh) - 1):+.3f}%")
    use(ys, -19.0)
    p = Turned(sh, threads=4)
    rng = np.random.default_rng(1)
    v = p.start()
    p.fun(v)
    v = v.copy()
    v[:-1] += 0.02 * rng.standard_normal(len(v) - 1)
    p.pull = 130.0
    _, gr = p.fun(v)
    held = p.contacts(p.points(v))[-1]
    worst = alone = 0.0
    w = p.shape_of(v)
    twist = np.append((untwisted(w, 1e-4).p - w.p).ravel(), 0.0)
    for k in range(4):
        d = twist if k > 2 else np.append(rng.standard_normal(len(v) - 1), 0.0)
        d = d / np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - gr @ d) / abs(num))
        e = [p.contacts(p.points(v + s * 1e-3 * d))[-1][0] for s in (1, -1)]
        own = p._back(held[1], p.points(v), p.psi_of(v)) @ d
        alone = max(alone, abs((e[0] - e[1]) / 2e-3 - own) / abs(own))
    g0 = p.laid(p.points(v))[0]
    th = float((g0 * (untwisted(sh, 1e-3).p - sh.p)).sum())
    print(f"勾配と差分のずれ: 全体 {worst:.1e}、角を保つ項だけ {alone:.1e}。1 段に 0.001 rad のねじりで theta {th:.5f} rad（5 段ぶんなら 0.005）。"
          f"押す節点 {int((np.abs(g0).sum(axis=1) > 0).sum())} / {p.n}、1 つを押す力の最大（力 130 d_f のとき、張力 1 に対して）{130 * float(np.linalg.norm(g0, axis=1).max()):.4f}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
