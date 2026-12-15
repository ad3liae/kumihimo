"""Task 099: the solves with the turn held at 0 beside Task 097's and the ones let go on.

    .build/task075/venv/bin/python Scripts/task099/compare.py sums                 # lengths, overlaps, windings, the turn, the torque
    .build/task075/venv/bin/python Scripts/task099/compare.py apart                # how far the shapes are from each other, mirrors too
    .build/task075/venv/bin/python Scripts/task099/compare.py itself               # does a braid's mirror lie on the braid: of the procedure, not of one solve
    .build/task075/venv/bin/python Scripts/task099/compare.py values yotsu|hira|maru   # Task 097's table (one braid a process)
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment, minimize
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import zero as sv  # noqa: E402

fa, fr, rv = sv.fa, sv.fr, sv.rv
TITLE = {"yotsu": "丸四つ組", "hira": "平源氏組", "maru": "丸源氏組"}
WHAT = {"was": "097（自由）", "free": "自由のまま解き続けた", "zero": "0 に固定"}
ADOPT = 1e-3                                        # the instructions' bound on the sum of lengths


def shape(name: str, how: str) -> tuple[fr.Shape, dict]:
    return sv.exported(name)[1:] if how == "was" else fr.load(sv.run_path(name, how))


def sums() -> None:
    print("| 組み | 解 | Σℓ（d_f） | Σℓ ÷（絹糸 × 長さ） | 097 との差 | 自由のまま解き続けたものとの差 | 最大めり込み（d_f） | 097 と巻き方の違う組 | 区間の回り | 0 に置いたときの回ろうとする力（d_f / rad） | 点 | 回・時間 |\n|" + "---|" * 12)
    for name in sv.NAMES:
        total = {h: float(shape(name, h)[0].lengths().sum()) for h in WHAT}
        for how, what in WHAT.items():
            sh, g = shape(name, how)
            prob = fa.Fast(sh, threads=4)
            tw = fr.twist(sh, shape(name, "was")[0])
            pull = f"{float(g['torque']):+.2f}" if how == "zero" else "—"
            print(f"| {TITLE[name]} | {what}（{g['done']}） | {total[how]:.3f} | {total[how] / (sh.silks * sh.L):.5f} | {100 * (total[how] / total['was'] - 1):+.4f}% | {100 * (total[how] / total['free'] - 1):+.4f}% | "
                  f"{prob.overlap(prob.start()):.1e} | {tw[1]} | {math.degrees(sh.psi):+.3f}° | {pull} | {len(sh.p)} | {len(json.loads(g['rounds']))}・{float(g['seconds']):.0f} 秒 |", flush=True)
        worst = max(total["zero"] / total[h] - 1 for h in ("was", "free"))
        print(f"  → {TITLE[name]}: 0 に固定すると長くなるのは多くて {100 * worst:+.4f}%、{'採る' if worst < ADOPT else '採らない'}（境は {100 * ADOPT:g}%）")


# ------------------------------------------------------------------------------ how far apart

def mirrored(sh: fr.Shape) -> fr.Shape:
    """y -> -y: the braid in a mirror that stands along the axis."""
    return fr.Shape(sh.p * np.array([1.0, -1.0, 1.0]), sh.off, sh.src, -sh.psi, sh.L)


def reversed_(sh: fr.Shape) -> fr.Shape:
    """x -> -x: the braid in a mirror that stands square to the axis, its start at the other end; silk f is the one that ends where f began."""
    back = np.argsort(sh.src)
    chains = []
    for f in range(sh.silks):
        c = sh.image(sh.chain(f), -1)[::-1]                                # x from 0 down to -L
        chains.append(c * np.array([-1.0, 1.0, 1.0]))
    return fr.from_chains(chains, back, -sh.psi, sh.L)


def cores(sh: fr.Shape, yarn_of: np.ndarray) -> tuple[fr.Shape, np.ndarray]:
    """Every yarn's middle, as Task 097's `check.cores`."""
    nums = np.unique(yarn_of)
    out = []
    for n in nums:
        mine = []
        for f in np.nonzero(yarn_of == n)[0]:
            p = sh.chain(int(f))
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            mine.append(np.stack([np.interp(np.linspace(0.0, u[-1], 241), u, p[:, c]) for c in range(3)], axis=1))
        out.append(np.mean(mine, axis=0))
    goes = np.array([int(np.searchsorted(nums, yarn_of[sh.src[np.nonzero(yarn_of == n)[0][0]]])) for n in nums])
    return fr.from_chains(out, goes, sh.psi, sh.L), nums


def put(p: np.ndarray, v, slow: float) -> np.ndarray:
    """Points turned by v[0] (and by `slow` a unit of length along the axis: the difference of the two cords' own slow turns) and moved by v[1]."""
    a = v[0] + slow * p[:, 0]
    c, k = np.cos(a), np.sin(a)
    return np.stack([p[:, 0] + v[1], c * p[:, 1] - k * p[:, 2], k * p[:, 1] + c * p[:, 2]], axis=1)


def laid_on(a: fr.Shape, b: fr.Shape, ya: np.ndarray, yb: np.ndarray, anywhere: bool) -> dict:
    """Cord a laid on cord b: the turn and the shift that bring a's yarns' middles nearest to some yarn's middle of b, their slow turns evened out; which yarn lies on
    which; then the silks of each such pair of yarns, matched one to one. `anywhere`: every turn and shift is tried, otherwise only near where they are."""
    ca, _ = cores(a, ya)
    cb, _ = cores(b, yb)
    far = [cb.followed(f, 6) for f in range(cb.silks)]
    tree, of = cKDTree(np.concatenate(far)), np.repeat(np.arange(len(far)), [len(p) for p in far])
    rows = [ca.followed(f, 1)[::6] for f in range(ca.silks)]
    mine, own = np.concatenate(rows), np.repeat(np.arange(len(rows)), [len(p) for p in rows])
    slow = (b.psi - a.psi) / a.L
    base = 3.0 * a.L                                                       # into the middle of b's six sections
    cost = lambda v: float((tree.query(put(mine, (v[0], base + v[1]), slow))[0] ** 2).mean())  # noqa: E731
    grid = [(t, x) for t in np.radians(np.arange(-180.0, 180.0, 7.5)) for x in np.linspace(-0.5, 0.5, 25) * a.L] if anywhere else [(b.psi * 3.0, 0.0)]
    best = minimize(cost, min(grid, key=cost), method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-10)).x
    e, k = tree.query(put(mine, (best[0], base + best[1]), slow))
    on = [set(of[k][own == y].tolist()) for y in range(len(rows))]
    out = dict(turn=float(best[0]), shift=float(best[1]) / a.L, core=e, one=all(len(v) == 1 for v in on) and len({next(iter(v)) for v in on}) == len(on))
    if not out["one"]:
        return out
    # the silks: b's followed through six sections, by the yarn they begin in; a's through one
    nb = np.unique(yb)
    e2 = []
    for y, v in enumerate(on):
        mine_s = [f for f in range(a.silks) if ya[f] == np.unique(ya)[y]]
        theirs = [f for f in range(b.silks) if yb[f] == nb[next(iter(v))]]
        pa = [put(fine(a.followed(f, 1), 0.1), (best[0], base + best[1]), slow) for f in mine_s]
        tb = [cKDTree(fine(b.followed(f, 6), 0.1)) for f in theirs]
        d = [[t.query(p)[0] for t in tb] for p in pa]
        i, j = linear_sum_assignment(np.array([[float((w ** 2).mean()) for w in r] for r in d]))
        e2 += [d[s][t] for s, t in zip(i, j)]
    out["silk"] = np.concatenate(e2)
    return out


def fine(c: np.ndarray, step: float) -> np.ndarray:
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    at = np.linspace(0.0, u[-1], int(math.ceil(u[-1] / step)) + 1)
    return np.stack([np.interp(at, u, c[:, k]) for k in range(3)], axis=1)


def _row(what: str, r: dict, unit: float) -> str:
    s = r.get("silk")
    return (f"| {what} | {math.degrees(math.remainder(r['turn'], 2 * math.pi)):+.1f}°、{math.remainder(r['shift'], 1.0):+.3f} 区間 | {np.median(r['core']) / unit:.3f} / {r['core'].max() / unit:.3f} | {'はい' if r['one'] else 'いいえ'} | "
            + (f"{np.median(s):.3f} / {np.percentile(s, 95):.3f} / {s.max():.3f}" if s is not None else "—") + " |")


HEAD = "置き方（回し、ずらし） | 糸の芯の離れ 中央値 / 最大（D） | どの糸も 1 本の糸に重なる | 絹糸どうしの離れ 中央値 / 95% / 最大（d_f） |\n|"


def apart() -> None:
    print("| 組み | 比べた 2 つ | " + HEAD + "---|" * 6)
    for name in sv.NAMES:
        s = {h: shape(name, h)[0] for h in WHAT}
        y = {h: np.asarray(shape(name, h)[1]["yarn_of"]) for h in WHAT}
        u = float(shape(name, "was")[1]["unit"])
        pairs = [("0 に固定 と 097", s["zero"], s["was"], y["zero"], y["was"], False), ("0 に固定 と 自由のまま続けた", s["zero"], s["free"], y["zero"], y["free"], False),
                 ("097 と 自由のまま続けた", s["was"], s["free"], y["was"], y["free"], False),
                 ("0 に固定 と 097 の鏡", mirrored(s["was"]), s["zero"], y["was"], y["zero"], True), ("097 と 097 の鏡", mirrored(s["was"]), s["was"], y["was"], y["was"], True),
                 ("0 に固定 と その鏡", mirrored(s["zero"]), s["zero"], y["zero"], y["zero"], True)]
        for what, a, b, ya, yb, anywhere in pairs:
            print(f"| {TITLE[name]} " + _row(what, laid_on(a, b, ya, yb, anywhere), u), flush=True)


def itself() -> None:
    print("| 組み（0 に固定した解） | 鏡 | " + HEAD + "---|" * 6)
    for name in sv.NAMES:
        sh, g = shape(name, "zero")
        y, u = np.asarray(g["yarn_of"]), float(g["unit"])
        for what, m in (("軸に沿って立てた鏡（左右）", mirrored(sh)), ("軸に直角に立てた鏡（天地）", reversed_(sh))):
            ym = y if what.startswith("軸に沿") else y
            print(f"| {TITLE[name]} " + _row(what, laid_on(m, sh, ym, y, True), u), flush=True)


# ---------------------------------------------------------------------------------- 097's table

def values(name: str) -> None:
    fa.BUILD = sv.BUILD
    os.makedirs(os.path.join(sv.BUILD, "peek"), exist_ok=True)
    if name == "yotsu":
        sys.path.insert(0, os.path.join(fa._SCRIPTS, "task081"))
        import measure as ms
        import values as vl
        print("| 解 | Σℓ ÷（絹糸 × 長さ） | 1 サイクル ÷ 横から見た幅 | 横から見た幅（D） | 外径（D） | 束の W/T | 紫の傾き（細かい / 粗い） | 緑の下の縁（粗い） | 糸の回り |\n|" + "---|" * 9)
        for how, what in WHAT.items():
            sh, g = shape(name, how)
            _, s = vl.yotsu_as_081(sh, g, ms)
            m, w, r = ms.br.measure(s), ms.lm.side_width(s), ms.read(s)
            print(f"| {what} | {sh.lengths().sum() / (sh.silks * sh.L):.4f} | {m.cycle / w:.3f} | {w / s.braid.unit:.3f} | {m.outer / s.braid.unit:.3f} | {m.ratio:.2f} | {r['fuji_fine']:+.1f}° / {r['fuji_coarse']:+.1f}° | "
                  f"{r['white_lower_coarse']:+.1f}° | " + " ".join(f"{t:+.2f}" for t in m.turns) + " |", flush=True)
        return
    mod = __import__({"hira": "hira", "maru": "maru"}[name])
    cs = []
    for how, what in WHAT.items():
        had = fa.BUILD
        if how == "was":
            fa.BUILD = rv.BUILD
        c = mod.cases([os.path.basename(sv.exported(name)[0])[:-4] if how == "was" else f"{name}_{how}"])[0]
        fa.BUILD = had
        cs.append((what,) + tuple(c[1:]))
    if name == "maru":
        mod.table(cs)
        mod.rm.same_way(cs)
        return
    for c in cs:                                                           # as Task 097's `values.hira`
        mod.ds.UNIT = c[1]["unit"]
        mod.rh.table([c])
        print(f"1 段 ÷ 幅: {float(c[1]['lam']) / mod.ds.measure(c[1]).width:.3f}\n", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "values":
        values(sys.argv[2])
    else:
        dict(sums=sums, apart=apart, itself=itself)[sys.argv[1]]()
