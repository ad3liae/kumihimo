"""Task 096: N silks a yarn laid along the cores of Task 095's N = 10 solves.

    .build/task075/venv/bin/python Scripts/task096/bundles.py [maru2.4 yatsu2.75 hira2.5]      # the first shapes' checks

- **The core** of a yarn: the mean of its ten silks' lines, each taken at equal shares of its own length in each section
  (Task 095's `meetings`: a mean at equal x jumps where silks go back along the axis), smoothed over SMOOTH D along it.
- **The section** is carried along the core without turning about it (Task 094's `maru_silks`): the packing of N circles
  (Task 075's, Packomania's outer diameters), scaled by `shrink`. After `per` sections the yarn is home, turned by per psi.
  What the carried section is off by then is taken out evenly over the way. It is known up to whole turns only: the one
  nearest the N = 10 solve's own turning of its silks about the core is taken, so the bundle is the same braid's.
- **D stays**: lengths here are in the new d_f = D / outer diameter(N), so the core and the section's length L grow.

Checks (`main`, and before every solve): yarn by yarn the cores' windings are the N = 10 solve's by construction; the laid
silks of two yarns wind as their cores do (laid thin, 0.05, against laid at `shrink`); laid with N = 10 the silks wind about one another as
the solve's do, silk by silk.

Units: the new d_f.
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fast as fa  # noqa: E402

fr = fa.fr
sys.path.insert(2, os.path.join(fa._SCRIPTS, "task075"))
import bundle as b075  # noqa: E402

RUNS095 = os.path.join(fa.REPO, ".build", "task095", "runs")
SMOOTH = 0.10                           # D
SHARES = 400                            # stations a section
THINNEST = 0.30                         # the least shrink
# The weaves whose bundles are laid with the least turn that closes. 八つ金剛: decided 2026-12-15 (the sum of lengths is 1.3-2.3%
# shorter and the silks run along the 目 as in the photo). 丸源氏 is the same either way; 平源氏 keeps the N = 10 solve's turn, which is 0.5% shorter.
LEAST = ("yatsu",)


def _more() -> dict:
    """Task 081's table: 37 and 61 (075's stops at 30, and 075's own fall-back for 37 is hexagonal rows 7.56 d_f wide)."""
    with open(os.path.join(fa._SCRIPTS, "task081", "packings.json"), encoding="utf-8") as f:
        return json.load(f)["packings"]


def outer(n: int) -> float:
    """D in d_f (Packomania's: Task 075's table, over 30 Task 081's)."""
    if b075.known_packing(n) is None:
        return float(_more()[str(n)]["ratio"])
    return b075.round_ratio(n)


def packed(n: int) -> np.ndarray:
    """(n, 2): the circles' centres about the centre of the circle round them all, d_f (as Task 078's Bundle.section)."""
    if b075.known_packing(n) is None:
        c = np.array(_more()[str(n)]["centres"], dtype=float)
        return np.column_stack([-c[:, 1], c[:, 0]])
    sec = b075.cross_section(n, None, 1.0)
    c = sec.centres
    if sec.enclosing_centre is not None:
        c = c - np.array(sec.enclosing_centre)
    return np.column_stack([-c[:, 1], c[:, 0]])


@dataclass
class Cores:
    name: str
    lam: float                          # D
    unit: float                         # D in the source's d_f
    psi: float
    L: float                            # source's d_f
    src1: np.ndarray                    # (Y,): yarn y goes on as yarn src1[y]
    per: int                            # sections until a yarn is home
    path: np.ndarray                    # (Y, (per + 2) SHARES + 1, 3): from the section before the yarn's own, smoothed
    raw: np.ndarray                     # the same, not smoothed
    silks: np.ndarray                   # (Y, 10, the same, 3)
    source: fr.Shape
    yarn_of: np.ndarray


def cores(name: str, smooth: float = SMOOTH, lam: float | None = None) -> Cores:
    """`lam` (D): the solve's lines stretched along the axis to another lambda (Task 090's rungs do the same); the windings stay."""
    sh, g = fr.load(os.path.join(RUNS095, f"{name}.npz"))
    if lam is not None and lam != float(g["lam"]):
        k = lam / float(g["lam"])
        sh = fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)
        g["lam"] = lam
    yarn_of = np.asarray(g["yarn_of"])
    yarns = int(yarn_of.max()) + 1
    src1 = np.array([yarn_of[sh.src[np.nonzero(yarn_of == y)[0][0]]] for y in range(yarns)])
    for y in range(yarns):
        if len(set(yarn_of[sh.src[yarn_of == y]])) != 1:
            raise RuntimeError("a yarn's silks part at the cut")
    per, at = 1, src1.copy()
    while (at != np.arange(yarns)).any():
        at, per = src1[at], per + 1
    before = np.argsort(sh.src)
    share = np.linspace(0.0, 1.0, SHARES + 1)

    def section(f: int) -> np.ndarray:
        c = sh.chain(f)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        return np.stack([np.interp(share * u[-1], u, c[:, k]) for k in range(3)], axis=1)
    one = [section(f) for f in range(sh.silks)]
    silks = []
    for y in range(yarns):
        rows = []
        for f in np.nonzero(yarn_of == y)[0]:
            h, out = int(before[f]), []
            for k in range(per + 2):
                out.append(sh.image(one[h], k - 1)[: None if k == per + 1 else -1])
                h = int(sh.src[h])
            rows.append(np.concatenate(out))
        silks.append(np.array(rows))
    raw = np.array([s.mean(axis=0) for s in silks])
    path = raw.copy()
    if smooth:
        step = np.linalg.norm(np.diff(raw, axis=1), axis=2).mean()             # one for all: the yarns of a loop must join
        for y in range(yarns):
            drift = np.linspace(0.0, 1.0, raw.shape[1])[:, None] * (raw[y, -1] - raw[y, 0])        # the ends are read nowhere; less bent by the filter so
            path[y] = gaussian_filter1d(raw[y] - drift, smooth * float(g["unit"]) / step, axis=0, mode="nearest") + drift
    return Cores(name, float(g["lam"]), float(g["unit"]), sh.psi, sh.L, src1, per, path, raw, silks, sh, yarn_of)


def carried(c: np.ndarray, tan: np.ndarray) -> np.ndarray:
    """Task 094's `carried_frame`: a unit vector square to the path carried along it without turning about it."""
    n = np.empty_like(c)
    a = c[0] * np.array([0.0, 1.0, 1.0])
    a = a - (a @ tan[0]) * tan[0]
    n[0] = a / np.linalg.norm(a)
    for i in range(len(c) - 1):
        v1 = c[i + 1] - c[i]
        k1 = v1 @ v1
        rl = n[i] - (2.0 / k1) * (v1 @ n[i]) * v1
        tl = tan[i] - (2.0 / k1) * (v1 @ tan[i]) * v1
        v2 = tan[i + 1] - tl
        k2 = v2 @ v2
        r = rl if k2 < 1e-24 else rl - (2.0 / k2) * (v2 @ rl) * v2
        r = r - (r @ tan[i + 1]) * tan[i + 1]
        n[i + 1] = r / np.linalg.norm(r)
    return n


@dataclass
class Frames:
    """Along the way home of one yarn of each loop (`loop` sections from its own; the loop's other yarns are its later
    sections): the core, the two directions of its section, the bend. W: the loops."""
    yarn: list                          # W: the yarn each starts as
    loop: list                          # W: sections until it is home
    c: list                             # W of (loop SHARES + 1, 3), source's d_f
    n: list
    w: list
    bend: list                         # the radius of the core's bend
    off: np.ndarray                     # (W,): taken out over the way home, rad
    own: np.ndarray                     # (W,): the N = 10 silks' own turning about the core, less the carried section's, rad
    start: np.ndarray                   # (W,): where the N = 10 section lies at the yarn's start: the packing turned by this


def laid_least(name: str) -> bool:
    return name.startswith(LEAST)


def frames(co: Cores, least: bool) -> Frames:
    """`least`: what is taken out on the way home is the least turn that closes, whatever the N = 10 silks do (for 八つ金剛 -43 deg
    over the section instead of +317: another winding inside the bundle, the yarns' own unchanged)."""
    out, done = [], set()
    for y in range(len(co.path)):
        if y in done:
            continue
        g, loop = y, 0
        while g not in done:
            done.add(g)
            g, loop = int(co.src1[g]), loop + 1
        i1, i2 = SHARES, (loop + 1) * SHARES
        ten = packed(len(co.silks[y]))
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(co.path[y], axis=0), axis=1))])
        cs = CubicSpline(u, co.path[y], axis=0)
        c, t, a = cs(u), cs(u, 1), cs(u, 2)
        size = np.linalg.norm(t, axis=1)
        bend = size ** 3 / np.maximum(np.linalg.norm(np.cross(t, a), axis=1), 1e-12)
        t = t / size[:, None]
        n = carried(c, t)
        w = np.cross(t, n)
        back = fr.rotated(n[i1], loop * co.psi)
        off = math.atan2(float(back @ w[i2]), float(back @ n[i2]))
        o = co.silks[y] - co.raw[y][None]
        p = np.stack([np.einsum("jkc,kc->jk", o, n), np.einsum("jkc,kc->jk", o, w)], axis=-1)[:, i1:i2 + 1]
        cross = (p[:, :-1, 0] * p[:, 1:, 1] - p[:, :-1, 1] * p[:, 1:, 0]).sum(axis=0)
        own = float(np.arctan2(cross, (p[:, :-1] * p[:, 1:]).sum(axis=(0, 2))).sum())
        if not least:
            off += 2 * math.pi * round((own - off) / (2 * math.pi))
        # the packing turned to lie as the solve's silks do at the yarn's start
        q = p[:, 0]
        start = math.atan2(float((ten[:, 0] * q[:, 1] - ten[:, 1] * q[:, 0]).sum()), float((ten * q).sum()))
        turn = off * (u[i1:i2 + 1] - u[i1]) / (u[i2] - u[i1])
        n, w = n[i1:i2 + 1], w[i1:i2 + 1]
        n2 = np.cos(turn)[:, None] * n + np.sin(turn)[:, None] * w
        w2 = np.cross(t[i1:i2 + 1], n2)
        out.append((y, loop, c[i1:i2 + 1], n2, w2, bend[i1:i2 + 1], off, own, start))
    return Frames(*[list(v) for v in zip(*out)])


def core_shape(co: Cores, raw: bool = False) -> fr.Shape:
    """The cores as a Shape of one line a yarn (source's d_f)."""
    path = co.raw if raw else co.path
    chains = [path[y, SHARES:2 * SHARES + 1].copy() for y in range(len(path))]
    sh = fr.from_chains(chains, co.src1, co.psi, co.L)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, sh.ends()))
    if gap > 1e-6 * co.unit:
        raise RuntimeError(f"the cores do not close ({gap:.2e})")
    return sh


def apart(co: Cores) -> tuple[float, float]:
    """(the least distance between two yarns' cores; between two places of one yarn over 1.5 D apart along it), source's d_f."""
    sh = core_shape(co)
    p = np.concatenate([sh.followed(y, 3)[::2] for y in range(sh.silks)])
    m = len(p) // sh.silks
    who, at = np.repeat(np.arange(sh.silks), m), np.tile(np.arange(m), sh.silks)
    ij = cKDTree(p).query_pairs(1.3 * co.unit, output_type="ndarray")
    d = np.linalg.norm(p[ij[:, 0]] - p[ij[:, 1]], axis=1)
    i, j = who[ij[:, 0]], who[ij[:, 1]]
    # the yarn followed through three sections is in its later ones where another yarn's line also lies: the same place
    other = (i != j) & (d > 1e-6)
    step = float(sh.lengths().mean()) / (SHARES / 2)
    own = (i == j) & (np.abs(at[ij[:, 0]] - at[ij[:, 1]]) * step > 1.5 * co.unit)
    near_same = other & _one_yarn(sh, ij, i, j, at, m)
    other &= ~near_same
    return float(d[other].min()), float(d[own].min()) if own.any() else math.inf


def _one_yarn(sh: fr.Shape, ij: np.ndarray, i: np.ndarray, j: np.ndarray, at: np.ndarray, m: int) -> np.ndarray:
    """Pairs that are one yarn's near places written under two names (a yarn's second section under its own number is the
    first of the yarn it goes on as, moved on: the two lines lie on each other a section along)."""
    per = SHARES // 2
    # the yarn's number at each place: the yarn it goes on as, section by section, with the section it is in
    hop = np.stack([np.arange(sh.silks), sh.src, sh.src[sh.src], sh.src[sh.src[sh.src]]])
    si, sj = np.minimum(at[ij[:, 0]] // per, 3), np.minimum(at[ij[:, 1]] // per, 3)
    gi, gj = hop[si, i], hop[sj, j]
    same_section = (gi == gj) & (si == sj)
    ends = ((sh.src[gi] == gj) & (sj == si + 1)) | ((sh.src[gj] == gi) & (si == sj + 1))
    along = np.abs((at[ij[:, 0]] - at[ij[:, 1]]))
    return (same_section | ends) & (along < 0.4 * per)


@dataclass
class Laid:
    shape: fr.Shape
    yarn_of: np.ndarray
    n: int                              # silks in a yarn of D (the thickest)
    unit: float                         # D in the new d_f
    lam: float
    shrink: float


def solid(n: int) -> float:
    """The silks' own cross-section, all together, over D^2."""
    return n * math.pi / 4.0 / outer(n) ** 2


def counts(co: Cores, n: int) -> np.ndarray:
    """(Y,): silks in each yarn: n in the yarns that had ten, and as many as the same share of it in the others (Task 092's 7
    in the horizontal yarns of 平源氏)."""
    had = np.bincount(co.yarn_of)
    return np.round(had * n / 10.0).astype(int)


def lay(co: Cores, fm: Frames, n: int, shrink: float, s_max: float = fr.S_MAX) -> Laid:
    k = outer(n) / co.unit
    yarns, many = len(co.src1), counts(co, n)
    begin = np.concatenate([[0], np.cumsum(many)])
    chains = [None] * begin[-1]
    for i, y in enumerate(fm.yarn):
        a, sec = fm.start[i], packed(int(many[y]))
        s = shrink * (sec @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]))
        for j in range(len(s)):
            line = k * fm.c[i] + s[j, 0] * fm.n[i] + s[j, 1] * fm.w[i]
            g = int(y)
            for m in range(fm.loop[i]):             # the yarn's section m is that of the yarn it goes on as, moved on m times
                q = fr.rotated(line[m * SHARES:(m + 1) * SHARES + 1], -m * co.psi)
                q[:, 0] -= m * co.L * k
                chains[begin[g] + j] = q
                g = int(co.src1[g])
    out = []
    for c in chains:
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        m = int(math.ceil(u[-1] / s_max - 1e-9))
        out.append(np.stack([np.interp(np.linspace(0.0, u[-1], m + 1), u, c[:, q]) for q in range(3)], axis=1))
    src = np.concatenate([begin[co.src1[y]] + np.arange(many[y]) for y in range(yarns)])
    sh = fr.from_chains(out, src, co.psi, co.L * k)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(out, sh.ends()))
    if gap > 1e-5:
        raise RuntimeError(f"the laid silks do not close ({gap:.2e} d_f)")
    return Laid(sh, np.repeat(np.arange(yarns), many), n, outer(n), co.lam, shrink)


def shrink_for(co: Cores, fm: Frames) -> float:
    """The largest scale at which round bundles along the cores neither meet nor are bent tighter than they are thick."""
    near, own = apart(co)
    return max(THINNEST, min(1.0, near / co.unit, own / co.unit, 2.0 * float(np.percentile(np.concatenate(fm.bend), 0.5)) / co.unit))


def wound(a: fr.Shape, b: fr.Shape, yarn_of: np.ndarray) -> tuple[int, int, int]:
    """Pairs of silks wound otherwise in a than in b, as Task 095's `twist` counts them: (of two yarns, of one yarn, pairs it could not cut)."""
    planes, left = fr.cut_planes([a, b])
    n = a.silks
    d, have = np.zeros((n, n)), np.eye(n, dtype=bool)
    for x0, on in planes:
        (wa, a0, a1), (wb, b0, b1) = fa.windings(a, x0), fa.windings(b, x0)
        e = wa - wb
        for pa, pb, s in ((a0, b0, 1.0), (a1, b1, -1.0)):
            ra, rb = pa[None] - pa[:, None], pb[None] - pb[:, None]
            e = e + s * np.angle(np.exp(1j * (np.arctan2(ra[..., 1], ra[..., 0]) - np.arctan2(rb[..., 1], rb[..., 0])))) / (2 * math.pi)
        new = on[:, None] & on[None, :] & ~have
        d[new] = e[new]
        have |= new
    off, one = np.triu(np.abs(d) > 0.5, 1), np.asarray(yarn_of)[:, None] == np.asarray(yarn_of)[None, :]
    return int((off & ~one).sum()), int((off & one).sum()), int(left)


def main(names: list[str]) -> None:
    np.seterr(all="ignore")
    for name in names or ["maru2.4", "yatsu2.75", "hira2.5"]:
        co = cores(name)
        fm = frames(co, laid_least(name))
        bend = np.concatenate(fm.bend)
        near, own = apart(co)
        print(f"{name}: L {co.L:.3f} d_f (N = 10), psi {math.degrees(co.psi):+.2f} deg, {len(co.src1)} yarns home after {sorted(set(fm.loop))} sections; cores: the smoothing moves them "
              f"{np.linalg.norm(co.path - co.raw, axis=2)[:, SHARES:-SHARES].max() / co.unit:.3f} D at most; nearest {near / co.unit:.3f} D (one yarn {own / co.unit:.3f}), "
              f"bend radius least {bend.min() / co.unit:.3f}, 1% {np.percentile(bend, 1) / co.unit:.3f}, 5% {np.percentile(bend, 5) / co.unit:.3f} D")
        print("  taken out on the way home (deg): " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + "; the N = 10 silks' own turning: "
              + " ".join(f"{math.degrees(v):+.0f}" for v in fm.own))
        t = fr.twist(core_shape(co), core_shape(co, raw=True))
        print(f"  cores smoothed against not: wound otherwise {t[1]} ({t[0]:.1e})")
        shrink = shrink_for(co, fm)
        print(f"  shrink {shrink:.3f}")
        for n in (10, 19, 37):
            la = lay(co, fm, n, shrink)
            pen = []
            for size in (shrink, 1.0):
                prob = fa.Fast(la.shape, threads=4)
                prob.dia = size
                pen.append(prob.overlap(prob.start()))
            t = fr.twist(la.shape, lay(co, fm, n, 0.05).shape)
            said = f"  N = {n}: D {la.unit:.3f} d_f, {la.shape.silks} silks, {len(la.shape.p)} nodes, overlap {pen[0]:.2e} at {shrink:.3f} ({pen[1]:.2f} at 1); against laid thin: wound otherwise {t[1]} ({t[0]:.2f}; {t[2]})"
            if n == 10:
                t = wound(la.shape, co.source, la.yarn_of)
                said += f"; against the solve: {t[0]} of two yarns, {t[1]} of one yarn" + (f", {t[2]} not cut" if t[2] else "")
            print(said, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
