"""Task 079: the maru-yotsu braid turned the way photo b turns (the recipe book p.10;
bookA in Task 054-078), the mirror of the way the text turns it (教科書 p.52, Task 078);
and the recipe book p.56's three colourings.

    .build/task075/venv/bin/python Scripts/task079/handedness.py            # the photo's way, lambda = 2 D: the numbers
    .build/task075/venv/bin/python Scripts/task079/handedness.py --text     # the text's way (Task 078 as it is)

**Two orientations.**

- `text`: Task 078 as it is. Seen from above the stand the vertical pair turns clockwise,
  the horizontal pair counter-clockwise (教科書 p.52: 縦は時計回り、横は反時計回り).
- `photo` (the default, the author's decision of 2026-12-13): the mirror of `text`. The
  vertical pair turns counter-clockwise, the horizontal pair clockwise. Photo b's 藤 runs
  up to the right (/) with the old end (地) on the left; the text's runs down (\\).

**The photo's way is the text's solve mirrored, not solved again.** The mirror y -> -y keeps
every length and every distance (a negation is exact in floating point), so the sum of
lengths, the closest pair and "no overlap" are the text's to the last bit; and the mirror of
a least sum of lengths is a least sum of lengths of the mirrored problem. The mirror swaps
east and west, so the photo's yarn starting in slot i is the mirror of the text's yarn
starting in slot SIGMA[i]. The ends' packings are mirrored too: the mirror of the best known
packing of N circles is as dense, so it is a closest packing as the ends ask. A two-ply
yarn mirrored is twisted the other way (S, not Z); photo b's yarn is untwisted.

Nothing in Task 078 is changed: its solves are read from .build/task078/cache when they are
there (read only); one that is not is solved by Task 078's code and kept in
.build/task079/cache.

Units and axes as Task 078's (strands.py): d_f = 1; x along the braid from the old end (地,
-L/2) to the braiding point (天, +L/2); y east, z north; seen from above (from +x)
counter-clockwise is positive.
"""
from __future__ import annotations

import argparse
import dataclasses
import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task078"))
import braid as br  # noqa: E402
import strands as st  # noqa: E402

cr = br.cr
PHOTO, TEXT = "photo", "text"
ORIENTATIONS = (PHOTO, TEXT)
ORIENTATION_NAMES = {PHOTO: "写真 b に合わせた（本文の鏡）", TEXT: "本文どおり（教科書 p.52、Task 078）"}
CACHE_078 = br.CACHE                                   # read only
CACHE = os.path.join(br.REPO, ".build", "task079", "cache")
FLIP = np.array([1.0, -1.0, 1.0])                      # the mirror y -> -y, on (x, y, z)
FLIP_YZ = np.array([-1.0, 1.0])                        # the same on (y, z)


# --------------------------------------------------------------------- the method

def slot_mirror(m: st.BraidMethod) -> tuple[int, ...]:
    """SIGMA: the slot the mirror y -> -y takes slot i to (an angle a goes to pi - a)."""
    out = []
    for a in m.slots:
        hit = [j for j, b in enumerate(m.slots) if abs(math.remainder(b - (math.pi - a), 2.0 * math.pi)) < 1e-9]
        if len(hit) != 1:
            raise ValueError(f"{m.name}: the slots are not mirrored onto themselves by y -> -y")
        out.append(hit[0])
    return tuple(out)


def mirror_method(m: st.BraidMethod, source: str | None = None) -> st.BraidMethod:
    """The method seen in a mirror: a move from slot a to b turning one way becomes a move
    from SIGMA[a] to SIGMA[b] turning the other way. The yarns still pass over the yarns that
    stay (a mirror keeps distances from the axis)."""
    sigma = slot_mirror(m)
    hands = tuple(tuple(st.Move(sigma[mv.start], sigma[mv.end], -mv.turn) for mv in hand) for hand in m.hands)
    return st.BraidMethod(name=m.name, source=source or (m.source + " の鏡"),
                          slots=m.slots, slot_names=m.slot_names, hands=hands)


# Task 078's MARU_YOTSU.source reads "bookA p.56（かわいい組ひもの教科書）"; bookA p.56 is the
# recipe book's page (うつくしい組ひもと小物のレシピ, docs/sources.md), the textbook's is p.52.
TEXT_SOURCE = "レシピ本 p.56 の図（教科書 p.52 の本文と同じ向き）"
MARU_YOTSU_PHOTO = mirror_method(st.MARU_YOTSU, "レシピ本 p.56 の図の鏡＝写真 b（レシピ本 p.10）の向き")
SIGMA = slot_mirror(st.MARU_YOTSU)                      # (NORTH, WEST, SOUTH, EAST)


def method_of(orientation: str) -> st.BraidMethod:
    if orientation == PHOTO:
        return MARU_YOTSU_PHOTO
    if orientation == TEXT:
        return st.MARU_YOTSU
    raise ValueError(f"orientation must be one of {ORIENTATIONS}, got {orientation!r}")


def orientation_of(s: br.Solved) -> str:
    return PHOTO if s.braid.method.hands == MARU_YOTSU_PHOTO.hands else TEXT


def mirrored(m: st.BraidMethod) -> st.BraidMethod:
    """The other orientation's method (the mirror is its own inverse)."""
    if m == st.MARU_YOTSU:
        return MARU_YOTSU_PHOTO
    if m == MARU_YOTSU_PHOTO:
        return st.MARU_YOTSU
    return mirror_method(m)


# ---------------------------------------------------------------------- the mirror

def _mirror_free(x: np.ndarray, chains: int, order: np.ndarray) -> np.ndarray:
    """Free coordinates (chains, K - 1, (y, z)) flattened: reordered and y negated."""
    return (x.reshape(chains, -1, 2)[order] * FLIP_YZ).ravel()


def mirror(s: br.Solved) -> br.Solved:
    """The text's solve seen in the mirror y -> -y, as a solve of the mirrored method: the
    yarn starting in slot i is the mirror of the yarn that started in slot SIGMA[i]."""
    m = s.braid.method
    sigma = slot_mirror(m)
    braid = dataclasses.replace(s.braid, method=mirrored(m))
    order = np.concatenate([np.nonzero(s.yarn_of == sigma[i])[0] for i in range(m.yarns)])
    yarn_of = np.concatenate([np.full(int((s.yarn_of == sigma[i]).sum()), i) for i in range(m.yarns)])
    ys = s.yarns
    yarns = br.YarnStage(stations=ys.stations, first=ys.first[list(sigma)] * FLIP_YZ,
                         solved=ys.solved[list(sigma)] * FLIP_YZ, tube=ys.tube, report=ys.report,
                         free=_mirror_free(ys.free, m.yarns, np.array(sigma)))
    return br.Solved(braid=braid, plan=br.plan(braid, s.plan.stations), yarns=yarns, stations=s.stations,
                     first=s.first[order] * FLIP, nodes=s.nodes[order] * FLIP, yarn_of=yarn_of,
                     ply_of=s.ply_of[order], report=s.report,
                     free=_mirror_free(s.free, len(order), order))


def text_cache_of(braid: st.Braid) -> str | None:
    """Where the text's solve of this braid is kept (Task 078's cache first), or None."""
    name = br.cache_name(braid)
    for d in (CACHE_078, CACHE):
        for f in (name, name.replace(".npz", ".jammed.txt")):
            if os.path.exists(os.path.join(d, f)):
                return d
    return None


def load(n: int = br.TABLE_N, kind: str = st.UNTWISTED, lam: float = 2.0, orientation: str = PHOTO,
         log=None) -> br.Solved:
    """The solve in this orientation: Task 078's (read from its cache, or solved and kept in
    .build/task079/cache), mirrored for the photo's way. Raises br.Jammed as Task 078 does."""
    braid = st.make_braid(n, kind, lam)
    s = br.load_or_solve(braid, cache=text_cache_of(braid) or CACHE, log=log)
    return mirror(s) if orientation == PHOTO else s


# --------------------------------------------------------------------- colourings

@dataclass(frozen=True)
class Palette:
    """bookA p.56 「糸の配色と配置」: the thread number and a colour for each slot (north,
    east, south, west, seen from above the stand) the yarn starts in. The colours are near
    ones picked by eye from the photographs a, b, c (bookA p.10), not measured."""
    key: str
    numbers: tuple[str, str, str, str]
    names: tuple[str, str, str, str]
    colours: tuple[tuple[float, float, float], ...]

    def label(self, m: st.BraidMethod = st.MARU_YOTSU) -> str:
        return "・".join(f"{s} {num}（{c}）" for s, num, c in zip(m.slot_names, self.numbers, self.names))


PINK_147 = (0.92, 0.79, 0.85)           # 桃: photo a
WHITE_169 = (0.96, 0.96, 0.97)          # 白: photo a
WHITE_163 = (0.95, 0.95, 0.96)          # 白: photo b
FUJI_148 = (0.60, 0.47, 0.57)           # 藤: photo b (a greyish mauve; the figure's 148 is bluer)
MATCHA_124 = (0.76, 0.77, 0.49)         # 抹茶: photo c

# Read from bookA p.56's figure (.build/task054/source/bookA-p56-maru-yotsu-instructions.png),
# arm by arm: a, north and west filled pink with 147 by the north arm, east and south white
# with 169 by the east arm (so each pair has one of each: not "vertical 147, horizontal 169");
# b, north and south white with 163, east and west 藤 with 148; c, all four 124.
PALETTES = {
    "a": Palette("a", ("147", "169", "169", "147"), ("桃", "白", "白", "桃"),
                 (PINK_147, WHITE_169, WHITE_169, PINK_147)),
    "b": Palette("b", ("163", "148", "163", "148"), ("白", "藤", "白", "藤"),
                 (WHITE_163, FUJI_148, WHITE_163, FUJI_148)),
    "c": Palette("c", ("124",) * 4, ("抹茶",) * 4, (MATCHA_124,) * 4),
}
PALETTE_KEYS = tuple(PALETTES)
SECOND_PLY = 0.86                       # the second ply of a two-ply yarn, this much darker (Task 078)


def silk_colours(s: br.Solved, palette: Palette) -> list[tuple[float, float, float]]:
    """A colour for every silk: its yarn's starting slot's (yarn i starts in slot i)."""
    out = []
    for i, ply in zip(s.yarn_of, s.ply_of):
        c = np.array(palette.colours[int(i)]) * (SECOND_PLY if ply == 1 else 1.0)
        out.append(tuple(float(v) for v in c))
    return out


# ------------------------------------------------- which way the silks run, from the side

@dataclass(frozen=True)
class Slope:
    """The silks of some yarns seen from one side, in a parallel view with x to the right
    (地 left, 天 right): every segment of them in the middle two cycles, as far as it is seen,
    and the angle it makes with x on the screen, up to the right positive."""
    side: str
    segments: int                   # segments of these yarns in the middle two cycles
    seen: float                     # of them, the seen part (in segments)
    mean: float                     # degrees, weighted by the seen length on the screen
    median: float                   # degrees, of the segments at least half seen
    up: float                       # the share of the seen length that runs up to the right


SIDES = {"-y": np.array([0.0, -1.0, 0.0]), "+z": np.array([0.0, 0.0, 1.0]),
         "+y": np.array([0.0, 1.0, 0.0]), "-z": np.array([0.0, 0.0, -1.0])}
SIDE_NAMES = {"-y": "-y の側（Task 078 の (b) と同じ）", "+z": "+z の側", "+y": "+y の側", "-z": "-z の側"}
SAMPLES = 5                         # points tested along each segment


def slope(s: br.Solved, yarns, side: str = "-y") -> Slope:
    """Seen from the side `side` (the camera's direction d, square to x; the screen's up is
    d x x so that x is to the right): a point of a silk's centre line is hidden when another
    silk's centre line passes within 0.5 d_f of it on the screen, nearer the camera (the
    silks do not overlap, so that one is then at least 0.87 d_f nearer and covers the point's
    surface). SAMPLES points along every segment of the yarns' silks in the middle two
    cycles (|x| <= lambda) are tested against every segment of every other silk."""
    d = SIDES[side]
    up = np.cross(d, br.X)
    nodes = s.nodes
    f, k1, _ = nodes.shape
    a0, a1 = nodes[:, :-1].reshape(-1, 3), nodes[:, 1:].reshape(-1, 3)
    fil = np.repeat(np.arange(f), k1 - 1)
    screen0 = np.stack([a0[:, 0], a0 @ up], axis=1)
    screen1 = np.stack([a1[:, 0], a1 @ up], axis=1)
    depth0, depth1 = a0 @ d, a1 @ d
    mid_x = (a0[:, 0] + a1[:, 0]) / 2.0
    mine = np.isin(s.yarn_of[fil], list(yarns)) & (np.abs(mid_x) <= s.braid.cycle + 1e-9)
    idx = np.nonzero(mine)[0]
    w = (np.arange(SAMPLES) + 0.5) / SAMPLES
    q = screen0[idx, None] + w[None, :, None] * (screen1 - screen0)[idx, None]          # (P, S, 2)
    qd = depth0[idx, None] + w[None, :] * (depth1 - depth0)[idx, None]                  # (P, S)
    qf = fil[idx]
    seg = screen1 - screen0
    seg2 = np.maximum((seg * seg).sum(axis=1), 1e-30)
    hidden = np.zeros(q.shape[:2], dtype=bool)
    for j in range(SAMPLES):
        p = q[:, j]                                                                     # (P, 2)
        u = np.clip(((p[:, None] - screen0[None]) * seg[None]).sum(axis=2) / seg2[None], 0.0, 1.0)
        near = screen0[None] + u[..., None] * seg[None]
        dist2 = ((p[:, None] - near) ** 2).sum(axis=2)
        front = depth0[None] + u * (depth1 - depth0)[None]
        hidden[:, j] = ((dist2 < 0.25) & (front > qd[:, j, None]) & (fil[None] != qf[:, None])).any(axis=1)
    seen = 1.0 - hidden.mean(axis=1)                                                    # (P,)
    angle = np.degrees(np.arctan2(seg[idx, 1], seg[idx, 0]))
    weight = seen * np.sqrt(seg2[idx])
    total = float(weight.sum())
    mostly = seen >= 0.5
    return Slope(side=side, segments=len(idx), seen=float(seen.sum()),
                 mean=float((weight * angle).sum() / total) if total else math.nan,
                 median=float(np.median(angle[mostly])) if mostly.any() else math.nan,
                 up=float(weight[angle > 0].sum() / total) if total else math.nan)


def horizontal_pair(m: st.BraidMethod = st.MARU_YOTSU) -> tuple[int, int]:
    """The yarns starting east and west (palette b's 藤)."""
    return (m.slot_names.index("東"), m.slot_names.index("西"))


def vertical_pair(m: st.BraidMethod = st.MARU_YOTSU) -> tuple[int, int]:
    """The yarns starting north and south (palette b's 白)."""
    return (m.slot_names.index("北"), m.slot_names.index("南"))


def slope_line(sl: Slope) -> str:
    way = "右上がり（/）" if sl.mean > 0 else "右下がり（\\）"
    return (f"{SIDE_NAMES[sl.side]}: 平均 {sl.mean:+.1f}°・中央値 {sl.median:+.1f}°、{way}。"
            f"見えている長さのうち右上がり {100 * sl.up:.0f}%（線分 {sl.segments} 本のうち見えている分 {sl.seen:.0f} 本ぶん）")


# --------------------------------------------------------------------------- main

def describe(s: br.Solved) -> str:
    m = br.measure(s)
    checks = br.crossing_checks(s)
    turns = "・".join(f"{n} {v:+.3f}" for n, v in zip(s.braid.method.slot_names, m.turns))
    over = sorted({(c.planned.over, c.planned.under) for c in checks})
    names = s.braid.method.slot_names
    fuji = slope(s, horizontal_pair())
    return (f"向き: {ORIENTATION_NAMES[orientation_of(s)]}\n"
            f"{br.describe(s)}\n"
            f"  turns: {turns} (negative: clockwise seen from above)\n"
            f"  over: {'、'.join(f'{names[a]}の糸が{names[b]}の糸の上' for a, b in over)}; "
            f"crossings {sum(c.ok for c in checks)} / {len(checks)}, silks passed through {br.passed_through(s)}\n"
            f"  the horizontal pair's silks from the side, 地 left: {slope_line(fuji)}")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=br.TABLE_N)
    ap.add_argument("--kind", default=st.UNTWISTED, choices=st.KINDS)
    ap.add_argument("--lam", type=float, default=2.0)
    ap.add_argument("--text", action="store_true", help="the text's way (Task 078) instead of the photo's")
    a = ap.parse_args(argv)
    print(describe(load(a.n, a.kind, a.lam, TEXT if a.text else PHOTO)))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
