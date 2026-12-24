"""Task 127: 十二平唐組, twelve threads on the round stand, worked figure by figure from the textbook's p.72-73, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task127/hands.py      # the moves, what passes over what, the permutation, the colours, figures 3 and 4 the other way about

**The stand.** The 組みはじめ: four threads on side 1 (the far one, north), two on side 4 (right, east), four on side 3 (near, south), two on side 2 (left, west). **A thread's number is
the place it begins at**, 1 .. 12, clockwise seen from above from the left end of side 1: 1-4 north, left to right; 5, 6 east, far then near; 7-10 south, right to left; 11, 12 west, near
then far. Arrays are by number - 1. Places are angles, clockwise from the north (`PLACE`), read off the textbook's figure; only their order is used.

**A dan** (figures 1-4, two threads a figure): 1 crosses the inner two of side 1 and lays them nearest on sides 4 and 2; 2 crosses the inner two of side 3 and lays them farthest on
sides 2 and 4; 3 takes the second from the near end of sides 2 and 4 to the two ends of side 1; 4 the middle one of the three that are left on each to the two ends of side 3.

**Which of two that cross is on top** the text does not say; the figures draw it. In figure 1 the left hand's arrow is whole and the right hand's broken where they meet, in figure 2 the
right hand's is whole; figures 3 and 4 and 「1段目終了」 draw the two violet threads of figure 2 the same way, the right hand's over the other. The recipe book's 平唐組 of sixteen threads
(p.67) says the same of the same two figures in words (「左手の糸が上になる」, 「右手の糸が上になる」) and numbers the hands: the lower one is laid first. So each crossing is two steps
here, the lower hand's thread and then the upper's.

**Over and under.** A carried thread goes the short way over the hole, over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084). Of two that cross,
the one carried first goes over the other as that one lies in its place; the other, carried after, lies on top of it over the hole. The two sayings are one crossing (Task 125).

`HIRAKARA_ORDER=swap` in the environment: figure 4 before figure 3 (p.73: 「【3】と【4】の工程を逆にすると、ひもの断面は台形になります」). The same threads go to the same places; of the two
that leave a side the one for side 3 is then the first.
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
PLACE = (330.0, 343.0, 18.0, 31.0, 81.0, 101.0, 149.0, 163.0, 197.0, 212.0, 260.0, 280.0)      # deg clockwise from the north
SIDES = {1: (0, 1, 2, 3), 4: (4, 5), 3: (6, 7, 8, 9), 2: (10, 11)}
SPAN = {1: (315.0, 45.0), 4: (45.0, 135.0), 3: (135.0, 225.0), 2: (225.0, 315.0)}               # the side's sector, clockwise
# (what the book calls it; the side; which of those on it, clockwise; where it is laid, deg; the hand). A step is one hand of a crossing, or two hands that never meet.
ONE = ((("1面の左から2番目", 1, 1, 112.0, "右手"),), (("1面の右から2番目", 1, -2, 248.0, "左手"),))
TWO = ((("3面の右から2番目", 3, 1, 292.0, "左手"),), (("3面の左から2番目", 3, -2, 68.0, "右手"),))
THREE = ((("2面の手前から2番目", 2, 1, 317.0, "左手"), ("4面の手前から2番目", 4, -2, 43.0, "右手")),)
FOUR = ((("2面の中央", 2, 1, 224.0, "左手"), ("4面の中央", 4, 1, 136.0, "右手")),)
# before figure 3 there are four on a side: its 「中央」 for figure 4 is then the second from the far end, the same thread
FOUR_FIRST = ((("2面の奥から2番目", 2, -2, 224.0, "左手"), ("4面の奥から2番目", 4, 1, 136.0, "右手")),)
THREE_AFTER = ((("2面の中央", 2, 1, 317.0, "左手"), ("4面の中央", 4, -2, 43.0, "右手")),)
ORDERS = {"book": ((1, ONE), (2, TWO), (3, THREE), (4, FOUR)), "swap": ((1, ONE), (2, TWO), (4, FOUR_FIRST), (3, THREE_AFTER))}         # (the book's number of the figure, its steps)
ORDER = os.environ.get("HIRAKARA_ORDER", "book")
COLOURS = {**{y: "黄" for y in (0, 1, 2, 3, 4, 5, 10, 11)}, 6: "青緑", 9: "青緑", 7: "紫", 8: "紫"}
AFTER_A_DAN = {**{y: "黄" for y in (0, 1, 2, 3, 5, 6, 9, 10)}, 4: "紫", 11: "紫", 7: "青緑", 8: "青緑"}
EDGED = {**{y: "桃" for y in (0, 1, 2, 3, 5, 10)}, **{y: "水色" for y in (4, 6, 7, 8, 9, 11)}}        # p.73, left: 「縁取り模様」


@dataclass(frozen=True)
class Move:
    dan: int
    figure: int                         # 1 .. 4, the book's
    step: int
    yarn: int
    said: str
    hand: str
    frm: float
    to: float
    way: float                          # deg, clockwise +
    passed: tuple[int, ...]             # the threads it goes over, in order


def _on(state: dict[int, float], side: int, which: int) -> int:
    a, b = SPAN[side]
    span = (b - a) % 360.0
    return sorted((((d - a) % 360.0), y) for y, d in state.items() if (d - a) % 360.0 < span)[which][1]


def settled(state: dict[int, float]) -> dict[int, float]:
    """The threads put back to the twelve places in the order they stand."""
    ring = sorted(state, key=lambda y: (state[y] - 315.0) % 360.0)
    return {y: PLACE[k] for k, y in enumerate(ring)}


def work(dans: int = 1, order: str = ORDER) -> tuple[list[Move], list[dict[int, float]]]:
    """(the moves; thread -> where it stands before the first step and after every one, the twelve places again after each dan)."""
    state = {y: PLACE[y] for y in range(YARNS)}
    moves, states, k = [], [dict(state)], 0
    for d in range(dans):
        for figure, steps in ORDERS[order]:
            for both in steps:
                up = [(_on(state, side, which), said, to, hand) for said, side, which, to, hand in both]
                rest = {y: a for y, a in state.items() if y not in {u[0] for u in up}}
                for y, said, to, hand in up:
                    way = (to - state[y] + 180.0) % 360.0 - 180.0
                    s = 1.0 if way > 0 else -1.0
                    on = sorted((s * (a - state[y]) % 360.0, q) for q, a in rest.items())
                    moves.append(Move(d, figure, k, y, said, hand, state[y], to, way, tuple(q for v, q in on if v < abs(way))))
                state = {**rest, **{y: to for y, _, to, _ in up}}
                k += 1
                states.append(dict(state))
        state = settled(state)
        states[-1] = dict(state)
    return moves, states


def goes(dans: int = 1, order: str = ORDER) -> np.ndarray:
    """(12,): thread y (number - 1) is at place goes[y] (number - 1) when the dans are done. `free.Shape.src`."""
    end = work(dans, order)[1][-1]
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

OUT, IN, FAR = 1.9, 0.60, 3.2           # D: where threads rest; where carried ones pass, inside; the same, outside (Task 126's)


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


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 30, order: str = ORDER) -> fr.Shape:
    """The twelve threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan (Task 126's). Only the braid is read from it: it is laid thin and grown.
    `turned`: the cord's own turn, deg a dan (another beginning of the same braid)."""
    moves, states = work(dans, order)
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
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(dans, order), math.radians(turned * dans), L)


def name(y: int) -> str:
    return str(y + 1)


def said_colours(before: dict[int, str], dans: int) -> dict[int, str]:
    g = goes(dans)
    return {int(g[y]): before[y] for y in range(YARNS)}


def main() -> None:
    for order in ("book", "swap"):
        print(("\n" if order == "swap" else "") + dict(book="教科書 p.72–73（4 手、1 手に 2 本）", swap="【4】を【3】より先に")[order] + "\n\n| 手 | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|")
        for m in work(1, order)[0]:
            print(f"| {m.figure} | {name(m.yarn)}（{m.said}、{m.hand}） | {'右回り' if m.way > 0 else '左回り'} | {'・'.join(name(q) for q in m.passed) or '無し'} |")
    g = goes(1, "book")
    print("\n1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)) + f"。【4】が先でも同じ: {np.array_equal(g, goes(1, 'swap'))}")
    print("回り方: " + "、".join("→".join(name(v) for v in c) for c in loops()) + f"。全部の糸が自分の場所に戻る: {home()} 段")
    once = [m.yarn for m in work()[0]]
    print(f"1 段に運ばれる糸: {sorted(y + 1 for y in once)}（{len(set(once))} 本、2 度運ばれる糸 {len(once) - len(set(once))}）")
    print(f"「1段目終了」の色の並びが図と同じ: {said_colours(COLOURS, 1) == AFTER_A_DAN}")
    back = next(d for d in range(1, 9) if said_colours(COLOURS, d) == COLOURS)
    print(f"教科書の図の配色が元に戻る: {back} 段（本: 「糸の色は3段ごとに戻ります」）")
    print(f"縁取り模様（1面と 2・4面の手前が桃、3面と 2・4面の奥が水色）は 1 段で変わらない: {said_colours(EDGED, 1) == EDGED}")
    i, j = np.triu_indices(YARNS, 1)
    sh = first_shape(1.0, 6)
    w0, off = so.linked(sh)
    vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
    print("6 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.0f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
    a = first_shape(2.0)
    print(f"上を外側に通した形と巻き方の違う組: {so.twist(first_shape(2.0, reading='outside'), a)[1]} / {len(i)}。【4】を先にした形とは: {so.twist(first_shape(2.0, order='swap' if ORDER == 'book' else 'book'), a)[1]}。"
          f"紐ごと 1 段 −30° ねじっただけの形とは: {so.twist(first_shape(2.0, turned=-30.0), a)[1]}")
    gg = np.concatenate([a.chain(y) for y in range(YARNS)])
    print(f"初めの形（λ 2 D）: 区間 {a.L:.2f} D、行き先 {(a.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、"
          f"継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
