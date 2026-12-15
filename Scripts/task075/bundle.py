"""Task 075: one braiding thread (one bobbin's worth) as a bundle of N silk filaments,
each filament a chain of capsules, pulled taut from both ends.

    python3 Scripts/task075/bundle.py [N]     # W/d_f and T/d_f for every row count m of N

**Construction, not a force solve.** No gravity, no time steps, no relaxation solver.
A thread pulled from both ends takes the shortest way between its ends; with nothing in
the way that is a straight line. So every filament's centre line is a line parallel to x
from x = -L/2 to x = +L/2, and the centres of its capsules are evenly spaced along it.

**The cross-section is not decided by the tension.** The filaments are not twisted, so
the same N can lie flat or round. It is chosen by hand with the row count m:

    m = 1            one row: a flat ribbon
    1 < m < m_max    hexagonal rows, each shifted half a pitch, the middle row the longest
                     (the counts follow the chords of an ellipse)
    m = m_max        the roundest row count. By default the best known packing of N
                     circles in a circle is used there instead (packings.json,
                     Packomania); with round_at_max=False the hexagonal rows are kept.

Units are those of the gauge's d_f. Axes: x along the thread, y across it (width W),
z up (thickness T). Nothing here draws; view.py does.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

ROW_PITCH = math.sqrt(3.0) / 2.0          # height between hexagonal rows, per d_f
HEX_ROWS = "hex-rows"
CIRCLE_PACKING = "circle-packing"
DEFAULT_LENGTH_IN_D = 20.0                # the default thread length, in round diameters D
# Two filaments closer than d_f * (1 + this) touch. The packings are stored to 9 decimals
# and were scaled apart by about 1e-6 so that none overlap; real gaps are 1e-4 or more.
CONTACT_TOLERANCE = 1e-5

_HERE = os.path.dirname(os.path.abspath(__file__))
PACKINGS_PATH = os.path.join(_HERE, "packings.json")


# --------------------------------------------------------------------------- gauges

@dataclass(frozen=True)
class Gauge:
    """A yarn as it is bought: how many silk filaments, and how thick each one is."""
    name: str
    filaments: int          # N
    diameter: float         # d_f, in mm
    provisional: bool = True


# **Provisional.** Neither the count nor the size of real silk has been checked with the
# author. d_f is chosen so that the round bundle's diameter D is the app's provisional
# thread diameter d = 2 mm (docs/architecture.md, 「糸の直径 d」), itself provisional.
PROVISIONAL_THREAD_DIAMETER_MM = 2.0


def provisional_gauge(n: int) -> Gauge:
    return Gauge(name=f"仮{n}本", filaments=n,
                 diameter=PROVISIONAL_THREAD_DIAMETER_MM / round_ratio(n))


# --------------------------------------------------------------- the round end: packings

@dataclass(frozen=True)
class KnownPacking:
    """N circles of diameter 1 in the smallest circle (centred on the origin)."""
    n: int
    centres: np.ndarray     # (n, 2)
    ratio: float            # container radius / circle radius, of these coordinates
    known_ratio: float      # Packomania's
    proven: bool            # printed in bold (proven optimal) on Packomania
    source: str


@lru_cache(maxsize=1)
def _packing_table() -> dict:
    with open(PACKINGS_PATH, encoding="utf-8") as f:
        return json.load(f)


def known_packing(n: int) -> KnownPacking | None:
    """The table's packing of n circles, or None when n is not in it or did not match."""
    table = _packing_table()
    e = table["packings"].get(str(n))
    if e is None or not e["matches_known"]:
        return None
    return KnownPacking(n=n, centres=np.array(e["centres"], dtype=float), ratio=e["ratio"],
                        known_ratio=e["known_ratio"],
                        proven=e["proven_optimal_on_packomania"], source=table["source"])


def round_ratio(n: int) -> float:
    """D / d_f of the round end: the packing's container, or, for an n not in the table,
    the smallest circle about the roundest hexagonal rows' centre that holds them."""
    p = known_packing(n)
    if p is not None:
        return p.ratio
    c = hex_rows(n, max_rows(n))
    return 2.0 * float(np.linalg.norm(c, axis=1).max()) + 1.0


# --------------------------------------------------------------------- hexagonal rows

def row_counts(n: int, m: int) -> tuple[int, ...]:
    """How many filaments lie in each of m hexagonal rows, bottom to top.

    Proportional to the chords of an ellipse at the rows' centre heights, so the middle
    row is the longest and the counts fall off toward the top and bottom. Every row has
    at least one filament. Leftovers go to the row furthest below its share; a tie goes
    to the middle, then to the lower row (the bundle lies on its bottom).
    """
    if n < 1 or not 1 <= m <= n:
        raise ValueError(f"row count m must be 1..{n}, got {m}")
    half = ((m - 1) * ROW_PITCH + 1.0) / 2.0
    heights = [(j - (m - 1) / 2.0) * ROW_PITCH for j in range(m)]
    weights = [math.sqrt(max(0.0, 1.0 - (y / half) ** 2)) for y in heights]
    ideal = [n * w / sum(weights) for w in weights]
    counts = [max(1, math.floor(x)) for x in ideal]
    middle = (m - 1) / 2.0
    while sum(counts) < n:
        j = max(range(m), key=lambda j: (ideal[j] - counts[j], -abs(j - middle), -j))
        counts[j] += 1
    while sum(counts) > n:
        j = min((j for j in range(m) if counts[j] > 1),
                key=lambda j: (ideal[j] - counts[j], -abs(j - middle), -j))
        counts[j] -= 1
    return tuple(counts)


_MAX_SHIFT_SEARCH = 12      # rows that cannot be centred; beyond this, alternate the shifts


def hex_rows(n: int, m: int, d: float = 1.0) -> np.ndarray:
    """Centres (y, z) of n circles of diameter d in m hexagonal rows, bounding box centred.

    Every centre is a point of one hexagonal lattice of spacing d (row j at height
    j * sqrt(3)/2 * d, odd rows shifted d/2), so no two circles overlap and neighbours
    touch. A row that cannot be centred on the lattice is moved d/2 left or right; of
    those choices the narrowest, then the most balanced, is kept.
    """
    counts = row_counts(n, m)
    best = None
    for parity0 in (0, 1):
        options = []
        for j, k in enumerate(counts):
            p = (parity0 + j) % 2
            a = -(k - 1) / 2.0 - p / 2.0          # first lattice index that centres the row
            options.append((int(a),) if a == int(a) else (math.floor(a), math.ceil(a)))
        free = [j for j, o in enumerate(options) if len(o) == 2]
        if len(free) > _MAX_SHIFT_SEARCH:
            combos = [tuple(options[j][i % 2] for i, j in enumerate(free))]
        else:
            combos = itertools.product(*(options[j] for j in free))
        for combo in combos:
            starts = [o[0] for o in options]
            for j, a in zip(free, combo):
                starts[j] = a
            lefts = [a + ((parity0 + j) % 2) / 2.0 for j, a in enumerate(starts)]
            rights = [l + k - 1 for l, k in zip(lefts, counts)]
            lo, hi = min(lefts), max(rights)
            middle = (lo + hi) / 2.0
            balance = sum(abs((l + r) / 2.0 - middle) for l, r in zip(lefts, rights))
            score = (round(hi - lo, 9), round(balance, 9))
            if best is None or score < best[0]:
                best = (score, lefts, middle)
    _, lefts, middle = best
    pts = []
    for j, (left, k) in enumerate(zip(lefts, counts)):
        z = (j - (m - 1) / 2.0) * ROW_PITCH
        pts += [(left + i - middle, z) for i in range(k)]
    return np.array(pts, dtype=float) * d


def _extent(c: np.ndarray, d: float) -> tuple[float, float]:
    return (float(np.ptp(c[:, 0])) + d, float(np.ptp(c[:, 1])) + d)


@lru_cache(maxsize=None)
def max_rows(n: int) -> int:
    """m_max: the row count whose hexagonal rows are roundest (W/T closest to 1).

    Rows are added until the bundle is taller than wide; more rows than that only stand
    the flat side up.
    """
    best = (math.inf, 1)
    for m in range(1, n + 1):
        w, t = _extent(hex_rows(n, m), 1.0)
        off = abs(math.log(w / t))
        if off < best[0] - 1e-12:
            best = (off, m)
        if w <= t:
            break
    return best[1]


# ------------------------------------------------------- the gauge table (provisional)

GAUGES = tuple(provisional_gauge(n) for n in (5, 10, 20, 30))
DEFAULT_GAUGE = GAUGES[1]                 # N = 10
FILAMENT_RANGE = (1, 30)


def gauge_for(n: int) -> Gauge:
    """The table's gauge with N filaments, or a provisional one made for N."""
    return next((g for g in GAUGES if g.filaments == n), provisional_gauge(n))


# ------------------------------------------------------------------- the cross-section

@dataclass(frozen=True)
class CrossSection:
    centres: np.ndarray                 # (N, 2): (y, z) of each filament, bounding box centred
    diameter: float                     # d_f
    rows: int                           # the m that was asked for
    max_rows: int                       # m_max for this N
    layout: str                         # HEX_ROWS or CIRCLE_PACKING
    row_counts: tuple[int, ...]         # bottom to top; () for the circle packing
    note: str                           # which arrangement was used, for the screen
    enclosing_centre: tuple[float, float] | None = None   # circle packing only
    enclosing_diameter: float | None = None

    @property
    def filaments(self) -> int:
        return len(self.centres)

    @property
    def width(self) -> float:
        return _extent(self.centres, self.diameter)[0]

    @property
    def thickness(self) -> float:
        return _extent(self.centres, self.diameter)[1]


def _contact_groups(c: np.ndarray) -> list[list[int]]:
    """Groups of circles (diameter 1) joined by contacts, largest first."""
    n = len(c)
    dist = np.linalg.norm(c[:, None] - c[None], axis=-1)
    touch = dist <= 1.0 + CONTACT_TOLERANCE
    groups, seen = [], set()
    for start in range(n):
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            i = todo.pop()
            group.append(i)
            for j in np.nonzero(touch[i])[0]:
                if int(j) not in seen:
                    seen.add(int(j))
                    todo.append(int(j))
        groups.append(sorted(group))
    return sorted(groups, key=len, reverse=True)


def _touch_rattlers(c: np.ndarray, container: float) -> tuple[np.ndarray, int]:
    """Slide loose circles onto the bundle until every circle is held by contacts.

    Best known packings may hold loose circles (rattlers), alone or as a loose pair. A
    taut filament there would rest on a neighbour, so a loose group is slid straight
    toward its nearest circle outside the group until they touch, if that keeps it inside
    the container and clear of the rest; the nearest group goes first. Returns the
    centres and how many circles were moved. Circle diameter is 1 here.
    """
    c = c.copy()
    moved: set[int] = set()
    for _ in range(len(c)):
        groups = _contact_groups(c)
        if len(groups) <= 1:
            break
        tries = []
        for g in groups[1:]:
            rest = [k for k in range(len(c)) if k not in g]
            dist = np.linalg.norm(c[g][:, None] - c[rest][None], axis=-1)
            i, j = np.unravel_index(int(dist.argmin()), dist.shape)
            tries.append((float(dist[i, j]), g, g[i], rest[j]))
        for gap, g, i, j in sorted(tries, key=lambda t: t[0]):
            shift = (c[j] - c[i]) / gap * (gap - 1.0 - 1e-9)
            new = c[g] + shift
            rest = [k for k in range(len(c)) if k not in g]
            clear = np.linalg.norm(new[:, None] - c[rest][None], axis=-1).min() >= 1.0
            inside = np.linalg.norm(new, axis=1).max() <= container - 0.5 + 1e-9
            if clear and inside:
                c[g] = new
                moved.update(g)
                break
        else:
            break
    return c, len(moved)


def cross_section(n: int, m: int | None = None, d: float = 1.0,
                  round_at_max: bool = True) -> CrossSection:
    """The cross-section of n filaments of diameter d in m rows (default: m_max)."""
    top = max_rows(n)
    m = top if m is None else m
    if not 1 <= m <= top:
        raise ValueError(f"row count m must be 1..{top} for N = {n}, got {m}")
    packing = known_packing(n) if (m == top and round_at_max) else None
    if packing is not None:
        c, moved = _touch_rattlers(packing.centres, packing.ratio / 2.0)
        mid = (c.min(axis=0) + c.max(axis=0)) / 2.0
        proven = "証明済み" if packing.proven else "既知の最良"
        note = f"最密円充填（Packomania N={n}、{proven}、D/d_f={packing.ratio:.4f}）"
        if moved:
            note += f"、遊びの{moved}本を隣へ寄せた"
        return CrossSection(centres=(c - mid) * d, diameter=d, rows=m, max_rows=top,
                            layout=CIRCLE_PACKING, row_counts=(), note=note,
                            enclosing_centre=(float(-mid[0] * d), float(-mid[1] * d)),
                            enclosing_diameter=packing.ratio * d)
    counts = row_counts(n, m)
    note = f"六方の段 {m}段（{'-'.join(map(str, counts))}）"
    if m == top and round_at_max:
        note += "、表に無い N なので最密円充填の代わり"
    return CrossSection(centres=hex_rows(n, m, d), diameter=d, rows=m, max_rows=top,
                        layout=HEX_ROWS, row_counts=counts, note=note)


# --------------------------------------------------------------------- capsule chains

@dataclass(frozen=True)
class CapsuleChain:
    """One silk filament: capsule i runs from nodes[i] to nodes[i + 1] with this radius."""
    nodes: np.ndarray       # (K + 1, 3)
    radius: float

    @property
    def capsules(self) -> np.ndarray:
        """(K, 2, 3): the two end points of each capsule's axis."""
        return np.stack([self.nodes[:-1], self.nodes[1:]], axis=1)

    @property
    def centres(self) -> np.ndarray:
        return (self.nodes[:-1] + self.nodes[1:]) / 2.0

    @property
    def count(self) -> int:
        return len(self.nodes) - 1


def taut_chain(y: float, z: float, length: float, spacing: float, radius: float) -> CapsuleChain:
    """A filament pulled taut between x = -L/2 and x = +L/2: a straight, evenly spaced chain.

    The number of capsules is the whole number nearest L / spacing (at least 1); the ends
    stay fixed, so the actual spacing is L divided by that number.
    """
    k = max(1, round(length / spacing))
    xs = np.linspace(-length / 2.0, length / 2.0, k + 1)
    nodes = np.column_stack([xs, np.full_like(xs, y), np.full_like(xs, z)])
    return CapsuleChain(nodes=nodes, radius=radius)


# ------------------------------------------------------------------------------ thread

@dataclass(frozen=True)
class Thread:
    gauge: Gauge
    section: CrossSection
    length: float
    requested_spacing: float
    filaments: tuple[CapsuleChain, ...]

    @property
    def spacing(self) -> float:
        """The actual centre spacing of the capsules (L / capsules per filament)."""
        return self.length / self.filaments[0].count

    @property
    def round_diameter(self) -> float:
        """D: the diameter of the round end, the same for every m."""
        return round_ratio(self.gauge.filaments) * self.gauge.diameter

    @property
    def width(self) -> float:
        return self.section.width

    @property
    def thickness(self) -> float:
        return self.section.thickness


def build_thread(gauge: Gauge | None = None, rows: int | None = None,
                 spacing: float | None = None, length: float | None = None,
                 round_at_max: bool = True) -> Thread:
    """The thread of this gauge with m rows (default m_max), capsule spacing s (default
    d_f) and length L (default 20 D), both ends pulled."""
    gauge = DEFAULT_GAUGE if gauge is None else gauge
    d = gauge.diameter
    section = cross_section(gauge.filaments, rows, d, round_at_max)
    s = d if spacing is None else spacing
    if s <= 0:
        raise ValueError("capsule spacing must be positive")
    big_d = round_ratio(gauge.filaments) * d
    length = DEFAULT_LENGTH_IN_D * big_d if length is None else length
    chains = tuple(taut_chain(y, z, length, s, d / 2.0) for y, z in section.centres)
    return Thread(gauge=gauge, section=section, length=length, requested_spacing=s,
                  filaments=chains)


# ------------------------------------------------------------------------------- table

def flatness_table(n: int) -> list[dict]:
    """W/d_f and T/d_f for every m of n: the hexagonal rows, and at m_max also the packing."""
    out = []
    top = max_rows(n)
    for m in range(1, top + 1):
        variants = [False, True] if (m == top and known_packing(n) is not None) else [False]
        for use_packing in variants:
            c = cross_section(n, m, 1.0, round_at_max=use_packing)
            out.append({"m": m, "layout": c.layout, "rows": c.row_counts, "note": c.note,
                        "W": c.width, "T": c.thickness, "W/T": c.width / c.thickness})
    return out


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_GAUGE.filaments
    g = gauge_for(n)
    print(f"N = {n}（{g.name}、d_f = {g.diameter:.4f} mm 仮）  m_max = {max_rows(n)}  "
          f"D/d_f = {round_ratio(n):.4f}")
    print("| m | 並び | W/d_f | T/d_f | W/T |")
    print("| --- | --- | --- | --- | --- |")
    for r in flatness_table(n):
        print(f"| {r['m']} | {r['note']} | {r['W']:.3f} | {r['T']:.3f} | {r['W/T']:.3f} |")


if __name__ == "__main__":
    main()
