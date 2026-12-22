"""Task 123: 江戸八つ組 on the disk of 32 slits, worked move by move from the textbook's p.64-65 and the recipe book's p.48, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task123/hands.py      # the moves, what passes over what, the permutation, the colours, the three orders and the two books against each other

**The disk.** 32 slits numbered clockwise seen from above, the book's top between 4 and 5 (`TOP`). **A thread's number is the place it begins at**, 1 .. 8, clockwise from the pair 4・5:
slits 4, 5, 12, 13, 20, 21, 28, 29 (the textbook's 組みはじめ, and the places the app gave 江戸八つ組 until Task 098). Arrays are by number - 1.

**A dan** (the textbook's 「1段目」, figures 1-10) carries every thread once: figures 1-4 take the anticlockwise thread of each pair (1, 7, 5, 3) a pair on clockwise, figure 5 slides the
first of them into the slit figure 4 emptied; figures 6-9 take the clockwise ones (2, 4, 6, 8) a pair back, figure 10 the same slide. The slits are the 組みはじめ's again after it (no drift).
So a dan is this repository's cycle, and lambda is its length.

**Three orders of the same dan** (`ORDERS`), to see that the order inside it does not change the braid:
- `book`: the textbook's ten figures, one move each;
- `recipe`: the recipe book's p.48, four figures of two threads (the right hand and the left), read off its pictures alone (`RECIPE`), each carried thread laid beside the pair it joins
  on the side it comes from and slid in after the next figure (the textbook's figures 5 and 10 are such a slide);
- `halves`: the four of a half at once, each straight into the slit it ends in. **The first shape is laid from this one** (in the other two a thread waits a slit beside another).

**Over and under.** A carried thread goes the short way over the hole, over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084).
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
import wide as wd  # noqa: E402   (Tasks 095-105: the solver, contacts with every section the silks reach, the winding counted soundly)

so, fr, fa = wd.so, wd.fr, wd.fa
SLITS, YARNS, TOP = 32, 8, 4.5
BEGIN = (4, 5, 12, 13, 20, 21, 28, 29)                                  # number - 1 -> slit
# the textbook p.64-65, figures 1-10 (「スリット4の糸をスリット11に。」 ...)
BOOK = ((4, 11), (28, 4), (20, 28), (12, 20), (11, 12), (5, 30), (13, 5), (21, 13), (29, 21), (30, 29))
# the recipe book p.48, figures 1-4 on the round stand, written on the same disk: 1 右手 the top pair's left to the east, 左手 the bottom pair's right to the west (clockwise);
# 2 右手 the east thread that was there before to the south, 左手 the west one to the north (clockwise; figure 2 draws the line from the inner of the two that lie there, the one just come
# lying outside it); 3 左手 the bottom pair's left to the east, 右手 the top pair's right to the west (anticlockwise); 4 右手 the east one that was there to the north, 左手 the west one to
# the south (anticlockwise). Laid beside the pair it joins on the side it comes from, slid in once the next figure has emptied the slit.
RECIPE = (((4, 11), (20, 27)), ((12, 20), (28, 4)), ((11, 12), (27, 28)),
          ((21, 14), (5, 30)), ((13, 5), (29, 21)), ((14, 13), (30, 29)))
HALVES = (((4, 12), (28, 4), (20, 28), (12, 20)), ((5, 29), (13, 5), (21, 13), (29, 21)))
ORDERS = {"book": tuple((m,) for m in BOOK), "recipe": RECIPE, "halves": HALVES}
# the 組みはじめ figure (p.64): a line through the middle is two opposite threads
COLOURS = {4: "マゼンタ", 20: "マゼンタ", 5: "生成り", 21: "生成り", 12: "シアン", 28: "シアン", 13: "黄緑", 29: "黄緑"}
# 「1段目終了」 (p.65), slit by slit as the figure draws them
AFTER_A_DAN = {4: "シアン", 5: "黄緑", 12: "マゼンタ", 13: "生成り", 20: "シアン", 21: "黄緑", 28: "マゼンタ", 29: "生成り"}
# the recipe book p.48 「糸の配色と配置」: 131 on the left of every pair, 129 on the right
RECIPE_COLOURS = ("131", "129") * 4


@dataclass(frozen=True)
class Move:
    dan: int                            # 0 ..
    step: int                           # moves with the same step are made at once
    yarn: int
    frm: int
    to: int
    passed: tuple[int, ...]             # the threads it goes over, in order


def on(n: int) -> int:
    return (n - 1) % SLITS + 1


def work(order: str = "halves", dans: int = 1) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; who is in which slit before the first step and after every step). Task 112's `work`: the threads of a step are taken up together."""
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states, k = [], [dict(slits)], 0
    for d in range(dans):
        for both in ORDERS[order]:
            up = []
            for a, b in both:
                if a not in slits:
                    raise ValueError(f"{order} step {k}: no thread in {a}")
                up.append((slits[a], a, b))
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


def carried(order: str = "halves") -> dict[int, tuple[int, tuple[int, ...]]]:
    """thread -> (the way it is carried in a dan, +1 clockwise; the threads it passes over), the moves of a thread put together."""
    out: dict[int, tuple[int, tuple[int, ...]]] = {}
    for m in work(order)[0]:
        way = 1 if (m.to - m.frm + SLITS // 2) % SLITS - SLITS // 2 > 0 else -1
        w, passed = out.get(m.yarn, (way, ()))
        out[m.yarn] = (w, passed + m.passed)
    return out


# ------------------------------------------------------------------------------------ the first shape

def slit_angle(n: float) -> float:
    """deg, anticlockwise seen from above from the east: the disk's own."""
    return 90.0 - 360.0 / SLITS * (n - TOP)


def spread(n: float) -> float:
    """deg: the slits put round so that the eight resting ones stand evenly (a pair's two 22.5 deg either side of its middle), the ones between them in proportion."""
    n = (n - BEGIN[0]) % SLITS                                          # 0 at slit 4
    pair, at = divmod(n, 8.0)
    mid = slit_angle(BEGIN[0] + 8.0 * pair + 0.5)
    if at <= 1.0:
        return mid + 22.5 - 45.0 * at
    return mid - 22.5 - 45.0 * (at - 1.0) / 7.0


OUT, IN, FAR = 1.75, 0.60, 2.9          # D: where threads rest; where carried ones pass, inside; the same, outside


def first_shape(lam: float, dans: int = 1, order: str = "halves", turned: float = 0.0, reading: str = "inside", fine: int = 30) -> fr.Shape:
    """The eight threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown (`one.py`).
    Every step takes the same share of the dan. `turned`: the cord's own turn put in, deg a dan (another beginning of the same braid)."""
    moves, states = work(order, dans)
    nst = len(states) - 1
    ang = [np.array([spread(BEGIN[y]) for y in range(YARNS)])]
    rad, at = [np.full(YARNS, OUT)], [0.0]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k in range(nst):
        a0 = ang[-1]
        where = {y: n for n, y in states[k + 1].items()}
        a1 = np.array([spread(where[y]) for y in range(YARNS)])
        d = (a1 - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.step == k):
            s = -1.0 if (m.to - m.frm + SLITS // 2) % SLITS - SLITS // 2 > 0 else 1.0    # a higher slit is clockwise
            d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
            if m.passed:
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


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    moves, states = work("book")
    print("教科書 p.64–65（1 手 1 本、10 手）\n\n| 手 | スリット | 動く糸 | 向き | 上を通る糸 |\n|---|---|---|---|---|")
    for m in moves:
        way = (m.to - m.frm + SLITS // 2) % SLITS - SLITS // 2
        print(f"| {m.step + 1} | {m.frm}→{m.to} | {name(m.yarn)} | {'右回り' if way > 0 else '左回り'} {abs(way)} | {'・'.join(name(q) for q in m.passed) or '無し'} |")
    print(f"\n1 段のあとのスリットが組みはじめと同じ: {set(states[-1]) == set(BEGIN)}")
    g = goes("book")
    print("1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
    print("ずれ（右回りを +、場所で）: " + " ".join(f"{y + 1}:{(g[y] - y + 4) % 8 - 4:+d}" for y in range(YARNS)))
    for d in range(1, 9):
        if np.array_equal(goes("book", d), np.arange(YARNS)):
            print(f"全部の糸が自分の場所に戻る: {d} 段")
            break
    end = work("book")[1][-1]
    print(f"「1段目終了」の色の並びが図と同じ: {all(COLOURS[BEGIN[y]] == AFTER_A_DAN[n] for n, y in end.items())}")
    for d in range(1, 9):
        e = work("book", d)[1][-1]
        if all(COLOURS[BEGIN[y]] == COLOURS[n] for n, y in e.items()):
            print(f"教科書の配色が元に戻る: {d} 段")
            break
    for d in range(1, 9):
        e = work("book", d)[1][-1]
        if all(RECIPE_COLOURS[y] == RECIPE_COLOURS[BEGIN.index(n)] for n, y in e.items()):
            print(f"レシピ本の配色（131 と 129 を交互）が元に戻る: {d} 段（どの場所の色も変わらない）")
            break

    print("\n糸ごとに（1 段の手をまとめて）:")
    base = carried("book")
    for y in range(YARNS):
        w, p = base[y]
        print(f"  {name(y)}: {'右回り' if w > 0 else '左回り'}に 1 対、上を通る糸 {'・'.join(name(q) for q in p)}")
    print("\n3 つの順の比べ:")
    for order in ORDERS:
        print(f"  {order}: 1 段の置き換えが教科書と同じ {np.array_equal(goes(order), goes('book'))}、糸ごとの向きと上を通る糸が同じ {carried(order) == base}")
    i, j = np.triu_indices(YARNS, 1)
    sh = {o: first_shape(1.0, 4, o) for o in ORDERS}
    w0, off = so.linked(sh["halves"])
    print(f"  4 段で 2 本の糸が回り合う数（halves）: {sorted(set(np.round(w0[i, j], 3).tolist()))}（整数から {off:.0e}）")
    for o in ("book", "recipe"):
        print(f"  {o} の初めの形と halves の初めの形で、巻き方の違う糸の組（4 段）: {so.twist(sh[o], sh['halves'])[1]} / 28")
    for dans in (1, 2):
        a, b = first_shape(2.0, dans), first_shape(2.0, dans, reading="outside")
        print(f"  {dans} 段を区間にしたとき、上を外側に通した形と巻き方の違う組: {so.twist(b, a)[1]} / 28")
    t = first_shape(2.0, 1, turned=-30.0)
    print(f"  紐ごと 1 段 −30° ねじっただけの形とは: {so.twist(t, first_shape(2.0))[1]} / 28")
    f = first_shape(2.0)
    gg = np.concatenate([f.chain(y) for y in range(YARNS)])
    print(f"初めの形（halves、λ 2 D）: 区間 {f.L:.2f} D、ねじ {math.degrees(f.psi):+.2f}°、行き先 {(f.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
