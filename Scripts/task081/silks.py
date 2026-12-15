"""Task 081: the braid of Task 078 with more silks to a yarn and finer nodes.

Task 078's four stages (Scripts/task078/strands.py) are used as they are; only the bundle's end
learns N = 37 and 61 (Task 075's table stops at 30; packings.json here, from Packomania), and the
braid is built with the node spacing s and the orientation as inputs.

**D stays the unit.** A yarn is one bundle of N silks (untwisted); D is its round end, D = R(N) d_f
(R the best known packing's ratio). lambda is in D, so with more silks the braid is as large and its
silks are finer: d_f = D / R(N). In the code d_f = 1, as in Task 075-080, so D in d_f grows with N.

**Two node spacings, one of each stage.**

- Stage one (the yarns as round tubes, Task 078) has 24 node planes a hand whatever s and N are
  (`yarn_stations`): it is Task 078's stage one, which in units of the tube does not depend on N
  (everything in it scales with D), so it is solved once for each lambda and kept (Task 078's own
  solves of N = 10, read from Task 078's cache, are used). Task 078's `stations_of` gives the same
  192 planes for every row it solved (L / s < 192 there); with s = 0.5 d_f and N = 37 it would not.
- Stage two (the silks) has the planes `silk_stations`: at s = d_f Task 078's `stations_of(braid, 6)`
  (the whole number nearest L / d_f, at least 6 a hand, a whole number in every hand); at s = 0.5 d_f
  exactly twice as many (1 / s times as many, rounded up to a whole number in every hand), so every
  capsule is cut in two. Task 078's rule with s = 0.5 put in would not double them: its floor of 6 a hand
  set the planes at lambda = 2 and 3 D for N = 10 (L / d_f below it: 64 planes instead of 48 at 2 D, not
  96), and its rounding to whole hands gives 120 for N = 19 at 3 D where s = d_f gives 64.

**Orientation.** `text` (the default, the author's decision of 2026-12-13 after Task 080): the text's
way, Task 078's MARU_YOTSU (seen from above the stand the vertical pair turns clockwise, the
horizontal pair counter-clockwise). `photo` is its mirror (Task 079's `mirror`, y -> -y), never
solved here.
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task079"))
import handedness as hd  # noqa: E402  (puts Task 078's folder on sys.path too)

br, st = hd.br, hd.st
b075 = st.b075
TEXT, PHOTO = hd.TEXT, hd.PHOTO
ORIENTATIONS = (TEXT, PHOTO)
ORIENTATION_NAMES = {TEXT: "本文どおり（教科書 p.52、Task 078）", PHOTO: "写真 b の向き（本文の鏡、Task 079）"}
PACKINGS_PATH = os.path.join(_HERE, "packings.json")
CYCLES = 4
PER_HAND_YARNS = br.PER_HAND_YARNS          # 24
PER_HAND = br.PER_HAND                      # 6


# ------------------------------------------------------------------ the round end

@lru_cache(maxsize=1)
def _table() -> dict:
    with open(PACKINGS_PATH, encoding="utf-8") as f:
        return json.load(f)


def known_packing(n: int) -> b075.KnownPacking | None:
    """Task 075's packing of n circles, or this folder's (37, 61), or None."""
    p = b075.known_packing(n)
    if p is not None:
        return p
    e = _table()["packings"].get(str(n))
    if e is None or not e["matches_known"]:
        return None
    return b075.KnownPacking(n=n, centres=np.array(e["centres"], dtype=float), ratio=e["ratio"],
                             known_ratio=e["known_ratio"], proven=e["proven_optimal_on_packomania"],
                             source=_table()["source"])


def round_ratio(n: int) -> float:
    """D / d_f."""
    p = known_packing(n)
    if p is None:
        raise ValueError(f"no best known packing of {n} circles here (Task 075: 1-30; Task 081: 37, 61)")
    return p.ratio


@lru_cache(maxsize=None)
def packed_centres(n: int) -> tuple[np.ndarray, int]:
    """The packing's centres about the container's centre, loose circles slid onto their
    neighbours as Task 075 does (`_touch_rattlers`), and how many were slid."""
    p = known_packing(n)
    c, moved = b075._touch_rattlers(p.centres, p.ratio / 2.0)
    return c, moved


@dataclass(frozen=True)
class Bundle(st.Bundle):
    """Task 078's bundle (strands.Bundle) for any N with a packing here: the same for N <= 30."""

    @property
    def diameter(self) -> float:
        return round_ratio(self.filaments)

    def section(self) -> np.ndarray:
        if b075.known_packing(self.filaments) is not None:
            return super().section()
        c, _ = packed_centres(self.filaments)
        return np.column_stack([-c[:, 1], c[:, 0]])      # as strands.Bundle: widest along e_t

    @property
    def note(self) -> str:
        if b075.known_packing(self.filaments) is not None:
            return super().note
        p = known_packing(self.filaments)
        moved = packed_centres(self.filaments)[1]
        return (f"最密円充填（Packomania N={self.filaments}、既知の最良、D/d_f={p.ratio:.4f}、2026-12-13 に読んだ）"
                + (f"、遊びの{moved}本を隣へ寄せた" if moved else ""))


# ------------------------------------------------------------------------ a braid

def make_braid(n: int, lam: float, spacing: float = 1.0, cycles: int = CYCLES) -> st.Braid:
    """Task 078's maru-yotsu braid of untwisted yarns of n silks, the text's way, lambda in D."""
    unit = round_ratio(n)
    silk = st.Silk(diameter_mm=b075.PROVISIONAL_THREAD_DIAMETER_MM / unit, spacing=spacing, gauge_name=f"仮{n}本")
    yarns = tuple(st.Untwisted(Bundle(silk, n)) for _ in range(st.MARU_YOTSU.yarns))
    return st.Braid(yarns=yarns, method=st.MARU_YOTSU, cycle=lam * unit, cycles=int(cycles), silk=silk, unit=unit)


def hands_of(braid: st.Braid) -> int:
    return len(braid.method.hands) * braid.cycles


def yarn_stations(braid: st.Braid) -> np.ndarray:
    """Stage one's node planes: PER_HAND_YARNS in every hand (Task 078's 192 for c = 4)."""
    return np.linspace(-braid.length / 2.0, braid.length / 2.0, PER_HAND_YARNS * hands_of(braid) + 1)


def silk_stations(braid: st.Braid) -> np.ndarray:
    """Stage two's node planes: Task 078's stations_of(braid, PER_HAND) for s = d_f (the whole number
    nearest L / d_f, at least PER_HAND in every hand, a whole number in every hand), and 1 / s times as
    many for a node spacing s (rounded up to a whole number in every hand): at s = 0.5 exactly twice."""
    hands = hands_of(braid)
    k1 = max(round(braid.length), PER_HAND * hands)
    k1 = hands * math.ceil(k1 / hands)
    k = hands * math.ceil(k1 / braid.silk.spacing / hands - 1e-9)
    return np.linspace(-braid.length / 2.0, braid.length / 2.0, k + 1)
