"""Task 135: 丸唐組 and 平唐組, sixteen threads on the round stand, worked figure by figure from the recipe book's p.66 and p.67, and the first shape of the threads.

    .build/task075/venv/bin/python Scripts/task135/hands.py      # both: the moves, what passes over what, the least repeat, the colours, the symmetries each has

**Which of the two** a process works is asked by TASK135=maru (the default) or TASK135=hira in the environment: `ORDER`.

**The stand.** Four threads on each side. **A thread's number is the place it begins at**, 1 .. 16, clockwise seen from above from the left end of side 1: 1-4 north (1面), left to right; 5-8 east
(4面), far to near; 9-12 south (3面), right to left; 13-16 west (2面), near to far. Arrays are by number - 1. Places are angles, clockwise from the north (`PLACE`); only their order is used.

**丸唐組** (p.66): every figure takes two threads that face each other, one hand each, the short way round over two others (「2本飛ばして」). Figures 1 and 2 go clockwise: the second thread of every
side, clockwise, to before the first of the next. Figures 3 and 4 go anticlockwise: the third of every side to after the last of the side before.

**平唐組** (p.67): 1 crosses the inner two of side 1 and lays them nearest on sides 4 and 2; 2 crosses the inner two of side 3 and lays them farthest on sides 2 and 4; 3 takes the thread that was
second from the near end of sides 2 and 4 to the two **ends** of side 1; 4 the one that was second from the far end to the two **ends** of side 3. The book says which of two that cross is on top
(1: the left hand's, 2: the right hand's) and numbers the hands, the lower one first: a crossing is two steps here, the lower and then the upper (Task 127's twelve threads, the same).

Figure 5 of both only sets the threads at their places again, in the order they stand.

**Over and under.** A carried thread goes the short way over the hole, over those it passes. **Over on the disk is inside in the cord** (Task 084). Of two that cross, the one carried first goes over
the other as that one lies in its place; the other, carried after, lies on top of it over the hole. The two sayings are one crossing (Task 125).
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
YARNS = 16
ORDER = os.environ.get("TASK135", "maru")
TITLE = {"maru": "丸唐組", "hira": "平唐組"}
PAGES = {"maru": 66, "hira": 67}
PLACE = tuple(float(c + d) for c in (0, 90, 180, 270) for d in (-22, -8, 8, 22))                 # deg clockwise from the north
PLACE = tuple(p % 360.0 for p in PLACE)
SPAN = {1: (315.0, 45.0), 4: (45.0, 135.0), 3: (135.0, 225.0), 2: (225.0, 315.0)}               # the side's sector, clockwise
# (what the book draws; the side; which of those on it now, clockwise; where it is laid, deg; the hand). A step is two hands that never meet, or one hand of a crossing.
MARU = ((1, ((("1面の左から2番目", 1, 1, 56.0, "右手"), ("3面の右から2番目", 3, 1, 236.0, "左手")),)),
        (2, ((("4面の、もとの奥から2番目", 4, 2, 146.0, "右手"), ("2面の、もとの手前から2番目", 2, 2, 326.0, "左手")),)),
        (3, ((("1面の、もとの右から2番目", 1, -2, 304.0, "左手"), ("3面の、もとの左から2番目", 3, -2, 124.0, "左手")),)),
        (4, ((("4面の、もとの手前から2番目", 4, 2, 34.0, "右手"), ("2面の、もとの奥から2番目", 2, 2, 214.0, "左手")),)))
ONE = ((("1面の左から2番目", 1, 1, 124.0, "右手"),), (("1面の右から2番目", 1, -2, 236.0, "左手"),))
TWO = ((("3面の右から2番目", 3, 1, 304.0, "左手"),), (("3面の左から2番目", 3, -2, 56.0, "右手"),))
THREE = ((("2面の、もとの手前から2番目", 2, 2, 326.0, "左手"), ("4面の、もとの手前から2番目", 4, -3, 34.0, "右手")),)
FOUR = ((("2面の、もとの奥から2番目", 2, 2, 214.0, "左手"), ("4面の、もとの奥から2番目", 4, 2, 146.0, "右手")),)
FOUR_FIRST = ((("2面の、もとの奥から2番目", 2, 3, 214.0, "左手"), ("4面の、もとの奥から2番目", 4, 2, 146.0, "右手")),)
THREE_AFTER = ((("2面の、もとの手前から2番目", 2, 2, 326.0, "左手"), ("4面の、もとの手前から2番目", 4, 2, 34.0, "右手")),)
ORDERS = {"maru": MARU, "hira": ((1, ONE), (2, TWO), (3, THREE), (4, FOUR)),
          # not the book's, for the comparing (`wound.py`): 平唐組 with 4 before 3; with the other hand's thread on top in 1 and 2
          "hira-swap": ((1, ONE), (2, TWO), (4, FOUR_FIRST), (3, THREE_AFTER)), "hira-other": ((1, ONE[::-1]), (2, TWO[::-1]), (3, THREE), (4, FOUR))}
# 「糸の配色と配置」, by place, and the colours of figure 6 (the end of a dan), read off the book
COLOURS = {"maru": {"a": "105 105 120 120".split() * 4, "b": "105 158 158 105".split() * 4},
           "hira": {"a": ["105"] * 8 + ["120", "132", "132", "158"] + ["105"] * 4, "b": ["105"] * 4 + "158 158 105 105".split() + ["158"] * 4 + "105 105 158 158".split()}}
AFTER_A_DAN = {"maru": "105 105 120 120".split() * 4, "hira": ["105"] * 4 + ["132", "105", "105", "105"] + ["105", "120", "158", "105"] + ["105", "105", "105", "132"]}       # both of `a`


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
    """The threads put back to the sixteen places in the order they stand (figure 5): none leaves its side."""
    out = {}
    for side, first in ((1, 0), (4, 4), (3, 8), (2, 12)):
        for k in range(4):
            out[_on(state, side, k)] = PLACE[first + k]
    if len(out) != YARNS:
        raise ValueError("not four on a side at the end of a dan")
    return out


def work(order: str = ORDER, dans: int = 1) -> tuple[list[Move], list[dict[int, float]]]:
    """(the moves; thread -> where it stands before the first step and after every one, the sixteen places again after each dan)."""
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


def goes(order: str = ORDER, dans: int = 1) -> np.ndarray:
    """(16,): thread y (number - 1) is at place goes[y] (number - 1) when the dans are done. `free.Shape.src`."""
    end = work(order, dans)[1][-1]
    return np.array([PLACE.index(end[y]) for y in range(YARNS)])


def home(order: str = ORDER) -> int:
    d = 1
    while not np.array_equal(goes(order, d), np.arange(YARNS)):
        d += 1
    return d


def loops(order: str = ORDER) -> list[list[int]]:
    g, seen, out = goes(order), set(), []
    for y in range(YARNS):
        if y not in seen:
            c = [y]
            while g[c[-1]] != y:
                c.append(int(g[c[-1]]))
            seen |= set(c)
            out.append(c)
    return out


def colours_after(order: str, before: list[str], dans: int) -> list[str]:
    out = [""] * YARNS
    for y, p in enumerate(goes(order, dans)):
        out[int(p)] = before[y]
    return out


def colours_back(order: str, which: str) -> int:
    c = COLOURS[order][which]
    return next(d for d in range(1, 17) if colours_after(order, c, d) == c)


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = 2.8, 0.65, 4.2           # D: where threads rest (sixteen touching in a ring: 2.56); where carried ones pass, inside; the same, outside (Task 129's)


def stands(state: dict[int, float]) -> np.ndarray:
    """(16,) deg, anticlockwise from the east: the threads of a state evenly round in their order, turned as a whole to lie nearest where they stand."""
    ring = sorted(state, key=lambda y: state[y])
    even = 90.0 - 360.0 / YARNS * np.arange(YARNS)
    off = np.array([90.0 - state[y] for y in ring]) - even
    even = even + math.degrees(np.angle(np.exp(1j * np.radians(off)).sum()))
    out = np.empty(YARNS)
    for y, a in zip(ring, even):
        out[y] = a
    return out


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 30, order: str = ORDER) -> fr.Shape:
    """The sixteen threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown (`tubes.py`).
    `turned`: the cord's own turn put in, deg a dan."""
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
    length = lam * dans
    a = np.radians(np.array(ang)) + np.radians(turned * dans) * share[:, None]
    return fr.from_chains([np.column_stack([share * length, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(order, dans), math.radians(turned * dans), length)


def quarter_turned(order: str) -> bool:
    """The stand turned a quarter gives the same dan (the figures 1 and 2, whose threads pass over none of each other's, taken as one step, and 3 and 4 as one)."""
    said = lambda ms, by: {((m.yarn + by) % YARNS, round(m.way, 6), tuple((q + by) % YARNS for q in m.passed)) for m in ms}  # noqa: E731
    ms = work(order)[0]
    return all(said([m for m in ms if m.figure in two], 4) == said([m for m in ms if m.figure in two], 0) for two in ((1, 2), (3, 4)))


def main() -> None:
    for order in ("maru", "hira"):
        moves, states = work(order)
        print(f"\n**{TITLE[order]}（レシピ本 p.{PAGES[order]}）**\n\n| 手 | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|")
        for m in moves:
            print(f"| {m.figure} | {m.yarn + 1}（{m.said}、{m.hand}） | {'時計回り' if m.way > 0 else '反時計回り'} {abs(m.way):.0f}° | {'・'.join(str(q + 1) for q in m.passed) or '無し'} |")
        g = goes(order)
        print("\n1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
        print("回り方: " + "、".join("→".join(str(v + 1) for v in c) for c in loops(order)) + f"。全部の糸が自分の場所に戻る: {home(order)} 段")
        print(f"1 段に運ばれる糸: {sorted(m.yarn + 1 for m in moves)}（{len({m.yarn for m in moves})} 本）")
        print(f"図 6（1 段の終わり）の a の色と同じ: {colours_after(order, COLOURS[order]['a'], 1) == AFTER_A_DAN[order]}。色が戻る: a {colours_back(order, 'a')} 段、b {colours_back(order, 'b')} 段")
        print(f"台を 90° 回しても同じ手（1・2 と 3・4 をそれぞれ一緒に見て）: {quarter_turned(order)}")
        i, j = np.triu_indices(YARNS, 1)
        w0, off = so.linked(first_shape(1.0, home(order), order=order))
        vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
        print(f"{home(order)} 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.1f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
        a = first_shape(2.0, order=order)
        print(f"上を外側に通した形と巻き方の違う組: {so.twist(first_shape(2.0, reading='outside', order=order), a)[1]} / {len(i)}")
        gg = np.concatenate([a.chain(y) for y in range(YARNS)])
        print(f"初めの形（λ 2 D）: 軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
