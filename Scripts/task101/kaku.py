"""Task 101: 角八つ組 on the round stand, worked thread by thread, from both books.

    .build/task075/venv/bin/python Scripts/task101/kaku.py      # the hands, what passes over what, the dan's permutation, the checks

**The stand.** Four faces as the books number them: 1 north (奥), 2 west (左), 3 south (手前), 4 east (右), two threads on each. **A thread's number is the place it
is at when the braid begins**, clockwise seen from above from 1 面's left: 1 = 1 面 左, 2 = 1 面 右, 3 = 4 面 奥, 4 = 4 面 手前, 5 = 3 面 右, 6 = 3 面 左, 7 = 2 面 手前,
8 = 2 面 奥. Arrays are by number - 1. (The app's eight places run the same way; which numbers the app takes is the next instructions' to decide.)

**The two books are written out separately** (`TEXTBOOK`, `RECIPE`), each as its own page has it, and worked by the same function.

**Over on the stand is inside in the cord** (Task 084), or `outside`, the other reading; here the two turn out to be the same braid turned by a quarter
(`tubes.py same`).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task099"))
import zero as sv  # noqa: E402   (Tasks 095-099: the solver, the laying of the bundles, the turn held)

fa, fr, rv = sv.fa, sv.fr, sv.rv

YARNS = 8
PLACES = ("1面 左", "1面 右", "4面 奥", "4面 手前", "3面 右", "3面 左", "2面 手前", "2面 奥")       # number 1 .. 8
# each face's two sides, clockwise seen from above
SIDES = {1: ("左", "右"), 4: ("奥", "手前"), 3: ("右", "左"), 2: ("手前", "奥")}
ROUND = (1, 4, 3, 2)                                                    # the faces clockwise
CENTRE = {1: 90.0, 4: 0.0, 3: -90.0, 2: 180.0}                          # deg from the east, counter-clockwise from above
CORNER_YARNS = (1, 8, 5, 4)             # the textbook p.59, 特徴: 1面左・2面奥・3面右・4面手前
CW, CCW = -1, +1


@dataclass(frozen=True)
class Take:
    hand: str                           # 右手 / 左手
    face: int
    which: str                          # a side of the face, or 中央 (the middle one of three)
    to: int
    where: str                          # the side it is laid down on
    turn: int                           # the way round it is carried


# the textbook p.58-59, the sentences under the figures 1-4
TEXTBOOK = (
    (Take("右手", 1, "右", 4, "奥", CW), Take("左手", 3, "左", 2, "手前", CW)),
    (Take("左手", 2, "中央", 1, "右", CW), Take("右手", 4, "中央", 3, "左", CW)),
    (Take("左手", 1, "左", 2, "奥", CCW), Take("右手", 3, "右", 4, "手前", CCW)),
    (Take("左手", 2, "中央", 3, "右", CCW), Take("右手", 4, "中央", 1, "左", CCW)),
)
# the recipe book p.49, figures 1-4, read off the pictures alone: which thread the balloon is at, where the arrow's head is, and the next picture. No words.
RECIPE = (
    (Take("右手", 1, "右", 4, "奥", CW), Take("左手", 3, "左", 2, "手前", CW)),
    (Take("左手", 2, "中央", 1, "右", CW), Take("右手", 4, "中央", 3, "左", CW)),
    (Take("左手", 1, "左", 2, "奥", CCW), Take("右手", 3, "右", 4, "手前", CCW)),
    (Take("左手", 2, "中央", 3, "右", CCW), Take("右手", 4, "中央", 1, "左", CCW)),
)
# the threads' colours at the start, number 1 .. 8, as the figures have them
TEXTBOOK_COLOURS = ("橙", "青", "緑", "橙", "橙", "黄", "黄", "橙")
TEXTBOOK_AFTER_A_DAN = ("橙", "黄", "青", "橙", "橙", "緑", "黄", "橙")      # p.59 「1段目終了」
RECIPE_COLOURS = ("サーモン", "桃", "桃", "サーモン", "サーモン", "白", "白", "サーモン")          # p.49 「糸の配色と配置」: 131, 129, 101
RECIPE_AFTER_A_DAN = ("サーモン", "白", "桃", "サーモン", "サーモン", "桃", "白", "サーモン")      # p.49 figure 5


@dataclass(frozen=True)
class Move:
    hand: int                           # 0 .. 3
    take: Take
    yarn: int                           # number - 1
    passed: tuple[int, ...]             # the threads it goes over, in order


def start() -> dict[int, list[int]]:
    """face -> its threads, clockwise."""
    return {f: [2 * k, 2 * k + 1] for k, f in enumerate(ROUND)}


def ring(faces: dict[int, list[int]]) -> list[int]:
    return [y for f in ROUND for y in faces[f]]


def work(hands=TEXTBOOK, dans: int = 1) -> tuple[list[Move], list[dict[int, list[int]]]]:
    """(the moves; the faces before the first hand and after every hand)."""
    faces, moves, states = start(), [], [start()]
    for d in range(dans):
        for h, takes in enumerate(hands):
            picked = []
            for tk in takes:                                            # both hands take up before either lays down
                on = faces[tk.face]
                if tk.which == "中央":
                    if len(on) != 3:
                        raise AssertionError("no middle thread")
                    picked.append(on[1])
                else:
                    picked.append(on[0] if SIDES[tk.face][0] == tk.which else on[-1])
            for tk, y in zip(takes, picked):
                before = ring(faces)
                faces = {f: [q for q in faces[f] if q != y] for f in ROUND}
                faces[tk.to] = [y] + faces[tk.to] if SIDES[tk.to][0] == tk.where else faces[tk.to] + [y]
                after = ring(faces)
                i, j = before.index(y), after.index(y)
                rest = [q for q in before if q != y]
                # between its old place and its new one, the way it is carried: rest[i] stood clockwise of the old place, rest[j] stands clockwise of the new one
                n = len(rest)
                passed = [rest[(i + k) % n] for k in range((j - i) % n)] if tk.turn == CW else [rest[(i - 1 - k) % n] for k in range((i - j) % n)]
                moves.append(Move(4 * d + h, tk, y, tuple(passed)))
            if set(moves[-1].passed + (moves[-1].yarn,)) & set(moves[-2].passed + (moves[-2].yarn,)):
                raise AssertionError("the two hands are in each other's way")
            states.append({f: list(v) for f, v in faces.items()})
        if any(len(v) != 2 for v in faces.values()):
            raise AssertionError("a face does not hold two after the dan")
    return moves, states


def goes(hands=TEXTBOOK) -> np.ndarray:
    """(8,): the thread at place p when a dan begins is at place goes[p] when it ends (both number - 1). `free.Shape.src`."""
    after = ring(work(hands)[1][-1])
    out = np.empty(YARNS, dtype=int)
    out[after] = np.arange(YARNS)
    return out


def period() -> int:
    g, now, n = goes(), goes(), 1
    while not np.array_equal(now, np.arange(YARNS)):
        now, n = g[now], n + 1
    return n


def angles(faces: dict[int, list[int]]) -> np.ndarray:
    """(8,) deg: where the threads lie when a hand is done: two on a face 45 deg apart, three 30, one at its middle."""
    out = np.empty(YARNS)
    for f, on in faces.items():
        gap = {1: 0.0, 2: 45.0, 3: 30.0}[len(on)]
        for k, y in enumerate(on):
            out[y] = CENTRE[f] + gap * ((len(on) - 1) / 2.0 - k)
    return out


OUT, IN, FAR = 1.75, 0.60, 2.9          # D: the radius threads rest at; carried ones pass at, inside; the same, outside


def first_shape(lam: float, reading: str = "inside", fine: int = 60) -> fr.Shape:
    """One dan of the eight threads' middles straight from the hands, D: every hand a quarter of the dan, its carried threads going the way round they are carried at
    radius IN (or FAR), everything else staying at OUT. Only the braid is read from it: it is laid thin and grown (`tubes.py`)."""
    moves, states = work()
    ang, rad = [angles(states[0])], [np.full(YARNS, OUT)]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for h in range(4):
        a0 = ang[-1]
        d = (angles(states[h + 1]) - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.hand == h):
            d[m.yarn] = (d[m.yarn] * m.take.turn) % 360.0 * m.take.turn  # the way it is carried, not the short one
            if m.passed:
                dip[m.yarn] = (IN if reading == "inside" else FAR) - OUT
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
    a, r = np.radians(np.array(ang)), np.array(rad)
    x = np.linspace(0.0, lam, len(a))
    return fr.from_chains([np.column_stack([x, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(), 0.0, lam)


def name(y: int) -> str:
    return f"{y + 1}（{PLACES[y]}）"


def main() -> None:
    for title, hands in (("教科書 p.58–59", TEXTBOOK), ("レシピ本 p.49", RECIPE)):
        moves, states = work(hands)
        print(title)
        for m in moves:
            t = m.take
            print(f"  手{m.hand + 1} {t.hand}: {name(m.yarn)} {t.face}面 {t.which} → {t.to}面 {t.where}、{'時計' if t.turn == CW else '反時計'}回り、上を通る糸 {len(m.passed)}"
                  + ("" if not m.passed else ": " + " ".join(name(q) for q in m.passed)))
        g = goes(hands)
        print("  1段で行く場所: " + " ".join(f"{p + 1}→{g[p] + 1}" for p in range(YARNS)))
        for d in range(1, 9):
            at = ring(work(hands, d)[1][-1])
            if at == list(range(YARNS)):
                print(f"  全部の糸が元の場所に戻る: {d} 段")
                break
    print(f"2 冊の置き換えが同じ: {np.array_equal(goes(TEXTBOOK), goes(RECIPE))}、手ごとの動く糸と上を通る糸も同じ: "
          + str([(m.yarn, m.passed) for m in work(TEXTBOOK)[0]] == [(m.yarn, m.passed) for m in work(RECIPE)[0]]))
    after = ring(work()[1][-1])
    print(f"1段目終了の色が図と同じ: 教科書 {tuple(TEXTBOOK_COLOURS[y] for y in after) == TEXTBOOK_AFTER_A_DAN}、レシピ本 {tuple(RECIPE_COLOURS[y] for y in after) == RECIPE_AFTER_A_DAN}")
    for what, c in (("教科書", TEXTBOOK_COLOURS), ("レシピ本", RECIPE_COLOURS)):
        d = next(d for d in range(1, 9) if [c[y] for y in ring(work(TEXTBOOK, d)[1][-1])] == list(c))
        print(f"{what}の配色が元に戻る: {d} 段")
    g, seen = goes(), set()
    for p in range(YARNS):
        loop = []
        while p not in seen:
            seen.add(p)
            loop.append(p)
            p = int(g[p])
        if loop:
            turns = {m.take.turn for m in work(TEXTBOOK, 4)[0] if m.yarn in loop}
            print("  輪: " + " → ".join(name(q) for q in loop) + f"、運ばれる向き {'・'.join('時計' if t == CW else '反時計' for t in sorted(turns))}回りだけ")
    print(f"「特徴」の 4 本 {CORNER_YARNS} は 1 つの輪: {set(q - 1 for q in CORNER_YARNS) == set(int(v) for v in (0, g[0], g[g[0]], g[g[g[0]]]))}")


if __name__ == "__main__":
    main()
