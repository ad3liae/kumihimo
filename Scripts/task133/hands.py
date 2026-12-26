"""Task 133: 鎖つなぎ組 and 八つ土筆組, eight threads on the round stand, worked figure by figure from the textbook's p.54-55 and p.56-57, and the first shape of the threads.

    .build/task075/venv/bin/python Scripts/task133/hands.py      # both: the moves, what passes over what, the least repeat, the recipe book's figures, the mirror each has with itself

**Which of the two** a process works is asked by TASK133=kusari (the default) or TASK133=tsukushi in the environment: `ORDER`.

**The stand.** One thread in the middle of each face and one on each border between two faces, 45 deg apart. **A thread's number is the place it begins at**, 1 .. 8 clockwise seen from above from
1面: 1 = 1面, 2 = 4・1面の境, 3 = 4面, 4 = 3・4面の境, 5 = 3面, 6 = 2・3面の境, 7 = 2面, 8 = 1・2面の境 (the app's places on its round stand of eight). Arrays are by number - 1.

**A figure** takes two threads that face each other and has them change places, both at once and both the same way round: half a turn. So after every figure the eight places are filled again, and each
pair keeps its own two places: **one dan is the repeat, with the threads of a pair changed over** (鎖つなぎ組: all four pairs; 八つ土筆組: the diagonal ones, the upright and the flat pair having
gone over twice). The colours of the books' figures are a pair's alike, so they come back every dan.

**Over and under.** A carried thread goes over the three it passes on its side. **Over on the disk is inside in the cord** (Task 084).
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
YARNS = 8
ORDER = os.environ.get("TASK133", "kusari")
PAIRS = {"縦": (1, 5), "横": (7, 3), "左斜め": (8, 4), "右斜め": (6, 2)}                         # the right hand's thread first, as the figures have it
CW, CCW = 1, -1
V, H, L, R = ("縦", CW), ("横", CCW), ("左斜め", CW), ("右斜め", CCW)
BOOK = {"kusari": (V, H, L, R),                                                                 # p.54-55, [1] .. [4]; the recipe book's p.46 has the same four
        "tsukushi": (V, H, V, H, L, R)}                                                         # p.56-57, [1] .. [6]
TITLE = {"kusari": "鎖つなぎ組", "tsukushi": "八つ土筆組", "yotsu": "丸四つ組"}
PAGES = {"kusari": (54, 55), "tsukushi": (56, 57)}
PINK = {"kusari": "縦", "tsukushi": "右斜め"}                                                   # the pair that is pink in the 組みはじめ figure; the other six are teal
WAY_OF = {y - 1: way for way, two in PAIRS.items() for y in two}                                # thread (number - 1) -> its pair's name


@dataclass(frozen=True)
class Move:
    dan: int
    step: int                           # a figure: its two threads are carried at once
    yarn: int
    frm: int
    to: int
    way: int                            # +1 clockwise
    passed: tuple[int, ...]             # the threads it goes over, in order


def work(order: str = ORDER, dans: int = 1) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; who is at which place before the first figure and after every one)."""
    at = {p: p - 1 for p in range(1, YARNS + 1)}
    moves, states, k = [], [dict(at)], 0
    for d in range(dans):
        for pair, way in BOOK[order]:
            a, b = PAIRS[pair]
            for frm, to in ((a, b), (b, a)):
                over = tuple(at[(frm - 1 + way * q) % YARNS + 1] for q in range(1, YARNS // 2))
                moves.append(Move(d, k, at[frm], frm, to, way, over))
            at[a], at[b] = at[b], at[a]
            k += 1
            states.append(dict(at))
    return moves, states


def goes(order: str = ORDER, dans: int = 1) -> np.ndarray:
    """(8,): thread y (number - 1) is at place goes[y] (number - 1) when so many dans are done. `free.Shape.src`."""
    out = np.empty(YARNS, dtype=int)
    for p, y in work(order, dans)[1][-1].items():
        out[y] = p - 1
    return out


def home(order: str = ORDER) -> int:
    d = 1
    while not np.array_equal(goes(order, d), np.arange(YARNS)):
        d += 1
    return d


def figures_colours(order: str = ORDER) -> tuple[str, ...]:
    return tuple("桃" if WAY_OF[y] == PINK[order] else "青緑" for y in range(YARNS))


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = 1.8, 0.62, 3.2           # D: where threads rest (eight touching in a ring: 1.31); where carried ones pass, inside; the same, outside


def place_angle(p: float) -> float:
    """deg, anticlockwise seen from above from the east."""
    return 90.0 - 45.0 * (p - 1)


def first_shape(lam: float, dans: int = 1, turned: float = 0.0, reading: str = "inside", fine: int = 30, order: str = ORDER) -> fr.Shape:
    """The eight threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown (`tubes.py`).
    `turned`: the cord's own turn put in, deg a dan."""
    moves, states = work(order, dans)
    nst = len(states) - 1
    start = np.array([place_angle(y + 1) for y in range(YARNS)])
    ang, rad, at = [start], [np.full(YARNS, OUT)], [0.0]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k in range(nst):
        a0, d, dip = ang[-1], np.zeros(YARNS), np.zeros(YARNS)
        for m in (m for m in moves if m.step == k):
            d[m.yarn] = -180.0 * m.way                                  # clockwise is a falling angle
            dip[m.yarn] = (IN if reading == "inside" else FAR) - OUT
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
            at.append((k + q) / nst)
    share, r = np.array(at), np.array(rad)
    length = lam * dans
    a = np.radians(np.array(ang)) + np.radians(turned * dans) * share[:, None]
    return fr.from_chains([np.column_stack([share * length, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(order, dans), math.radians(turned * dans), length)


def in_itself(p: np.ndarray, length: float) -> np.ndarray:
    """The mirror each of the two braids has with itself: the cord turned end for end in a mirror square to its axis, a quarter turn round, and half a dan along (`main` shows it on the hands).
    Because of it neither way round is before the other, and a section need not turn."""
    return np.stack([length - p[..., 0], -p[..., 2], p[..., 1]], axis=-1)


def its_own_mirror(order: str) -> int | None:
    """How many figures on the dan read backwards, every way round reversed twice (the mirror, and backwards) and every pair a quarter turn on, is the dan again; None if it never is.
    Read backwards in a mirror square to the axis, a pair that went clockwise goes anticlockwise."""
    names = list(PAIRS)
    quarter = {"縦": "横", "横": "縦", "左斜め": "右斜め", "右斜め": "左斜め"}
    assert set(quarter) == set(names)
    back = [(quarter[p], -w) for p, w in reversed(BOOK[order])]
    n = len(back)
    return next((k for k in range(n) if [back[(i + k) % n] for i in range(n)] == list(BOOK[order])), None)


def main() -> None:
    for order in BOOK:
        moves, states = work(order)
        print(f"\n**{TITLE[order]}（教科書 p.{PAGES[order][0]}–{PAGES[order][1]}）**\n\n| 手 | 組 | 動く糸（場所） | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
        for k, (pair, way) in enumerate(BOOK[order]):
            mine = [m for m in moves if m.step == k]
            print(f"| {k + 1} | {pair} | " + "、".join(f"{m.yarn + 1}（{m.frm}→{m.to}）" for m in mine) + f" | {'時計回り' if way > 0 else '反時計回り'} | "
                  + " ／ ".join("・".join(str(q + 1) for q in m.passed) for m in mine) + " |")
        g = goes(order)
        print("\n1 段で行く場所: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)) + f"。全部の糸が自分の場所に戻る: {home(order)} 段。1 段に運ぶ回数 {len(moves)} 本ぶん（"
              + "、".join(f"{p} {sum(m.yarn + 1 in two for m in moves) // 2} 回" for p, two in PAIRS.items()) + "）")
        c = figures_colours(order)
        print(f"組みはじめの図の色は 1 段で元と同じ: {all(c[int(g[y])] == c[y] for y in range(YARNS))}（桃は{PINK[order]}）")
        print(f"軸に垂直な鏡に映して 90° 回すと、{its_own_mirror(order)} 手ずらした同じ組みになる（None なら、ならない）")
        a = first_shape(2.0, order=order)
        i, j = np.triu_indices(YARNS, 1)
        w0, off = so.linked(first_shape(1.0, 2, order=order))
        vals, many = np.unique(np.round(w0[i, j], 3), return_counts=True)
        print("2 段で 2 本の糸が回り合う数: " + "、".join(f"{v:+.1f} 回が {n} 組" for v, n in zip(vals, many)) + f"（/ {len(i)}。整数から {off:.0e}）")
        print(f"上を外側に通した形と巻き方の違う組: {so.twist(first_shape(2.0, reading='outside', order=order), a)[1]} / {len(i)}")
        gg = np.concatenate([a.chain(y) for y in range(YARNS)])
        print(f"初めの形（λ 2 D）: 軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D、継ぎ目の離れ {max(float(np.linalg.norm(a.chain(y)[-1] - a.ends()[y])) for y in range(YARNS)):.1e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
