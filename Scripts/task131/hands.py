"""Task 131: 内記組, sixteen threads in eight pairs, worked figure by figure from the recipe book's p.68-69 (丸台) and the textbook's p.102-103 (disk), and the first shapes of the threads.

    .build/task075/venv/bin/python Scripts/task131/hands.py      # the moves of both books, what passes over what, the permutation, the mirror

**The stand.** Eight pairs 45 deg apart, the first at the top of the figure. **A thread's number is the place it begins at**, 1 .. 16 clockwise from the left one of the top pair, as in the app:
the textbook's slits 1, 2, 5, 6, ..., 29, 30. Arrays are by number - 1.

**A dan**: every pair's anticlockwise thread goes clockwise over its partner to the anticlockwise side of the next pair; then every pair's clockwise thread goes anticlockwise over its (new)
partner to the clockwise side of the pair before. The recipe book does it in 4 + 4 figures of two threads over against each other, the textbook in 9 + 9 of one (the first thread of each round
waits in an empty slit until its place is free). **Every thread is carried once a dan and passes over one thread and under one.** The slits do not drift, so the section has no turn of its own.

**Over and under.** Over on the disk is inside in the cord (Task 084).

**The first shapes**: `round`, a ring; `flat`, the ring pressed lightly from two sides to an ellipse of the same length round, its long axis through the places (`flat`) or between them
(`flatb`). Where the ring is pressed no thread is moved past another: it is the same braid (`wound.py`). `ring` is the round ring with the eight threads of a round carried all at once, so that
it is the same after an eighth of a turn: a solve keeps that as long as nothing disturbs it, and tells whether there is a hollow tube at all (the books' figures, one after another, are not even).
**Full size from the first** (`full()`): the same rings but wide enough that threads of D do not touch, so that nothing is grown and the pull alone draws the tube in, as on the stand; the
eight of a round are carried at once.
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
YARNS, PAIRS = 16, 8
ORDER = "recipe"                        # the hands that are solved (the two books' are one braid): Task 125's modules ask for this name

# The recipe book's eight figures as its arrows are drawn: (the place its thread began this round at, clockwise +1). Two threads a figure, right hand first in 1-3, left first in 4-7 as printed.
RECIPE = (((1, 1), (9, 1)), ((3, 1), (11, 1)), ((5, 1), (13, 1)), ((15, 1), (7, 1)), ((2, -1), (10, -1)), ((16, -1), (8, -1)), ((14, -1), (6, -1)), ((4, -1), (12, -1)))
# The textbook's, slit -> slit, as printed.
BOOK = ((1, 4), (29, 1), (25, 29), (21, 25), (17, 21), (13, 17), (9, 13), (5, 9), (4, 5), (2, 31), (6, 2), (10, 6), (14, 10), (18, 14), (22, 18), (26, 22), (30, 26), (31, 30))
BEGIN = tuple(4 * p + k for p in range(PAIRS) for k in (1, 2))           # the textbook's slits of places 1 .. 16

RECIPE_COLOURS = {y: {2: "赤", 10: "赤", 6: "白", 14: "白"}.get(y, "紺") for y in range(YARNS)}          # 「糸の配色と配置」: 144 at places 3 and 11, 169 at 7 and 15, 155 the rest
FIGURE = {y: "白" if y // 2 % 2 == 0 else "桃" for y in range(YARNS)}                                    # p.102's 組みはじめ: the pairs by turns (drawn grey and pink; the heading's cord is white and pink)
HOUNDSTOOTH = {y: "青" if y // 4 % 2 == 0 else "黄" for y in range(YARNS)}                               # p.103, 千鳥格子: four by four
CHECK = {y: {0: "朱", 8: "朱", 4: "緑", 12: "緑"}.get(y, "生成り") for y in range(YARNS)}                 # p.103, チェック: 1・17 and 9・25, the rest one colour


@dataclass(frozen=True)
class Move:
    dan: int
    step: int                           # a figure: its threads are carried at once
    yarn: int
    way: int                            # clockwise +1
    frm: int                            # pairs, 0-7
    to: int
    passed: tuple[int, ...]             # the threads it goes over


State = tuple[tuple[int, ...], ...]     # each pair's threads clockwise


def _carried(state: list[list[int]], y: int, way: int) -> tuple[int, int, tuple[int, ...]]:
    p = next(k for k, ring in enumerate(state) if y in ring)
    i = state[p].index(y)
    over = tuple(state[p][i + 1:]) if way > 0 else tuple(reversed(state[p][:i]))
    state[p].remove(y)
    q = (p + way) % PAIRS
    state[q].insert(0 if way > 0 else len(state[q]), y)
    return p, q, over


def work(order: str = ORDER, dans: int = 1) -> tuple[list[Move], list[State]]:
    """(the moves; the stand before the first figure and after every one)."""
    state = [[2 * p, 2 * p + 1] for p in range(PAIRS)]
    moves, states, step = [], [tuple(map(tuple, state))], 0
    for d in range(dans):
        if order == "recipe":
            for half in (RECIPE[:4], RECIPE[4:]):
                at = {2 * p + 1 + k: y for p, ring in enumerate(state) for k, y in enumerate(ring)}
                for both in half:
                    for place, way in both:
                        y = at[place]
                        moves.append(Move(d, step, y, way, *_carried(state, y, way)))
                    states.append(tuple(map(tuple, state)))
                    step += 1
        else:
            slit = {BEGIN[2 * p + k]: y for p, ring in enumerate(state) for k, y in enumerate(ring)}
            for a, b in BOOK:
                if b in slit:
                    raise ValueError(f"slit {b} is taken")
                y = slit.pop(a)
                way = 1 if (b - a) % 32 < 16 else -1
                over = tuple(slit[n] for n in ((a + way * k - 1) % 32 + 1 for k in range(1, (way * (b - a)) % 32)) if n in slit)
                slit[b] = y
                if abs(b - a) == 1:                                     # the thread that waited steps into its place: it passes nothing
                    if over:
                        raise ValueError("a step past a thread")
                    continue
                moves.append(Move(d, step, y, way, *_carried(state, y, way)))
                if moves[-1].passed != over:
                    raise ValueError(f"{a} -> {b} passes {over}, not {moves[-1].passed}")
                states.append(tuple(map(tuple, state)))
                step += 1
            if {n: y for n, y in slit.items()} != {BEGIN[2 * p + k]: y for p, ring in enumerate(state) for k, y in enumerate(ring)}:
                raise ValueError("the slits do not end as the pairs do")
        if any(len(r) != 2 for r in state):
            raise ValueError("a dan does not end in pairs")
    return moves, states


def goes(order: str = ORDER, dans: int = 1) -> np.ndarray:
    """(16,): thread y (number - 1) is at place goes[y] (number - 1) when so many dans are done. `free.Shape.src`."""
    out = np.empty(YARNS, dtype=int)
    for p, ring in enumerate(work(order, dans)[1][-1]):
        for k, y in enumerate(ring):
            out[y] = 2 * p + k
    return out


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


# ------------------------------------------------------------------------------------ the first shapes

OUT, IN, FAR = 3.0, 1.8, 4.2            # D: where threads rest (sixteen touching in a ring: 2.56); where carried ones pass, inside; the same, outside
SHAPES = ("round", "flat", "flatb", "ring", "press", "pressb")
SHAPE = "round"                         # `base.use_shape` sets it
PRESSED = 1.75                          # D: half the pressed ring's thickness, by the resting threads' middles: carried threads of the two faces still pass clear of each other


TOGETHER = False                       # the eight threads of a round carried at once


def full() -> None:
    """Rings that threads of D have room in."""
    global OUT, IN, FAR, PRESSED, TOGETHER
    OUT, IN, FAR, PRESSED, TOGETHER = 4.4, 3.1, 5.7, 3.0, True


def place_angle(n: float) -> float:
    """deg, anticlockwise seen from above from the east: place n (1-16) with the sixteen evenly round, pair 1's middle at the top."""
    return 90.0 + 11.25 - 22.5 * (n - 1.0)


def stands(state: State) -> np.ndarray:
    """(16,) deg: the threads evenly round in their order, turned as a whole to lie nearest their pairs."""
    ring = [(y, 90.0 - 45.0 * p - 22.5 * (k - (len(r) - 1) / 2.0)) for p, r in enumerate(state) for k, y in enumerate(r)]
    even = -22.5 * np.arange(YARNS)
    even = even + math.degrees(np.angle(np.exp(1j * np.radians(np.array([a for _, a in ring]) - even)).sum()))
    out = np.empty(YARNS)
    for (y, _), a in zip(ring, even):
        out[y] = a
    return out


def _ellipse() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(the share of the way round, the points, the normals inward) of an ellipse `PRESSED` thick (half) and as long round as the ring."""
    t = np.linspace(0.0, 2.0 * np.pi, 7201)

    def round_(a: float) -> np.ndarray:
        return np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(a * np.cos(t)), np.diff(PRESSED * np.sin(t))))])
    lo, hi = OUT, 2.0 * OUT
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if round_(mid)[-1] < 2.0 * np.pi * OUT else (lo, mid)
    s = round_(lo)
    n = np.stack([-PRESSED * np.cos(t), -lo * np.sin(t)], axis=1)
    return s / s[-1], np.stack([lo * np.cos(t), PRESSED * np.sin(t)], axis=1), n / np.linalg.norm(n, axis=1)[:, None]


def _track() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The same of a band pressed until its two faces' carried threads all but touch: two straight faces, joined by half circles."""
    h = OUT - IN + 0.55
    c = 0.5 * math.pi * (OUT - h)
    s = np.linspace(0.0, 2.0 * math.pi * OUT, 7201)                      # from the right end's middle, anticlockwise
    q = 0.5 * math.pi * h
    a = np.interp(s, [0.0, q, q + 2.0 * c, 3.0 * q + 2.0 * c, 3.0 * q + 4.0 * c, 4.0 * q + 4.0 * c], np.array([0.0, 0.5, 0.5, 1.5, 1.5, 2.0]) * math.pi)
    x = np.interp(s, [0.0, q, q + 2.0 * c, 3.0 * q + 2.0 * c, 3.0 * q + 4.0 * c, 4.0 * q + 4.0 * c], [c, c, -c, -c, c, c])
    n = np.stack([np.cos(a), np.sin(a)], axis=1)
    return s / s[-1], np.stack([x, np.zeros_like(x)], axis=1) + h * n, -n


def ring(deg: np.ndarray, r: np.ndarray, shape: str) -> np.ndarray:
    """(..., 2) D: a thread `deg` round and `r` from the middle of the round ring, on the ring of this shape: as far round it, as deep in it."""
    if shape in ("round", "ring"):
        a = np.radians(deg)
        return np.stack([r * np.cos(a), r * np.sin(a)], axis=-1)
    share, at, inward = _track() if shape.startswith("press") else _ellipse()
    long = place_angle(5.0) if shape in ("flat", "press") else place_angle(4.5)     # the long axis's end at the right: a place, or half way between two
    s = ((np.asarray(deg) - long) / 360.0) % 1.0
    read = lambda v: np.stack([np.interp(s, share, v[:, k]) for k in (0, 1)], axis=-1)  # noqa: E731
    return read(at) + (OUT - np.asarray(r))[..., None] * read(inward)


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 24, order: str = ORDER, shape: str | None = None) -> fr.Shape:
    """The sixteen threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid, and which shape the ring has, are read from it: it is laid thin
    and grown (`tubes.py`). `turned`: the cord's own turn put in, deg a dan."""
    moves, states = work(order, dans)
    many = len(RECIPE) // 2 if (shape or SHAPE) == "ring" or TOGETHER else 1        # figures carried at once: they pass over different threads, so their order is nothing to the braid
    states = states[::many]
    nst = len(states) - 1
    ang = [stands(states[0])]
    rad, at = [np.full(YARNS, OUT)], [0.0]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k in range(nst):
        a0 = ang[-1]
        d = (stands(states[k + 1]) - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.step // many == k):
            if d[m.yarn] * m.way >= 0.0:                                # clockwise is a falling angle
                raise ValueError("a carried thread goes the other way")
            dip[m.yarn] = (IN if reading == "inside" or reading == "apart" and m.way > 0 else FAR) - OUT        # "apart": to be told from the braid (`wound.py`)
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
            at.append((k + q) / nst)
    share = np.array(at)
    L = lam * dans
    p = ring(np.array(ang), np.array(rad), shape or SHAPE)              # (when, thread, 2)
    a = np.radians(turned * dans) * share
    c, s = np.cos(a)[:, None], np.sin(a)[:, None]
    y, z = c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1]
    return fr.from_chains([np.column_stack([share * L, y[:, k], z[:, k]]) for k in range(YARNS)], goes(order, dans), math.radians(turned * dans), L)


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    for order, title in (("recipe", "レシピ本 p.68–69（丸台、8手）"), ("book", "教科書 p.102–103（ディスク、9＋9手。仮置きから入る手を除く）")):
        moves, states = work(order)
        print(f"\n**{title}**\n\n| 手 | 動く糸（場所の番号） | 向き | 上を通る糸 | 手のあとの並び（真上の対から時計回り） |\n|---|---|---|---|---|")
        for k in range(len(states) - 1):
            mine = [m for m in moves if m.step == k]
            print(f"| {k + 1} | " + "、".join(name(m.yarn) for m in mine) + f" | {'時計回り' if mine[0].way > 0 else '反時計回り'} | " + " ／ ".join("・".join(name(q) for q in m.passed) for m in mine)
                  + " | " + " ".join("-".join(name(y) for y in r) for r in states[k + 1]) + " |")
        g = goes(order)
        print("\n1 段で行く場所: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)) + f"。輪: {'、'.join('→'.join(name(v) for v in c) for c in loops(order))}。全部の糸が元の場所に戻る: {home(order)} 段")
    same = {o: {(m.yarn, m.way, m.passed) for m in work(o)[0]} for o in ("recipe", "book")}
    print(f"\n2冊で、どの糸がどちら回りにどの糸の上を越えるか: {'同じ' if same['recipe'] == same['book'] else '違う'}（{len(same['recipe'])} 手）")
    over = {y: [m for m in work("recipe", 2)[0] if m.yarn == y] for y in range(YARNS)}
    under = {y: [m for m in work("recipe", 2)[0] if y in m.passed] for y in range(YARNS)}
    print("どの糸も 1 段に、1 本の上を 1 度、1 本の下を 1 度: " + str(all(len(over[y]) == len(under[y]) == 2 and all(len(m.passed) == 1 for m in over[y]) for y in range(YARNS)))
          + "、上と下は交互: " + str(all([w for _, w in sorted([(m.step, 1) for m in over[y]] + [(m.step, -1) for m in under[y]])] in ([1, -1, 1, -1], [-1, 1, -1, 1]) for y in range(YARNS))))
    for title, col in (("レシピ本の配色", RECIPE_COLOURS), ("教科書 p.102", FIGURE), ("p.103 左（千鳥格子）", HOUNDSTOOTH), ("p.103 右（チェック）", CHECK)):
        d = next(d for d in range(1, 17) if all(col[int(goes("recipe", d)[y])] == col[y] for y in range(YARNS)))
        print(f"{title}: 台の上の色が元に戻るのは {d} 段")
    i, j = np.triu_indices(YARNS, 1)
    w0, off = so.linked(first_shape(1.0, 8))
    vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
    print("8 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.0f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
    for s in SHAPES:
        a = first_shape(5.0, shape=s)
        gg = np.concatenate([a.chain(y) for y in range(YARNS)])
        print(f"初めの形 {s}: 糸の芯の広がり {np.ptp(gg[:, 1]):.2f} × {np.ptp(gg[:, 2]):.2f} D、継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}、"
              f"上を外側に通した形と巻き方の違う組 {so.twist(first_shape(5.0, reading='outside', shape=s), a)[1]}、輪のままの形と {so.twist(first_shape(5.0, shape='round'), a)[1]} / {len(i)}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
