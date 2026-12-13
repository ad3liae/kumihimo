"""Task 082: 八つ金剛組 on the disk (the textbook p.37 8S, p.36 8Z), and the braid's first shape.

    .build/task075/venv/bin/python Scripts/task082/kongo.py            # the procedure worked on the disk, and the first shape

**The procedure is the app's table, read as the book prints it.** `BraidMethodCatalog.swift`'s
`yatsuKongoSDisk` / `yatsuKongoZDisk` (`BookDiskKongo.cycle`): the starting slits 4・5, 12・13, 20・21,
28・29 (`yatsuKongoStartingSlits`, yarn i in the i-th of them), one printed dan of four moves, and the
next dan the same moved round by the drift (+1 for 8S, -1 for 8Z; the disk's slits are numbered
clockwise, slit 4.5 at the top). One cycle is two dan: every yarn moved once. **A printed figure is one
move and one instant** (the app's `.oneThreadAnInstant`): the moves of a dan are worked one after the
other, as the four figures are. A moving yarn goes the short way round (14 slits) and passes over every
yarn it reaches on the way (the textbook's figures: the arrow crosses the pair on that side, both of it).

**The braid's first shape keeps the disk's order on a ring of eight equally spaced places.** On the disk a
pair sits in two neighbouring slits (11.25 deg apart), which as yarns of diameter D would overlap; the
braid has them side by side. So between moves the eight yarns are on a ring 45 deg apart, in the disk's
order, and the ring turns as the disk's yarns turn on average: in a move the mover goes round k places (k
the yarns it passes, 2 here), each yarn it passes falls back one place to make room, and the whole ring
turns by the disk's mean turn, (the mover's sweep on the disk) / 8 = 157.5 / 8 deg for 8S. After a cycle
every yarn is in its own place again and the ring has turned 157.5 deg (8S counter-clockwise seen from
above), exactly as the disk's yarns have (each moved -14 slits once). The ends' ring (the left end, 地)
is the starting places; the right end (天) the same ring turned c x 157.5 deg.

Within a move (Task 078's `plan`, the same easing and the same in-and-out): the mover goes out to
R_out and turns by its own change; every other yarn turns by its own change at R_in. All of them turn
with the same ease(u), so the mover passes each yarn it passes once and no other (checked).

Units: d_f = 1. Axes as Task 078's (strands.py): x along the braid from the old end (地, -L/2) to the
braiding point (天, +L/2); y east, z north; an angle about x from +y toward +z, counter-clockwise seen
from above the stand (from +x) positive.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task081"))
import silks as sk  # noqa: E402  (puts Task 079's and 078's folders on sys.path too)

br, st = sk.br, sk.st
b075 = st.b075

NOTCHES = 32                                    # BookDiskKongo.notchCount
NOTCH = 2.0 * math.pi / NOTCHES
SLIT_AT_TOP = 4.5                               # BookDiskKongo.slitAtTheTop
STARTING_SLITS = (4, 5, 12, 13, 20, 21, 28, 29)  # BraidMethodCatalog.yatsuKongoStartingSlits
PLACES = len(STARTING_SLITS)
PLACE = 2.0 * math.pi / PLACES                  # 45 deg between the ring's places
CYCLES = 4
PER_HAND_YARNS = 8                              # stage one's planes a move: 64 a cycle (Task 078: 24 a hand, 2
                                                # hands a cycle, 48; at 12 a hand, 24 a cycle, its tubes kinked).
                                                # The first shape's mover turns 13.7 deg a plane; the solved
                                                # yarns 2.5 deg on average. At 16 a move each L-BFGS-B iteration
                                                # cost twice as much and no rung converged in 4000 (solve.py)
PER_HAND = int(os.environ.get("KONGO_PER_HAND", "3"))   # stage two's planes a move, at least: 24 a cycle,
                                                # the same planes for each crossing a yarn makes as Task 078's
                                                # 12 a cycle (a yarn there crosses 2 a cycle, here 4). Too few for
                                                # kongo (the results); --per-hand 8 (stage one's) in solve.py,
                                                # measure.py and sheets.py sets it, through the environment so
                                                # that the processes of --jobs get it too
MARGIN = br.MARGIN


def wrapped(n: int) -> int:
    return (n - 1) % NOTCHES + 1


def short_way(start: int, end: int) -> int:
    """BookDiskKongo.shortWay: slits from start to end the short way, + clockwise."""
    forward = (end - start) % NOTCHES
    return forward if 2 * forward <= NOTCHES else forward - NOTCHES


def notch_angle(n: float) -> float:
    """The slit's angle about x (from +y toward +z, counter-clockwise seen from above): slit 4.5 at
    the top (north, +z), the numbers running clockwise."""
    return math.pi / 2.0 - (n - SLIT_AT_TOP) * NOTCH


def ring_radius(diameter: float, angles) -> float:
    """The least radius at which circles of this diameter at these angles do not overlap: set by the
    narrowest gap. (Task 078's `braid.ring_radius` divides by the widest gap's chord, which is the same
    when the gaps are equal, as they always were there; seven stayers here leave one gap twice as wide.)"""
    a = np.sort(np.mod(np.asarray(angles, dtype=float), 2.0 * math.pi))
    if len(a) < 2:
        return 0.0
    gaps = np.diff(np.concatenate([a, [a[0] + 2.0 * math.pi]]))
    return float(diameter / (2.0 * np.sin(np.minimum(gaps, math.pi) / 2.0).min()))


def mirror_slit(n: int) -> int:
    """The mirror y -> -y (east and west swapped) on the disk: the slit at pi - (its angle)."""
    return wrapped(int(2 * SLIT_AT_TOP) - n)


def ring_angles() -> np.ndarray:
    """The ends' ring: yarn i (starting in STARTING_SLITS[i]) at the i-th of eight places 45 deg
    apart, clockwise from the north pair's west place; each pair astride its compass point."""
    return math.pi / 2.0 + PLACE / 2.0 - PLACE * np.arange(PLACES)


# ------------------------------------------------------------------------- the method

@dataclass(frozen=True)
class DiskMethod:
    """A spiral of the disk book (BookDiskKongo.cycle): a printed dan and its drift."""
    name: str
    key: str                                    # "8S" or "8Z"
    source: str
    printed_dan: tuple[tuple[int, int], ...]
    drift: int                                  # slits a dan, + clockwise
    starting_slits: tuple[int, ...] = STARTING_SLITS

    @property
    def yarns(self) -> int:
        return len(self.starting_slits)

    @property
    def slots(self) -> tuple[float, ...]:
        """The ends' ring (the left end's)."""
        return tuple(float(a) for a in ring_angles())

    @property
    def slot_names(self) -> tuple[str, ...]:
        side = {0: "北", 1: "北", 2: "東", 3: "東", 4: "南", 5: "南", 6: "西", 7: "西"}
        return tuple(f"{side[i]}{s}" for i, s in enumerate(self.starting_slits))

    def dan(self, k: int) -> tuple[tuple[int, int], ...]:
        """BookDiskKongo.dan: the printed dan moved round k dan's worth of drift."""
        return tuple((wrapped(a + self.drift * k), wrapped(b + self.drift * k)) for a, b in self.printed_dan)

    @property
    def hands(self) -> tuple[tuple[tuple[int, int]], ...]:
        """One cycle (two dan), a move a hand: what Task 078's code counts (len) as the hands of a cycle."""
        return tuple((mv,) for k in range(2) for mv in self.dan(k))

    def moves(self, cycles: int) -> list[tuple[int, int]]:
        return [mv for k in range(2 * cycles) for mv in self.dan(k)]


YATSU_KONGO_S = DiskMethod(
    name="八つ金剛組（8S-スパイラル）", key="8S",
    source="教科書 p.37（アプリの yatsuKongoSDisk: 刷られた1段とずれ +1）",
    printed_dan=((20, 6), (4, 22), (12, 30), (28, 14)), drift=+1)
YATSU_KONGO_Z = DiskMethod(
    name="八つ金剛組（8Z-スパイラル）", key="8Z",
    source="教科書 p.36（アプリの yatsuKongoZDisk: 刷られた1段とずれ -1）",
    printed_dan=((5, 19), (21, 3), (29, 11), (13, 27)), drift=-1)
METHODS = {m.key: m for m in (YATSU_KONGO_S, YATSU_KONGO_Z)}


# ---------------------------------------------------------------------- on the disk

@dataclass(frozen=True)
class DiskMove:
    """One move worked on the disk."""
    index: int                                  # 0, 1, ... in order
    mover: int                                  # the yarn (by its starting slit's index)
    start: int                                  # slit
    end: int                                    # slit
    slits: int                                  # BookDiskKongo.shortWay: + clockwise
    passed: tuple[int, ...]                     # the yarns it passes over, in the order it reaches them
    order_after: tuple[int, ...]                # the yarns clockwise from slit 1 after the move

    @property
    def turn(self) -> int:
        """+1 counter-clockwise seen from above, -1 clockwise."""
        return -int(np.sign(self.slits))


def work(method: DiskMethod, cycles: int) -> tuple[list[DiskMove], dict[int, int]]:
    """The moves of c cycles worked on the disk, one figure at a time; and where every yarn is at the end
    (yarn -> slit)."""
    on = {slit: i for i, slit in enumerate(method.starting_slits)}
    out = []
    for j, (a, b) in enumerate(method.moves(cycles)):
        if a not in on or b in on:
            raise ValueError(f"{method.key} move {j}: {a} -> {b} is not a move of the disk as it stands")
        w = short_way(a, b)
        step = int(np.sign(w))
        passed = tuple(on[wrapped(a + step * q)] for q in range(1, abs(w)) if wrapped(a + step * q) in on)
        yarn = on.pop(a)
        on[b] = yarn
        out.append(DiskMove(index=j, mover=yarn, start=a, end=b, slits=w, passed=passed,
                            order_after=tuple(on[s] for s in sorted(on))))
    return out, {i: s for s, i in on.items()}


def turn_per_cycle(method: DiskMethod) -> np.ndarray:
    """(yarns,): how far each yarn turns about the braid's axis in a cycle, radians, counter-clockwise
    positive: on the disk (BookDiskKongo's `travelled`, slits a round) and so on the ring."""
    moves, _ = work(method, 1)
    out = np.zeros(method.yarns)
    for mv in moves:
        out[mv.mover] += -mv.slits * NOTCH
    return out


# --------------------------------------------------------------- the app's stand table

def app_stand_table(method: DiskMethod) -> list[tuple[int, int, int]]:
    """BookDiskKongo.rounds for one cycle (BookDiskKongo.cycle: one round of two steps, a step a dan),
    in Python: the app's table on the eight-place stand (place p at notch 4p - 3 of 32): (thread, from
    notch, to notch) in order, the first moves then the tidying. Threads are 1-8 as the app numbers them
    (by the place they start at). The places are worked out after each dan, as the app does: the threads
    that did not move in the dan keep their places, and that fixes where the order starts."""
    places = method.yarns
    stand = 4 * places
    on_disk = {slit: i + 1 for i, slit in enumerate(method.starting_slits)}
    place_of = {t: t for t in range(1, places + 1)}
    start_place = dict(place_of)
    braided: list[int] = []
    travelled: dict[int, int] = {}
    for step in (method.dan(0), method.dan(1)):
        movers = []
        for a, b in step:
            thread = on_disk.pop(a)
            if b in on_disk:
                raise ValueError(f"{a} -> {b}: the slit is taken")
            on_disk[b] = thread
            travelled[thread] = travelled.get(thread, 0) + short_way(a, b)
            movers.append(thread)
        order = [on_disk[s] for s in sorted(on_disk)]
        stayed = [k for k, t in enumerate(order) if t not in movers]
        first = stayed[0]
        offset = place_of[order[first]] - 1 - first
        new_place = {t: (k + offset) % places + 1 for k, t in enumerate(order)}
        if any(new_place[order[k]] != place_of[order[k]] for k in stayed):
            raise AssertionError("the threads that stayed do not keep their places")
        place_of = new_place
        braided += [t for t in movers if t not in braided]

    def resting(p: int) -> int:
        return 4 * p - 3

    def landing(t: int, p: int) -> int:
        return (resting(p) - (-1 if travelled[t] < 0 else 1) - 1) % stand + 1

    out = [(t, resting(start_place[t]), landing(t, place_of[t])) for t in braided]
    out += [(t, landing(t, place_of[t]), resting(place_of[t])) for t in braided]
    return out


def app_stand_passes(method: DiskMethod) -> list[tuple[int, tuple[int, ...]]]:
    """The app's stand table worked move by move: each thread's first move (thread, the threads it passes
    over the short way), in the app's numbering 1-8."""
    table = app_stand_table(method)
    stand = 4 * method.yarns
    on = {4 * p - 3: p for p in range(1, method.yarns + 1)}
    out = []
    for k, (t, a, b) in enumerate(table):
        forward = (b - a) % stand
        w = forward if 2 * forward <= stand else forward - stand
        step = int(np.sign(w))
        passed = tuple(on[(a + step * q - 1) % stand + 1] for q in range(1, abs(w))
                       if (a + step * q - 1) % stand + 1 in on)
        on[b] = on.pop(a)
        if k < method.yarns:
            out.append((t, passed))
    return out


# ------------------------------------------------------------------- the first shape

@dataclass(frozen=True)
class RingMove:
    """One move on the ring: where every yarn starts (unwound angle) and how far it turns."""
    disk: DiskMove
    start: np.ndarray                           # (yarns,) radians
    change: np.ndarray                          # (yarns,) radians


def ring_moves(method: DiskMethod, cycles: int) -> list[RingMove]:
    """The disk's moves on the ring of eight places (module docstring), checked against the disk's order."""
    moves, _ = work(method, cycles)
    phi = ring_angles().astype(float)
    out = []
    for mv in moves:
        mean = -mv.slits * NOTCH / method.yarns          # the disk's yarns turn this much on average
        change = np.full(method.yarns, mean)
        change[mv.mover] += mv.turn * PLACE * len(mv.passed)
        for p in mv.passed:
            change[p] -= mv.turn * PLACE
        out.append(RingMove(disk=mv, start=phi.copy(), change=change))
        phi = phi + change
        # the ring's order, clockwise from the top (as the disk's slits run), against the disk's
        clockwise = np.mod(math.pi / 2.0 - phi, 2.0 * math.pi)
        ring_order = tuple(int(i) for i in np.argsort(clockwise))
        disk_order = mv.order_after
        r = ring_order.index(disk_order[0])
        if ring_order[r:] + ring_order[:r] != disk_order:
            raise AssertionError(f"move {mv.index}: the ring's order {ring_order} is not the disk's {disk_order}")
        gaps = np.diff(np.sort(np.mod(phi, 2.0 * math.pi)))
        if not np.allclose(gaps, PLACE):
            raise AssertionError(f"move {mv.index}: the ring's places are not 45 deg apart")
    return out


def make_braid(n: int, lam: float, method: DiskMethod = YATSU_KONGO_S, spacing: float = 1.0,
               cycles: int = CYCLES) -> st.Braid:
    """Eight untwisted yarns of n silks (Task 081's bundle: any N with a packing), lambda in D."""
    unit = sk.round_ratio(n)
    silk = st.Silk(diameter_mm=b075.PROVISIONAL_THREAD_DIAMETER_MM / unit, spacing=spacing, gauge_name=f"仮{n}本")
    yarns = tuple(st.Untwisted(sk.Bundle(silk, n)) for _ in range(method.yarns))
    return st.Braid(yarns=yarns, method=method, cycle=lam * unit, cycles=int(cycles), silk=silk, unit=unit)


def hands_of(braid: st.Braid) -> int:
    return len(braid.method.hands) * braid.cycles


def yarn_stations(braid: st.Braid) -> np.ndarray:
    """Stage one's planes: PER_HAND_YARNS a move."""
    return np.linspace(-braid.length / 2.0, braid.length / 2.0, PER_HAND_YARNS * hands_of(braid) + 1)


def silk_stations(braid: st.Braid) -> np.ndarray:
    """Stage two's planes: Task 081's rule (the whole number nearest L / s, at least PER_HAND a move, a
    whole number in every move), with PER_HAND = 3."""
    hands = hands_of(braid)
    k = max(round(braid.length / braid.silk.spacing), PER_HAND * hands)
    k = hands * math.ceil(k / hands - 1e-9)
    return np.linspace(-braid.length / 2.0, braid.length / 2.0, k + 1)


def plan(braid: st.Braid, stations: np.ndarray | None = None, margin: float = MARGIN) -> br.Plan:
    """The procedure's first shape on the ring (module docstring), as Task 078's Plan: every yarn's centre
    (angle unwound, distance from the axis) at every plane, and every crossing the procedure makes."""
    m = braid.method
    t = yarn_stations(braid) if stations is None else stations
    hands = hands_of(braid)
    h_len = braid.length / hands
    dy = max(y.diameter for y in braid.yarns)
    r0 = ring_radius(dy, m.slots)
    k = m.yarns
    psi = np.zeros((k, len(t)))
    rho = np.zeros((k, len(t)))
    moving = np.zeros((k, len(t)), dtype=bool)
    crossings = []
    r_in = r_out = r0
    for j, rm in enumerate(ring_moves(m, braid.cycles)):
        mv = rm.disk
        stayers = [i for i in range(k) if i != mv.mover]
        # (within the move every gap between stayers stays 45 deg or more: the yarns the mover passes
        # fall back into its place as it goes, all with the same ease)
        hin = max(ring_radius(dy * (1.0 + margin), rm.start[stayers]),
                  ring_radius(dy * (1.0 + margin), (rm.start + rm.change)[stayers]),
                  dy * (1.0 + margin) / 2.0)
        hout = hin + dy * (1.0 + margin)
        r_in, r_out = (hin, hout) if j == 0 else (max(r_in, hin), max(r_out, hout))
        x0 = -braid.length / 2.0 + j * h_len
        last = j == hands - 1
        sel = (t >= x0 - 1e-9) & ((t <= x0 + h_len + 1e-9) if last else (t < x0 + h_len - 1e-9))
        u = np.clip((t[sel] - x0) / h_len, 0.0, 1.0)
        bump = np.sin(math.pi * u)
        g = br.ease(u)
        for i in range(k):
            psi[i, sel] = rm.start[i] + rm.change[i] * g
            if i == mv.mover:
                rho[i, sel] = r0 + (hout - r0) * bump
                moving[i, sel] = True
            else:
                rho[i, sel] = r0 - (r0 - hin) * bump
        # every pair whose angles meet in this move: the mover over each yarn it passes, and nothing else
        for q in stayers:
            d0 = rm.start[mv.mover] - rm.start[q]
            d1 = d0 + rm.change[mv.mover] - rm.change[q]
            levels = [L for L in range(math.floor(min(d0, d1) / (2 * math.pi)) - 1,
                                       math.ceil(max(d0, d1) / (2 * math.pi)) + 2)
                      if min(d0, d1) < 2.0 * math.pi * L < max(d0, d1)]
            if (q in mv.passed) != (len(levels) == 1) or len(levels) > 1:
                raise AssertionError(f"move {j}: yarn {mv.mover} and yarn {q} meet {len(levels)} times "
                                     f"(passed: {q in mv.passed})")
            if levels:
                frac = (2.0 * math.pi * levels[0] - d0) / (d1 - d0)
                crossings.append(br.PlannedCrossing(hand=j, cycle=j // len(m.hands), over=mv.mover, under=q,
                                                    x=x0 + br._ease_inverse(frac) * h_len, level=levels[0]))
        # and no two stayers meet (they all turn with the same ease; a stayer's change differs by 45 deg at most)
    crossings.sort(key=lambda c: (c.x, c.over, c.under))
    return br.Plan(stations=t, psi=psi, rho=rho, moving=moving, crossings=tuple(crossings),
                   slots_at_end=tuple(range(k)), r0=r0, r_in=r_in, r_out=r_out, hand_length=h_len)


def mirror_yarns(method: DiskMethod) -> tuple[int, ...]:
    """SIGMA for the mirror y -> -y between 8S and 8Z (the same starting slits): the yarn in slit s goes to
    the yarn in slit mirror_slit(s)."""
    idx = {s: i for i, s in enumerate(method.starting_slits)}
    return tuple(idx[mirror_slit(s)] for s in method.starting_slits)


# ------------------------------------------------------------------------------- show

def describe_disk(method: DiskMethod, cycles: int = 1) -> str:
    moves, end = work(method, cycles)
    names = method.slot_names
    lines = [f"{method.name}  {method.source}"]
    for mv in moves:
        lines.append(f"  move {mv.index + 1}: {names[mv.mover]} {mv.start} -> {mv.end} "
                     f"({abs(mv.slits)} slits {'counter-clockwise' if mv.turn > 0 else 'clockwise'}), over "
                     + ", ".join(names[p] for p in mv.passed))
    turns = turn_per_cycle(method) / (2.0 * math.pi)
    lines.append("  turns a cycle on the disk: " + " ".join(f"{v:+.4f}" for v in turns))
    lines.append("  after the cycle: " + ", ".join(f"{names[i]} at {end[i]}" for i in range(method.yarns)))
    return "\n".join(lines)


def main() -> None:
    for method in (YATSU_KONGO_S, YATSU_KONGO_Z):
        print(describe_disk(method))
        print("  the app's stand table (8 places): "
              + ", ".join(f"{t}: {a}->{b}" for t, a, b in app_stand_table(method)[:method.yarns]))
        print("  worked on the stand, the first moves: "
              + "; ".join(f"{t} over {','.join(map(str, p)) or '-'}" for t, p in app_stand_passes(method)))
        b = make_braid(10, 3.0, method)
        pl = plan(b)
        print(f"  first shape N = 10, lambda = 3 D, c = {b.cycles}: R0 {pl.r0 / b.unit:.3f} D, R_in {pl.r_in / b.unit:.3f} D, "
              f"R_out {pl.r_out / b.unit:.3f} D, {len(pl.stations) - 1} planes, {len(pl.crossings)} crossings; "
              f"end to end each yarn turns {' '.join(f'{v:+.3f}' for v in (pl.psi[:, -1] - pl.psi[:, 0]) / (2 * math.pi))}")
        print()


if __name__ == "__main__":
    main()
