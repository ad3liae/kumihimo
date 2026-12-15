"""Task 094: 十六丸源氏組 on the round stand, worked thread by thread (the recipe book p.73, the textbook p.94-95).

    .build/task075/venv/bin/python Scripts/task094/maru_genji.py      # the hands, the dan's permutation, the checks

This module stands in for Task 092's `genji` (maru_kit.py): the same names, the same stand, the same yarn numbers, so
that 092's tubes, dans, repeat and silks work this braid without a change. The stand, the angles and the pieces that do
not know the braid (`Take`, `Move`, `ring_ccw`, `passed_between`, ...) are 092's own, loaded by path as `genji092`.

**The stand** is 092's (its module docstring): face 1 north (奥), 2 west, 3 south (手前), 4 east; sixteen places 22.5 deg
apart, place p holds yarn p at the start; face 1: 0-3 and face 3: 8-11 west to east, face 2: 4-7 and face 4: 12-15
north to south.

**The hands** (both books, word for word the same takes): the outer two yarns of a face to the middle of the face
opposite, one in each hand (「丸源氏手取り」): 3 -> 1, 1 -> 3, 4 -> 2, 2 -> 4. The recipe book's figure 5 only spaces the
yarns out again. The left hand goes round the west (hands 1-2) or the south (3-4), the right hand the east or the north.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)


def _load092():
    if "genji092" in sys.modules:
        return sys.modules["genji092"]
    spec = importlib.util.spec_from_file_location("genji092", os.path.join(_SCRIPTS, "task092", "genji.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["genji092"] = module
    spec.loader.exec_module(module)
    return module


g92 = _load092()
FACES, PER_FACE, YARNS, PLACE = g92.FACES, g92.PER_FACE, g92.YARNS, g92.PLACE
FACE_NAMES, VERTICAL, HORIZONTAL = g92.FACE_NAMES, g92.VERTICAL, g92.HORIZONTAL
PLACE_ANGLES, place_angle = g92.PLACE_ANGLES, g92.place_angle
Take, Move, RingHand = g92.Take, g92.Move, g92.RingHand
ring_ccw, start_faces, passed_between, over_counts, name = (g92.ring_ccw, g92.start_faces, g92.passed_between,
                                                            g92.over_counts, g92.name)

HANDS = (
    (Take("左手", 3, "左端", 1, "中央", -1), Take("右手", 3, "右端", 1, "中央", +1)),
    (Take("左手", 1, "左端", 3, "中央", +1), Take("右手", 1, "右端", 3, "中央", -1)),
    (Take("右手", 4, "奥", 2, "中央", +1), Take("左手", 4, "手前", 2, "中央", -1)),
    (Take("右手", 2, "奥", 4, "中央", -1), Take("左手", 2, "手前", 4, "中央", +1)),
)
N_HANDS = len(HANDS)


def work(dans: int = 1) -> tuple[list, dict[int, list[int]]]:
    """092's `work` for these hands: (the moves, the faces after)."""
    faces = start_faces()
    out = []
    for d in range(dans):
        for h, takes in enumerate(HANDS):
            picked = [(tk, faces[tk.face][g92._index(faces[tk.face], tk.which)]) for tk in takes]
            for k, (tk, yarn) in enumerate(picked):
                before = ring_ccw(faces)
                faces = {f: [y for y in faces[f] if y != yarn] for f in faces}
                faces[tk.to_face] = g92._insert(faces[tk.to_face], yarn, tk.where, picked[0][1] if k else None)
                after = ring_ccw(faces)
                out.append(Move(hand=N_HANDS * d + h, take=tk, yarn=yarn,
                                passed=passed_between(before, after, yarn, tk.turn),
                                faces_after=tuple(tuple(faces[f]) for f in range(1, 5))))
            sets = [set(m.passed) | {m.yarn} for m in out[-2:]]
            if sets[0] & sets[1]:
                raise AssertionError(f"hand {h + 1}: the two takes are not apart")
        if any(len(faces[f]) != PER_FACE for f in faces):
            raise AssertionError("a face does not hold four after the dan")
    return out, faces


def dan_permutation() -> np.ndarray:
    """after[p] = the yarn at place p after one dan."""
    _, faces = work(1)
    return np.array([y for f in range(1, 5) for y in faces[f]])


def period() -> int:
    after = dan_permutation()
    cur = np.arange(YARNS)
    for c in range(1, 50):
        cur = cur[after]
        if np.array_equal(cur, np.arange(YARNS)):
            return c
    raise AssertionError("no period")


def ring_hands(dans: int) -> list:
    """092's `ring_hands` for these hands: every hand on the ring of sixteen places."""
    moves, _ = work(dans)
    phi = PLACE_ANGLES.copy()
    out = []
    for h in range(N_HANDS * dans):
        ms = [m for m in moves if m.hand == h]
        change = np.zeros(YARNS)
        for m in ms:
            change[m.yarn] += m.take.turn * PLACE * len(m.passed)
            for q in m.passed:
                change[q] -= m.take.turn * PLACE
        out.append(RingHand(hand=h, start=phi.copy(), change=change, movers=tuple(m.yarn for m in ms),
                            passed=tuple(m.passed for m in ms), turns=tuple(m.take.turn for m in ms)))
        phi = phi + change
        order = [int(i) for i in np.argsort(np.mod(phi - PLACE_ANGLES[15] + 1e-9, 2.0 * math.pi))]
        stand = ring_ccw({f + 1: list(ms[-1].faces_after[f]) for f in range(4)})
        r = order.index(stand[0])
        if order[r:] + order[:r] != stand:
            raise AssertionError(f"hand {h}: the ring's order {order} is not the stand's {stand}")
        gaps = np.diff(np.sort(np.mod(phi, 2.0 * math.pi)))
        if not np.allclose(gaps, PLACE):
            raise AssertionError(f"hand {h}: the ring's places are not 22.5 deg apart")
    return out


def ring_after_dan() -> tuple[np.ndarray, np.ndarray]:
    hands = ring_hands(1)
    end = hands[-1].start + hands[-1].change
    off = np.angle(np.exp(1j * (end[dan_permutation()] - PLACE_ANGLES)))
    return end - PLACE_ANGLES, off


# ------------------------------------------------------------------------------- the colours

BLUE, RED, WHITE = "青 155", "赤 144", "白 169"


def _scheme(faces: dict[int, tuple[str, str, str, str]]) -> dict[int, str]:
    return {(f - 1) * PER_FACE + q: c for f, cs in faces.items() for q, c in enumerate(cs)}


# the recipe book p.73 「糸の配色と配置」, each face in the numbering's order (faces 1, 3 west to east; 2, 4 north to south)
SCHEMES = {
    "a": _scheme({1: (BLUE, BLUE, WHITE, WHITE), 2: (BLUE, BLUE, WHITE, WHITE),
                  3: (WHITE, WHITE, BLUE, BLUE), 4: (WHITE, WHITE, BLUE, BLUE)}),
    "b": _scheme({1: (BLUE, BLUE, RED, RED), 2: (WHITE,) * 4, 3: (BLUE, BLUE, RED, RED), 4: (WHITE,) * 4}),
}
# the textbook p.94 組みはじめ
TEXTBOOK_COLOURS = _scheme({1: ("桃", "橙", "橙", "桃"), 2: ("紺",) * 4, 3: ("灰", "朱", "朱", "灰"), 4: ("紺",) * 4})


def textbook_colour(y: int) -> str:
    return TEXTBOOK_COLOURS[y]


# ----------------------------------------------------------------------- against the app's tables

def app_dan_permutation() -> np.ndarray:
    """MaruGenjiSimulation.cycle's endState (exchangedGroup: [destination[1], source[0], source[3], destination[2]];
    north and south west to east, east and west north to south), in this module's places."""
    f = {k: list(range((k - 1) * 4, k * 4)) for k in range(1, 5)}
    ex = lambda keep, give: [keep[1], give[0], give[3], keep[2]]  # noqa: E731
    return np.array(ex(f[1], f[3]) + ex(f[2], f[4]) + ex(f[3], f[1]) + ex(f[4], f[2]))


# book C Fig.32 as the app has it (BraidMethodCatalog.maruGenjiDisk)
BOOK_C_FIG32 = ((17, 4), (22, 3), (6, 19), (1, 20), (9, 28), (14, 27), (30, 11), (25, 12), (2, 1), (3, 2), (5, 6),
                (4, 5), (21, 22), (20, 21), (18, 17), (19, 18), (29, 30), (28, 29), (26, 25), (27, 26), (10, 9),
                (11, 10), (13, 14), (12, 13))


def book_c_worked() -> tuple[list, np.ndarray]:
    """092's `book_c_worked` on Fig.32: (every move's (yarn, from, to, the yarns it passes the short way), the dan's
    permutation)."""
    board_to_yarn = {b: (f - 1) * PER_FACE + q for f, bs in g92.BOARD_FACES.items() for q, b in enumerate(bs)}
    on = {n: board_to_yarn[b] for n, b in g92.DISK_RESTING.items()}
    out = []
    for a, b in BOOK_C_FIG32:
        if a not in on or b in on:
            raise AssertionError(f"book C {a} -> {b} is not a move of the disk as it stands")
        fwd = (b - a) % 32
        w = fwd if 2 * fwd <= 32 else fwd - 32
        step = 1 if w > 0 else -1
        passed = tuple(on[(a + step * q - 1) % 32 + 1] for q in range(1, abs(w)) if (a + step * q - 1) % 32 + 1 in on)
        y = on.pop(a)
        on[b] = y
        out.append((y, a, b, passed))
    after = np.zeros(YARNS, dtype=int)
    for n, y in on.items():
        after[board_to_yarn[g92.DISK_RESTING[n]]] = y
    return out, after


# ------------------------------------------------------------------------------------ show

def describe() -> list[str]:
    lines = ["One dan (the recipe book p.73, hands 1-4; the textbook p.94-95 the same takes):"]
    moves, _ = work(1)
    for m in moves:
        tk = m.take
        lines.append(f"  hand {m.hand + 1} {tk.hand_side}: {name(m.yarn)} -> {FACE_NAMES[tk.to_face]} の {tk.where}, "
                     f"{'counter-clockwise' if tk.turn > 0 else 'clockwise'}, over {len(m.passed)}: "
                     + " ".join(name(q) for q in m.passed))
        lines.append("      faces after: " + " | ".join(" ".join(name(y) for y in fl) for fl in m.faces_after))
    after = dan_permutation()
    lines.append("  after one dan, place <- yarn: " + ", ".join(f"{name(p)} <- {name(int(after[p]))}" for p in range(YARNS)))
    lines.append(f"  every yarn back in its own place after {period()} dan")
    seen, cyc = set(), []
    for p in range(YARNS):
        c, q = [], p
        while q not in seen:
            seen.add(q)
            c.append(q)
            q = int(np.nonzero(after == q)[0][0])
        if c:
            cyc.append(c)
    lines.append("  the rounds (yarn -> the place it goes to): " + "; ".join(" -> ".join(name(q) for q in c) for c in cyc))
    for nm, col in (("recipe a", SCHEMES["a"]), ("recipe b", SCHEMES["b"]), ("textbook", TEXTBOOK_COLOURS)):
        cur, back = np.arange(YARNS), 0
        for d in range(1, 9):
            cur = cur[after]
            if all(col[int(cur[p])] == col[p] for p in range(YARNS)):
                back = d
                break
        lines.append(f"  colours of {nm} back after {back} dan")
    end = [TEXTBOOK_COLOURS[int(after[p])] for p in range(YARNS)]
    lines.append("  the textbook's colours after one dan (p.95 1段目終了): " + " | ".join(" ".join(end[4 * f:4 * f + 4]) for f in range(4)))
    lines.append(f"  the app's MaruGenjiSimulation dan = this dan: {np.array_equal(app_dan_permutation(), after)}")
    bc, bc_after = book_c_worked()
    lines.append(f"  book C Fig.32 (the app's maruGenjiDisk) worked on the disk, its dan = this dan: {np.array_equal(bc_after, after)}")
    mine = [{(m.yarn, frozenset(m.passed)) for m in moves if m.hand == h} for h in range(4)]
    theirs = [{(y, frozenset(p)) for y, _, _, p in bc[2 * h:2 * h + 2]} for h in range(4)]
    lines.append(f"  book C's eight crossing moves, two an instant = the four hands, yarn by yarn and what each passes: {mine == theirs}")
    lines.append(f"  book C's sixteen tidying moves pass nothing: {all(not p for _, _, _, p in bc[8:])}")
    lines.append("  passes in a dan (V faces 1, 3; H faces 2, 4): " + ", ".join(f"{k} {v}" for k, v in over_counts(moves).items()))
    turn, off = ring_after_dan()
    lines.append("  on the ring, each yarn's turn over the dan (deg): " + " ".join(f"{math.degrees(v):+.1f}" for v in turn))
    lines.append(f"  the ring's offset from the start's places after the dan: {np.degrees(np.abs(off)).max():.2e} deg")
    return lines


if __name__ == "__main__":
    print("\n".join(describe()))
