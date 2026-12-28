"""Task 137: 十六金剛返し組, sixteen threads on the disk of 32 slits: so many dan of S, the hand-over, as many of Z, the hand-over; the textbook's p.46-47 against the recipe book's p.64.

    .build/task075/venv/bin/python Scripts/task137/hands.py      # the moves, what passes over what, the permutation, the figures, half a round in the mirror, the 八つ's way of it

**The disk, the numbers, a dan of S and of Z** are Task 129's (`Scripts/task129/hands.py`, read here as `h129`): slits 1 .. 32 clockwise seen from above, a thread's number the place it
begins at. The slits stand one on after a dan of S and one back after a dan of Z.

**The hand-over** (textbook [6], [12]; recipe [1], [4]): the thread laid last in every pair is lifted over its partner to the partner's far side. Over is inside in the cord (Task 084).

**The two books begin a run with different threads** (`BOOKS`). S goes on anticlockwise from pair to pair and Z clockwise. After the last figure of S (its pair the uppermost):
- the textbook's Z begins with the pair **next on anticlockwise** ([7]: the one S would have taken next, the undermost) and comes back over the uppermost second;
- the recipe book's Z begins with the pair **clockwise** of the uppermost ([3], text and figure).
The turn from Z to S is the mirror of it in both ([1] after [12]; the recipe book's figure [6]. Its text at [6] says 「時計回りで隣」 again, but its figure and p.62 begin with the anticlockwise one).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
_spec = importlib.util.spec_from_file_location("hands129", os.path.join(_SCRIPTS, "task129", "hands.py"))
h129 = importlib.util.module_from_spec(_spec)
sys.modules["hands129"] = h129
_spec.loader.exec_module(h129)
wd, so, fr, fa = h129.wd, h129.so, h129.fr, h129.fa
SLITS, YARNS, TOP, BEGIN = h129.SLITS, h129.YARNS, h129.TOP, h129.BEGIN
on, stands, slit_angle = h129.on, h129.stands, h129.slit_angle

S_DAN = h129.BOOK["S"]                                                                          # p.46 [1] .. [4], the pairs at 1・2, 5・6, ...
Z_DAN = (((7, 21), (23, 5)), ((11, 25), (27, 9)), ((15, 29), (31, 13)), ((19, 1), (3, 17)))     # [7] .. [10], the pairs at 2・3, 6・7, ...
OVER = ((8, 6), (12, 10), (16, 14), (20, 18), (24, 22), (28, 26), (32, 30), (4, 2))             # [6], the pairs at 3・4, 7・8, ...
BACK = ((32, 2), (4, 6), (8, 10), (12, 14), (16, 18), (20, 22), (24, 26), (28, 30))             # [12], the pairs at 32・1, 4・5, ...
BOOKS = {"textbook": (0, 1, 2, 3), "recipe": (2, 3, 0, 1)}                                      # the order Z's figures are made in
SIX = {"S": {3, 4, 7, 8, 11, 12, 15, 16, 19, 20, 23, 24, 27, 28, 31, 32}, "Z": {32, 1, 4, 5, 8, 9, 12, 13, 16, 17, 20, 21, 24, 25, 28, 29}}      # the red slits of [5] and [11]
FIGURE = {y: ("灰緑", "茶", "桃", "水色")[y // 2 % 4] for y in range(YARNS)}                     # the textbook's 組みはじめ
RECIPE_COLOURS = h129.RECIPE_COLOURS                                                            # p.64's 「糸の配色と配置」, the same as p.62's


@dataclass(frozen=True)
class Move:
    kind: str                           # S, Z, o, b
    dan: int                            # 1 .. in its run; 0: a hand-over
    step: int                           # moves of one step are made at once
    yarn: int
    frm: int
    to: int
    way: int                            # slits, clockwise +
    passed: tuple[int, ...]             # the threads it goes over, in order


def word(dans: int) -> str:
    return "S" * dans + "o" + "Z" * dans + "b"


def steps(w: str, book: str = "textbook") -> list[tuple[str, int, tuple[tuple[int, int], ...]]]:
    """(kind, the dan in its run, the moves made at once): the book's numbers moved on with where the dan before left the pairs (`at`: how far they stand from 1・2)."""
    out, at, run, before = [], 0, 0, ""
    for c in w:
        run = run + 1 if c == before else 1
        before = c
        if c == "S":
            out += [(c, run, tuple((on(a + at), on(b + at)) for a, b in fig)) for fig in S_DAN]
            at += 1
        elif c == "o":                                                  # the book's is for pairs at 3・4, 7・8: two on (or six: the pairs stand four apart)
            out.append((c, 0, tuple((on(a + at - 2), on(b + at - 2)) for a, b in OVER)))
            at -= 1
        elif c == "Z":                                                  # for pairs at 2・3, 6・7: one on in where they stand, but five in who stands there
            out += [(c, run, tuple((on(a + at - 5), on(b + at - 5)) for a, b in Z_DAN[k])) for k in BOOKS[book]]
            at -= 1
        elif c == "b":                                                  # for pairs at 32・1: one back
            out.append((c, 0, tuple((on(a + at + 1), on(b + at + 1)) for a, b in BACK)))
            at += 1
    return out


def work(w: str, book: str = "textbook") -> tuple[list[Move], list[dict[int, int]]]:
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states = [], [dict(slits)]
    for k, (kind, dan, both) in enumerate(steps(w, book)):
        up = [(slits[a], a, b) for a, b in both]
        rest = {n: y for n, y in slits.items() if y not in {u[0] for u in up}}
        for y, a, b in up:
            way = (b - a + SLITS // 2) % SLITS - SLITS // 2
            if abs(way) == SLITS // 2 or b in rest:
                raise ValueError(f"{w} step {k}: {a} -> {b} is no move")
            s = 1 if way > 0 else -1
            moves.append(Move(kind, dan, k, y, a, b, way, tuple(rest[on(a + s * q)] for q in range(1, abs(way)) if on(a + s * q) in rest)))
        for y, a, b in up:
            if b in rest:
                raise ValueError("two threads in one slit")
            rest[b] = y
        slits = rest
        states.append(dict(slits))
    return moves, states


def drift(w: str) -> int:
    return w.count("S") - w.count("Z") - w.count("o") + w.count("b")


def goes(w: str, book: str = "textbook") -> np.ndarray:
    """(16,): thread y (number - 1) ends at the place goes[y], the places standing `drift` on. `free.Shape.src`."""
    end = {on(n - drift(w)): y for n, y in work(w, book)[1][-1].items()}
    if set(end) != set(BEGIN):
        raise ValueError("the threads do not end on the slits they began in, moved on")
    out = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        out[y] = BEGIN.index(n)
    return out


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = h129.OUT, h129.IN, h129.FAR


def shares(w: str) -> np.ndarray:
    """The end of every step as a share of the section: every dan the same length of cord, its figures a quarter of it each; a hand-over takes a fifth of the dan it follows."""
    out, dans = [], 0
    for k, c in enumerate(w):
        if c in "SZ":
            cut = 5 if k + 1 < len(w) and w[k + 1] in "ob" else 4
            out += [dans + (q + 1) / cut for q in range(4)]
            dans += 1
        else:
            out.append(float(dans))
    return np.array(out) / dans


def turns(w: str, a_dan: float, share: np.ndarray) -> np.ndarray:
    """rad: the cord's own turn put in on top of the disk's, `a_dan` deg a dan of S and the other way in Z."""
    runs = [a_dan if c == "S" else -a_dan for c in w if c in "SZ"]
    return np.radians(np.interp(share, np.arange(len(runs) + 1) / len(runs), np.concatenate([[0.0], np.cumsum(runs)])))


def lines(lam: float, w: str, book: str = "textbook", turned: float = 0.0, fine: int = 30, handed: str = "inside") -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(share of the section; angle, rad; radius, D) of the sixteen threads' middles over one section straight from the moves. `handed`: "outside" lays the hand-overs alone the other way."""
    moves, states = work(w, book)
    ang, rad, at = [stands(states[0])], [np.full(YARNS, OUT)], [0.0]
    ends = np.concatenate([[0.0], shares(w)])
    q = np.arange(1, fine + 1) / fine
    ease = q * q * (3.0 - 2.0 * q)
    for k in range(len(states) - 1):
        a0, a1 = ang[-1], stands(states[k + 1])
        d = (a1 - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.step == k):
            s = -1.0 if m.way > 0 else 1.0                              # clockwise is a falling angle
            d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
            dip[m.yarn] = IN - OUT if m.kind in "SZ" else (1.7 - OUT if handed == "inside" else 1.0)
        for e, v in zip(ease, q):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * (math.sin(math.pi * v) ** 0.5 if v < 1.0 else 0.0))
            at.append(ends[k] + v * (ends[k + 1] - ends[k]))
    share = np.array(at)
    return share, np.radians(np.array(ang)) + turns(w, turned, share)[:, None], np.array(rad)


def first_shape(lam: float, w: str, book: str = "textbook", turned: float = 0.0, handed: str = "inside") -> fr.Shape:
    share, a, r = lines(lam, w, book, turned, handed=handed)
    L = lam * sum(c in "SZ" for c in w)
    psi = -2.0 * math.pi * drift(w) / SLITS + float(turns(w, turned, np.array([1.0]))[0])
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], goes(w, book), psi, L)


def waits(book: str, dans: int = 6) -> dict[str, list[int]]:
    """At either turn ("o": S to Z, "b": Z to S), pair by pair clockwise from 1・2 as the first dan of S has them: how many figures from its last stitch before the turn to its first after (4 within
    a run). A stitch laid over the hole goes to where it lies outside, and stays the outermost there until the next: where the wait is 6 the cord has a long 目, where it is 2 a short one."""
    order = {"S": [0, 3, 2, 1], "Z": [{0: 0, 1: 1, 2: 2, 3: 3}[k] for k in BOOKS[book]]}            # the pairs the figures lift from: S [1]..[4] at 1・2 (17・18), 13・14, 9・10, 5・6
    out = {}
    for turn, a, b in (("o", "S", "Z"), ("b", "Z", "S")):
        out[turn] = [4 - order[a].index(q) + order[b].index(q) for q in range(4)]
    return out


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    for book in BOOKS:
        w = word(6 if book == "textbook" else 8)
        moves, states = work(w, book)
        print(f"\n**{dict(textbook='教科書 p.46–47（6段ずつ）', recipe='レシピ本 p.64（8段ずつ、ディスクに書き直したもの）')[book]}**\n\n| 段 | 手（スリット） | 動く糸 | その下になる糸 |\n|---|---|---|---|")
        for k, (kind, dan, _) in enumerate(steps(w, book)):
            if kind in "SZ" and dan > 1:
                continue
            mine = [m for m in moves if m.step == k]
            print(f"| {dict(S='S 1', Z='Z 1', o='持ち替え（S のあと）', b='持ち替え（Z のあと）')[kind]} | " + "、".join(f"{m.frm}→{m.to}" for m in mine) + " | " + "、".join(name(m.yarn) for m in mine) + " | "
                  + " ／ ".join("・".join(name(q) for q in m.passed) for m in mine) + " |")
        print(f"\n1 工程で全部の糸が組みはじめのスリットに戻る: {states[-1] == states[0]}")
        for k, (kind, _, _) in enumerate(steps(w, book)):
            if kind in "ob":
                hand, laid = [m for m in moves if m.step == k], {m.yarn for m in moves if k - 4 <= m.step < k}
                print(f"持ち替え {kind}: 動くのは直前の 1 段で置いた 8 本ちょうど {({m.yarn for m in hand} == laid)}、それぞれ相方 1 本だけを越える {all(len(m.passed) == 1 for m in hand)}")
    print("\n**返しをはさんで、同じ対の目と目が何手空くか**（一様な所は 4 手。対は組みはじめのスリットで呼ぶ。色はレシピ本の配色 ／ 教科書の組みはじめの図）\n\n| 本 | 返し | "
          + " | ".join(f"{BEGIN[2 * q]}・{BEGIN[2 * q + 1]}（{RECIPE_COLOURS[2 * q][4:]} ／ {FIGURE[2 * q]}）" for q in range(4)) + " |\n|" + "---|" * 6)
    for book, title in (("textbook", "教科書"), ("recipe", "レシピ本")):
        for turn, t in (("o", "S → Z"), ("b", "Z → S")):
            print(f"| {title} | {t} | " + " | ".join(str(v) if v == 4 else f"**{v}**" for v in waits(book)[turn]) + " |")
    w = word(6)
    states = work(w)[1]
    at = [k for k, s in enumerate(steps(w)) if s[0] in "ob"]
    print(f"\n教科書: S 6 段のあとのスリットが図 [5] と同じ {set(states[at[0]]) == SIX['S']}、Z 6 段のあとが図 [11] と同じ {set(states[at[1]]) == SIX['Z']}")
    print("Z の 1 段は十六金剛Z（p.44）の 1 段と同じ手（始める手だけが違う）: "
          + str(any({(on(a + k), on(b + k)) for f in h129.BOOK["Z"] for a, b in f} == {m for f in Z_DAN for m in f} for k in range(SLITS))))
    for n in (4, 6, 8):
        print(f"{n} 段ずつ: S {n} 段と持ち替えのあと、糸の行き先 " + " ".join(f"{y + 1}→{g + 1}" for y, g in enumerate(goes('S' * n + 'o')[:4])) + " …")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
