"""Task 114: ねじり三角組 (No.35) on the disk of 32 slits, 15 threads, worked move by move from the textbook's p.106-107, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task114/hands.py      # the moves, what passes over what, the turn and the permutation of a dan, when all are home

**The disk.** 32 slits numbered clockwise seen from above, the book's top between 4 and 5 (as Task 112). **A thread's number is the place it begins at**, 1 .. 15, clockwise
from the top: 1・2 the pair at 4・5, 3・4・5 the three at 9・10・11, 6・7 at 15・16, 8・9・10 at 20・21・22, 11・12 at 26・27, 13・14・15 at 31・32・1 (`BEGIN`). Arrays are by number - 1.
The pairs are the book's 2本の組 (薄桃 in the figures), the threes its 3本の組 (臙脂).

**A dan** is the book's six moves [1]-[6], one thread at a time. After it the slits have moved on by one anticlockwise (「反時計回りに一つずれます」): the next dan is the same
moves with every slit one less (`steps`). **The section is one dan**: its end is its start turned by one slit, every thread going on as whoever began where it has come to.

**Over and under.** A carried thread goes the short way over the hole (the book's arrows are chords on that side of the middle: [1]-[3] clockwise past 8 or 9 slits, [4]-[6]
anticlockwise past 13 or 14), over every thread in the slits between. **Over on the disk is inside in the cord** (Task 084).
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
SLITS, YARNS, TOP = 32, 15, 4.5
BEGIN = (4, 5, 9, 10, 11, 15, 16, 20, 21, 22, 26, 27, 31, 32, 1)        # number - 1 -> slit
PAIRS = (0, 1, 5, 6, 10, 11)                                             # the threads of the 2本の組 (number - 1)
THREES = tuple(y for y in range(YARNS) if y not in PAIRS)
GROUPS = ((0, 1), (2, 3, 4), (5, 6), (7, 8, 9), (10, 11), (12, 13, 14))   # as they begin, clockwise from the top
DAN = ((5, 14), (16, 25), (27, 3), (1, 19), (22, 8), (11, 30))          # p.106-107 [1]-[6]
AFTER_ONE = {3, 4, 8, 9, 10, 14, 15, 19, 20, 21, 25, 26, 30, 31, 32}      # p.107 「1段目終了」, the red numbers
COLOURS = ("薄桃",) * 2 + ("臙脂",) * 3 + ("薄桃",) * 2 + ("臙脂",) * 3 + ("薄桃",) * 2 + ("臙脂",) * 3      # 組みはじめ's lines, the photo p.106
DRIFT = -1                                                               # slits a dan


@dataclass(frozen=True)
class Move:
    dan: int                            # 0 ..
    hand: int                           # 1 .. 6, the book's figure
    yarn: int
    frm: int
    to: int
    way: int                            # +1 clockwise, -1 anticlockwise
    passed: tuple[int, ...]             # the threads it goes over, in the order it meets them


def on(n: int) -> int:
    return (n - 1) % SLITS + 1


def steps(dans: int = 1) -> list[tuple[int, int, int, int]]:
    """(dan, hand, from, to): the book's numbers moved on by one slit anticlockwise every dan."""
    return [(d, h + 1, on(a + d * DRIFT), on(b + d * DRIFT)) for d in range(dans) for h, (a, b) in enumerate(DAN)]


def work(dans: int = 1) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; slit -> thread before the first and after every move)."""
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states = [], [dict(slits)]
    for d, h, a, b in steps(dans):
        if a not in slits:
            raise ValueError(f"dan {d} [{h}]: no thread in {a}")
        if b in slits:
            raise ValueError(f"dan {d} [{h}]: {b} is taken")
        way = (b - a + SLITS // 2) % SLITS - SLITS // 2
        if abs(way) == SLITS // 2:
            raise ValueError(f"dan {d} [{h}]: {a} -> {b} goes through the middle")
        s = 1 if way > 0 else -1
        y = slits.pop(a)
        passed = tuple(slits[on(a + s * k)] for k in range(1, abs(way)) if on(a + s * k) in slits)
        moves.append(Move(d, h, y, a, b, s, passed))
        slits[b] = y
        states.append(dict(slits))
    return moves, states


def permutation() -> np.ndarray:
    """(YARNS,): thread y ends the dan in the slit where thread src[y] began, turned on by the dan's drift: y goes on as src[y] in the next section."""
    _, states = work()
    end = {on(n - DRIFT): y for n, y in states[-1].items()}
    if set(end) != set(BEGIN):
        raise ValueError("a dan does not end on the slits it began on, moved on by one")
    src = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        src[y] = BEGIN.index(n)
    return src


def home(src: np.ndarray) -> int:
    return so.home(src)


def cycles(src: np.ndarray) -> list[list[int]]:
    out, seen = [], set()
    for y in range(len(src)):
        if y in seen:
            continue
        c, g = [], y
        while g not in seen:
            seen.add(g)
            c.append(g)
            g = int(src[g])
        out.append(c)
    return out


def notch_angle(n: float) -> float:
    """deg, anticlockwise seen from above from the east (right)."""
    return 90.0 - 360.0 / SLITS * (n - TOP)


# ------------------------------------------------------------------------------------ the first shape

OUT, IN = 2.6, 0.6          # D: where threads rest (15 round at 24 deg apart are 1.09 D apart at full size), where carried ones pass
SPREAD = 24.0               # deg between the threads of a group (360 / 15)


def groups(state: dict[int, int]) -> list[list[int]]:
    """Runs of filled slits, clockwise, each as its slits in order."""
    filled = sorted(state)
    start = next(n for n in filled if on(n - 1) not in state)
    out, run = [], []
    for k in range(SLITS):
        n = on(start + k)
        if n in state:
            run.append(n)
        elif run:
            out.append(run)
            run = []
    if run:
        out.append(run)
    return out


def angles(state: dict[int, int]) -> np.ndarray:
    """deg: each thread about its run's middle, SPREAD apart, clockwise as the slits run."""
    a = np.full(YARNS, np.nan)
    for run in groups(state):
        mid = notch_angle(run[0] + (len(run) - 1) / 2.0)
        for k, n in enumerate(run):
            a[state[n]] = mid - SPREAD * (k - (len(run) - 1) / 2.0)
    return a


def first_shape(lam: float, turned: float = 0.0, fine: int = 24, out: float = OUT) -> fr.Shape:
    """The fifteen threads' middles over one dan straight from the moves, D; lam: the length of a dan. Only the braid is read from it: it is laid thin and grown (`one.py`).
    `turned`: the cord's own turn put in on top of the disk's, deg a dan."""
    moves, states = work()
    ang, rad, at = [angles(states[0])], [np.full(YARNS, out)], [0.0]
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k, m in enumerate(moves):
        a0, a1 = ang[-1], angles(states[k + 1])
        d = (a1 - a0 + 180.0) % 360.0 - 180.0
        s = -1.0 if m.way > 0 else 1.0                                     # clockwise on the disk is the angle going down
        d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
        dip = np.zeros(YARNS)
        dip[m.yarn] = IN - out
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(out + dip * math.sin(math.pi * q) ** 0.5)
            at.append((k + q) / len(moves))
    share = np.array(at)
    r = np.array(rad)
    a = np.radians(np.array(ang)) + np.radians(turned) * share[:, None]
    psi = -2.0 * math.pi * DRIFT / SLITS + math.radians(turned)
    src = permutation()
    return fr.from_chains([np.column_stack([share * lam, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], src, psi, lam)


def name(y: int) -> str:
    return str(y + 1)


def kind(y: int) -> str:
    return "2" if y in PAIRS else "3"


def main() -> None:
    moves, states = work()
    print("| 手 | スリット | 動く糸（組） | 向き・越える切り込み | 上を通る糸（＝その内側へ入る） | 越える糸の数 |\n|---|---|---|---|---|---|")
    for m in moves:
        span = (m.to - m.frm) * m.way % SLITS
        print(f"| [{m.hand}] | {m.frm}→{m.to} | {name(m.yarn)}（{kind(m.yarn)} 本の組） | {'時計回り' if m.way > 0 else '反時計回り'} {span} | "
              + "・".join(f"{name(q)}" for q in m.passed) + f" | {len(m.passed)}（2 本の組 {sum(q in PAIRS for q in m.passed)}、3 本の組 {sum(q in THREES for q in m.passed)}） |")
    print(f"1 段のあとのスリット = 図「1段目終了」: {set(states[-1]) == AFTER_ONE}、組みはじめを 1 つ反時計回りにずらしたもの: {set(states[-1]) == {on(n - 1) for n in BEGIN}}")
    print(f"1 段の回り: スリット {DRIFT:+d} = 台の上で {360.0 / SLITS:.2f}° 反時計回り（上から見て）")
    print("1 段の途中の組: " + " → ".join("・".join(str(len(r)) for r in groups(s)) for s in states))
    src = permutation()
    print(f"名札のずらし（糸 y は次の区間で糸 src[y] として続く）: {(src + 1).tolist()}")
    cs = cycles(src)
    print("輪: " + "、".join("-".join(name(y) for y in c) + f"（{len(c)}）" for c in cs) + f"。全部が自分の番号に戻るのは {home(src)} 段")
    print("輪ごとの組: " + "、".join("".join(kind(y) for y in c) for c in cs))
    back = math.lcm(SLITS, home(src))
    print(f"全部の糸が組みはじめのスリットそのものに戻るのは {back} 段（スリットが 1 周する {SLITS} 段と、名札が戻る {home(src)} 段の最小公倍数）: "
          f"{work(back)[1][-1] == states[0]}、それより前には戻らない: {not any(work(d)[1][-1] == states[0] for d in range(1, back))}")
    once = {}
    for m in work(home(src))[0]:
        once.setdefault(m.yarn, []).append(m.dan)
    print("名札が戻るまでの段で、糸ごとに動く回数: " + "、".join(f"{name(y)}: {len(once.get(y, []))}" for y in range(YARNS)))
    sh = first_shape(5.0)
    w, off = so.linked(sh)
    i, j = np.triu_indices(YARNS, 1)
    print(f"初めの形: 区間 {sh.L:.2f} D、ねじ {math.degrees(sh.psi):+.2f}°、名札が戻るまでに 2 本が回り合う数 {sorted(set(w[i, j].astype(int).tolist()))}（整数から {off:.0e}）")
    turned = first_shape(5.0, turned=-20.0)
    print(f"紐ごとねじっただけ（1 段 −20°）なら、巻き方の違う組: {so.twist(turned, sh)[1]} / {len(i)}")
    g = np.concatenate([sh.chain(y) for y in range(YARNS)])
    print(f"軸から {np.hypot(g[:, 1], g[:, 2]).min():.2f}〜{np.hypot(g[:, 1], g[:, 2]).max():.2f} D")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
