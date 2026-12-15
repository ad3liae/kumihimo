"""Task 095: measures that need only the silks' polylines, the same for a plane solve and a free one.

    .build/task075/venv/bin/python Scripts/task095/shapes.py          # the table of every run there is

- **Runs across** (Task 091's): the segments leaning more than RUN_LEAN = 80 deg from the axis, taken together where they
  follow each other along the silk, and how far across (square to the axis) each run goes. Here the lean is the angle from
  the direction the silk goes on in (+x), so a segment going back along the axis leans more than 90 deg and belongs to a
  run. Cut at the section's end as Task 091 cut them (its numbers come out the same on its own shape).
- **Going back**: the stretches where x falls along the silk: how many, how far back, on how many silks, how far from the axis.
- **Straight pieces**: the longest piece of silk that turns by less than STRAIGHT = 5 deg from end to end and leans more
  than 80 deg: on planes a whole step across is one straight piece, however long.
- **Within one thin layer** (`in_layer`): how far across a silk goes while its x stays within one gap between the plane
  solve's planes: the cut itself, a silk lying in one thin layer square to the axis, whatever the nodes are.
- **On planes** (`on_planes`): (y, z) of every silk at planes x = k h, for the older measures that want planes. Where a silk
  crosses a plane more than once, the middle crossing.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free as fr  # noqa: E402
import sources as so  # noqa: E402

RUN_LEAN = 80.0                         # deg
STRAIGHT = 5.0                          # deg
RUNS = os.path.join(so.BUILD, "task095", "runs")


def plane_shape(name: str) -> tuple[fr.Shape, so.Planes]:
    pl = so.load(name)
    return fr.from_chains([np.column_stack([pl.t, q]) for q in pl.yz], pl.src, pl.psi, float(pl.t[-1])), pl


def leans(c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(each segment's angle from +x, deg; how far across it goes)."""
    d = np.diff(c, axis=0)
    across = np.linalg.norm(d[:, 1:], axis=1)
    return np.degrees(np.arctan2(across, d[:, 0])), across


def stretches(on: np.ndarray) -> list[tuple[int, int]]:
    """[(first, past the last)] of the runs of True."""
    e = np.diff(np.concatenate([[0], on.astype(int), [0]]))
    return list(zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]))


def runs_across(sh: fr.Shape, lean: float = RUN_LEAN) -> list[tuple[int, int, int, float]]:
    """[(silk, first segment, segments, how far across)]"""
    out = []
    for f in range(sh.silks):
        a, across = leans(sh.chain(f))
        out += [(f, int(i), int(j - i), float(across[i:j].sum())) for i, j in stretches(a > lean)]
    return out


def going_back(sh: fr.Shape) -> dict:
    """Read on two sections of each silk, counting the stretches that begin in the first."""
    back, where, silks, length = [], [], set(), 0.0
    before = np.argsort(sh.src)         # the silk whose next section is this one
    for f in range(sh.silks):
        c = sh.followed(f, 2)
        m = int(sh.count[f])
        dx = np.diff(c[:, 0])
        ell = np.linalg.norm(np.diff(c, axis=0), axis=1)
        length += float(ell[:m][dx[:m] < 0].sum())
        for i, j in stretches(dx < 0):
            if i >= m or (i == 0 and np.diff(sh.chain(int(before[f]))[-2:, 0])[0] < 0):
                continue                # it begins in the next section, or began in the one before
            back.append(float(c[i, 0] - c[j, 0]))
            where.append(float(np.median(np.linalg.norm(c[i:j + 1, 1:], axis=1))))
            silks.add(f)
    total = float(sh.lengths().sum())
    return dict(count=len(back), silks=len(silks), back=np.array(back), where=np.array(where), share=length / total,
                segments=int(sum((np.diff(sh.chain(f)[:, 0]) < 0).sum() for f in range(sh.silks))))


def straight_pieces(sh: fr.Shape) -> np.ndarray:
    """(F,): the longest piece of each silk leaning more than RUN_LEAN whose directions all lie within STRAIGHT of its first's."""
    out = np.zeros(sh.silks)
    for f in range(sh.silks):
        c = sh.chain(f)
        a, _ = leans(c)
        d = np.diff(c, axis=0)
        ell = np.linalg.norm(d, axis=1)
        u = d / ell[:, None]
        for i, j in stretches(a > RUN_LEAN):
            for s in range(i, j):
                ok = u[s:j] @ u[s] > math.cos(math.radians(STRAIGHT))
                n = len(ok) if ok.all() else int(np.argmin(ok))
                out[f] = max(out[f], float(ell[s:s + n].sum()))
    return out


def in_layer(sh: fr.Shape, layer: float, step: float = 0.05) -> list[float]:
    """Each place where a silk goes across while its x stays within `layer`: how far (the widest first at each place, places
    not overlapping; those over 1 d_f)."""
    out = []
    for f in range(sh.silks):
        c = sh.chain(f)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        at = np.linspace(0.0, u[-1], int(u[-1] / step) + 2)
        p = np.stack([np.interp(at, u, c[:, k]) for k in range(3)], axis=1)
        go = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p[:, 1:], axis=0), axis=1))])
        x = p[:, 0]
        far, end = np.zeros(len(x)), np.zeros(len(x), dtype=int)
        for i in range(len(x)):
            lo = np.minimum.accumulate(x[i:i + int(25 / step)])
            hi = np.maximum.accumulate(x[i:i + int(25 / step)])
            j = i + int(np.count_nonzero(hi - lo <= layer * 1.001)) - 1
            far[i], end[i] = go[j] - go[i], j
        used = np.zeros(len(x), dtype=bool)
        for i in np.argsort(-far):
            if far[i] <= 1.0:
                break
            if not used[i:end[i] + 1].any():
                used[i:end[i] + 1] = True
                out.append(float(far[i]))
    return sorted(out, reverse=True)


def folds(sh: fr.Shape) -> np.ndarray:
    """Every node's turn (deg)."""
    out = []
    for f in range(sh.silks):
        c = sh.followed(f, 2)[:int(sh.count[f]) + 2]
        d = np.diff(c, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        out.append(np.degrees(np.arccos(np.clip((d[:-1] * d[1:]).sum(axis=1), -1.0, 1.0))))
    return np.concatenate(out)


def radii(sh: fr.Shape, reach: float = 0.5) -> np.ndarray:
    """Every place's bend (d_f): the circle through the points `reach` before and after it along the silk (the same
    scale on any spacing)."""
    out = []
    for f in range(sh.silks):
        c = sh.followed(f, 2)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        at = np.arange(reach, reach + float(u[int(sh.count[f])]), 0.1)
        p, q, r = (np.stack([np.interp(at + e, u, c[:, k]) for k in range(3)], axis=1) for e in (-reach, 0.0, reach))
        area = np.linalg.norm(np.cross(p - q, r - q), axis=1)
        out.append(np.linalg.norm(p - q, axis=1) * np.linalg.norm(r - q, axis=1) * np.linalg.norm(p - r, axis=1) / np.maximum(2 * area, 1e-12))
    return np.concatenate(out)


def on_planes(sh: fr.Shape, per: int) -> np.ndarray:
    """(F, per + 1, 2): every silk at x = 0, h, ... L, the last plane the first one's image."""
    h = sh.L / per
    at = sh.L + np.arange(per + 1) * h
    out = np.full((sh.silks, per + 1, 2), np.nan)
    for f in range(sh.silks):
        c = sh.followed(f, 3)
        x = c[:, 0]
        a, b = x[:-1], x[1:]
        for k, v in enumerate(at):
            i = np.nonzero((np.minimum(a, b) <= v) & (v < np.maximum(a, b)))[0]
            i = i[(len(i) - 1) // 2] if len(i) else int(np.argmin(np.abs(0.5 * (a + b) - v)))
            w = float(np.clip((v - a[i]) / (b[i] - a[i]), 0.0, 1.0))
            out[sh.src[f], k] = c[i, 1:] * (1 - w) + c[i + 1, 1:] * w
    c, s = math.cos(-sh.psi), math.sin(-sh.psi)
    out = np.stack([c * out[..., 0] - s * out[..., 1], s * out[..., 0] + c * out[..., 1]], axis=-1)
    c, s = math.cos(sh.psi), math.sin(sh.psi)
    first = out[sh.src, 0]
    out[:, -1] = np.stack([c * first[:, 0] - s * first[:, 1], s * first[:, 0] + c * first[:, 1]], axis=-1)
    return out


def lines(sh: fr.Shape, copies: int, step: float = 0.2) -> np.ndarray:
    """(F, P, 3): every silk followed through `copies` sections, P points evenly along it (every silk as many), on its own
    straight pieces. Checked: no step longer than `step`, so no silk is joined to another."""
    cs = [sh.followed(f, copies) for f in range(sh.silks)]
    us = [np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]) for c in cs]
    n = int(math.ceil(max(u[-1] for u in us) / step)) + 1
    out = np.stack([np.stack([np.interp(np.linspace(0.0, u[-1], n), u, c[:, k]) for k in range(3)], axis=1) for c, u in zip(cs, us)])
    if np.linalg.norm(np.diff(out, axis=1), axis=2).max() > step * 1.001:
        raise RuntimeError("a silk's line has a gap")
    return out


def measured(nm: str, sh: fr.Shape, plain: fr.Shape, unit: float, gap: float) -> dict:
    prob = fr.Free(sh, threads=4)
    prob.take(sh)
    pen = prob.overlap(prob.start())
    ra = runs_across(sh)
    far = np.array([r[3] for r in ra]) if ra else np.zeros(1)
    gb = going_back(sh)
    st = straight_pieces(sh)
    fo, rr = folds(sh), radii(sh)
    lean = np.concatenate([leans(sh.chain(f))[0] for f in range(sh.silks)])
    ell = sh.spacings()
    own = same_silk(sh)
    return dict(name=nm, nodes=len(sh.p), sum=float(sh.lengths().sum()), overlap=pen, twist=fr.twist(sh, plain), runs=len(ra), far=far.max(),
                far99=float(np.percentile(far, 99)), over1=int((far > 1.0).sum()), back=gb, straight=st, layer=in_layer(sh, gap), fold=(fo.max(), float(np.percentile(fo, 99))),
                radius=(float(np.percentile(rr, 1)), float(np.percentile(rr, 5))), seg=float(ell.max()), unit=unit,
                steep=float(ell[lean > 80].sum() / ell.sum()), mid=float(ell[(lean > 80) & (lean < 100)].sum() / ell.sum()), own=own)


def same_silk(sh: fr.Shape) -> float:
    """The least distance between two places of one silk farther apart than SELF_GAP along it (1 where none is nearer)."""
    prob = fr.Free(sh)
    q = prob.points(prob.start())
    low = 1.0
    i, j = prob.pairs(q, 1.0 + 2 * float(sh.spacings().max()))
    jj = j - prob.n * (j >= prob.n)
    si, sj = prob.silk[i], prob.silk[jj]
    on = np.where(j >= prob.n, sj == sh.src[si], si == sj)
    if on.any():
        d, *_ = fr.cr.segment_distances(q[prob.a2[i[on]]], q[prob.b2[i[on]]], q[prob.a2[j[on]]], q[prob.b2[j[on]]])
        low = min(low, float(d.min()))
    return low


HEAD = ("| 形 | 点 | Σℓ（d_f） | 面の解との差 | めり込み | 巻き方の違う組 | 80° より寝た連なり | 横へ行く最大 | 上位 1% | 1 d_f を超える連なり | まっすぐ寝た線の最大（絹糸ごとの中央値） | 面の隙間 1 つの厚さの中で横へ行く最大（1・2・3 d_f を超える所） | "
        "逆に戻る所（絹糸） | 戻る量 最大 / 中央値 | その長さ | 戻る所の軸からの距離（D） | 寝た所の長さ | 折れ角 最大 / 上位 1% | 半径の 1% / 5% | 同じ絹糸どうしの最短 |\n|" + "---|" * 20)


def row(m: dict, base: float) -> str:
    b = m["back"]
    return (f"| {m['name']} | {m['nodes']} | {m['sum']:.2f} | {100 * (m['sum'] / base - 1):+.2f}% | {m['overlap']:.1e} | {m['twist'][1]} | {m['runs']} | {m['far']:.2f} | "
            f"{m['far99']:.2f} | {m['over1']} | {m['straight'].max():.2f}（{np.median(m['straight']):.2f}） | {max(m['layer'] + [0.0]):.2f}（{len(m['layer'])}・{sum(v > 2 for v in m['layer'])}・{sum(v > 3 for v in m['layer'])}） | {b['count']}（{b['silks']} 本） | "
            + (f"{b['back'].max():.2f} / {np.median(b['back']):.2f} | {100 * b['share']:.1f}% | {np.median(b['where']) / m['unit']:.2f}" if b["count"] else "— | 0% | —")
            + f" | {100 * m['steep']:.1f}% | {m['fold'][0]:.0f}° / {m['fold'][1]:.0f}° | {m['radius'][0]:.2f} / {m['radius'][1]:.2f} | {m['own']:.3f} |")


def main() -> None:
    print(HEAD)
    for name in ("yatsu4", "yatsu3", "yatsu2.75", "maru2.4", "hira2.5"):
        poly, pl = plane_shape(name)
        base, gap = float(poly.lengths().sum()), float(pl.t[1] - pl.t[0])
        print(row(measured(f"{name} 面（{pl.per} 面、隙間 {gap:.4f}）", poly, poly, pl.unit, gap), base), flush=True)
        for s_max in (0.5, 0.35):
            print(row(measured(f"{name} 面の解を {s_max:g} で引き直し", fr.from_planes(pl.t, pl.yz, pl.psi, pl.src, s_max), poly, pl.unit, gap), base), flush=True)
        for path in sorted(glob.glob(os.path.join(RUNS, f"{name}*.npz"))):
            stem = os.path.basename(path)[:-4]
            if stem != name and not stem.startswith(name + "_"):
                continue
            sh, g = fr.load(path)
            print(row(measured(f"{stem}（{g['done']}、{len(json.loads(g['rounds']))} 回、{float(g.get('seconds', math.nan)):.0f} 秒）", sh, poly, pl.unit, gap), base), flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
