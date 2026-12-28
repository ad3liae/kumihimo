"""Task 137: Task 105's problem with **half a round** as the section: the section's end is its start **in the mirror**, z -> -z, moved on by L (a glide), relabelled by `src`.

    .build/task075/venv/bin/python Scripts/task137/glide.py      # the gradient; half a round of the hands against the whole; a solve read as half a round and as a whole one

`books.py` has it that either book's round is itself when it goes on half a round and is looked at in the mirror. Everything of Tasks 095-105 puts the next section where it is by
`free.rotated(p, k psi)`, k sections on. Here the angle `GLIDE` stands for the mirror: `rotated(p, k GLIDE)` is the mirror for an odd k and nothing for an even one; every other angle is
what it was. The mirror fixes how the cord is turned about its axis (its own line y stays where it is), and the round's own turn is 0 of itself.

- `Glide`: the turn is no variable. With so long a section no silk reaches the section after next: two copies are enough (`copies`), which are looked after at every respacing.
- `twist`: pairs of silks wound otherwise than in the first shape, over one section from the middle of S to the middle of Z (over a whole round S and Z undo each other: Task 112), cut at
  planes that both silks cross once, each cross-section turned as a whole to lie on the other's, as Task 112's `otherwise`.
- `whole`: the shape over a whole round as an ordinary `Shape` with psi 0.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hands as hd  # noqa: E402

wd, so, fr, fa = hd.wd, hd.so, hd.fr, hd.fa
GLIDE = 1.0e6                           # no angle that anything here turns by
_turned = fr.rotated


def rotated(p: np.ndarray, psi: float) -> np.ndarray:
    k = round(psi / GLIDE)
    if k == 0 or abs(psi - k * GLIDE) > 1e-3:
        return _turned(p, psi)
    p = np.array(p, dtype=float)
    if k % 2:
        p[..., 2] *= -1.0
    return p


fr.rotated = rotated
_twist = fr.twist


class Glide(wd.Wide):
    """The section's turn no variable. Every silk's last point is one other silk's first node in the mirror, so a segment's far end is nobody else's: no `add.at` is needed."""

    def take(self, sh: fr.Shape) -> None:
        self.copies = 2
        super().take(sh)
        x = sh.p[:, 0]
        self.copies = 2 if float(np.ptp(x)) + 2.0 + 4.0 * fr.STEP < 2.0 * sh.L else 3
        self.a2 = np.concatenate([self.a + k * self.q_nodes for k in range(self.copies)])
        self.b2 = np.concatenate([self.b + k * self.q_nodes for k in range(self.copies)])
        self.a32, self.b32 = self.a2.astype(np.int32), self.b2.astype(np.int32)

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        out = super()._back(g, q, psi)
        out[-1] = 0.0
        return out


def use(silks: int, turn: str) -> None:
    """`turn`: "glide", or Task 123's "zero" and "free" for a whole round."""
    wd.use(np.ones(silks))
    if turn == "glide":
        fr.Free = fa.Fast = Glide
    elif turn == "zero":
        fr.Free = fa.Fast = Held


class Held(wd.Wide):
    """Task 123's: the turn 0, what pulls on it kept."""
    torque = math.nan
    last: "Held | None" = None

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        Held.last = self

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        out = super()._back(g, q, psi)
        self.torque = float(out[-1]) * self.scale
        out[-1] = 0.0
        return out


# --------------------------------------------------------------------------------------- the winding

def _once(sh: fr.Shape, at: np.ndarray) -> np.ndarray:
    """(planes, silks): the silk crosses the plane, and the one a section on, once each."""
    out = np.ones((len(at), sh.silks), dtype=bool)
    for f in range(sh.silks):
        x = sh.followed(f, 4)[:, 0]
        lo, hi = np.minimum(x[:-1], x[1:]), np.maximum(x[:-1], x[1:])
        for d in (0.0, sh.L):
            a = np.sort(lo)
            b = np.sort(hi)
            out[:, f] &= np.searchsorted(a, at + d, side="right") - np.searchsorted(b, at + d, side="right") == 1
    return out


def twist(a: fr.Shape, b: fr.Shape) -> tuple[float, int, str]:
    """In `sound.twist`'s place: (the largest difference, pairs wound otherwise and pairs that no plane cuts, how many planes)."""
    if abs(a.psi) < 0.5 * GLIDE:
        return _twist(a, b)
    n = a.silks
    at = a.L * (0.62 + 0.76 * (np.arange(120) + 0.5) / 120)             # no plane near a hand-over
    once = _once(a, at) & _once(b, at)
    need, d, planes = np.triu(np.ones((n, n), dtype=bool), 1), np.zeros((n, n)), 0
    off = 0.0
    while need.any() and planes < 8:
        gain = [int((need & (o[:, None] & o[None, :])).sum()) for o in once]
        k = int(np.argmax(gain))
        if not gain[k]:
            break
        planes += 1
        on = once[k]
        (wa, a0, a1), (wb, b0, b1) = fa.windings(a, float(at[k])), fa.windings(b, float(at[k]))
        e = wa - wb
        for s, u, v in ((1.0, a0, b0), (-1.0, a1, b1)):
            cu, cv = (z[:, 0] + 1j * z[:, 1] for z in (u - u[on].mean(axis=0), v - v[on].mean(axis=0)))
            turn = np.angle((cu[on] * cv[on].conj()).sum())
            with np.errstate(all="ignore"):
                step = np.angle((cu[None] - cu[:, None]) / (cv[None] - cv[:, None]) * np.exp(-1j * turn))
            e = e + s * (step + turn) / (2.0 * math.pi)
        new = need & on[:, None] & on[None, :]
        whole = np.round(e)
        off = max(off, float(np.abs(e - whole)[new].max()))
        d[new] = (whole - np.median(whole[new]))[new]
        need &= ~new
    left = int(need.sum())
    return float(np.abs(d).max()), int(np.count_nonzero(d)) + left, f"planes {planes}, off whole numbers {off:.0e}" + (f", {left} pairs not cut" if left else "")


fr.twist = twist


# ---------------------------------------------------------------------------------------- the shapes

def axis_of(dans: int, book: str) -> float:
    """rad: the direction of the mirror's own line on the disk. The mirror takes the pair S begins with to the pair Z begins with."""
    first = 0 if book == "textbook" else 2                              # which pair, clockwise from 1・2
    return math.radians(0.5 * (hd.slit_angle(1.5) + hd.slit_angle(1.5 + dans - 1 + 4 * first)))


def first_half(lam: float, dans: int, book: str, turned: float = 0.0) -> fr.Shape:
    """The hands' first shape of S and its hand-over, ending in the mirror."""
    w = "S" * dans + "o"
    share, a, r = hd.lines(lam, w, book, 0.0)
    a = a - axis_of(dans, book) + math.radians(turned) * dans * (share - 0.5)[:, None]          # the cord's own turn, as much either way from the middle of S: the ends stay each other's mirror
    L = lam * dans
    src = np.empty(hd.YARNS, dtype=int)
    for y in range(hd.YARNS):
        d = np.abs(np.angle(np.exp(1j * (a[0] + a[-1, y]))))
        src[y] = int(np.argmin(d))
        if d[src[y]] > 1e-9 or abs(r[0, src[y]] - r[-1, y]) > 1e-9:
            raise ValueError(f"half a round does not end in the mirror ({math.degrees(d[src[y]]):.2f} deg)")
    if sorted(src) != list(range(hd.YARNS)):
        raise ValueError("two threads go on as one")
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(hd.YARNS)], src, GLIDE, L)


def whole(sh: fr.Shape) -> fr.Shape:
    """Two sections of a glide: the whole round, psi 0."""
    return fr.from_chains([sh.followed(f, 2) for f in range(sh.silks)], sh.src[sh.src], 0.0, 2.0 * sh.L)


def home(sh: fr.Shape) -> list[int]:
    seen, out = set(), []
    for f in range(sh.silks):
        k, g = 0, f
        while g not in seen:
            seen.add(g)
            g, k = int(sh.src[g]), k + 1
        if k:
            out.append(k)
    return out


def main() -> None:
    for book in hd.BOOKS:
        for dans in (4, 6, 8):
            sh = first_half(2.6, dans, book)
            gap = max(float(np.linalg.norm(sh.chain(y)[-1] - sh.ends()[y])) for y in range(sh.silks))
            two = whole(sh)
            hand = hd.first_shape(2.6, hd.word(dans), book)
            t = _twist(two, hand)
            print(f"{book} {dans} 段ずつ: 半工程の行き先 " + " ".join(f"{y + 1}→{g + 1}" for y, g in enumerate(sh.src)) + f"、輪の長さ {sorted(set(home(sh)))}、継ぎ目 {gap:.0e}、"
                  f"1 工程で全部戻る {np.array_equal(two.src, np.arange(16))}、手順の 1 工程と巻き方の違う組 {t[1]}")
    sh = fr.resampled(first_half(3.0, 4, "textbook"), 0.2, cubic=False).shape
    use(sh.silks, "glide")
    p = Glide(sh, 0.2, threads=2)
    p.dia = 0.6
    rng = np.random.default_rng(1)
    v = p.start()
    v[:-1] += 0.02 * rng.standard_normal(len(v) - 1)
    _, g = p.fun(v)
    worst = 0.0
    for _ in range(4):
        d = np.append(rng.standard_normal(len(v) - 1), 0.0)
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - g @ d) / abs(num))
    two = whole(p.shape_of(v))
    said = []
    for spring in (0.0, fr.SPRING):                                     # the spring measures each silk's nodes against the mean spacing of its own piece: half a round's piece is not the whole's
        use(sh.silks, "glide")
        a = Glide(p.shape_of(v), 0.2, spring, threads=2)
        use(two.silks, "zero")
        b = Held(two, 0.2, spring, threads=2)
        a.dia = b.dia = 0.6
        x, y = 2 * a.fun(a.start())[0], b.fun(b.start())[0]
        said.append(f"節点のばね {spring:g}: {x:.6f} と {y:.6f}、差 {x - y:.1e}")
    print(f"勾配と差分のずれ {worst:.1e}。半工程の値の 2 倍と、1 工程をまとめて測った値: " + "。".join(said))

if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
