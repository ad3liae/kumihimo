"""Task 129: 十六金剛組 S and Z, sixteen threads on the disk of 32 slits, worked figure by figure from the textbook's p.45 and p.44, against the recipe book's p.62 and p.63, and the first
shape of the threads.

    .build/task075/venv/bin/python Scripts/task129/hands.py      # the moves, what passes over what, the permutation, the least repeat, the two books, S against Z

**The disk.** 32 slits numbered clockwise seen from above, the book's top between 4 and 5 (`TOP`). **A thread's number is the place it begins at**, 1 .. 16, clockwise from slit 1: slits
1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29, 30 (the 組みはじめ of both, and the places the app had until Task 098). Arrays are by number - 1.

**A dan** is four figures of two threads. S takes the anticlockwise thread of a pair and of the pair over against it, each anticlockwise over the hole to the clockwise side of the other
pair, and goes on to the next pair **anticlockwise**; Z is the same the other way round. After a dan the slits stand one on, clockwise in S (+1) and anticlockwise in Z (-1), and the
threads are eight of them carried: **two dan carry every thread once** (八つ金剛's cycle, whose lambda is 2.67 D for two dan). `dans` and lambda here count **dans**.

**The recipe book** (`RECIPE`) has no numbers; its figures are read off as pairs of the round stand (N, NE, ...), which of the two is taken and on which side it is laid.

**Over and under.** A carried thread goes the short way (14 slits) over the hole, over those it passes, six of them (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task105"))
import wide as wd  # noqa: E402   (Tasks 095-105: the solver)

so, fr, fa = wd.so, wd.fr, wd.fa
SLITS, YARNS, TOP = 32, 16, 4.5
BEGIN = (1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29, 30)                             # number - 1 -> slit
BOOK = {"S": (((17, 3), (1, 19)), ((13, 31), (29, 15)), ((9, 27), (25, 11)), ((5, 23), (21, 7))),              # p.45, [1] .. [4]
        "Z": (((2, 16), (18, 32)), ((6, 20), (22, 4)), ((10, 24), (26, 8)), ((14, 28), (30, 12)))}             # p.44
DRIFT = {"S": 1, "Z": -1}
END = {"S": (2, 3, 6, 7, 10, 11, 14, 15, 18, 19, 22, 23, 26, 27, 30, 31), "Z": (32, 1, 4, 5, 8, 9, 12, 13, 16, 17, 20, 21, 24, 25, 28, 29)}   # the red slits of 「1段目終了」
ROUND = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")                                            # clockwise
# the recipe book, p.62 (S) and p.63 (Z): figure by figure, (the pair a thread is taken from; which of the two, clockwise "a" the first, "b" the second; the pair it is laid beside; on its
# anticlockwise side "<" or its clockwise side ">"; the hand)
RECIPE = {"S": ((("N", "a", "S", ">", "左手"), ("S", "a", "N", ">", "右手")), (("NW", "a", "SE", ">", "左"), ("SE", "a", "NW", ">", "右")),
                (("E", "a", "W", ">", "右"), ("W", "a", "E", ">", "左")), (("NE", "a", "SW", ">", "左"), ("SW", "a", "NE", ">", "右"))),
          "Z": ((("N", "b", "S", "<", "右手"), ("S", "b", "N", "<", "左手")), (("NE", "b", "SW", "<", "右"), ("SW", "b", "NE", "<", "左")),
                (("W", "b", "E", "<", "右"), ("E", "b", "W", "<", "左")), (("NW", "b", "SE", "<", "右"), ("SE", "b", "NW", "<", "左")))}
ORDER = "S"                             # the braid that is solved: Task 125's modules ask for this name
# the 組みはじめ figures: p.45 and p.44 (the same colours on the same slits), and the recipe book's 「糸の配色と配置」 (p.62, p.63: the same again), a pair and the pair over against it alike
FIGURE = {y: ("灰", "藤鼠", "桃", "水色")[y // 2 % 4] for y in range(YARNS)}
RECIPE_COLOURS = {y: ("132 桃", "120 黄緑", "158 水色", "172 金")[y // 2 % 4] for y in range(YARNS)}             # the pair 1・2 at N


@dataclass(frozen=True)
class Move:
    dan: int
    step: int                           # a figure: its two threads are carried at once
    yarn: int
    frm: int
    to: int
    way: int                            # slits, clockwise +
    passed: tuple[int, ...]             # the threads it goes over, in order


def on(n: int) -> int:
    return (n - 1) % SLITS + 1


def from_recipe(braid: str) -> tuple:
    """The recipe book's four figures written on the disk, its N pair on slits 1 and 2."""
    first = {p: 1 + 4 * k for k, p in enumerate(ROUND)}                 # the pair's anticlockwise slit
    state, out = dict(first), []
    for both in RECIPE[braid]:
        fig = tuple((on(state[a] + (which == "b")), on(state[b] + (2 if side == ">" else -1))) for a, which, b, side, _ in both)
        for a, which, *_ in both:
            state[a] += 1 if which == "a" else -1                       # the pair stands one slit on, with the thread that comes to it
        out.append(fig)
    return tuple(out)


def work(braid: str = ORDER, dans: int = 1, book: dict = BOOK) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; who is in which slit before the first figure and after every one). The slits of a dan stand `DRIFT` on from the dan before."""
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states, k = [], [dict(slits)], 0
    for d in range(dans):
        for both in book[braid]:
            both = [(on(a + d * DRIFT[braid]), on(b + d * DRIFT[braid])) for a, b in both]
            up = [(slits[a], a, b) for a, b in both]
            rest = {n: y for n, y in slits.items() if y not in {u[0] for u in up}}
            for y, a, b in up:
                way = (b - a + SLITS // 2) % SLITS - SLITS // 2
                if abs(way) == SLITS // 2 or b in rest:
                    raise ValueError(f"{braid} step {k}: {a} -> {b} is no move")
                s = 1 if way > 0 else -1
                moves.append(Move(d, k, y, a, b, way, tuple(rest[on(a + s * q)] for q in range(1, abs(way)) if on(a + s * q) in rest)))
            for y, a, b in up:
                if b in rest:
                    raise ValueError("two threads in one slit")
                rest[b] = y
            slits = rest
            k += 1
            states.append(dict(slits))
    return moves, states


def goes(braid: str = ORDER, dans: int = 1) -> np.ndarray:
    """(16,): thread y (number - 1) is at place goes[y] (number - 1) when so many dans are done, the places standing `DRIFT` a dan on. `free.Shape.src`."""
    end = {on(n - dans * DRIFT[braid]): y for n, y in work(braid, dans)[1][-1].items()}
    if set(end) != set(BEGIN):
        raise ValueError("the threads do not end on the slits they began in, moved on")
    out = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        out[y] = BEGIN.index(n)
    return out


def home(braid: str = ORDER) -> int:
    d = 1
    while not np.array_equal(goes(braid, d), np.arange(YARNS)):
        d += 1
    return d


def loops(braid: str = ORDER) -> list[list[int]]:
    g, seen, out = goes(braid), set(), []
    for y in range(YARNS):
        if y not in seen:
            c = [y]
            while g[c[-1]] != y:
                c.append(int(g[c[-1]]))
            seen |= set(c)
            out.append(c)
    return out


def across(n: int) -> int:
    """The slit over against n in the mirror that takes the 組みはじめ to itself and 1・2 to each other."""
    return on(3 - n)


def in_mirror(y: int) -> int:
    """Thread y (number - 1) of S seen in that mirror: the number - 1 of Z's thread."""
    return BEGIN.index(across(BEGIN[y]))


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = 2.8, 0.65, 4.2           # D: where threads rest (sixteen touching in a ring: 2.56); where carried ones pass, inside; the same, outside


def slit_angle(n: float) -> float:
    """deg, anticlockwise seen from above from the east."""
    return 90.0 - 360.0 / SLITS * (n - TOP)


def stands(state: dict[int, int]) -> np.ndarray:
    """(16,) deg: the threads of a state evenly round in their order, turned as a whole to lie nearest their slits."""
    ring = sorted(state)
    even = -360.0 / YARNS * np.arange(YARNS)
    off = np.array([slit_angle(n) for n in ring]) - even
    even = even + math.degrees(np.angle(np.exp(1j * np.radians(off)).sum()))
    out = np.empty(YARNS)
    for n, a in zip(ring, even):
        out[state[n]] = a
    return out


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 30, order: str = ORDER) -> fr.Shape:
    """The sixteen threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown (`tubes.py`).
    `turned`: the cord's own turn put in on top of the disk's, deg a dan. `order`: "S" or "Z"."""
    moves, states = work(order, dans)
    nst = len(states) - 1
    ang = [stands(states[0])]
    rad, at = [np.full(YARNS, OUT)], [0.0]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k in range(nst):
        a0 = ang[-1]
        a1 = stands(states[k + 1])
        d = (a1 - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.step == k):
            s = -1.0 if m.way > 0 else 1.0                              # clockwise is a falling angle
            d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
            dip[m.yarn] = (IN if reading == "inside" else FAR) - OUT
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
            at.append((k + q) / nst)
    share, r = np.array(at), np.array(rad)
    L = lam * dans
    a = np.radians(np.array(ang)) + np.radians(turned * dans) * share[:, None]
    psi = math.radians(turned * dans - 360.0 / SLITS * DRIFT[order] * dans)
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(order, dans), psi, L)


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    for braid, page in (("S", 45), ("Z", 44)):
        moves, states = work(braid)
        print(f"\n**十六金剛組 {braid}（教科書 p.{page}）**\n\n| 手 | スリット | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
        for k in range(4):
            mine = [m for m in moves if m.step == k]
            print(f"| {k + 1} | " + "、".join(f"{m.frm}→{m.to}" for m in mine) + " | " + "、".join(name(m.yarn) for m in mine) + f" | {'時計回り' if mine[0].way > 0 else '反時計回り'} {abs(mine[0].way)} | "
                  + " ／ ".join("・".join(name(q) for q in m.passed) for m in mine) + " |")
        g = goes(braid)
        print(f"\n1 段のあとのスリットが図「1段目終了」と同じ: {set(states[-1]) == set(END[braid])}")
        print("1 段で行く場所（番号 → 番号、1 段ごとに場所が 1 スリットずれる）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
        print("回り方: " + "、".join("→".join(name(v) for v in c) for c in loops(braid)) + f"。全部の糸が自分の場所に戻る: {home(braid)} 段。"
              f"2 段で運ばれる糸 {len({m.yarn for m in work(braid, 2)[0]})} 本（1 段に {len({m.yarn for m in moves})} 本）")
        print(f"レシピ本の 4 手をディスクに書くと教科書と同じ（順も）: {[set(f) for f in from_recipe(braid)] == [set(f) for f in BOOK[braid]]}")
        for what, col in (("組みはじめの図の色", FIGURE), ("レシピ本の配色", RECIPE_COLOURS)):
            print(f"{what}: 1 段で、どの場所も同じ色のまま: {all(col[int(g[y])] == col[y] for y in range(YARNS))}")
    print("\n**S と Z**")
    print(f"S の 4 手をスリット n → 3 − n で映すと Z の 4 手（順も）: {[{(across(a), across(b)) for a, b in f} for f in BOOK['S']] == [set(f) for f in BOOK['Z']]}、組みはじめも同じ: {sorted(map(across, BEGIN)) == list(BEGIN)}")
    print(f"行き先も鏡: {all(in_mirror(int(goes('S')[y])) == goes('Z')[in_mirror(y)] for y in range(YARNS))}。S の糸 n は Z の糸 " + " ".join(f"{y + 1}→{in_mirror(y) + 1}" for y in range(YARNS)))
    # a figure is the same as the one before it, the disk turned back a pair: the least repeat
    s = work("S", 2)[0]
    print("手 k + 1 は手 k を 1 対ぶん反時計回りに回したもの: " + str(all({((p.frm - m.frm) % SLITS, p.way, len(p.passed)) for m, p in zip(s[2 * k:2 * k + 2], s[2 * k + 2:2 * k + 4])} <= {(28, -14, 6), (29, -14, 6), (12, -14, 6), (13, -14, 6)}
                                                                                                     for k in range(7))))
    i, j = np.triu_indices(YARNS, 1)
    w0, off = so.linked(first_shape(1.0, 4))
    vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
    print("4 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.0f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
    a = first_shape(2.0)
    print(f"上を外側に通した形と巻き方の違う組: {so.twist(first_shape(2.0, reading='outside'), a)[1]} / {len(i)}。紐ごと 1 段 −20° ねじっただけの形とは: {so.twist(first_shape(2.0, turned=-20.0), a)[1]}")
    gg = np.concatenate([a.chain(y) for y in range(YARNS)])
    print(f"初めの形（S、λ 2 D）: 区間 {a.L:.2f} D、ねじ {math.degrees(a.psi):+.2f}°、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、"
          f"継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
