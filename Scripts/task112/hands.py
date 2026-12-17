"""Task 112: 八つ金剛返し組 (8S&Z-スパイラル) on the disk of 32 slits, worked move by move from the textbook's p.38-39, and the first shape of its threads.

    .build/task075/venv/bin/python Scripts/task112/hands.py      # the moves, what passes over what, the permutation, against the app's S and Z and the app's old 返し組

**The disk.** 32 slits numbered clockwise seen from above, the book's top between 4 and 5. **A thread's number is the place it begins at**, 1 .. 8, clockwise from the pair 1・2:
slits 1, 2, 9, 10, 17, 18, 25, 26 (the same as the app's old recipe had). Arrays are by number - 1.

**The round** (1 工程): six dan of S, the hand-over [4], six dan of Z, the hand-over [8]. A dan moves four threads, two at a time (the book's two figures), and the slits have moved on
by one after it: +1 (clockwise) in S, -1 in Z. **Two dan are one cycle** of the app's 八つ金剛 (every thread carried once), so a round is six cycles. (`WORD`; other numbers of dan work too.)

**Over and under.** A carried thread goes the short way (14 slits) over the hole, over those it passes. The hand-over: the thread just laid is lifted over its partner to the slit on the
partner's far side. Both sources say *over*: the author (2026-09-26, 「隣の紐を向こう側へ跨がせる」), and the figures after the two hand-overs (p.38 [5], p.39 「1工程終了」), where at all
eight pairs the moved thread's line runs on and the partner's stops beneath it (`FIGURES`). **Over on the disk is inside in the cord** (Task 084).
"""
from __future__ import annotations

import math
import os
import re
import subprocess
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task105"))
import wide as wd  # noqa: E402   (Tasks 095-105: the solver, contacts with every section the silks reach, the winding counted soundly)

so, fr, fa = wd.so, wd.fr, wd.fa
SLITS, YARNS, TOP = 32, 8, 4.5
BEGIN = (1, 2, 9, 10, 17, 18, 25, 26)                                   # number - 1 -> slit
# p.38, figure by figure
S_DAN = (((17, 3), (1, 19)), ((25, 11), (9, 27)))                       # [1], [2]
Z_DAN = (((7, 21), (23, 5)), ((31, 13), (15, 29)))                      # [5], [6]
OVER = ((8, 6), (16, 14), (24, 22), (32, 30))                           # [4] 「隣り合う糸の右側を動かします」
BACK = ((32, 2), (8, 10), (16, 18), (24, 26))                           # [8] 「隣り合う糸の左側を動かします」
AFTER_SIX_S, AFTER_SIX_Z = {7, 8, 15, 16, 23, 24, 31, 32}, {32, 1, 8, 9, 16, 17, 24, 25}             # the red slits of [3] and [7]
WORD = "S" * 6 + "o" + "Z" * 6 + "b"
# read off the enlarged figures: after the hand-over, (the slit of the line that runs on, the slit of the line that stops under it) at the four pairs
FIGURES = {"o": ((6, 7), (14, 15), (22, 23), (30, 31)), "b": ((2, 1), (10, 9), (18, 17), (26, 25))}
COLOURS = ("からし", "からし", "桃", "桃", "からし", "からし", "桃", "桃")                  # 組みはじめ: 1・2 and 17・18 orange in the figure, からし in the photo
CATALOG_HAD = "bc47450^"                                                # the last commit before Task 098 took the 返し組 out of the app


@dataclass(frozen=True)
class Move:
    dan: int                            # 1 .. in its own run; 0: a hand-over
    kind: str                           # S, Z, o, b
    step: int                           # moves with the same step are made at once
    yarn: int
    frm: int
    to: int
    passed: tuple[int, ...]             # the threads it goes over, in order


def on(n: int) -> int:
    return (n - 1) % SLITS + 1


def steps(word: str = WORD) -> list[tuple[str, int, tuple[tuple[int, int], ...]]]:
    """(kind, the dan in its run, the moves made at once), the book's numbers moved on as it says: +1 a dan of S, -1 a dan of Z, wherever the dan before left the pairs."""
    out, at, run, before = [], 0, 0, ""                                 # at: how far the pairs stand from 1・2
    for c in word:
        run = run + 1 if c == before else 1
        before = c
        if c == "S":
            out += [(c, run, tuple((on(a + at), on(b + at)) for a, b in fig)) for fig in S_DAN]
            at += 1
        elif c == "o":                                                  # the book's is for pairs at 7・8, six on; it leaves them at 6・7
            out.append((c, 0, tuple((on(a + at - 6), on(b + at - 6)) for a, b in OVER)))
            at -= 1
        elif c == "Z":                                                  # pairs at 6・7, five on
            out += [(c, run, tuple((on(a + at - 5), on(b + at - 5)) for a, b in fig)) for fig in Z_DAN]
            at -= 1
        elif c == "b":                                                  # pairs at 32・1, one back
            out.append((c, 0, tuple((on(a + at + 1), on(b + at + 1)) for a, b in BACK)))
            at += 1
    return out


def work(word: str = WORD) -> tuple[list[Move], list[dict[int, int]]]:
    """(the moves; who is in which slit before the first step and after every step)."""
    slits = {n: y for y, n in enumerate(BEGIN)}
    moves, states = [], [dict(slits)]
    for k, (kind, dan, both) in enumerate(steps(word)):
        up = []
        for a, b in both:
            if a not in slits:
                raise ValueError(f"{word} step {k}: no thread in {a}")
            up.append((slits[a], a, b))
        rest = {n: y for n, y in slits.items() if y not in {u[0] for u in up}}
        for y, a, b in up:
            way = (b - a + SLITS // 2) % SLITS - SLITS // 2
            if abs(way) == SLITS // 2 or b in rest:
                raise ValueError(f"{word} step {k}: {a} -> {b} is no move")
            s = 1 if way > 0 else -1
            passed = tuple(rest[on(a + s * d)] for d in range(1, abs(way)) if on(a + s * d) in rest)
            moves.append(Move(dan, kind, k, y, a, b, passed))
            rest[b] = y
        slits = rest
        if len(slits) != YARNS:
            raise ValueError("two threads in one slit")
        states.append(dict(slits))
    return moves, states


def notch_angle(n: float) -> float:
    """deg, anticlockwise seen from above from the east (right)."""
    return 90.0 - 360.0 / SLITS * (n - TOP)


def pairs(state: dict[int, int]) -> list[tuple[float, int, int]]:
    """(the pair's middle, its anticlockwise thread, its clockwise one)."""
    out = []
    for n, y in state.items():
        if on(n + 1) in state and on(n - 1) not in state:
            out.append((n + 0.5, y, state[on(n + 1)]))
    if len(out) != YARNS // 2:
        raise ValueError(f"not four pairs: {sorted(state)}")
    return out


OUT, IN, HALF = 1.75, 0.60, 22.5        # D: where threads rest, where carried ones pass; deg: a pair's threads either side of its middle (the eight evenly round)


def angles(state: dict[int, int]) -> np.ndarray:
    a = np.empty(YARNS)
    for mid, first, second in pairs(state):
        a[first], a[second] = notch_angle(mid) + HALF, notch_angle(mid) - HALF
    return a


def drift(word: str) -> int:
    return word.count("S") - word.count("Z") - word.count("o") + word.count("b")


def shares(word: str) -> np.ndarray:
    """The end of every step as a share of the section: every dan the same length of cord, the two figures of a dan half of it each; a hand-over takes a third of the dan it follows."""
    out, dans = [], 0
    for k, c in enumerate(word):
        if c in "SZ":
            third = k + 1 < len(word) and word[k + 1] in "ob"
            out += [dans + (1 / 3 if third else 1 / 2), dans + (2 / 3 if third else 1.0)]
            dans += 1
        else:
            out.append(float(dans))
    return np.array(out) / dans


def dan_ends(word: str = WORD) -> np.ndarray:
    n = word.count("S") + word.count("Z")
    return np.arange(n + 1) / n


def turns_of(word: str, a_dan: float, share: np.ndarray) -> np.ndarray:
    """rad: the cord's own turn put in on top of the disk's, `a_dan` deg a dan of S and the other way in Z."""
    runs = [a_dan if c == "S" else -a_dan for c in word if c in "SZ"]
    return np.radians(np.interp(share, dan_ends(word), np.concatenate([[0.0], np.cumsum(runs)])))


def first_shape(lam: float, word: str = WORD, turned: float = 0.0, fine: int = 30, handed: str = "inside") -> fr.Shape:
    """The eight threads' middles over one section straight from the moves, D; lam: the length of a cycle (two dan). Only the braid is read from it: it is laid thin and grown
    (`one.py`). `turned`: the cord's own turn, deg a dan of S. `handed`: "outside" lays the hand-overs alone the other way over (no source says so: only to see what it would do)."""
    moves, states = work(word)
    ang, rad, at = [angles(states[0])], [np.full(YARNS, OUT)], [0.0]
    ends = np.concatenate([[0.0], shares(word)])
    w = np.arange(1, fine + 1) / fine
    ease = w * w * (3.0 - 2.0 * w)
    for k in range(len(states) - 1):
        a0, a1 = ang[-1], angles(states[k + 1])
        d = (a1 - a0 + 180.0) % 360.0 - 180.0
        dip = np.zeros(YARNS)
        for m in (m for m in moves if m.step == k):
            s = -1.0 if (m.to - m.frm + 16) % SLITS - 16 > 0 else 1.0    # a higher slit is clockwise
            d[m.yarn] = s * ((a1[m.yarn] - a0[m.yarn]) * s % 360.0)
            dip[m.yarn] = IN - OUT if m.kind in "SZ" or handed == "inside" else 1.0
        for e, q in zip(ease, w):
            ang.append(a0 + e * d)
            rad.append(OUT + dip * math.sin(math.pi * q) ** 0.5)
            at.append(ends[k] + q * (ends[k + 1] - ends[k]))
    share = np.array(at)
    r, a = np.array(rad), np.radians(np.array(ang)) + turns_of(word, turned, share)[:, None]
    cycles = (word.count("S") + word.count("Z")) / 2.0
    L = lam * cycles
    # the section's end is its start turned by psi, the thread at place p going on as whoever begins there
    psi = -2.0 * math.pi * drift(word) / SLITS + float(turns_of(word, turned, np.array([1.0]))[0])
    end = {on(n - drift(word)): y for n, y in states[-1].items()}
    if set(end) != set(BEGIN):
        raise ValueError("the threads do not end on the slits they began in, moved on")
    src = np.empty(YARNS, dtype=int)
    for n, y in end.items():
        src[y] = BEGIN.index(n)
    return fr.from_chains([np.column_stack([share * L, r[:, y] * np.cos(a[:, y]), r[:, y] * np.sin(a[:, y])]) for y in range(YARNS)], src, psi, L)


# ------------------------------------------------------------------------------------ against the app

def in_the_app() -> dict[str, tuple[set, int]]:
    """The app's S and Z as its Swift file has them (Task 097's `app.py`): (one dan's moves, the drift a dan)."""
    sys.path.insert(1, os.path.join(_SCRIPTS, "task097"))
    import app
    out = {}
    for c in "SZ":
        t = app.table(f"yatsu-kongo-{c.lower()}-8")
        out[c] = ([tuple(m) for m in t.moves[:4]], t.drift // 2)
    return out


def had_by_the_app() -> dict[str, list[tuple[int, int]]]:
    """The 返し組 the app had until Task 098 (Tasks 053, 062, 068), out of the history."""
    text = subprocess.run(["git", "-C", fa.REPO, "show", f"{CATALOG_HAD}:Kumihimo/Domain/BraidMethodCatalog.swift"], check=True, capture_output=True, text=True).stdout
    text = text[text.index("static let yatsuKongoGaeshiRounds"):]
    return {k: [(int(a), int(b)) for a, b in re.findall(r"\((\d+),\s*(\d+)\)", re.search(rf"let {k} = \[(.*?)\]", text).group(1))] for k in ("s", "z", "over", "back")}


def _crossed(sh: fr.Shape, x0: float, x1: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """((F, F): the turns the line from thread i to thread j sweeps between two planes, every piece with its sign (`sound.swept`'s way, between any two planes); (F, 2) where each
    thread is at either plane: the mean of its crossings' places, signs counted)."""
    grid = np.linspace(x0, x1, 2001)
    back = np.argsort(sh.src)
    cut, ends = [], np.zeros((2, sh.silks, 2))
    for f in range(sh.silks):
        g, k = f, 2
        for _ in range(k):
            g = int(back[g])
        p, got = sh.image(sh.followed(g, 2 * k + 1), -k), []
        for a, b, s in fr._pieces(p):
            q = p[a:b + 1][::s]
            i, j = np.searchsorted(grid, (q[0, 0], q[-1, 0]))
            if j - i < 1:
                continue
            yz = np.stack([np.interp(grid[i:j], q[:, 0], q[:, c]) for c in (1, 2)], axis=1)
            got.append((s, i, j, yz))
            if i == 0:
                ends[0, f] += s * yz[0]
            if j == len(grid):
                ends[1, f] += s * yz[-1]
        cut.append(got)
    out = np.zeros((sh.silks, sh.silks))
    for i in range(sh.silks):
        for j in range(i + 1, sh.silks):
            for s, a0, a1, a in cut[i]:
                for t, b0, b1, b in cut[j]:
                    lo, hi = max(a0, b0), min(a1, b1)
                    if hi - lo > 1:
                        r = b[lo - b0:hi - b0] - a[lo - a0:hi - a0]
                        u, v = r[:-1], r[1:]
                        out[i, j] += s * t * float(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(axis=1)).sum()) / (2.0 * math.pi)
    return out + out.T, ends[0], ends[1]


def otherwise(a: fr.Shape, b: fr.Shape, planes: tuple[float, float, float]) -> np.ndarray:
    """(2, pairs): the pairs of threads wound otherwise in a than in b **between planes** (shares of the section): the S half and the Z half each by itself. `sound.twist` counts over the whole
    section, and there S and Z undo each other: it does not see both hand-overs laid the other way over. Here the ends are not home: at each plane the one shape is turned as a
    whole to lie as near the other as it will, and what is left of each pair's angle is closed the short way; whole numbers, the same for all pairs where nothing went through."""
    i, j = np.triu_indices(a.silks, 1)
    out = []
    for p, q in zip(planes[:-1], planes[1:]):
        (wa, a0, a1), (wb, b0, b1) = _crossed(a, p * a.L, q * a.L), _crossed(b, p * b.L, q * b.L)
        e = (wa - wb)[i, j]
        for s, u, v in ((1.0, a0, b0), (-1.0, a1, b1)):
            cu, cv = (complex(1) * z[:, 0] + 1j * z[:, 1] for z in (u - u.mean(axis=0), v - v.mean(axis=0)))
            whole = np.angle((cu * cv.conj()).sum())
            d = np.angle((cu[j] - cu[i]) / (cv[j] - cv[i]) * np.exp(-1j * whole))
            e = e + s * (d + whole) / (2.0 * math.pi)
        n = np.round(e)
        out.append(n != np.median(n))
    return np.array(out)


def halves(a: fr.Shape, b: fr.Shape, planes: tuple[float, float, float]) -> list[int]:
    """How many pairs are `otherwise` in each half, **wherever in the middle of S and Z the planes stand** (SHIFTS). A plane is no end of the braid: two neighbours that have turned about one another by half a
    turn just there are counted with that plane, and not with another; a pair that went through is counted with every plane that is not between the place and the hand-over."""
    got = np.ones((2, a.silks * (a.silks - 1) // 2), dtype=bool)
    for d in SHIFTS:
        got &= otherwise(a, b, tuple(p + d for p in planes))
    return [int(v.sum()) for v in got]


SHIFTS = (-0.06, -0.03, 0.0, 0.03, 0.06)                                # of a round: 0.7 and 0.4 dan either way
HALVES = (0.25, 0.75, 1.25)                                             # through the middle of S, of Z, of the next S: one hand-over in each


def name(y: int) -> str:
    return str(y + 1)


def main() -> None:
    moves, states = work()
    print("| 段 | 手（スリット） | 動く糸 | 上を通る糸 |\n|---|---|---|---|")
    for k, (kind, dan, _) in enumerate(steps()):
        mine = [m for m in moves if m.step == k]
        what = {"S": f"S {dan}", "Z": f"Z {dan}", "o": "持ち替え [4]", "b": "持ち替え [8]"}[kind]
        print(f"| {what} | " + "、".join(f"{m.frm}→{m.to}" for m in mine) + " | " + "、".join(name(m.yarn) for m in mine) + " | " + "、".join("・".join(name(q) for q in m.passed) for m in mine) + " |")
    at = [k for k, s in enumerate(steps()) if s[0] in "ob"]
    print(f"6 段の S のあとのスリットが図 [3] と同じ: {set(states[at[0]]) == AFTER_SIX_S}、6 段の Z のあとが図 [7] と同じ: {set(states[at[1]]) == AFTER_SIX_Z}")
    print(f"1 工程で全部の糸が自分の組みはじめのスリットに戻る: {states[-1] == states[0]}")
    for k in at:
        hand = [m for m in moves if m.step == k]
        laid = {m.yarn for m in moves if m.step in (k - 1, k - 2)}
        figure = FIGURES[hand[0].kind]
        state = states[k + 1]
        agree = all((m.to, next(n for n, y in state.items() if y == m.passed[0])) in figure for m in hand)
        print(f"持ち替え {hand[0].kind}: 動くのは直前の段が置いた 4 本ちょうど {({m.yarn for m in hand} == laid)}、それぞれ相方 1 本だけを越える {all(len(m.passed) == 1 for m in hand)}、"
              f"図で上に描かれた線は動いた糸 {agree}（{len(figure)} か所）")
    app = in_the_app()
    for c, dan in (("S", S_DAN), ("Z", Z_DAN)):
        mine, (theirs, d) = {m for fig in dan for m in fig}, app[c]
        turn = [k for k in range(SLITS) if {(on(a + k), on(b + k)) for a, b in theirs} == mine]
        # the same figures in the same order too: the app writes its two moves one after the other
        same = [k for k in turn if [{(on(a + k), on(b + k)) for a, b in theirs[h:h + 2]} for h in (0, 2)] == [set(fig) for fig in dan]]
        print(f"{c} の 1 段 = アプリの八つ金剛 {c} の 1 段を {turn} スリット回したもの（2 つの図の順まで同じになるのは {same}）。1 段のずれ {d:+d}")
    had = had_by_the_app()
    print("アプリから外した返し組の表と同じ: " + "、".join(f"{k} {tuple(had[k]) == tuple(v)}" for k, v in (("s", tuple(m for f in S_DAN for m in f)), ("z", tuple(m for f in Z_DAN for m in f)), ("over", OVER), ("back", BACK))))
    sh = first_shape(2.67)
    w, off = so.linked(sh)
    i, j = np.triu_indices(YARNS, 1)
    print(f"1 工程で 2 本の糸が回り合う数: {sorted(set(w[i, j].astype(int).tolist()))}（整数から {off:.0e}）")
    out, more = first_shape(2.67, handed="outside"), first_shape(2.67, turned=-26.0)
    print(f"持ち替えだけ逆（下をくぐる）にすると、巻き方の違う糸の組: 1 工程で数えて {so.twist(out, sh)[1]} / 28、S と Z の真ん中で分けて数えて {halves(out, sh, HALVES)} / 28")
    print(f"紐ごとねじっただけなら: 1 工程 {so.twist(more, sh)[1]}、分けて {halves(more, sh, HALVES)}")
    g = np.concatenate([sh.chain(y) for y in range(YARNS)])
    print(f"初めの形: 区間 {sh.L:.2f} D、ねじ {math.degrees(sh.psi):+.2f}°、行き先 {(sh.src + 1).tolist()}、軸から {np.hypot(g[:, 1], g[:, 2]).min():.2f}〜{np.hypot(g[:, 1], g[:, 2]).max():.2f} D")
    for word, what in (("SSSS", "八つ金剛 S の 2 サイクル"), ("ZZZZ", "Z の 2 サイクル"), ("S" * 12 + "o" + "Z" * 12 + "b", "12 段ずつの返し")):
        s = first_shape(2.67, word)
        print(f"{what}: ねじ {math.degrees(s.psi):+.2f}°、行き先 {(s.src + 1).tolist()}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
