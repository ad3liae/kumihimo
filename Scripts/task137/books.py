"""Task 137: are the two books' 十六金剛返し組 one braid? The words of crossings, between two planes, cut for cut.

    .build/task075/venv/bin/python Scripts/task137/books.py [DANS]      # that many dan of S and of Z in both (4)

Task 125's characteristic polynomial is the same for a braid and for the same braid read from its other end, so by itself it does not tell the cord from the cord upside down. Here **the whole
Burau matrix** of one round is compared, modulo a prime at three `t` drawn by lot: both braids are cut at a height where the sixteen threads stand evenly round, and one of them is turned about
the axis place by place (16) and begun at every step of its round; the matrices are equal only where the two are one braid from that height on, thread for thread.
`upside down`: the cord turned half a turn about a line across it, (x, y, z) -> (-x, -y, z). `in the mirror`: z -> -z.
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hands as hd  # noqa: E402

P = (1 << 61) - 1
MIDDLE = 8                              # steps: two dan of S in
TS = tuple(int(v) for v in np.random.default_rng(137).integers(2, 1 << 60, 3))


def crossings(u: np.ndarray, v: np.ndarray) -> list[tuple[int, int]]:
    """u, v: (stations, 16): across the view and towards it. The word: (the lower of the two ranks that change, +1 or -1)."""
    got, n = [], u.shape[1]
    for i in range(n):
        for j in range(i + 1, n):
            d, near = u[:, i] - u[:, j], v[:, i] - v[:, j]
            for k in np.nonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0)[0]:
                s = d[k] / (d[k] - d[k + 1])
                got.append((k + s, i, j, d[k], near[k] * (1 - s) + near[k + 1] * s))
    order, out = list(np.argsort(u[0])), []
    for _, i, j, before, near in sorted(got):
        a, b = order.index(i), order.index(j)
        if abs(a - b) != 1:
            raise ValueError("two crossings at one place")
        up = i if before < 0 else j
        out.append((min(a, b), 1 if (near if up == i else -near) > 0 else -1))
        order[a], order[b] = order[b], order[a]
    return out


def burau(w: list[tuple[int, int]], n: int = hd.YARNS) -> tuple:
    out = []
    for t in TS:
        ti = pow(t, -1, P)
        m = [[int(i == j) for j in range(n)] for i in range(n)]
        for k, s in w:
            for r in m:
                p, q = r[k], r[k + 1]
                r[k], r[k + 1] = ((p * (1 - t) + q) % P, p * t % P) if s > 0 else (q * ti % P, (p + q * (1 - ti)) % P)
        out.append(tuple(map(tuple, m)))
    return tuple(out)


def rounds(book: str, dans: int, fine: int = 30) -> tuple[np.ndarray, np.ndarray, int]:
    """(angle, radius) over one round, and how many stations a step has."""
    _, a, r = hd.lines(1.0, hd.word(dans), book, fine=fine)
    return a, r, fine


def begun(a: np.ndarray, r: np.ndarray, src: np.ndarray, at: int) -> tuple[np.ndarray, np.ndarray]:
    """The round begun at station `at`: thread y goes on as src[y]."""
    return np.concatenate([a[at:], a[1:at + 1][:, src]]), np.concatenate([r[at:], r[1:at + 1][:, src]])


def seen(a: np.ndarray, r: np.ndarray, deg: float) -> tuple[np.ndarray, np.ndarray]:
    a = a - np.radians(deg)
    return r * np.cos(a), r * np.sin(a)


def matrix(a: np.ndarray, r: np.ndarray) -> tuple:
    for deg in (4.0, 6.5, 9.0, 13.0, 17.5):
        try:
            return deg, burau(crossings(*seen(a, r, deg)))
        except ValueError:
            continue
    raise ValueError("no side to look from")


def same(one: tuple, two: tuple) -> list[tuple[int, int]]:
    """(the step of the second round it is begun at, the places it is turned by) wherever the second is the first."""
    (a, r, fine), (b, s, _) = one, two
    src = np.arange(hd.YARNS)                                           # every thread is home after a round
    a, r = begun(a, r, src, MIDDLE * fine)                              # the first is cut within a run of S, away from the hand-overs: only what is far from the cut may be written otherwise
    even = np.sort(np.degrees(a[0]) % 360.0)[0] % (360.0 / hd.YARNS)
    deg, want = matrix(a, r)
    out = []
    for step in range((len(b) - 1) // fine):
        c, q = begun(b, s, src, step * fine)
        off = even - np.sort(np.degrees(c[0]) % 360.0)[0] % (360.0 / hd.YARNS)
        for k in range(hd.YARNS):
            d = c + np.radians(off + k * 360.0 / hd.YARNS)
            for look in (deg,):
                try:
                    if burau(crossings(*seen(d, q, look))) == want:
                        out.append((step, k))
                except ValueError:
                    pass
    return out


def flipped(one: tuple) -> tuple:
    a, r, fine = one
    return (np.pi - a[::-1]), r[::-1], fine                             # y -> -y


def mirrored(one: tuple) -> tuple:
    a, r, fine = one
    return -a, r, fine


def main(dans: int) -> None:
    from concurrent.futures import ProcessPoolExecutor
    t, q = rounds("textbook", dans), rounds("recipe", dans)
    asks = {"教科書どうし": (t, t), "レシピ本どうし": (q, q), "教科書 と レシピ本": (t, q), "教科書 と 天地を返したレシピ本": (t, flipped(q)), "教科書 と 天地を返した教科書": (t, flipped(t)),
            "教科書 と 鏡に映した教科書": (t, mirrored(t)), "レシピ本 と 鏡に映したレシピ本": (q, mirrored(q)), "教科書 と 鏡に映したレシピ本": (t, mirrored(q))}
    per = (len(t[0]) - 1) // t[2]
    print(f"{dans} 段ずつ、1 工程 {per} 歩（持ち替えを 1 歩に数える）。始める歩と、軸まわりに回す場所の数（1 場所 22.5°）を全部試す")
    with ProcessPoolExecutor(6) as pool:
        for (what, _), got in zip(asks.items(), pool.map(same, [v[0] for v in asks.values()], [v[1] for v in asks.values()])):
            print(f"| {what} | " + (f"同じ（合う始め方 {len(got)} 通り。例: {got[0][0]} 歩めから、{got[0][1]} 場所回す）" if got else "違う（合う始め方が無い）") + " |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
