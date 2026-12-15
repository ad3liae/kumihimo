"""Task 092: 十六平源氏組 on the round stand (the textbook p.96-97), worked thread by thread.

    .build/task075/venv/bin/python Scripts/task092/genji.py            # the hands, the dan's permutation, the checks

**The stand** (the textbook's figures, seen from above, the braider at face 3): face 1 north (奥), face 2 west, face 3
south (手前), face 4 east. Axes as Task 078's (strands.py): y east, z north, an angle about x from +y toward +z,
counter-clockwise seen from above positive. Sixteen places 22.5 deg apart, four a face; **place p holds yarn p at the
start**, numbered face by face in the book's own order of naming: face 1 west to east (左から), face 2 north to south
(奥から手前), face 3 west to east, face 4 north to south.

    face 1: 0 1 2 3   at 123.75 101.25 78.75 56.25 deg
    face 2: 4 5 6 7   at 146.25 168.75 191.25 213.75
    face 3: 8 9 10 11 at 236.25 258.75 281.25 303.75
    face 4: 12 13 14 15 at 33.75 11.25 -11.25 -33.75

**A hand moves two yarns at once** (the right hand and the left hand, "それぞれ"); they never pass each other and pass
disjoint yarns (checked), so they are worked one after the other on the ring and eased together in the first shape.
A moving yarn passes over every yarn between where it was and where it lands, going the way the book's arrow goes:
the right hand on the north side (hands 1-2) or the east side (hands 3-6), the left hand on the south or west side.
Hand 7 only spaces the yarns out again (no yarn passes another).

**On the ring** (the first shape, as Task 082's kongo): the sixteen yarns stay 22.5 deg apart; in a move the mover goes
round k places (k the yarns it passes) and each yarn it passes falls back one place. No yarn turns on average.

Units: D (the diameter of the thick yarn) where not said.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

FACES = 4
PER_FACE = 4
YARNS = FACES * PER_FACE
PLACE = 2.0 * math.pi / YARNS                    # 22.5 deg
FACE_NAMES = {1: "1面（奥）", 2: "2面（左）", 3: "3面（手前）", 4: "4面（右）"}
VERTICAL = tuple(range(0, 4)) + tuple(range(8, 12))     # faces 1 and 3: 縦方向
HORIZONTAL = tuple(range(4, 8)) + tuple(range(12, 16))  # faces 2 and 4: 横方向


def place_angle(p: int) -> float:
    """The start angle of place p (radians): face 1 from the west, ... (module docstring)."""
    face, q = divmod(p, PER_FACE)
    deg = {0: 123.75 - 22.5 * q, 1: 146.25 + 22.5 * q, 2: 236.25 + 22.5 * q, 3: 33.75 - 22.5 * q}[face]
    return math.radians(deg)


PLACE_ANGLES = np.array([place_angle(p) for p in range(YARNS)])


def ring_ccw(faces: dict[int, list[int]]) -> list[int]:
    """The yarns counter-clockwise from the south end of face 4 (-33.75 deg): face 4 south to north, face 1 east to
    west, face 2 north to south, face 3 west to east (each face in the book's order, faces 4 and 1 reversed)."""
    return faces[4][::-1] + faces[1][::-1] + faces[2] + faces[3]


def start_faces() -> dict[int, list[int]]:
    return {f: list(range((f - 1) * PER_FACE, f * PER_FACE)) for f in range(1, FACES + 1)}


# ------------------------------------------------------------------------------- the hands

@dataclass(frozen=True)
class Take:
    """One hand's take of one yarn, as the book says it."""
    hand_side: str                  # "右手" / "左手"
    face: int                       # the face it is taken from
    which: str                      # "奥" "手前" "左から2番目" "右から2番目" "左端" "右端"
    to_face: int
    where: str                      # "中央" "左端の糸の右側" "右端の糸の左側" "左端" "右端"
    turn: int                       # +1 counter-clockwise seen from above, -1 clockwise (the side the hand goes)


# The textbook p.96-97 (and the recipe book p.72, hands 1-6, the same takes: checked against its figures).
HANDS = (
    (Take("右手", 4, "奥", 2, "中央", +1), Take("左手", 4, "手前", 2, "中央", -1)),
    (Take("右手", 2, "奥", 4, "中央", -1), Take("左手", 2, "手前", 4, "中央", +1)),
    (Take("左手", 3, "左から2番目", 1, "中央", -1), Take("右手", 3, "右から2番目", 1, "中央", +1)),
    (Take("左手", 1, "左から2番目", 3, "中央", +1), Take("右手", 1, "右から2番目", 3, "中央", -1)),
    (Take("左手", 3, "左端", 1, "左端の糸の右側", -1), Take("右手", 3, "右端", 1, "右端の糸の左側", +1)),
    (Take("左手", 1, "左端", 3, "左端", +1), Take("右手", 1, "右端", 3, "右端", -1)),
)
HAND_TEXT = (
    "4面の奥の糸を右手で、手前の糸を左手で取り、それぞれ2面の中央へ",
    "2面の奥の糸を右手で、手前の糸を左手で取り、それぞれ4面の中央へ",
    "3面の左から2番目を左手で、右から2番目を右手で取り、それぞれ1面の中央へ",
    "1面の左から2番目を左手で、右から2番目を右手で取り、それぞれ3面の中央へ",
    "3面の左端を左手で1面の左端の糸の右側へ、3面の右端を右手で1面の右端の糸の左側へ",
    "1面の左端を左手で3面の左端へ、1面の右端を右手で3面の右端へ",
)


def _index(face_list: list[int], which: str) -> int:
    n = len(face_list)
    return {"奥": 0, "手前": n - 1, "左から2番目": 1, "右から2番目": n - 2, "左端": 0, "右端": n - 1}[which]


def _insert(face_list: list[int], yarn: int, where: str, partner: int | None = None) -> list[int]:
    """The face with the yarn put where the book says. Two takes of one hand to the middle of one face land side by
    side, the first take's on the side its hand comes from (the book's order of naming): the second goes just after
    the first (`partner`)."""
    out = list(face_list)
    n = len(out)
    if where == "中央":
        if n % 2:
            if partner is None or partner not in out:
                raise ValueError("no middle in an odd face")
            out.insert(out.index(partner) + 1, yarn)
        else:
            out.insert(n // 2, yarn)
    elif where == "左端の糸の右側":
        out.insert(1, yarn)
    elif where == "右端の糸の左側":
        out.insert(n - 1, yarn)
    elif where == "左端":
        out.insert(0, yarn)
    elif where == "右端":
        out.append(yarn)
    else:
        raise ValueError(where)
    return out


@dataclass(frozen=True)
class Move:
    hand: int                       # 0 .. 5
    take: Take
    yarn: int
    passed: tuple[int, ...]         # in the order it reaches them
    faces_after: tuple[tuple[int, ...], ...]   # faces 1-4 in the book's order, after the move


def passed_between(before: list[int], after: list[int], mover: int, turn: int) -> tuple[int, ...]:
    """The yarns the mover passes: walking from its old place the way it turns, every yarn up to and including the
    one that is its neighbour behind it after the move."""
    others_b = [y for y in before if y != mover]
    others_a = [y for y in after if y != mover]
    r = others_a.index(others_b[0])
    if others_a[r:] + others_a[:r] != others_b:
        raise AssertionError("a move changed the order of the yarns that stayed")
    a = after.index(mover)
    behind = after[a - 1] if turn > 0 else after[(a + 1) % len(after)]
    b = before.index(mover)
    step = 1 if turn > 0 else -1
    if before[(b - step) % len(before)] == behind:
        return ()                    # it did not pass anything
    out = []
    k = b
    while True:
        k = (k + step) % len(before)
        out.append(before[k])
        if before[k] == behind:
            return tuple(out)
        if len(out) >= len(before):
            raise AssertionError("did not land")


def work(dans: int = 1) -> tuple[list[Move], dict[int, list[int]]]:
    """The hands of `dans` dan worked on the stand (hand 7 only spaces the yarns out). (moves, faces after)."""
    faces = start_faces()
    out = []
    for d in range(dans):
        for h, takes in enumerate(HANDS):
            # both takes are read from the faces as they are before the hand
            picked = [(tk, faces[tk.face][_index(faces[tk.face], tk.which)]) for tk in takes]
            for k, (tk, yarn) in enumerate(picked):
                before = ring_ccw(faces)
                faces = {f: [y for y in faces[f] if y != yarn] for f in faces}
                faces[tk.to_face] = _insert(faces[tk.to_face], yarn, tk.where, picked[0][1] if k else None)
                after = ring_ccw(faces)
                out.append(Move(hand=6 * d + h, take=tk, yarn=yarn, passed=passed_between(before, after, yarn, tk.turn),
                                faces_after=tuple(tuple(faces[f]) for f in range(1, 5))))
            sets = [set(m.passed) | {m.yarn} for m in out[-2:]]
            if sets[0] & sets[1]:
                raise AssertionError(f"hand {h + 1}: the two takes are not apart")
        if any(len(faces[f]) != PER_FACE for f in faces):
            raise AssertionError("a face does not hold four after the dan")
    return out, faces


def dan_permutation() -> np.ndarray:
    """after[p] = the yarn at place p after one dan (yarn p at place p before it)."""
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


# ----------------------------------------------------------------------- against the other tables

def app_dan_permutation() -> np.ndarray:
    """The app's HiraGenjiSimulation.cycle endState, in this module's places: north = south, south = north,
    east = [east[1], west[0], west[3], east[2]], west = [west[1], east[0], east[3], west[2]] (each list in the
    book's order: north and south west to east, east and west north to south)."""
    f1, f2, f3, f4 = (list(range(0, 4)), list(range(4, 8)), list(range(8, 12)), list(range(12, 16)))
    north, south = f3, f1
    east = [f4[1], f2[0], f2[3], f4[2]]
    west = [f2[1], f4[0], f4[3], f2[2]]
    return np.array(north + west + south + east)


# book C Fig.20 as the app has it (BraidMethodCatalog.hiraGenjiDisk), 32 notches numbered clockwise; the resting
# notches of the board positions (diskRestingNotches: notch -> board position), and the board positions of each face
# in the book's order (HiraGenjiBoardState.initial).
BOOK_C_FIG20 = ((9, 28), (14, 27), (30, 11), (25, 12), (18, 4), (21, 3), (5, 18), (2, 21), (17, 5), (22, 2), (6, 17),
                (1, 22), (29, 30), (28, 29), (26, 25), (27, 26), (10, 9), (11, 10), (13, 14), (12, 13), (2, 1),
                (3, 2), (5, 6), (4, 5))
DISK_RESTING = {1: 15, 2: 16, 5: 1, 6: 2, 9: 3, 10: 4, 13: 5, 14: 6, 17: 7, 18: 8, 21: 9, 22: 10, 25: 11, 26: 12,
                29: 13, 30: 14}
BOARD_FACES = {1: (15, 16, 1, 2), 4: (3, 4, 5, 6), 3: (10, 9, 8, 7), 2: (14, 13, 12, 11)}


def book_c_worked() -> tuple[list[tuple[int, int, int, tuple[int, ...]]], np.ndarray]:
    """Book C Fig.20 worked on the 32-notch disk, the short way, two moves an instant (threadsPerStep 2): every move's
    (yarn, from, to, the yarns it passes), in this module's yarn numbers; and the dan's permutation (after[p])."""
    board_to_yarn = {}
    for f, bs in BOARD_FACES.items():
        for q, b in enumerate(bs):
            board_to_yarn[b] = (f - 1) * PER_FACE + q
    notch_of_board = {b: n for n, b in DISK_RESTING.items()}
    on = {notch_of_board[b]: y for b, y in board_to_yarn.items()}
    out = []
    for a, b in BOOK_C_FIG20:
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
        b = DISK_RESTING[n]
        f = next(f for f, bs in BOARD_FACES.items() if b in bs)
        after[(f - 1) * PER_FACE + BOARD_FACES[f].index(b)] = y
    return out, after


# ------------------------------------------------------------------------------- the colours

TEXTBOOK_COLOURS = {0: "藤", 1: "藤", 2: "黒", 3: "朱", 8: "藤", 9: "藤", 10: "黒", 11: "朱"}   # p.96 組みはじめ
RECIPE_COLOURS = {y: ("青 155" if y in VERTICAL else "白 169") for y in range(YARNS)}        # レシピ本 p.72


def textbook_colour(y: int) -> str:
    return TEXTBOOK_COLOURS.get(y, "サーモン")


# ---------------------------------------------------------------------------- over and inside

def over_counts(moves: list[Move]) -> dict[str, int]:
    """Every pass of a mover over a yarn, by kind: V over H, H over V, V over V, H over H."""
    kind = lambda y: "V" if y in VERTICAL else "H"  # noqa: E731
    out = {"V over H": 0, "H over V": 0, "V over V": 0, "H over H": 0}
    for m in moves:
        for q in m.passed:
            out[f"{kind(m.yarn)} over {kind(q)}"] += 1
    return out


# --------------------------------------------------------------------------- the ring (first shape)

@dataclass(frozen=True)
class RingHand:
    """One hand on the ring: where every yarn starts (unwound) and how far it turns; the movers and what they pass."""
    hand: int
    start: np.ndarray               # (16,) radians
    change: np.ndarray              # (16,) radians
    movers: tuple[int, ...]
    passed: tuple[tuple[int, ...], ...]
    turns: tuple[int, ...]


def ring_hands(dans: int) -> list[RingHand]:
    moves, _ = work(dans)
    phi = PLACE_ANGLES.copy()
    out = []
    for h in range(6 * dans):
        ms = [m for m in moves if m.hand == h]
        change = np.zeros(YARNS)
        for m in ms:
            change[m.yarn] += m.take.turn * PLACE * len(m.passed)
            for q in m.passed:
                change[q] -= m.take.turn * PLACE
        out.append(RingHand(hand=h, start=phi.copy(), change=change, movers=tuple(m.yarn for m in ms),
                            passed=tuple(m.passed for m in ms), turns=tuple(m.take.turn for m in ms)))
        phi = phi + change
        # the ring's order against the stand's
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
    """(the unwound turn of each yarn over one dan, rad; the offset of the ring from the start's places, rad: 0 when
    yarn after[p] ends at place p's angle)."""
    hands = ring_hands(1)
    end = hands[-1].start + hands[-1].change
    after = dan_permutation()
    off = np.angle(np.exp(1j * (end[after] - PLACE_ANGLES)))
    return end - PLACE_ANGLES, off


# ------------------------------------------------------------------------------------ show

def name(y: int) -> str:
    f, q = divmod(y, PER_FACE)
    side = {0: ("左端", "左2", "右2", "右端"), 1: ("奥", "奥2", "手前2", "手前"), 2: ("左端", "左2", "右2", "右端"),
            3: ("奥", "奥2", "手前2", "手前")}[f][q]
    return f"{f + 1}面{side}"


def describe() -> list[str]:
    lines = []
    moves, faces = work(1)
    lines.append("The textbook p.96-97, one dan (hand 7 spaces the yarns out):")
    for m in moves:
        tk = m.take
        lines.append(f"  hand {m.hand + 1} {tk.hand_side}: {name(m.yarn)} ({FACE_NAMES[tk.face]} の {tk.which}) -> "
                     f"{FACE_NAMES[tk.to_face]} の {tk.where}, {'counter-clockwise' if tk.turn > 0 else 'clockwise'}, "
                     f"over {len(m.passed)}: " + " ".join(name(q) for q in m.passed))
        lines.append("      faces after: " + " | ".join(" ".join(name(y) for y in fl) for fl in m.faces_after))
    after = dan_permutation()
    lines.append("  after one dan, place <- yarn: " + ", ".join(f"{name(p)} <- {name(int(after[p]))}" for p in range(YARNS)))
    lines.append(f"  every yarn back in its own place after {period()} dan")
    cyc = []
    seen = set()
    for p in range(YARNS):
        if p in seen:
            continue
        c, q = [], p
        while q not in seen:
            seen.add(q)
            c.append(q)
            q = int(np.nonzero(after == q)[0][0])    # where yarn q goes
        cyc.append(c)
    lines.append("  the yarns' rounds (yarn -> the place it goes to): "
                 + "; ".join(" -> ".join(name(q) for q in c) for c in cyc))
    col = [textbook_colour(int(after[p])) == textbook_colour(p) for p in range(YARNS)]
    lines.append(f"  colours after one dan = the start's (p.97 1段目終了): {all(col)}")
    app = app_dan_permutation()
    lines.append(f"  the app's HiraGenjiSimulation dan = this dan: {np.array_equal(app, after)}")
    bc, bc_after = book_c_worked()
    lines.append(f"  book C Fig.20 (the app's hiraGenjiDisk) worked on the disk, its dan = this dan: {np.array_equal(bc_after, after)}")
    mine = [{(m.yarn, frozenset(m.passed)) for m in moves if m.hand == h} for h in range(6)]
    theirs = [{(y, frozenset(p)) for y, _, _, p in bc[2 * h:2 * h + 2]} for h in range(6)]
    lines.append("  book C's twelve crossing moves, two an instant = this dan's six hands, yarn by yarn and what each "
                 f"passes: {mine == theirs} (book C names the two of hands 3-6 right hand first)")
    lines.append(f"  book C's twelve tidying moves pass nothing: {all(not p for _, _, _, p in bc[12:])}")
    vert = all(after[p] in VERTICAL and (after[p] < 4) != (p < 4) for p in VERTICAL)
    lines.append(f"  every vertical yarn changes face (レシピ本 p.72 「縦方向の糸がすべて向い合う糸と入れ替わる」): {vert}")
    oc = over_counts(moves)
    lines.append("  passes in a dan: " + ", ".join(f"{k} {v}" for k, v in oc.items()))
    turn, off = ring_after_dan()
    lines.append("  on the ring, each yarn's turn over the dan (deg): " + " ".join(f"{math.degrees(v):+.1f}" for v in turn))
    lines.append(f"  the ring's offset from the start's places after the dan: {np.degrees(np.abs(off)).max():.2e} deg")
    return lines


if __name__ == "__main__":
    print("\n".join(describe()))
