"""Task 125: 唐八つ組 on the disk of 32 slits, worked move by move from the textbook's p.60-61 and the recipe book's p.50, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task125/hands.py      # the moves, what passes over what, the permutation, the colours, the two books against each other, figures 3 and 4 the other way about

**The disk, the numbers** are Task 123's: slits 4, 5, 12, 13, 20, 21, 28, 29 at the 組みはじめ, a thread's number the place it begins at, 1 .. 8. Arrays are by number - 1.

**A dan** (figures 1-7): figures 1-2 cross the two threads of the north and lay them south of the east and the west pair (4 -> 14, then 5 -> 27); 3-4 cross the two of the south and lay
them north of those pairs (20 -> 30, then 21 -> 11); 5 takes the upper thread of each old pair down to the south, 6 the lower one up to the north; 7 slides the four that were crossed
back to the slits of the 組みはじめ. Every thread is carried once. The recipe book's four figures are the same moves two at a time, with no figure 7; which of the two crosses on top is
written in it.

**Three orders of the same dan** (`ORDERS`): `book`, the textbook's; `recipe`, the recipe book's, its (1) before its (2); `swap`, the textbook's with figure 4 before figure 3
(「【3】→【4】の工程は、【4】→【3】と逆にしても構いません」). The first shape is laid from `ORDER`: `book`, or what KARA_ORDER in the environment says.

**Over and under.** A carried thread goes the short way over the hole, over those it passes (Task 112's `work`). **Over on the disk is inside in the cord** (Task 084). Of two that
cross, the one carried first goes over the other as that one lies in its slit; the other, carried after, lies on top of it over the hole. The two sayings are one crossing.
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

# the textbook p.60-61, figures 1-7 (「スリット4の糸をはずし、スリット14に挟みます。」 ... 「【組みはじめ】と同じ番号のスリットに糸を戻します。」)
BOOK = (((4, 14),), ((5, 27),), ((20, 30),), ((21, 11),), ((12, 20), (29, 21)), ((13, 5), (28, 4)), ((11, 12), (14, 13), (30, 29), (27, 28)))
# the recipe book p.50, figures 1-4 on the round stand, on the same disk: 1 「左手の糸が上になる」: (1) the right hand takes the top pair's left to the lower right, (2) the left hand its
# right to the lower left; 2 「右手の糸が上になる」: (1) the left hand the bottom pair's right to the upper left, (2) the right hand its left to the upper right; 3 the upper of the two that
# lie between, on each side, to the south; 4 the lower ones to the north. It lays no thread back: the four that lie apart are the next round's between which nothing is laid.
RECIPE = (((4, 14),), ((5, 27),), ((20, 30),), ((21, 11),), ((29, 21), (12, 20)), ((28, 4), (13, 5)), BOOK[6])
SWAP = (BOOK[0], BOOK[1], BOOK[3], BOOK[2], *BOOK[4:])
ORDERS = {"book": BOOK, "recipe": RECIPE, "swap": SWAP}
ORDER = os.environ.get("KARA_ORDER", "book")
# the 組みはじめ figure (p.60): the north and the south pair salmon, the east and the west violet; 「1段目終了」 (p.61) the other way about, 「糸の色は2段ごとに戻ります」
COLOURS = {4: "サーモン", 5: "サーモン", 12: "紫", 13: "紫", 20: "サーモン", 21: "サーモン", 28: "紫", 29: "紫"}
AFTER_A_DAN = {4: "紫", 5: "紫", 12: "サーモン", 13: "サーモン", 20: "紫", 21: "紫", 28: "サーモン", 29: "サーモン"}
RECIPE_COLOURS = ("131", "129") * 4     # the recipe book p.50 「糸の配色と配置」, slits 4 .. 29: 131 the first of every pair clockwise, 129 the second


def work(order: str = ORDER, dans: int = 1) -> tuple[list[Move], list[dict[int, int]]]:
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
            for y, _, b in up:
                rest[b] = y
            slits = rest
            if len(slits) != YARNS:
                raise ValueError("two threads in one slit")
            states.append(dict(slits))
            k += 1
    return moves, states


def goes(order: str = ORDER, dans: int = 1) -> np.ndarray:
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


def carried(order: str = ORDER) -> dict[int, tuple[int, tuple[int, ...]]]:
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


def first_shape(lam: float, dans: int = 1, order: str = ORDER, turned: float = 0.0, reading: str = "inside", fine: int = 30) -> fr.Shape:
    """The eight threads' middles over `dans` dans straight from the moves, D; lam: the length of a dan (Task 123's `first_shape`). Only the braid is read from it: it is laid thin and
    grown. A state's threads stand evenly round (four lie side by side at the east and the west after figure 4, a slit apart on the disk). `turned`: the cord's own turn, deg a dan."""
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


def renamed(order: tuple, of) -> tuple:
    """The order with every slit n read as of(n), figure by figure."""
    return tuple(tuple((of(a), of(b)) for a, b in step) for step in order)


def main() -> None:
    moves, states = work("book")
    print("教科書 p.60–61（7 手。【5】【6】は 2 本、【7】は 4 本を 1 手で動かす）\n\n| 手 | スリット | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
    for m in moves:
        w = way_of(m)
        print(f"| {m.step + 1} | {m.frm}→{m.to} | {name(m.yarn)} | {'右回り' if w > 0 else '左回り'} {abs(w)} | {'・'.join(name(q) for q in m.passed) or '無し（寄せる）'} |")
    print(f"\n1 段のあとのスリットが組みはじめと同じ: {set(states[-1]) == set(BEGIN)}")
    g = goes("book")
    print("1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)))
    home = next(d for d in range(1, 9) if np.array_equal(goes("book", d), np.arange(YARNS)))
    print(f"全部の糸が自分の場所に戻る: {home} 段")
    ring, seen = [], set()
    for y in range(YARNS):
        if y not in seen:
            c = [y]
            while g[c[-1]] != y:
                c.append(int(g[c[-1]]))
            seen |= set(c)
            ring.append("→".join(str(v + 1) for v in c))
    print("回り方: " + "、".join(ring))
    end = states[-1]
    print(f"「1段目終了」の色の並びが図と同じ: {all(COLOURS[BEGIN[y]] == AFTER_A_DAN[n] for n, y in end.items())}")
    for title, cols in (("教科書の図の配色", tuple(COLOURS[n] for n in BEGIN)), ("レシピ本の配色", RECIPE_COLOURS)):
        back = next(d for d in range(1, 9) if all(cols[y] == cols[BEGIN.index(n)] for n, y in work("book", d)[1][-1].items()))
        print(f"{title}が元に戻る: {back} 段")

    base = carried("book")
    print(f"\nレシピ本 p.50 の 4 手（①を先に、②を後に。【7】だけ教科書のものを足す）: 1 段の置き換えが教科書と同じ {np.array_equal(goes('recipe'), g)}、糸ごとの向きと上を通る糸が同じ {carried('recipe') == base}")
    st = work("recipe")[0]
    for a, b, said in ((0, 1, "図 1「左手の糸が上になる」"), (2, 3, "図 2「右手の糸が上になる」")):
        print(f"  {said}: 後に置く糸 {name(st[b].yarn)}（スリット {st[b].frm} の糸）が穴の上で {name(st[a].yarn)} の上。先に運ぶ {name(st[a].yarn)} はスリットに居る {name(st[b].yarn)} の上を通る: "
              f"{st[b].yarn in st[a].passed}")
    i, j = np.triu_indices(YARNS, 1)
    sh = {o: first_shape(1.0, 4, o) for o in ("book", "recipe", "swap")}
    for o in ("book", "swap"):
        w0, off = so.linked(sh[o])
        print(f"4 段で 2 本の糸が回り合う数（{o}）: {sorted(set(np.round(w0[i, j], 3).tolist()))}（整数から {off:.0e}）")
    print(f"教科書とレシピ本の初めの形で、巻き方の違う糸の組（4 段）: {so.twist(sh['book'], sh['recipe'])[1]} / 28")
    w0, w1 = so.linked(sh["book"])[0], so.linked(sh["swap"])[0]
    d = (w1 - w0)[i, j]
    print(f"【4】を【3】より先にすると: 1 段の置き換えが同じ {np.array_equal(goes('swap'), g)}、巻き方の違う糸の組（4 段） {so.twist(sh['book'], sh['swap'])[1]} / 28: "
          + "、".join(f"{name(int(p))}{name(int(q))} が {v:+.0f} 回" for p, q, v in zip(i, j, np.round(d, 3)) if abs(v) > 0.5))
    cs = carried("swap")
    print("  上を通る糸が違うのは " + "、".join(f"{name(y)}（{'・'.join(name(q) for q in base[y][1])} → {'・'.join(name(q) for q in cs[y][1])}）" for y in range(YARNS) if set(cs[y][1]) != set(base[y][1])))
    for dans in (1, 2):
        a, b = first_shape(2.0, dans), first_shape(2.0, dans, reading="outside")
        print(f"{dans} 段を区間にしたとき、上を外側に通した形と巻き方の違う組: {so.twist(b, a)[1]} / 28")
    half = lambda n: on(n + 16)  # noqa: E731
    east = lambda n: on(9 - n)  # noqa: E731         the mirror through the line between 4 and 5
    north = lambda n: on(25 - n)  # noqa: E731       the mirror through the line between 12 and 13
    half_book = renamed(BOOK, half)
    print("\n台を 180° 回した手順（図 3・4 → 1・2 → 6 → 5 → 7 の順になる）:")
    for title, order in (("教科書を 180° 回したもの", half_book), ("教科書を左右に映したもの", renamed(BOOK, east)), ("教科書を上下に映したもの", renamed(BOOK, north)),
                         ("【4】【3】の順を 180° 回したもの", renamed(SWAP, half)), ("【4】【3】の順を左右に映したもの", renamed(SWAP, east)), ("【4】【3】の順を上下に映したもの", renamed(SWAP, north))):
        ORDERS["_t"] = order
        t = first_shape(1.0, 4, "_t")
        same = {o: so.twist(t, sh[o])[1] for o in ("book", "swap")} if np.array_equal(goes("_t"), g) else None
        print(f"  {title}: " + (f"巻き方の違う組は 教科書と {same['book']}、【4】【3】の順と {same['swap']}（/ 28）" if same else "1 段の置き換えが違う"))
    f = first_shape(2.0)
    gg = np.concatenate([f.chain(y) for y in range(YARNS)])
    print(f"\n初めの形（{ORDER}、λ 2 D）: 区間 {f.L:.2f} D、ねじ {math.degrees(f.psi):+.2f}°、行き先 {(f.src + 1).tolist()}、軸から {np.hypot(gg[:, 1], gg[:, 2]).min():.2f}〜{np.hypot(gg[:, 1], gg[:, 2]).max():.2f} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
