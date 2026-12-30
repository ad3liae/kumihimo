"""Task 140: 十二金剛返し組, twelve threads on the disk of 32 slits: six dan of S, the hand-over, six of Z, the hand-over, worked figure by figure from the textbook's p.42-43.

    .build/task075/venv/bin/python Scripts/task140/hands.py      # the moves, what passes over what, the figures between, half a round in the mirror

**The disk, the numbers, the first shape's evenly standing threads** are Task 130's (`Scripts/task130/hands.py`, read here as `h130`): slits 1 .. 32 clockwise seen from above, a thread's number the
place it begins at. The names here are those of Task 137's `hands.py` (十六金剛返し組), whose solver asks for them.

**Six pairs do not go evenly into 32 slits** (5, 6, 5, 5, 6, 5 from pair to pair), so a figure of the book is good only where the book has the pairs: `steps` moves it on by what the pairs have moved
since (`AT`: where they stand, in slits on from the 組みはじめ, at the first [5], [6] and [10]).

**The hand-over** ([5], [10]): the thread laid last in every pair is lifted over its partner to the partner's far side. Over is inside in the cord (Task 084).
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
_spec = importlib.util.spec_from_file_location("hands130", os.path.join(_SCRIPTS, "task130", "hands.py"))
h130 = importlib.util.module_from_spec(_spec)
sys.modules["hands130"] = h130
_spec.loader.exec_module(h130)
wd, so, fr, fa = h130.wd, h130.so, h130.fr, h130.fa
SLITS, YARNS, TOP, BEGIN = h130.SLITS, h130.YARNS, h130.TOP, h130.BEGIN
on, stands, slit_angle = h130.on, h130.stands, h130.slit_angle

S_DAN = (((17, 3), (1, 19)), ((12, 30), (28, 14)), ((6, 24), (22, 8)))                          # [1] .. [3], the pairs at 1・2, 6・7, 12・13, ...
Z_DAN = (((7, 21), (23, 5)), ((12, 26), (28, 10)), ((18, 32), (2, 16)))                         # [6] .. [8], the pairs at 1・2, 6・7, 11・12, ... minus one: at 5
OVER = ((8, 6), (13, 11), (19, 17), (24, 22), (29, 27), (3, 1))                                 # [5]
BACK = ((32, 2), (5, 7), (11, 13), (16, 18), (21, 23), (27, 29))                                # [10]
AT = {"S": 0, "o": 6, "Z": 5, "b": -1}
# the order of Z's three figures: the book's, and the two it is not (`out.py` shows it tells them apart; p.40 on its own begins with the pair at 18・17)
BOOKS = {"textbook": (0, 1, 2), "p40": (2, 0, 1), "second": (1, 2, 0)}
FIGURES = len(S_DAN)                                                                            # a dan
SIX = {"S": {2, 3, 7, 8, 12, 13, 18, 19, 23, 24, 28, 29}, "Z": {32, 1, 5, 6, 11, 12, 16, 17, 21, 22, 27, 28}}   # the red slits of [4] and [9]
FIGURE = h130.FIGURE                                                                            # the 組みはじめ of p.42, as p.41's and p.40's: a pair and the pair over against it
# the colours of the lines in the figures between, by slit
BETWEEN = {"[4] S 6 段のあと": (18, {"朱": (7, 8, 23, 24), "サーモン": (12, 13, 28, 29), "灰みの藤": (2, 3, 18, 19)}),
           "[6] 持ち替えのあと": (19, {"朱": (6, 7, 22, 23), "サーモン": (11, 12, 27, 28), "灰みの藤": (1, 2, 17, 18)}),
           "[9] Z 6 段のあと": (37, {"朱": (32, 1, 16, 17), "サーモン": (5, 6, 21, 22), "灰みの藤": (11, 12, 27, 28)}),
           "1 工程終了": (38, {"朱": (1, 2, 17, 18), "サーモン": (6, 7, 22, 23), "灰みの藤": (12, 13, 28, 29)})}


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
    """(kind, the dan in its run, the moves made at once)."""
    out, at, run, before = [], 0, 0, ""
    for c in w:
        run = run + 1 if c == before else 1
        before = c
        by = at - AT[c]
        moved = lambda fig: tuple((on(a + by), on(b + by)) for a, b in fig)  # noqa: E731,B023
        if c in "SZ":
            out += [(c, run, moved(fig)) for fig in (S_DAN if c == "S" else [Z_DAN[q] for q in BOOKS[book]])]
        else:
            out.append((c, 0, moved(OVER if c == "o" else BACK)))
        at += {"S": 1, "o": -1, "Z": -1, "b": 1}[c]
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
    """(12,): thread y (number - 1) ends at the place goes[y], the places standing `drift` on. `free.Shape.src`."""
    end = {on(n - drift(w)): y for n, y in work(w, book)[1][-1].items()}
    if set(end) != set(BEGIN):
        raise ValueError("the threads do not end on the slits they began in, moved on")
    out = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        out[y] = BEGIN.index(n)
    return out


# ------------------------------------------------------------------------------------ the first shape

OUT, IN, FAR = h130.OUT, h130.IN, h130.FAR


def shares(w: str) -> np.ndarray:
    """The end of every step as a share of the section: every dan the same length of cord, its figures as much of it each; a hand-over takes as much as a figure of the dan it follows."""
    out, dans = [], 0
    for k, c in enumerate(w):
        if c in "SZ":
            cut = FIGURES + (k + 1 < len(w) and w[k + 1] in "ob")
            out += [dans + (q + 1) / cut for q in range(FIGURES)]
            dans += 1
        else:
            out.append(float(dans))
    return np.array(out) / dans


def turns(w: str, a_dan: float, share: np.ndarray) -> np.ndarray:
    """rad: the cord's own turn put in on top of the disk's, `a_dan` deg a dan of S and the other way in Z."""
    runs = [a_dan if c == "S" else -a_dan for c in w if c in "SZ"]
    return np.radians(np.interp(share, np.arange(len(runs) + 1) / len(runs), np.concatenate([[0.0], np.cumsum(runs)])))


def lines(lam: float, w: str, book: str = "textbook", turned: float = 0.0, fine: int = 30, handed: str = "inside") -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(share of the section; angle, rad; radius, D) of the twelve threads' middles over one section straight from the moves. `handed`: "outside" lays the hand-overs alone the other way."""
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
            dip[m.yarn] = IN - OUT if m.kind in "SZ" else (1.3 - OUT if handed == "inside" else 1.0)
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


def across(n: int) -> int:
    """The slit over against n in the mirror that takes S to Z here."""
    return on(24 - n)


def waits() -> dict[str, list[int]]:
    """At either turn, pair by pair clockwise from 1・2 as the first dan of S has them: how many figures from its last stitch before the turn to its first after (3 within a run)."""
    w = word(6)
    moves, states = work(w)
    out = {}
    per = 6 * FIGURES
    # the last figure to lay each pair before a turn, the first to lift from it after; the pairs called by the threads that stand together as the turn is made
    for turn, k in (("o", per), ("b", 2 * per + 1)):
        ring = sorted(states[k])
        first = next(i for i in range(YARNS) if on(ring[i] + 1) == ring[(i + 1) % YARNS])
        ring = ring[first:] + ring[:first]
        got = []
        for i in range(0, YARNS, 2):
            pair = {states[k][ring[i]], states[k][ring[i + 1]]}
            last = max(m.step for m in moves if m.step < k and m.yarn in pair)
            after = [m.step + (0 if m.step > k else 2 * per + 2) for m in moves if m.yarn in pair and m.kind in "SZ" and (m.step > k or m.step < per)]
            got.append(min(after) - last - 1)
        out[turn] = got
    return out


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    w = word(6)
    moves, states = work(w)
    print("**十二金剛返し組（教科書 p.42–43、6段ずつ）**\n\n| 段 | 手（スリット） | 動く糸 | その下になる糸 |\n|---|---|---|---|")
    for k, (kind, dan, _) in enumerate(steps(w)):
        if kind in "SZ" and dan > 1:
            continue
        mine = [m for m in moves if m.step == k]
        print(f"| {dict(S='S 1', Z='Z 1', o='持ち替え（S のあと）', b='持ち替え（Z のあと）')[kind]} | " + "、".join(f"{m.frm}→{m.to}" for m in mine) + " | " + "、".join(name(m.yarn) for m in mine) + " | "
              + " ／ ".join("・".join(name(q) for q in m.passed) for m in mine) + " |")
    many = {k: sum(m.kind == k for m in moves) for k in "SoZb"}
    print(f"\n糸を動かす回数: S {many['S']}、持ち替え {many['o']}、Z {many['Z']}、持ち替え {many['b']}、計 {len(moves)}")
    print(f"1 工程で全部の糸が組みはじめのスリットに戻る: {states[-1] == states[0]}")
    at = [k for k, s in enumerate(steps(w)) if s[0] in "ob"]
    for k in at:
        hand, laid = [m for m in moves if m.step == k], {m.yarn for m in moves if k - FIGURES <= m.step < k}
        print(f"持ち替え {steps(w)[k][0]}: 動くのは直前の 1 段で置いた 6 本ちょうど {({m.yarn for m in hand} == laid)}、それぞれ相方 1 本だけを越える {all(len(m.passed) == 1 for m in hand)}")
    print(f"S 6 段のあとのスリットが図 [4] と同じ {set(states[at[0]]) == SIX['S']}、Z 6 段のあとが図 [9] と同じ {set(states[at[1]]) == SIX['Z']}")
    for what, (k, want) in BETWEEN.items():
        got = {c: tuple(sorted(n for n, y in states[k].items() if FIGURE[y] == c)) for c in want}
        print(f"図 {what} の線の色が、回した結果と同じ: {all(got[c] == tuple(sorted(want[c])) for c in want)}")
    mirrored = [{(across(a), across(b)) for a, b in s[2]} for s in steps(w)]
    half = len(mirrored) // 2
    print(f"スリット n を 24 − n に写すと、前の半工程（{half} 歩）が後の半工程に、順も含めて重なる: {mirrored[:half] == [set(s[2]) for s in steps(w)[half:]]}、"
          f"組みはじめも持ち替えのあとの並びに: {sorted(map(across, BEGIN)) == sorted(states[at[0] + 1])}")
    book = {tuple(sorted(f)) for f in h130.BOOK["S"]}
    print(f"S の 1 段は十二金剛S（p.41）と同じ手 {({tuple(sorted(f)) for f in S_DAN} == book)}。Z の 1 段が十二金剛Z（p.40）の手を何スリットか回したものか: "
          + str([k for k in range(SLITS) if {tuple(sorted((on(a + k), on(b + k)) for a, b in f)) for f in h130.BOOK["Z"]} == {tuple(sorted(f)) for f in Z_DAN}] or "どれも違う（始める対が違う）"))
    v = waits()
    print("返しをはさんで、同じ対の目と目が何手空くか（一様な所は 3 手。その高さで 1・2 か、その手前の対から時計回りに）: S → Z " + "・".join(map(str, v["o"])) + "、Z → S " + "・".join(map(str, v["b"])))
    for n in (4, 6, 8):
        print(f"{n} 段ずつ: S {n} 段と持ち替えのあと、糸の行き先 " + " ".join(f"{y + 1}→{g + 1}" for y, g in enumerate(goes("S" * n + "o"))))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
