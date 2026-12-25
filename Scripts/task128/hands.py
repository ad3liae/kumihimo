"""Task 128: 綾杉組, twelve threads on the round stand, worked figure by figure from the textbook's p.76-77, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task128/hands.py      # the moves, what passes over what, the permutation, the least repeat, the colours

**The stand.** The 組みはじめ: six threads on side 1 (the far one, north), six on side 3 (near, south), each in two threes with a gap of 4 cm between them, none on sides 2 and 4. **A thread's
number is the place it begins at**, 1 .. 12, clockwise seen from above from the left end of side 1: 1-3 the left three of side 1, 4-6 its right three, 7-9 the right three of side 3 (7 its
right end), 10-12 its left three (12 its left end). 1-3 and 7-9 are one group (「左斜め」, black in the figures), 4-6 and 10-12 the other (「右斜め」, pink).

**The figures**, two threads each, carried at the same time: 1 the left end of side 1 to the gap of side 3 and the right end of side 3 to the gap of side 1, **both clockwise**; 2 the right
end of side 1 to the gap of side 3 and the left end of side 3 to the gap of side 1, **both anticlockwise**. 3 and 5 are 1 again, 4 and 6 are 2 again: a dan is three times figures 1 and 2.
Clockwise is the long way round for the thread of figure 1 (215 deg): the book draws it over the other two of its three, round the hole on side 4's side and so over the other group's three,
and over the two that are left of its own group on side 3. The way a thread goes is therefore said here (`way`), not taken to be the shorter.

**The repeat is figures 1 and 2** (`goes(1)`): every figure is drawn with the threads put back to their three places, so after figure 2 the stand is as it was but for whose thread is where.
`dans` below, and lambda, count **repeats**: a dan of the book is three.

**Over and under.** A carried thread goes over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084). The two of one figure go round the same way half a
turn apart and never meet.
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
YARNS, A_DAN = 12, 3                    # threads; repeats to the book's dan
PLACE = (322.0, 334.0, 346.0, 14.0, 26.0, 38.0, 142.0, 154.0, 166.0, 194.0, 206.0, 218.0)      # deg clockwise from the north, as the figures draw them
SIDES = {1: (0, 1, 2, 3, 4, 5), 3: (6, 7, 8, 9, 10, 11)}
SPAN = {1: (315.0, 45.0), 3: (135.0, 225.0)}                                                    # the side's sector, clockwise
# (what the book calls it; the side; which of those on it, clockwise; where it is laid, deg; the hand; clockwise +1)
ONE = (("1面の左端", 1, 0, 177.0, "右手", 1), ("3面の右端", 3, 0, 357.0, "左手", 1))
TWO = (("1面の右端", 1, -1, 183.0, "左手", -1), ("3面の左端", 3, -1, 3.0, "右手", -1))
ORDER = "book"
BLACK, PINK = (0, 1, 2, 6, 7, 8), (3, 4, 5, 9, 10, 11)                                          # the two groups
COLOURS = {**{y: "黒" for y in BLACK}, **{y: "桃" for y in PINK}}                               # p.76: 組みはじめ, and the heading's photo
YABANE = {0: "赤紫", 1: "紫", 2: "紺", 3: "紺", 4: "紫", 5: "赤紫", 6: "赤紫", 7: "紫", 8: "紺", 9: "紺", 10: "紫", 11: "赤紫"}       # p.77, left: 「矢絣模様」
SIX = {0: "緑", 1: "青", 2: "濃紫", 8: "黄緑", 7: "水色", 6: "山吹", **{y: "生成り" for y in PINK}}                                    # p.77, right: 「6色のらせん模様」


@dataclass(frozen=True)
class Move:
    repeat: int
    figure: int                         # 1 or 2, the book's (3, 5 and 4, 6 are the same)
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


def work(dans: int = 1, short: bool = False) -> tuple[list[Move], list[dict[int, float]]]:
    """(the moves; thread -> where it stands before the first figure and after every one, put back to the places) of so many repeats.
    `short`: every thread carried the shorter way round instead of the book's (to tell the two apart: `wound.py`)."""
    state = {y: PLACE[y] for y in range(YARNS)}
    moves, states, k = [], [dict(state)], 0
    for d in range(dans):
        for figure, both in ((1, ONE), (2, TWO)):
            up = [(_on(state, side, which), said, to, hand, turn) for said, side, which, to, hand, turn in both]
            rest = {y: a for y, a in state.items() if y not in {u[0] for u in up}}
            for y, said, to, hand, turn in up:
                s = float(-turn if short else turn)
                way = s * (s * (to - state[y]) % 360.0)
                on = sorted((s * (a - state[y]) % 360.0, q) for q, a in rest.items())
                moves.append(Move(d, figure, k, y, said, hand, state[y], to, way, tuple(q for v, q in on if v < abs(way))))
            state = settled({**rest, **{y: to for y, _, to, _, _ in up}})
            k += 1
            states.append(dict(state))
    return moves, states


def goes(dans: int = 1) -> np.ndarray:
    """(12,): thread y (number - 1) is at place goes[y] (number - 1) when so many repeats are done. `free.Shape.src`."""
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
    """The twelve threads' middles over `dans` repeats straight from the moves, D; lam: the length of a repeat (Task 126's). Only the braid is read from it: it is laid thin and grown.
    `turned`: the cord's own turn, deg a repeat (another beginning of the same braid). `order`: "book", or "short" (every thread carried the shorter way round)."""
    moves, states = work(dans, order == "short")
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
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(dans), math.radians(turned * dans), L)


def name(y: int) -> str:
    return str(y + 1)


def said_colours(before: dict[int, str], dans: int) -> dict[int, str]:
    g = goes(dans)
    return {int(g[y]): before[y] for y in range(YARNS)}


def main() -> None:
    print("教科書 p.76–77（6 手、1 手に 2 本を同時に）\n\n| 手 | 動く糸（区間の始まりの場所） | 向き | 上を通る糸（通る順） |\n|---|---|---|---|")
    for m in work(A_DAN)[0]:
        print(f"| {m.step + 1}（図 {m.figure} の手） | {name(m.yarn)}（{m.said}、{m.hand}） | {'時計回り' if m.way > 0 else '反時計回り'} {abs(m.way):.0f}° | {'・'.join(name(q) for q in m.passed) or '無し'} |")
    g, dan = goes(1), goes(A_DAN)
    print("\n図 1・2 の 2 手で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
    print("回り方: " + "、".join("→".join(name(v) for v in c) for c in loops()) + f"。全部の糸が自分の場所に戻る: {home()} 回（{home() / A_DAN:g} 段）")
    print("1 段（6 手）で行く場所: " + " ".join(f"{y + 1}→{dan[y] + 1}" for y in range(YARNS)))
    one = [(m.figure, m.said, m.hand, m.to, m.way, [PLACE.index(s[q]) for q in m.passed]) for m, s in ((m, work(A_DAN)[1][m.step]) for m in work(A_DAN)[0])]
    print(f"3 回のくり返しの、手・向き・上を通る場所がどれも同じ: {one[:4] == one[4:8] == one[8:]}。1 手だけでは閉じない（図 1 と図 2 は向きが逆）")
    lifted = [m.yarn for m in work(A_DAN)[0]]
    print(f"1 段に運ばれる糸: {len(set(lifted))} 本（2 度運ばれる糸 {len(lifted) - len(set(lifted))}）、2 手では {len(set(lifted[:4]))} 本")
    for title, col in (("組みはじめの図（黒・桃）", COLOURS), ("矢絣模様", YABANE), ("6色のらせん模様", SIX)):
        print(f"{title}の色が元に戻る: {next(d for d in range(1, 9) if said_colours(col, d) == col)} 回（段は 3 回）")
    # the stand turned half round, and seen in a mirror with a figure's delay
    half = lambda y: (y + 6) % 12  # noqa: E731
    print(f"台を半回転しても同じ手: {all(goes()[half(y)] == half(goes()[y]) for y in range(YARNS))}")
    i, j = np.triu_indices(YARNS, 1)
    sh = first_shape(1.0, 6)
    w0, off = so.linked(sh)
    vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
    print("6 回（2 段）で 2 本の糸が回り合う数: " + "、".join(f"{v:+.0f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
    a = first_shape(2.0)
    print(f"上を外側に通した形と巻き方の違う組: {so.twist(first_shape(2.0, reading='outside'), a)[1]} / {len(i)}。近いほうを回した形とは: {so.twist(first_shape(2.0, order='short'), a)[1]}。"
          f"紐ごと 1 回 −30° ねじっただけの形とは: {so.twist(first_shape(2.0, turned=-30.0), a)[1]}")
    gg = np.concatenate([a.chain(y) for y in range(YARNS)])
    print(f"初めの形（λ 2 D）: 区間 {a.L:.2f} D、行き先 {(a.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、"
          f"継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
