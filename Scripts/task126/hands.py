"""Task 126: 江戸源氏組, twelve threads on the round stand, worked figure by figure from the textbook's p.74-75 and the recipe book's p.59, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task126/hands.py      # the moves, what passes over what, the permutation, the colours, the two books against each other

**The stand.** The 組みはじめ is uneven: two threads on side 1 (the far one, north), four on side 4 (right, east), two on side 3 (near, south), four on side 2 (left, west). **A thread's number is
the place it begins at**, 1 .. 12, clockwise seen from above from the left one of side 1: 1, 2 north; 3-6 east, far to near; 7, 8 south, right then left; 9-12 west, near to far. Arrays
are by number - 1. Places are angles here, clockwise from the north (`PLACE`), read off the textbook's figure; only their order is used.

**A dan** (figures 1-4, two threads a figure, one in each hand): 1 takes the two of side 3 up into the middle of side 1; 2 the two that were there down to side 3; 3 the outermost two of side 4
into the middle of side 2; 4 the outermost two of side 2 (six lie there then) into the middle of side 4. The recipe book's figures 1-4 are the same; its 5 only spaces them out again.

**Over and under.** A carried thread goes the short way over the hole, over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084). The two threads of a
figure go by different sides of the stand and never pass each other, so which hand is first says nothing.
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
YARNS = 12
THICK, THIN = (0, 1, 6, 7), (2, 3, 4, 5, 8, 9, 10, 11)                  # number - 1: sides 1 and 3, sides 2 and 4
PLACE = (336.0, 24.0, 73.0, 84.0, 96.0, 107.0, 156.0, 204.0, 253.0, 264.0, 276.0, 287.0)      # deg clockwise from the north
SIDES = {1: (0, 1), 4: (2, 3, 4, 5), 3: (6, 7), 2: (8, 9, 10, 11)}
SIDE_OF = {y: s for s, ys in SIDES.items() for y in ys}
# (the thread that stands at this place, where it is laid) twice a figure; a place is an end of a side or its middle
#   p.74: 1 「3面の左側の糸を左手で、右側の糸を右手で取ります。それぞれ1面の中央に」 2 「1面の左端の糸を左手で取り3面の左側へ、右端の糸を右手で取り3面の右側に」
#   3 「4面の奥の糸を右手で、手前の糸を左手で取ります。それぞれ2面の中央に」 p.75: 4 「2面の奥の糸を右手で、手前の糸を左手で取ります。それぞれ4面の中央に」
BOOK = ((("3左", 354.0), ("3右", 6.0)), (("1左", 204.0), ("1右", 156.0)), (("4奥", 273.0), ("4手前", 267.0)), (("2奥", 87.0), ("2手前", 93.0)))
# the recipe book p.59, figures 1-4: the left hand from the lower left between the two at the top, the right from the lower right; the outer two at the top down; the upper right end to the
# upper middle of the left side, the lower right to its lower middle; the upper left end to the upper middle of the right, the lower left to its lower middle
RECIPE = BOOK
ENDS = {"1左": (315.0, 45.0, 0), "1右": (315.0, 45.0, -1), "4奥": (45.0, 135.0, 0), "4手前": (45.0, 135.0, -1), "3右": (135.0, 225.0, 0), "3左": (135.0, 225.0, -1), "2手前": (225.0, 315.0, 0),
        "2奥": (225.0, 315.0, -1)}       # the side's sector clockwise, and which of those in it (clockwise): the first or the last
SAID = ("1面の中央", "3面の左右", "2面の中央", "4面の中央")
COLOURS = {0: "黄", 1: "黄", 6: "紫", 7: "紫", **{y: "青緑" for y in THIN}}
AFTER_A_DAN = {0: "紫", 1: "紫", 6: "黄", 7: "黄", **{y: "青緑" for y in THIN}}


@dataclass(frozen=True)
class Move:
    dan: int
    step: int
    yarn: int
    frm: float
    to: float
    way: float                          # deg, clockwise +
    passed: tuple[int, ...]             # the threads it goes over, in order


def _sector(state: dict[int, float], end: str) -> int:
    a, b, which = ENDS[end]
    span = (b - a) % 360.0
    on = sorted((((d - a) % 360.0), y) for y, d in state.items() if (d - a) % 360.0 < span)
    return on[which][1]


def settled(state: dict[int, float]) -> dict[int, float]:
    """The threads put back to the twelve places in the order they stand (the recipe book's figure 5, 「組みやすい位置に置き直す」)."""
    ring = sorted(state, key=lambda y: (state[y] - 315.0) % 360.0)
    return {y: PLACE[k] for k, y in enumerate(ring)}


def work(dans: int = 1, order: tuple = BOOK) -> tuple[list[Move], list[dict[int, float]]]:
    """(the moves; thread -> where it stands before the first figure and after every one, the twelve places again after each dan)."""
    state = {y: PLACE[y] for y in range(YARNS)}
    moves, states, k = [], [dict(state)], 0
    for d in range(dans):
        for f, both in enumerate(order):
            up = [(_sector(state, end), to) for end, to in both]
            rest = {y: a for y, a in state.items() if y not in {u[0] for u in up}}
            for y, to in up:
                way = (to - state[y] + 180.0) % 360.0 - 180.0
                s = 1.0 if way > 0 else -1.0
                on = sorted((s * (a - state[y]) % 360.0, q) for q, a in rest.items())
                moves.append(Move(d, k, y, state[y], to, way, tuple(q for v, q in on if v < abs(way))))
            state = {**rest, **dict(up)}
            if f == len(order) - 1:
                state = settled(state)
            states.append(dict(state))
            k += 1
    return moves, states


def goes(dans: int = 1) -> np.ndarray:
    """(12,): thread y (number - 1) is at place goes[y] (number - 1) when the dans are done. `free.Shape.src`."""
    end = work(dans)[1][-1]
    return np.array([PLACE.index(end[y]) for y in range(YARNS)])


def home() -> int:
    d = 1
    while not np.array_equal(goes(d), np.arange(YARNS)):
        d += 1
    return d


def loops() -> list[list[int]]:
    g, seen, out = goes(), set(), []
    for y in range(YARNS):
        if y not in seen:
            c = [y]
            while g[c[-1]] != y:
                c.append(int(g[c[-1]]))
            seen |= set(c)
            out.append(c)
    return out


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = 1.9, 0.60, 3.2           # D: where threads rest; where carried ones pass, inside; the same, outside


def stands(state: dict[int, float]) -> np.ndarray:
    """(12,) deg, anticlockwise from the east: the threads of a state evenly round in their order, turned as a whole to lie nearest where they stand."""
    ring = sorted(state, key=lambda y: state[y])
    even = 90.0 - 30.0 * np.arange(YARNS)
    off = np.array([90.0 - state[y] for y in ring]) - even
    even = even + math.degrees(np.angle(np.exp(1j * np.radians(off)).sum()))
    out = np.empty(YARNS)
    for y, a in zip(ring, even):
        out[y] = a
    return out


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 30) -> fr.Shape:
    """The twelve threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown.
    `turned`: the cord's own turn, deg a dan (another beginning of the same braid)."""
    moves, states = work(dans)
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
    share = np.array(at)
    L = lam * dans
    r = np.array(rad)
    a = np.radians(np.array(ang)) + np.radians(turned * dans) * share[:, None]
    # the last standing is the first's, seen a dan on: whole turns left over are none of the braid's
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(dans), math.radians(turned * dans), L)


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    moves, states = work()
    print("教科書 p.74–75（4 手、1 手に 2 本）\n\n| 手 | 動く糸 | どこへ | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
    for m in moves:
        print(f"| {m.step + 1} | {name(m.yarn)}（{SIDE_OF[PLACE.index(m.frm)] if m.frm in PLACE else '?'}面） | {SAID[m.step]} | {'右回り' if m.way > 0 else '左回り'} | {'・'.join(name(q) for q in m.passed) or '無し'} |")
    g = goes()
    print("\n1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
    print("回り方: " + "、".join("→".join(name(v) for v in c) for c in loops()) + f"。全部の糸が自分の場所に戻る: {home()} 段")
    once = {m.yarn for m in moves}
    print(f"1 段に運ばれる糸: {sorted(y + 1 for y in once)}（太い糸は全部、細い糸は 8 本のうち {len(once & set(THIN))} 本）")
    after = {int(g[y]): COLOURS[y] for y in range(YARNS)}
    print(f"「1段目終了」の色の並びが図と同じ: {after == AFTER_A_DAN}")
    back = next(d for d in range(1, 9) if all(COLOURS[y] == COLOURS[int(goes(d)[y])] for y in range(YARNS)))
    print(f"教科書の図の配色が元に戻る: {back} 段（本: 「3本取りの糸束の色は2段ごとに戻ります」）")
    halves = {y: "奥" if y in (2, 3, 10, 11) else "手前" for y in THIN}
    print(f"細い糸の奥の 4 本（3・4・11・12）と手前の 4 本（5・6・9・10）は入れかわらない: {all(halves[y] == halves[int(g[y])] for y in THIN)}")
    i, j = np.triu_indices(YARNS, 1)
    sh = first_shape(1.0, 4)
    w0, off = so.linked(sh)
    vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
    print("4 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.0f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
    for dans in (1, 2):
        a, b = first_shape(2.0, dans), first_shape(2.0, dans, reading="outside")
        print(f"{dans} 段を区間にしたとき、上を外側に通した形と巻き方の違う組: {so.twist(b, a)[1]} / {len(i)}")
    t = first_shape(2.0, 1, turned=-30.0)
    print(f"紐ごと 1 段 −30° ねじっただけの形とは: {so.twist(t, first_shape(2.0))[1]} / {len(i)}")
    f = first_shape(2.0)
    gg = np.concatenate([f.chain(y) for y in range(YARNS)])
    print(f"初めの形（λ 2 D）: 区間 {f.L:.2f} D、行き先 {(f.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、"
          f"継ぎ目の離れ {max(float(np.linalg.norm(f.chain(y)[-1] - f.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
