"""Task 103: 十六金剛ねじり組 on the round stand, worked thread by thread from the recipe book's figures, and 十六金剛組 Z beside it.

    .build/task075/venv/bin/python Scripts/task103/nejiri.py      # the hands, what passes over what, the permutation, against 十六金剛組 Z, the checks

**The stand.** Eight pairs, `PAIRS`, 45 deg apart. **A thread's number is the place it is at when the braid begins**, clockwise seen from above from the north pair's
left: 1 = 北 左, 2 = 北 右, 3 = 北東 上, ... 16 = 北西 上. Arrays are by number - 1. (Which numbers the app takes is the next instructions' to decide.)

**The hands** (`NEJIRI`, p.65, figures 1-4; `KONGO_Z`, p.63) are read off the pictures, the book has no words for them. Every hand is the same thing: of two pairs
the thread at the clockwise end is taken up, and the two change pairs, each laid down at the other pair's anticlockwise end. The two arrows never lie on each other:
the two threads pass each other **clockwise** in every figure. Between neighbours on one side (hands 2 and 4) their ways cross, and the figure after has one of
them on top: the one whose arrow lies nearer the middle (`Hand.upper`).

**Over on the stand is inside in the cord** (Task 084): the carried threads pass inside all that lie still, the upper one of the two inside the other.

**The textbook has the same braid under another name**: p.88 「Z-凹凸ねじり16本組」, on the disk of 32 notches (`DISK`, written down from its figures by itself; p.89, the S,
is its mirror). `on_disk` works it and `main` compares: the same exchanges in the same order, over the same threads.

**The colours** (p.65 「糸の配色と配置」): 132 pink north and south, 172 yellow (the photo's gold) east and west, 158 blue on the four diagonals. The threads of
「横方向」 are the yellow ones, `ACROSS`: the only ones that are pulled by w (`pulled.py`).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task099"))
import zero as sv  # noqa: E402   (Tasks 095-099: the solver, the laying of the bundles)

fa, fr, rv = sv.fa, sv.fr, sv.rv

YARNS = 16
PAIRS = ("北", "北東", "東", "南東", "南", "南西", "西", "北西")               # clockwise
CENTRE = tuple(90.0 - 45.0 * k for k in range(8))                       # deg from the east, anticlockwise from above
PLACES = ("北 左", "北 右", "北東 上", "北東 下", "東 上", "東 下", "南東 上", "南東 下", "南 右", "南 左", "南西 下", "南西 上", "西 下", "西 上", "北西 下", "北西 上")
COLOUR = tuple("桃" if p in (0, 4) else "黄" if p in (2, 6) else "水色" for p in range(8) for _ in range(2))
ACROSS = np.array([c == "黄" for c in COLOUR])
GROUPS = {"横（黄）": ACROSS, "縦（桃）": np.array([c == "桃" for c in COLOUR]), "斜め（水色）": np.array([c == "水色" for c in COLOUR])}


@dataclass(frozen=True)
class Hand:
    right: tuple[str, str]              # the right hand's thread: from the clockwise end of this pair, to the anticlockwise end of that
    left: tuple[str, str]
    upper: str                          # 右 / 左: the one on top where their ways cross; "" where they do not


NEJIRI = (Hand(("西", "東"), ("東", "西"), ""), Hand(("北東", "南東"), ("南東", "北東"), "左"),
          Hand(("北", "南"), ("南", "北"), ""), Hand(("北西", "南西"), ("南西", "北西"), "右"))
KONGO_Z = (Hand(("北", "南"), ("南", "北"), ""), Hand(("北東", "南西"), ("南西", "北東"), ""),
           Hand(("西", "東"), ("東", "西"), ""), Hand(("北西", "南東"), ("南東", "北西"), ""))
# figure 5 of p.65, every pair's two from its anticlockwise end: the colours are all the pairs began with, and which of the two lies over the hole is the one just laid
AFTER_A_CYCLE = {p: (COLOUR[2 * k], COLOUR[2 * k]) for k, p in enumerate(PAIRS)}

# The textbook's p.88: the notches the threads begin in, clockwise (32 at the top's left, 1 the next), and the moves of the four figures
DISK_BEGIN = (32, 1, 5, 6, 8, 9, 11, 12, 16, 17, 21, 22, 24, 25, 27, 28)
DISK = (((1, 15), (17, 31)), ((12, 20), (22, 10)), ((9, 23), (25, 7)), ((6, 26), (28, 4)))
DISK_END = (31, 32, 4, 5, 7, 8, 10, 11, 15, 16, 20, 21, 23, 24, 26, 27)       # 「1段目終了」


@dataclass(frozen=True)
class Move:
    hand: int                           # 0 .. 3
    who: str                            # 右手 / 左手
    yarn: int                           # number - 1
    frm: int                            # pairs
    to: int
    turn: int                           # the way round it is carried, +1 anticlockwise
    inner: bool                         # passes inside the other hand's too
    passed: tuple[int, ...]             # the threads it goes over, in order, the other hand's among them where their ways cross


def work(hands=NEJIRI, cycles: int = 1) -> tuple[list[Move], list[list[list[int]]]]:
    """(the moves; the pairs, each from its anticlockwise end, before the first hand and after every hand)."""
    pairs = [[2 * k, 2 * k + 1] for k in range(8)]
    moves, states = [], [[list(p) for p in pairs]]
    for c in range(cycles):
        for h, hand in enumerate(hands):
            ways = [(("右手", *hand.right), hand.upper == "右"), (("左手", *hand.left), hand.upper == "左")]
            ends = [(who, PAIRS.index(a), PAIRS.index(b), inner) for (who, a, b), inner in ways]
            picked = [pairs[a][-1] for _, a, _, _ in ends]
            apart = (ends[0][2] - ends[0][1]) % 8                       # the pairs' distance clockwise: 4 opposite
            for (who, a, b, inner), y, other in zip(ends, picked, picked[::-1]):
                # clockwise past each other: opposite pairs both go clockwise; of neighbours on a side the outer one the short way, the inner one back the same side
                turn = -1 if apart == 4 else (-1 if (b - a) % 8 < 4 else +1)
                ring = [q for p in pairs for q in p]
                i, out = ring.index(y), []
                for k in range(1, YARNS):
                    q = ring[(i - turn * k) % YARNS]
                    if turn < 0 and q == pairs[b][0] or turn > 0 and q == pairs[(b - 1) % 8][-1]:
                        break                                           # clockwise it stops before the pair's first; anticlockwise it passes the whole pair
                    out.append(q)
                if apart != 4 and not inner:
                    out = [q for q in out if q != other]                # it is passed over, it does not pass over
                moves.append(Move(4 * c + h, who, y, a, b, turn, inner, tuple(out)))
            for (_, a, _, _), y in zip(ends, picked):
                pairs[a].remove(y)
            for (_, _, b, _), y in zip(ends, picked):
                pairs[b].insert(0, y)
            states.append([list(p) for p in pairs])
    return moves, states


def goes(hands=NEJIRI) -> np.ndarray:
    """(16,): the thread at place p when a cycle begins is at place goes[p] when it ends (both number - 1). `free.Shape.src`."""
    after = [q for p in work(hands)[1][-1] for q in p]
    out = np.empty(YARNS, dtype=int)
    out[after] = np.arange(YARNS)
    return out


def on_disk() -> tuple[list[tuple[int, int, int, frozenset[int]]], bool]:
    """(hand, thread, way round, the threads it goes over) of every move of p.88, the threads numbered as here with the disk's first pair, 32 and 1, in the west; whether
    the notches after it are the book's. One thread at a time, the shorter way round, over every thread whose notch it passes."""
    at = {n: (12 + k) % YARNS for k, n in enumerate(DISK_BEGIN)}
    out = []
    for h, hand in enumerate(DISK):
        for a, b in hand:
            turn = -1 if (b - a) % 32 < 16 else +1                      # the notches are numbered clockwise
            y = at.pop(a)
            over = []
            n = a
            while n != b:
                if n in at:
                    over.append(at[n])
                n = (n - turn - 1) % 32 + 1
            out.append((h, y, turn, frozenset(over)))
            at[b] = y
    return out, tuple(sorted(at)) == tuple(sorted(DISK_END))


def loops(g: np.ndarray) -> list[list[int]]:
    seen, out = set(), []
    for p in range(len(g)):
        loop = []
        while p not in seen:
            seen.add(p)
            loop.append(p)
            p = int(g[p])
        if loop:
            out.append(loop)
    return out


IN_PAIR = 15.0                          # deg between the two of a pair; every pair ends a cycle this much further round, anticlockwise: the section's first turn
OUT, IN, BETWEEN = 2.75, 0.60, 1.60     # D: the radius the threads lie at; carried ones pass at; the outer one of two whose ways cross


def first_shape(lam: float, fine: int = 60) -> fr.Shape:
    """One cycle of the sixteen threads' middles straight from the hands, D: every hand a quarter of it, all that lies still at OUT. Only the braid is read from it: it
    is laid thin and grown (`tubes.py`)."""
    moves, states = work()
    ang = np.empty(YARNS)
    for k in range(8):
        ang[2 * k], ang[2 * k + 1] = CENTRE[k] + IN_PAIR / 2, CENTRE[k] - IN_PAIR / 2
    angs, rads = [ang], [np.full(YARNS, OUT)]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for h in range(4):
        d, dip = np.zeros(YARNS), np.zeros(YARNS)
        for m in (m for m in moves if m.hand == h):
            crossing = any(q.inner for q in moves if q.hand == h)
            to = CENTRE[m.to] + 1.5 * IN_PAIR                           # beyond the pair's anticlockwise one
            d[m.yarn] = ((to - angs[-1][m.yarn]) * m.turn) % 360.0 * m.turn
            dip[m.yarn] = (BETWEEN if crossing and not m.inner else IN) - OUT
        a0 = angs[-1]
        for e, q in zip(ease, w):
            angs.append(a0 + e * d)
            rads.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
    a, r = np.radians(np.array(angs)), np.array(rads)
    x = np.linspace(0.0, lam, len(a))
    return fr.from_chains([np.column_stack([x, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(), math.radians(IN_PAIR), lam)


def name(y: int) -> str:
    return f"{y + 1}（{PLACES[y].replace(' ', '')}）"


def main() -> None:
    for title, hands in (("十六金剛ねじり組 p.65", NEJIRI), ("十六金剛組Z p.63", KONGO_Z)):
        moves, states = work(hands)
        print(title)
        for m in moves:
            print(f"  手{m.hand + 1} {m.who}: {name(m.yarn)} {COLOUR[m.yarn] if hands is NEJIRI else ''} {PAIRS[m.frm]} → {PAIRS[m.to]}、{'時計' if m.turn < 0 else '反時計'}回り、上を通る糸 {len(m.passed)}: "
                  + " ".join(str(q + 1) for q in m.passed))
        g = goes(hands)
        print("  1 回で行く場所: " + " ".join(f"{p + 1}→{g[p] + 1}" for p in range(YARNS)))
        n, now = 1, g.copy()
        while not np.array_equal(now, np.arange(YARNS)):
            n, now = n + 1, g[now]
        print(f"  全部の糸が元の場所に戻る: {n} 回（場所は台の上で 1 回に糸 1 本ぶん、反時計回りへずれていく）")
        print("  輪: " + " / ".join(" → ".join(str(q + 1) for q in lo) for lo in loops(g)))
    moves, states = work()
    print("図 5 の色の並びと同じ: " + str(all(tuple(COLOUR[q] for q in states[-1][k]) == AFTER_A_CYCLE[p] for k, p in enumerate(PAIRS))))
    half = lambda y: (y + 8) % YARNS  # noqa: E731
    a, b = [m for m in moves if m.hand == 1], [m for m in moves if m.hand == 3]
    print("手 4 は手 2 を半周回したもの: " + str(sorted((half(m.yarn), tuple(half(q) for q in m.passed)) for m in a) == sorted((m.yarn, m.passed) for m in b)))
    disk, ends = on_disk()
    print(f"教科書 p.88「Z-凹凸ねじり16本組」: 1 段のあとの切り込みが図と同じ {ends}、手ごとに動く糸・回る向き・上を通る糸がこの手順と同じ "
          + str(sorted((h, y, t, sorted(o)) for h, y, t, o in disk) == sorted((m.hand, m.yarn, m.turn, sorted(m.passed)) for m in moves)))
    z, n = {(m.frm, m.to): m.yarn for m in work(KONGO_Z)[0]}, {(m.frm, m.to): m.yarn for m in moves}
    print("Z と同じ交換: " + "、".join(f"{PAIRS[i]}→{PAIRS[j]}" for i, j in n if (i, j) in z) + "。ねじりだけ: " + "、".join(f"{PAIRS[i]}→{PAIRS[j]}" for i, j in n if (i, j) not in z)
          + "。Z だけ: " + "、".join(f"{PAIRS[i]}→{PAIRS[j]}" for i, j in z if (i, j) not in n))
    sh = first_shape(5.0)
    prob = fa.Fast(fr.resampled(sh, 0.2, cubic=False).shape, 0.2)
    prob.dia = 0.35
    print(f"初めの形: 太さ 0.35 D で敷いたときの重なり {prob.overlap(prob.start()):.3f} D、区間の回り {math.degrees(sh.psi):+.0f}°")


if __name__ == "__main__":
    main()
