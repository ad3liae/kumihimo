"""Task 078: the four stages a braid is built from. Types only; braid.py builds and solves.

    1. Silk     one filament: a chain of capsules of diameter d_f, nodes about s apart (Task 075)
    2. Bundle   N silks; at an end, the best known packing of N circles in a circle (Task 075)
    3. Yarn     one bobbin's worth (玉1つぶん), one of two kinds:
                  Untwisted  one bundle of N silks (the default)
                  TwoPly     two bundles of N/2 silks twisted together as in Task 077
    4. Braid    k yarns and a method: which yarn goes where, which way round, over what

Stage 4 asks a yarn only for what every kind has (how many silks, the circle round its end,
its section in its own frame), so a braid is solved by the same code whatever its yarns are.

Units: d_f = 1 (the Silk keeps the gauge's d_f in mm for the screen). Axes: x along the
braid, from its old end (-L/2) toward the braiding point (+L/2). Seen from above the stand
(from +x looking back), y is east (right) and z north (up); an angle about the x axis is
measured from +y toward +z, so counter-clockwise seen from above is positive.

A yarn's own frame at a point of its path: (radial, tangential) = (e_r, e_t), e_r pointing
from the braid's axis out through the yarn's centre, e_t = e_r turned a quarter turn
counter-clockwise; (e_r, e_t, +x) is right-handed. A yarn section is given in that frame.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_HERE, "..", "task075"))   # after this folder: both have a view.py
import bundle as b075  # noqa: E402

DEFAULT_TWIST = 0.25            # turns per D of a two-ply yarn (Task 077's L = 8 D, T = 2)
UNTWISTED = "untwisted"
TWO_PLY = "two-ply"
KINDS = (UNTWISTED, TWO_PLY)
KIND_NAMES = {UNTWISTED: "撚り無し", TWO_PLY: "2本撚り"}


def rotate(points: np.ndarray, angle) -> np.ndarray:
    """(..., 2) points turned by angle (the first axis toward the second)."""
    c, s = np.cos(angle), np.sin(angle)
    p, q = points[..., 0], points[..., 1]
    return np.stack([c * p - s * q, s * p + c * q], axis=-1)


# ------------------------------------------------------------------ stage 1: silk

@dataclass(frozen=True)
class Silk:
    """One silk filament: a chain of capsules (Task 075). Lengths in d_f."""
    diameter_mm: float              # d_f in mm, from the gauge (provisional, Task 075)
    spacing: float = 1.0            # the requested node spacing s, in d_f
    gauge_name: str = ""


# ---------------------------------------------------------------- stage 2: bundle

@dataclass(frozen=True)
class Bundle:
    """N silks, held at an end in the best known packing of N circles (Task 075)."""
    silk: Silk
    filaments: int                  # N

    @property
    def diameter(self) -> float:
        """D of this bundle: the circle round its end, in d_f."""
        return b075.round_ratio(self.filaments)

    def section(self) -> np.ndarray:
        """(N, 2): the end packing about the centre of its circle, in (radial, tangential).
        Task 075's packing lies widest along its y; that axis is laid along e_t (a quarter
        turn, not a mirror), so a bundle lies widest along the braid's surface."""
        sec = b075.cross_section(self.filaments, None, 1.0)
        c = sec.centres
        if sec.enclosing_centre is not None:
            c = c - np.array(sec.enclosing_centre)
        return np.column_stack([-c[:, 1], c[:, 0]])

    @property
    def note(self) -> str:
        return b075.cross_section(self.filaments, None, 1.0).note


# ------------------------------------------------------------------ stage 3: yarn

@dataclass(frozen=True)
class Untwisted:
    """A yarn of one bundle (撚り無し)."""
    bundle: Bundle
    kind: str = field(default=UNTWISTED, init=False)

    @property
    def filaments(self) -> int:
        return self.bundle.filaments

    @property
    def plies(self) -> int:
        return 1

    @property
    def ply_of(self) -> np.ndarray:
        """(filaments,): which ply each silk belongs to."""
        return np.zeros(self.filaments, dtype=int)

    @property
    def diameter(self) -> float:
        """The circle round the yarn's end section, in d_f."""
        return self.bundle.diameter

    def section(self, along: float = 0.0) -> np.ndarray:
        """(filaments, 2) in the yarn's own frame, at x-distance `along` (d_f) from the
        left end: the same everywhere (nothing twists it)."""
        return self.bundle.section()

    @property
    def label(self) -> str:
        return f"撚り無し（絹糸 {self.filaments} 本の束1本）"

    @property
    def key(self) -> str:
        """Every input of the yarn, for a file name."""
        return f"{self.kind}{self.filaments}"


@dataclass(frozen=True)
class TwoPly:
    """A yarn of two bundles of N/2 silks twisted together (2本撚り, Task 077).

    At the left end the two bundles' circles sit side by side along e_t, touching at the
    yarn's centre; Q is P turned half way round the centre (Task 077's ends). Along the
    yarn the pair turns right-handedly about the direction of travel (Z, as Task 077's
    T > 0) by `twist` turns per `unit` of x (D of the untwisted yarn of all N silks)."""
    half: Bundle                    # one ply: N/2 silks
    twist: float = DEFAULT_TWIST    # turns per unit
    unit: float = 1.0               # D of the untwisted yarn of 2 N/2 silks, in d_f
    kind: str = field(default=TWO_PLY, init=False)

    @property
    def filaments(self) -> int:
        return 2 * self.half.filaments

    @property
    def plies(self) -> int:
        return 2

    @property
    def ply_of(self) -> np.ndarray:
        return np.repeat([0, 1], self.half.filaments)

    @property
    def diameter(self) -> float:
        return 2.0 * self.half.diameter

    def base(self) -> np.ndarray:
        a = self.half.section() + np.array([0.0, -self.half.diameter / 2.0])
        return np.concatenate([a, -a])

    def section(self, along: float = 0.0) -> np.ndarray:
        return rotate(self.base(), 2.0 * math.pi * self.twist * along / self.unit)

    @property
    def label(self) -> str:
        return (f"2本撚り（絹糸 {self.half.filaments} 本の束2本、Z、{self.twist:g} 回/D）")

    @property
    def key(self) -> str:
        return f"{self.kind}{self.filaments}_tw{self.twist:g}"


def make_yarn(kind: str, n: int, silk: Silk, twist: float = DEFAULT_TWIST):
    """A yarn of n silks of this kind ("untwisted" or "two-ply"; two-ply needs an even n)."""
    if kind == UNTWISTED:
        return Untwisted(Bundle(silk, n))
    if kind == TWO_PLY:
        if n % 2:
            raise ValueError(f"a two-ply yarn needs an even number of silks, got {n}")
        return TwoPly(Bundle(silk, n // 2), twist=twist, unit=b075.round_ratio(n))
    raise ValueError(f"kind must be one of {KINDS}, got {kind!r}")


# ----------------------------------------------------------------- stage 4: braid

@dataclass(frozen=True)
class Move:
    """In one hand, the yarn at slot `start` goes to slot `end`, turning about the braid's
    axis the way `turn` says (+1 counter-clockwise seen from above, -1 clockwise), and
    passes over every yarn that stays in a slot on its way."""
    start: int
    end: int
    turn: int


@dataclass(frozen=True)
class BraidMethod:
    name: str
    source: str
    slots: tuple[float, ...]        # the angle of each slot about x (from +y toward +z)
    slot_names: tuple[str, ...]
    hands: tuple[tuple[Move, ...], ...]   # one cycle; the cycle repeats

    @property
    def yarns(self) -> int:
        return len(self.slots)

    def sweep(self, move: Move) -> float:
        """The angle the moving yarn turns through (signed)."""
        a, b = self.slots[move.start], self.slots[move.end]
        if move.turn > 0:
            d = (b - a) % (2.0 * math.pi)
            return d if d > 1e-12 else 2.0 * math.pi
        d = (a - b) % (2.0 * math.pi)
        return -(d if d > 1e-12 else 2.0 * math.pi)


# bookA p.56 (丸四つ組), read from the arrows of the figures 1 and 2 (seen from above):
# hand 1, the right hand takes the north yarn down the east side to the south and the
# left hand the south yarn up the west side to the north (both clockwise); hand 2, the
# left hand takes the east yarn over the north side to the west and the right hand the
# west yarn under the south side to the east (both counter-clockwise). Task 054's
# maruYotsuDisk: [[1 -> 3, 3 -> 1], [2 -> 4, 4 -> 2]].
NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
MARU_YOTSU = BraidMethod(
    name="丸四つ組",
    source="bookA p.56（かわいい組ひもの教科書）",
    slots=(math.pi / 2.0, 0.0, -math.pi / 2.0, math.pi),
    slot_names=("北", "東", "南", "西"),
    hands=((Move(NORTH, SOUTH, -1), Move(SOUTH, NORTH, -1)),
           (Move(EAST, WEST, +1), Move(WEST, EAST, +1))),
)


@dataclass(frozen=True)
class Braid:
    """k yarns on the stand (yarn i starts in slot i) braided by a method: c cycles of
    length lam each, so L = c lam. Lengths in d_f."""
    yarns: tuple
    method: BraidMethod
    cycle: float                    # lambda, in d_f
    cycles: int                     # c
    silk: Silk
    unit: float                     # D: the round diameter of an untwisted yarn of N silks

    @property
    def length(self) -> float:
        return self.cycle * self.cycles

    @property
    def filaments(self) -> int:
        return sum(y.filaments for y in self.yarns)

    @property
    def yarn_kind(self) -> str:
        kinds = {y.kind for y in self.yarns}
        return kinds.pop() if len(kinds) == 1 else "mixed"


def make_braid(n: int = 10, kind: str = UNTWISTED, cycle_in_d: float = 2.0, cycles: int = 4,
               twist: float = DEFAULT_TWIST, spacing: float = 1.0,
               method: BraidMethod = MARU_YOTSU) -> Braid:
    """A braid of the method's number of yarns, each of n silks of this kind, with the
    cycle lambda in D (the round diameter of an untwisted yarn of n silks)."""
    g = b075.gauge_for(n)
    silk = Silk(diameter_mm=g.diameter, spacing=spacing, gauge_name=g.name)
    unit = b075.round_ratio(n)
    yarns = tuple(make_yarn(kind, n, silk, twist) for _ in range(method.yarns))
    return Braid(yarns=yarns, method=method, cycle=cycle_in_d * unit, cycles=int(cycles),
                 silk=silk, unit=unit)
