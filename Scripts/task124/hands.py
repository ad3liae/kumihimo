"""Task 124: 八つ瀬組 on the disk of 32 slits, worked move by move from the textbook's p.66-67 and the recipe book's p.52, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task124/hands.py      # the moves, what passes over what, the permutation, the colours, the two books against each other, 江戸八つ組

**The disk, the numbers** are Task 123's: slits 4, 5, 12, 13, 20, 21, 28, 29 at the 組みはじめ, a thread's number the place it begins at, 1 .. 8. Arrays are by number - 1.

**A dan** (figures 1-10) carries every thread once: figure 1 slides the clockwise pair's east and west threads (12, 28) a slit back, out of the way; figures 2-3 take the anticlockwise
threads of north and south (1, 5) a pair on clockwise, 4-5 the two that were slid (3, 7); figure 6 slides 13 and 29 a slit on, 7-8 take 2 and 6 a pair back, 9-10 the two that were slid
(4, 8). The slits are the 組みはじめ's again after it. The permutation is 江戸八つ組's: **what differs is what a carried thread passes over: two threads each time**, one of the
other way round and one of its own (江戸八つ組: one, of the other way round).

**Two orders of the same dan** (`ORDERS`): `book`, the textbook's ten figures; `halves` (the name Task 123's code asks for: the order the first shape is laid from), the recipe book's
four figures of two threads, the right hand and the left, with the textbook's slides where the recipe book lays a thread between two that lie apart.

**Over and under.** A carried thread goes the short way over the hole, over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)


def _by_path(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


edo = _by_path("hands123", os.path.join(_SCRIPTS, "task123", "hands.py"))      # Task 123's: the disk, `Move`, the solver's modules
wd, so, fr, fa = edo.wd, edo.so, edo.fr, edo.fa
SLITS, YARNS, TOP, BEGIN = edo.SLITS, edo.YARNS, edo.TOP, edo.BEGIN
Move, on, slit_angle, name = edo.Move, edo.on, edo.slit_angle, edo.name

# the textbook p.66-67, figures 1-10 (「12の糸を11に、28の糸を27に。」「スリット4の糸をスリット12に。」 ...); figures 1 and 6 are two threads, made at once
BOOK = (((12, 11), (28, 27)), ((4, 12),), ((20, 28),), ((11, 20),), ((27, 4),), ((13, 14), (29, 30)), ((5, 29),), ((21, 13),), ((14, 5),), ((30, 21),))
# the recipe book p.52, figures 1-4 on the round stand, on the same disk: 1 右手 the top pair's left to the east, 左手 the bottom pair's right to the west, each laid between the two
# that lie there; 2 右手 the upper of the east ones to the south, 左手 the lower of the west ones to the north; 3 左手 the top pair's right to the west, 右手 the bottom pair's left to the
# east, again between the two; 4 左手 the upper of the west ones to the south, 右手 the lower of the east ones to the north.
RECIPE = (((4, 12), (20, 28)), ((11, 20), (27, 4)), ((5, 29), (21, 13)), ((30, 21), (14, 5)))
HALVES = (BOOK[0], RECIPE[0], RECIPE[1], BOOK[5], RECIPE[2], RECIPE[3])
ORDERS = {"book": BOOK, "halves": HALVES}
COLOURS = edo.COLOURS                                                   # the 組みはじめ figure (p.66) is 江戸八つ組's: 4・20 magenta, 5・21 grey (生成り), 12・28 cyan, 13・29 yellow-green
AFTER_A_DAN = edo.AFTER_A_DAN                                           # 「1段目終了」 (p.67), slit by slit as the figure draws them: the same as 江戸八つ組's
# the recipe book p.52 「糸の配色と配置」, slits 4 .. 29: a, 131 the first of every pair clockwise, 129 the second; b, 131 the north and the south pair, 129 the east and the west one
RECIPE_COLOURS = {"a": ("131", "129") * 4, "b": ("131", "131", "129", "129") * 2}


def work(order: str = "halves", dans: int = 1) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; who is in which slit before the first step and after every step). Task 112's `work`: the threads of a step are taken up together."""
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states, k = [], [dict(slits)], 0
    for d in range(dans):
        for both in ORDERS[order]:
            for a, _ in both:
                if a not in slits:
                    raise ValueError(f"{order} step {k}: no thread in {a}")
            up = [(slits[a], a, b) for a, b in both]
            rest = {n: y for n, y in slits.items() if y not in {u[0] for u in up}}
            for y, a, b in up:
                way = (b - a + SLITS // 2) % SLITS - SLITS // 2
                if abs(way) == SLITS // 2 or b in rest:
                    raise ValueError(f"{order} step {k}: {a} -> {b} is no move")
                s = 1 if way > 0 else -1
                passed = tuple(rest[on(a + s * q)] for q in range(1, abs(way)) if on(a + s * q) in rest)
                moves.append(Move(d, k, y, a, b, passed))
                rest[b] = y
            slits = rest
            if len(slits) != YARNS:
                raise ValueError("two threads in one slit")
            states.append(dict(slits))
            k += 1
    return moves, states


def goes(order: str = "halves", dans: int = 1) -> np.ndarray:
    """(8,): thread y (number - 1) is at place goes[y] (number - 1) when the dans are done. `free.Shape.src`."""
    end = work(order, dans)[1][-1]
    if set(end) != set(BEGIN):
        raise ValueError("the threads do not end on the slits they began in")
    out = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        out[y] = BEGIN.index(n)
    return out


def way_of(m: Move) -> int:
    """How many slits, clockwise +."""
    return (m.to - m.frm + SLITS // 2) % SLITS - SLITS // 2


def carried(order: str = "halves") -> dict[int, tuple[int, tuple[int, ...]]]:
    """thread -> (the way it is carried in a dan, +1 clockwise; the threads it passes over, in order), the slides left out."""
    out: dict[int, tuple[int, tuple[int, ...]]] = {}
    for m in work(order)[0]:
        if m.passed:
            if m.yarn in out:
                raise ValueError("a thread carried twice in a dan")
            out[m.yarn] = (1 if way_of(m) > 0 else -1, m.passed)
    return out


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = 1.75, 0.60, 2.9          # D: where threads rest; where carried ones pass, inside; the same, outside (Task 123's)


def stands(state: dict[int, int]) -> np.ndarray:
    """(8,) deg, anticlockwise from the east: where the threads of a state stand, evenly round in the order of their slits, turned as a whole to lie nearest the slits themselves."""
    ns = sorted(state)
    even = 90.0 - 45.0 * np.arange(YARNS)
    off = np.array([slit_angle(n) for n in ns]) - even
    even = even + math.degrees(np.angle(np.exp(1j * np.radians(off)).sum()))
    out = np.empty(YARNS)
    for n, a in zip(ns, even):
        out[state[n]] = a
    return out


def first_shape(lam: float, dans: int = 1, order: str = "halves", turned: float = 0.0, reading: str = "inside", fine: int = 30) -> fr.Shape:
    """The eight threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan (Task 123's `first_shape`). Only the braid is read from it: it is laid thin and
    grown. A state's threads stand evenly round (three lie side by side at the east and the west while a pair waits, a slit apart on the disk). `turned`: the cord's own turn, deg a dan."""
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
        for m in (m for m in moves if m.step == k and m.passed):
            s = -1.0 if way_of(m) > 0 else 1.0                          # a higher slit is clockwise
            d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
            dip[m.yarn] = (IN if reading == "inside" else FAR) - OUT
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
            at.append((k + q) / nst)
    share = np.array(at)
    L = lam * dans
    r = np.array(rad)
    a = np.radians(np.array(ang)) + np.radians(turned * dans) * share[:, None]
    psi = math.radians(turned * dans)
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(order, dans), psi, L)


def main() -> None:
    moves, states = work("book")
    print("教科書 p.66–67（10 手。【1】と【6】は 2 本を 1 手で寄せる）\n\n| 手 | スリット | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
    for m in moves:
        w = way_of(m)
        print(f"| {m.step + 1} | {m.frm}→{m.to} | {name(m.yarn)} | {'右回り' if w > 0 else '左回り'} {abs(w)} | {'・'.join(name(q) for q in m.passed) or '無し（寄せる）'} |")
    print(f"\n1 段のあとのスリットが組みはじめと同じ: {set(states[-1]) == set(BEGIN)}")
    g = goes("book")
    print("1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)) + f"、江戸八つ組と同じ {np.array_equal(g, edo.goes('book'))}")
    home = next(d for d in range(1, 9) if np.array_equal(goes("book", d), np.arange(YARNS)))
    print(f"全部の糸が自分の場所に戻る: {home} 段")
    end = states[-1]
    print(f"「1段目終了」の色の並びが図と同じ: {all(COLOURS[BEGIN[y]] == AFTER_A_DAN[n] for n, y in end.items())}")
    for title, cols in (("教科書の図の配色", tuple(COLOURS[n] for n in BEGIN)), ("レシピ本の配色 a", RECIPE_COLOURS["a"]), ("レシピ本の配色 b", RECIPE_COLOURS["b"])):
        back = next(d for d in range(1, 9) if all(cols[y] == cols[BEGIN.index(n)] for n, y in work("book", d)[1][-1].items()))
        print(f"{title}が元に戻る: {back} 段")

    print("\n糸ごとに（寄せる手を除く）:")
    base = carried("book")
    for y in range(YARNS):
        w, p = base[y]
        print(f"  {name(y)}: {'右回り' if w > 0 else '左回り'}に 1 対、上を通る糸 {'・'.join(name(q) for q in p)}（江戸八つ組は {'・'.join(name(q) for q in edo.carried('book')[y][1])}）")
    print(f"\nレシピ本 p.52 の 4 手（halves）: 1 段の置き換えが教科書と同じ {np.array_equal(goes('halves'), g)}、糸ごとの向きと上を通る糸（順も）が同じ {carried('halves') == base}")
    i, j = np.triu_indices(YARNS, 1)
    sh = {o: first_shape(1.0, 4, o) for o in ORDERS}
    w0, off = so.linked(sh["halves"])
    print(f"4 段で 2 本の糸が回り合う数（halves）: {sorted(set(np.round(w0[i, j], 3).tolist()))}（整数から {off:.0e}）")
    print(f"教科書の順の初めの形とレシピ本の順の初めの形で、巻き方の違う糸の組（4 段）: {so.twist(sh['book'], sh['halves'])[1]} / 28")
    for dans in (1, 2):
        a, b = first_shape(2.0, dans), first_shape(2.0, dans, reading="outside")
        print(f"{dans} 段を区間にしたとき、上を外側に通した形と巻き方の違う組: {so.twist(b, a)[1]} / 28、江戸八つ組の初めの形とは {so.twist(edo.first_shape(2.0, dans), a)[1]} / 28")
    # the mirror through the line between 4 and 5: slit n -> 9 - n turns figures 2-5 into figures 7-10
    mirror = lambda n: on(9 - n)  # noqa: E731
    half = [set((mirror(a), mirror(b)) for a, b in s) for s in HALVES[:3]] == [set(s) for s in HALVES[3:]]
    quarter = [set((on(a + 8), on(b + 8)) for a, b in s) for s in HALVES[1:3]] == [set(s) for s in HALVES[1:3]]
    print(f"前半の手（【1】〜【5】）を 4・5 の間の線で映すと後半（【6】〜【10】）になる: {half}。台を 90° 回しても同じ手順か: {quarter}")
    f = first_shape(2.0)
    gg = np.concatenate([f.chain(y) for y in range(YARNS)])
    print(f"初めの形（halves、λ 2 D）: 区間 {f.L:.2f} D、ねじ {math.degrees(f.psi):+.2f}°、行き先 {(f.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
