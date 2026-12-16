"""Task 105: is a solve sound where its threads run far back down the cord? Two things the solver's own checks do not see there.

    .build/task075/venv/bin/python Scripts/task105/sound.py known                 # the winding below, on threads whose answer is known
    .build/task075/venv/bin/python Scripts/task105/sound.py tubes|silks [MOST]    # every solve of both tasks up to this lambda

1. **The sections farther on** (`apart`). Task 095's contacts are between a section and itself or the next one. A thread that runs back more than half a section can meet
   the section after next, which nothing holds it off. Here every section up to FAR on is looked at.
2. **The winding** (`linked`). Task 095's `twist`, the check that stops a solve as 「すり抜け」, walks every silk through three sections from its cut and needs a plane that both silks of
   a pair cross once. A thread that runs far back comes into those sections from outside them (then the sum is no whole number), or crosses every plane more than once (then
   the pair counts as wound otherwise without having been looked at). Here: two endless silks a whole number of sections from home (`per`: four for this braid) sweep
   round each other by the same angle in every such stretch, per x psi and whole turns. **The whole turns do not change unless one silk goes through the other**, wherever either
   turns back, and no plane is asked for. Every piece that comes into the stretch is counted: the silks are walked from BEFORE sections before it to as many after.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weak as wk  # noqa: E402

nj, fr = wk.nj, wk.fr
FAR = 4
WAS = fr.twist                                                          # Task 095's


def home(src: np.ndarray) -> int:
    n, now = 1, np.asarray(src).copy()
    while not np.array_equal(now, np.arange(len(src))):
        n, now = n + 1, np.asarray(src)[now]
    return n


def excursion(sh: fr.Shape) -> float:
    """The farthest a silk runs back behind a place it has been at, in sections."""
    worst = 0.0
    for f in range(sh.silks):
        x = sh.followed(f, 3)[:, 0]
        worst = max(worst, float((np.maximum.accumulate(x) - x).max()))
    return worst / sh.L


def apart(sh: fr.Shape, far: int = FAR) -> list[float]:
    """The least distance between a silk of the section and one of the section k on, k = 0 .. far (neighbours along one silk left out). 1 is touching."""
    a, b = sh.segments()
    q = np.concatenate([sh.p, sh.ends()])
    silk = np.repeat(np.arange(sh.silks), sh.count)
    along = np.arange(len(sh.p)) - sh.off[silk]
    reach = 1.0 + 1.05 * float(np.linalg.norm(q[b] - q[a], axis=1).max())
    gap = int(math.ceil(fr.SELF_GAP / float(np.median(sh.spacings()))))
    mid = 0.5 * (q[a] + q[b])
    tree, out, to = cKDTree(mid), [], np.arange(sh.silks)               # to[f]: the silk f goes on as, k sections on
    before = np.zeros(sh.silks, dtype=int)                              # and how many segments of the way there lie in the sections between
    for k in range(far + 1):
        qk = sh.image(q, k)
        ij = tree.sparse_distance_matrix(cKDTree(0.5 * (qk[a] + qk[b])), reach, output_type="ndarray")
        i, j = ij["i"], ij["j"]
        on = i < j if k == 0 else np.ones(len(i), dtype=bool)
        same = silk[j] == to[silk[i]]
        step = before[silk[i]] + along[j] - along[i]
        on &= ~(same & (np.abs(step) <= gap))
        i, j = i[on], j[on]
        out.append(float(fr.cr.segment_distances(q[a[i]], q[b[i]], qk[a[j]], qk[b[j]])[0].min()) if len(i) else math.inf)
        before = before + sh.count[to]
        to = np.asarray(sh.src)[to]
    return out


def swept(sh: fr.Shape) -> np.ndarray:
    """(F, F): the turns the line from endless silk i to endless silk j sweeps in one section (named as at the stretch's own section), every piece with its sign."""
    back = int(math.ceil(excursion(sh))) + 2
    inv = np.argsort(sh.src)
    x0 = 0.5 * sh.L + 1e-7 * math.pi
    x1 = x0 + sh.L
    owner, sign, data, marks = [], [], [], [np.array([x0, x1])]
    for f in range(sh.silks):
        g = f
        for _ in range(back):
            g = int(inv[g])
        line = sh.image(sh.followed(g, 2 * back + 2), -back)
        for a, b, s in fr._pieces(line):
            q = line[a:b + 1][::s]
            if q[-1, 0] <= x0 or q[0, 0] >= x1 or q[-1, 0] - q[0, 0] < 1e-12:
                continue
            owner.append(f)
            sign.append(s)
            data.append(q)
            marks.append(q[(q[:, 0] > x0) & (q[:, 0] < x1), 0])
    owner, sign = np.array(owner), np.array(sign, dtype=float)
    grid = np.unique(np.concatenate(marks))
    yz = np.full((len(data), len(grid), 2), np.nan)
    for i, q in enumerate(data):
        on = (grid >= q[0, 0] - 1e-12) & (grid <= q[-1, 0] + 1e-12)
        for c in (0, 1):
            yz[i, on, c] = np.interp(grid[on], q[:, 0], q[:, 1 + c])
    lo, hi = np.array([np.nonzero(~np.isnan(v[:, 0]))[0][[0, -1]] if (~np.isnan(v[:, 0])).any() else (0, 0) for v in yz]).T
    out = np.zeros((sh.silks, sh.silks))
    for i in range(len(data)):
        j = np.nonzero((np.arange(len(data)) > i) & (owner != owner[i]) & (lo < hi[i]) & (hi > lo[i]))[0]
        if not len(j):
            continue
        rel = yz[j, lo[i]:hi[i] + 1] - yz[i, lo[i]:hi[i] + 1]
        u, v = rel[:, :-1], rel[:, 1:]
        t = np.arctan2(u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0], (u * v).sum(axis=-1))
        w = np.nansum(t, axis=1) * sign[i] * sign[j] / (2 * math.pi)
        np.add.at(out, (np.full(len(j), owner[i]), owner[j]), w)
        np.add.at(out, (owner[j], np.full(len(j), owner[i])), w)
    return out


def linked(sh: fr.Shape) -> tuple[np.ndarray, float]:
    """((F, F) whole turns of endless silks i and j round each other until both are home; the farthest any is from whole)."""
    one, per, now = swept(sh), home(sh.src), np.arange(sh.silks)
    total = np.zeros_like(one)
    for _ in range(per):
        total += one[now[:, None], now[None, :]]
        now = np.asarray(sh.src)[now]
    total -= per * sh.psi / (2 * math.pi)
    np.fill_diagonal(total, 0.0)
    whole = np.round(total)
    return whole, float(np.abs(total - whole).max())


_KEPT: dict = {}


def twist(a: fr.Shape, b: fr.Shape) -> tuple[float, int, str]:
    """In `fr.twist`'s place: (the largest difference, pairs wound otherwise, how far from whole numbers)."""
    key = (b.p.tobytes(), b.psi)
    if key not in _KEPT:
        _KEPT.clear()
        _KEPT[key] = linked(b)
    (wb, rb_), (wa, ra) = _KEPT[key], linked(a)
    d = np.abs(wa - wb)
    if max(ra, rb_) > 0.05:
        raise RuntimeError(f"the winding is no whole number ({ra:.2f}, {rb_:.2f})")
    return float(d.max()), int(np.count_nonzero(np.triu(d) > 0.5)), f"off whole numbers {max(ra, rb_):.0e}"


def known() -> None:
    """Two endless threads wound round each other n times in a section, one of them folded back (a Z) on its way; then one taken through the other."""
    def pair(n: float, fold: float, jump: bool = False) -> fr.Shape:
        s = np.linspace(0.0, 1.0, 241)
        L = 10.0
        x = L * (s + fold * np.sin(2 * math.pi * s))                    # runs back where fold > 1 / 2 pi
        a = 2 * math.pi * n * s
        one = np.column_stack([x, 1.5 * np.cos(a), 1.5 * np.sin(a)])
        if jump:                                                        # a loop of one carried round the other: the line between them goes once more round
            b = 2 * math.pi * s
            one = np.column_stack([x, 1.5 * np.cos(a + b), 1.5 * np.sin(a + b)])
        return fr.from_chains([one, np.column_stack([L * s, 0 * s, 0 * s])], np.arange(2), 2 * math.pi * (n % 1.0), L)
    for n, fold in ((0.0, 0.0), (0.0, 0.6), (1.0, 0.0), (1.0, 0.6), (2.3, 0.0), (2.3, 1.1)):
        w, off = linked(pair(n, fold))
        w2, off2 = linked(pair(n, fold, True))
        print(f"巻き {n:g} 回、後戻り {excursion(pair(n, fold)):.2f} 区間: {w[0, 1]:+.0f}（整数から {off:.0e}）、答え {math.floor(n):+d}。もう 1 回まわすと {w2[0, 1]:+.0f}（{off2:.0e}）")


def every(kind: str, most: float) -> None:
    print("| 解 | 止まった訳 | いちばん深い後戻り（区間） | いちばん近い所（太さ）: 同じ区間・次・2 つ先・3・4 | 手順と巻き方の違う組（整数からの外れ） | 前の数え方 |\n|---|---|---|---|---|---|")
    hands = {}
    for d in (wk.OLD, wk.RUNS):
        for nm in sorted(os.listdir(d)):
            if not nm.startswith(kind + "_"):
                continue
            sh, g = fr.load(os.path.join(d, nm))
            if g["lam"] > most:
                continue
            yarn_of = np.asarray(g["yarn_of"])
            if not hands:
                hands["w"] = linked(nj.first_shape(5.0))[0]
            w, off = linked(sh)
            want = hands["w"][yarn_of[:, None], yarn_of[None, :]]
            other = yarn_of[:, None] != yarn_of[None, :]
            bad = int(np.count_nonzero(np.triu((np.abs(w - want) > 0.5) & other)))
            rounds = str(g["rounds"])
            print(f"| {nm[:-4]} | {g['done']} | {excursion(sh):.2f} | " + "・".join(f"{v:.3f}" if v < 9 else "—" for v in apart(sh)) + f" | {bad}（{off:.0e}） | {rounds.rsplit('twist', 2)[1].split(',')[0][3:]} |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "known":
        known()
    else:
        every(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 99.0)
