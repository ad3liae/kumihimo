"""Task 138: a dan of the 金剛 braids read off a photo by its 目 (stitches): how far along the cord and how far round it the 目 of one colour's band follow each other.

**What a dan is on the cord.** The hand that begins a dan carries the same four places' threads every dan (the stand's places keep their colours), so the next 目 *of the same band* is the next dan's:
one dan along the cord and one dan's turn round it. A thread is carried every other dan only, but its band has four threads and shows one 目 a dan. (`check.py` proves it on the solves, whose
dan is known.)

**The reading.** The straightened strip (Task 129's `photo`: the cord's middle and outline) is unrolled as a round cord of the outline's width: rows at even steps of the angle, 60 deg either side of
the middle. Its brightness over its own blur leaves the dark seams between the 目, neither the colours nor the light from above. Laid on itself moved by (x, a) it fits best where a dan's step is;
the score of a step is the mean of the fits at one step, two, three ... as far as the strip still overlaps (`steps`), so the step is measured over several dans at once.

**Then every 目 is used** (`settled`): those of the other bands too. Read off the band's own 目 alone a dan is right to 1 % for sixteen threads but 6 % short for eight, whose dan goes round by 37 deg:
the 目 stand out less than the outline and draw together towards the edges. **The turn is therefore taken from the colours' period**
(Task 129's reading, right to 1 % on the solves): 180 deg x a dan / the period, which needs neither the width nor the round.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize

HALF = 60.0                             # deg either side of the middle that is read
STEP = 1.5                              # deg a row of the unrolled strip
FINE = (0.012, 0.09)                    # widths: the blur taken before, and the blur divided by
MOST = {4: 35.0, 3: 40.0, 2: 50.0}      # deg by the hands of a dan: its turn is less, two dans' is more
LEAST_OVERLAP = 45.0                    # deg of the way round a comparison must still overlap by


@dataclass(frozen=True)
class Dan:
    along: float                        # a dan / width
    turn: float                         # deg a dan, + where the bands rise to the right (／) in the strip as it lies
    fit: float                          # the mean correlation at one step, two ...; at all the 目 (`settled`)
    rival: float                        # the best such mean a tenth of a width or 5 deg away or more
    steps: int

    @property
    def period(self) -> float:
        return 180.0 / abs(self.turn) * self.along


def unrolled(rgb: np.ndarray) -> np.ndarray:
    """(rows over the width, along, 3), as far apart both ways -> (angle -60 .. 60 deg, along, 3); row 0 the lowest angle, the strip's upper edge side."""
    rows = rgb.shape[0]
    at = (0.5 + 0.5 * np.sin(np.radians(np.arange(-HALF, HALF + 0.1, STEP)))) * rows - 0.5
    x = np.arange(rgb.shape[1], dtype=float)
    return np.stack([map_coordinates(rgb[..., c].astype(float), [np.repeat(at[:, None], len(x), 1), np.repeat(x[None], len(at), 0)], order=1, mode="nearest") for c in range(3)], axis=-1)


def seams(rgb: np.ndarray) -> np.ndarray:
    """The unrolled strip's brightness over its blur, clipped, no mean."""
    rows = rgb.shape[0]
    u = unrolled(rgb).mean(axis=-1)
    deg = 180.0 / math.pi * 2.0 / STEP                                  # rows of the unrolled strip a width of arc
    b = [gaussian_filter(u, (s * deg, s * rows)) for s in FINE]
    q = np.log(np.maximum(b[0], 1.0)) - np.log(np.maximum(b[1], 1.0))
    s = float(np.std(q))
    q = np.clip(q, -2.5 * s, 2.5 * s)
    return q - q.mean()


def fits(pieces: list[np.ndarray], most: int) -> np.ndarray:
    """The correlation of each piece with itself moved by (a rows, x columns), all pieces together: [a + rows - 1, x], x 0 .. most; every overlap by its own power."""
    r = pieces[0].shape[0]
    a = np.arange(-(r - 1), r) % (2 * r)
    top, left, right, many = (np.zeros((2 * r - 1, most + 1)) for _ in range(4))
    for q in pieces:
        shape = (2 * r, q.shape[1] + most + 1)
        f, one, sq = (np.fft.rfft2(v, shape) for v in (q, np.ones_like(q), q * q))
        for into, v in ((top, f.conj() * f), (left, sq.conj() * one), (right, one.conj() * sq), (many, one.conj() * one)):
            into += np.fft.irfft2(v, shape)[a][:, :most + 1]
    return np.where(many > 0.5, top / np.sqrt(np.maximum(left * right, 1e-9)), 0.0)


def dan(strips: np.ndarray | list[np.ndarray], sign: int, hands: int) -> Dan:
    """Begun by `one_dan` (the band's own 目), settled on all of them (`settled`). `sign`: +1 where the bands rise to the right in the strip, -1 where they fall. A list: pieces of one cord."""
    strips = strips if isinstance(strips, list) else [strips]
    return settled(strips, one_dan(strips, sign, (0.22, 0.80), (12.0, MOST[hands])), hands)


def settled(strips: list[np.ndarray], first: Dan, hands: int) -> Dan:
    """The step near `first` (12 % along, 6 deg) whose whole lattice fits best: every hand of a dan lays its two 目 a `hands`-th of a dan farther along and the same way farther round, and the cord is
    the same after half a turn, so all the 目 lie k hands' steps from one another. Steps that go nearly along the cord come in this way, which the narrowing towards the edges does not touch.
    The mean of the fits of the steps within 3 widths and 60 deg, each by its overlap."""
    rows, qs = strips[0].shape[0], [seams(v) for v in strips]
    r, sign = qs[0].shape[0], math.copysign(1.0, first.turn)
    most = min(int(3.0 * rows), int(0.75 * max(q.shape[1] for q in qs)))
    c = fits(qs, most)

    def score(v: np.ndarray, branch: int) -> float:
        k = np.arange(1, int(most / rows / v[0] * hands) + 1)
        a = (k * (v[1] * 25.0 + 180.0 * branch) / hands + 90.0) % 180.0 - 90.0
        w = np.clip(2 * HALF - LEAST_OVERLAP - np.abs(a), 0.0, None)
        x = k * v[0] / hands * rows
        w = np.where(x < most, w, 0.0)
        return float((w * map_coordinates(c, [-sign * a / STEP + r - 1, x], order=1, mode="constant")).sum() / max(w.sum(), 1e-9))
    best = (-np.inf, None)
    for branch in range(hands):
        for x in np.arange(0.88, 1.121, 0.01) * first.along:
            for a in np.arange(-6.0, 6.1, 1.0) + abs(first.turn):
                v = score(np.array([x, a / 25.0]), branch)
                if v > best[0]:
                    best = (v, (np.array([x, a / 25.0]), branch))
    (at, branch) = best[1]
    got = minimize(lambda v: -score(v, branch), at, method="Nelder-Mead", options=dict(initial_simplex=[at, at + [0.006, 0.0], at + [0.0, 0.03]], xatol=1e-4, fatol=1e-6))
    return Dan(float(got.x[0]), sign * float(got.x[1]) * 25.0, -float(got.fun), first.rival, first.steps)


def one_dan(strips: np.ndarray | list[np.ndarray], sign: int, along: tuple[float, float], turn: tuple[float, float]) -> Dan:
    """`sign`: +1 where the bands rise to the right in the strip, -1 where they fall. A list: pieces of one cord, read as one."""
    strips = strips if isinstance(strips, list) else [strips]
    rows, qs = strips[0].shape[0], [seams(v) for v in strips]
    r = qs[0].shape[0]
    most = min(int(6 * along[1] * rows), int(0.75 * max(q.shape[1] for q in qs)))
    c = fits(qs, most)

    def at(a: np.ndarray, x: np.ndarray) -> np.ndarray:
        """`a` deg upward in the strip (towards row 0), `x` widths."""
        return map_coordinates(c, [np.atleast_1d(-a / STEP + r - 1), np.atleast_1d(x * rows)], order=1, mode="constant")

    def score(x: np.ndarray, a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        n = np.clip(((2 * HALF - LEAST_OVERLAP) / a).astype(int), 1, 5)
        s = np.zeros_like(x)
        for k in range(1, 6):
            on = (k <= n) & (k * x * rows < most)
            s += np.where(on, at(sign * k * a, k * x), 0.0)
        return s / n, n
    xs, ts = np.arange(along[0], along[1], 0.005), np.arange(turn[0], turn[1], 0.5)
    X, A = np.meshgrid(xs, ts, indexing="ij")
    s, n = score(X.ravel(), A.ravel())
    s = s.reshape(X.shape)
    i, j = np.unravel_index(int(s.argmax()), s.shape)
    far = (np.abs(X - xs[i]) >= 0.10) | (np.abs(A - ts[j]) >= 5.0)
    keep = int(n.reshape(X.shape)[i, j])

    def held(v: np.ndarray) -> float:
        return -float(np.mean([at(np.array(sign * k * v[1] * 25.0), np.array(k * v[0]))[0] for k in range(1, keep + 1)]))
    best = minimize(held, [xs[i], ts[j] / 25.0], method="Nelder-Mead", options=dict(initial_simplex=[[xs[i], ts[j] / 25.0], [xs[i] + 0.01, ts[j] / 25.0], [xs[i], ts[j] / 25.0 + 0.03]], xatol=1e-4, fatol=1e-6))
    return Dan(float(best.x[0]), sign * float(best.x[1]) * 25.0, -float(best.fun), float(s[far].max()), keep)


def eyes(rgb: np.ndarray, d: Dan, hands: int) -> np.ndarray:
    """Where the 目 are if they lie on the lattice of `d`: (n, 3): widths along, widths from the strip's upper edge, the hand (0 .. hands - 1) that laid it: which band. The lattice repeats every half
    turn, and a hand's step is a dan's / `hands` along; which of the `hands` ways round that is and where the first one lies are what fits the bright middles of the strip best."""
    rows, q = rgb.shape[0], gaussian_filter(seams(rgb), (3.0, 0.05 * rgb.shape[0]))
    r, n = q.shape
    long, sign = n / rows, math.copysign(1.0, d.turn)
    best = (-np.inf, None)
    for k in range(hands):
        step = np.array([d.along / hands, (d.turn + 180.0 * k) / hands])
        m = np.arange(-hands, int(long / step[0]) + hands)
        for x0 in np.arange(0.0, step[0], 0.02):
            for a0 in np.arange(-90.0, 90.0, 3.0):
                x, a = x0 + m * step[0], (a0 + m * step[1] + 90.0) % 180.0 - 90.0
                on = (np.abs(a) < 45.0) & (x > 0) & (x < long)
                v = float(map_coordinates(q, [(HALF - a[on]) / STEP, x[on] * rows], order=1).mean()) if on.any() else -np.inf
                if v > best[0]:
                    best = (v, np.stack([x, 0.5 - 0.5 * np.sin(np.radians(a)), m % hands], axis=-1)[(np.abs(a) < 80.0) & (x > 0) & (x < long)])
    return best[1]
