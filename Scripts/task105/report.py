"""Task 105: Task 103's tables with the weak tensions beside the others, and whether a weakly pulled thread comes loose.

    .build/task075/venv/bin/python Scripts/task105/report.py tubes|best [5,3,2]          # the ladders; the least of all the beginnings (`weak.py tubes best`)
    .build/task075/venv/bin/python Scripts/task105/report.py silks [most lambda]
    .build/task075/venv/bin/python Scripts/task105/report.py shortest [most lambda]      # every w and lambda: E of every beginning, the shortest first

**Loose** (`loose`), of the yellow threads: how far the braid's width is theirs alone at the edges (D, both sides' mean over the cuts: the width with them less the width
without, halved), how much of their length runs back down the cord, and how much of it nothing touches (no other thread within 1.02 thicknesses). A thread pulled at
all is straight where nothing touches it, so a loop of slack cannot be in a settled solve; what can be is a loop held open by what goes through it.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weak as wk  # noqa: E402

tu, sk, nj, fr, pu, rb = wk.tu, wk.sk, wk.nj, wk.fr, wk.pu, wk.rb


def loose(sh: fr.Shape, unit: float, yarn_of: np.ndarray, angle: float) -> tuple[float, float, float]:
    ours = nj.ACROSS[np.asarray(yarn_of)]
    pts, who, share = [], [], 0.0
    total = 0.0
    for f in range(sh.silks):
        line = rb.untwisted(sh.followed(f, 3), sh.psi, sh.L)
        seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
        if ours[f]:
            total += float(seg.sum())
            share += float(seg[np.diff(line[:, 0]) < 0].sum())
        u = np.concatenate([[0.0], np.cumsum(seg)])
        at = np.linspace(0.0, u[-1], int(math.ceil(u[-1] / 0.05)) + 1)
        pts.append(np.stack([np.interp(at, u, line[:, k]) for k in range(3)], axis=1) - np.array([sh.L, 0, 0]))
        who.append(np.full(len(at), f))
    p, who = np.concatenate(pts), np.concatenate(who)
    u = p[:, 1] * math.cos(angle) + p[:, 2] * math.sin(angle)
    out = []
    for x in (np.arange(rb.CUTS) + 0.5) / rb.CUTS * sh.L:
        near = np.abs(p[:, 0] - x) < 0.5
        r = np.sqrt(0.25 - (p[near, 0] - x) ** 2)
        a, hi, lo = ours[who[near]], u[near] + r, u[near] - r
        out.append(0.5 * ((hi.max() - lo.min()) - (hi[~a].max() - lo[~a].min())))
    # what touches a yellow silk: any silk of another yarn or of its own but itself (its own next turns of the cord are other silks by `followed`'s start)
    on = (p[:, 0] >= 0) & (p[:, 0] < sh.L) & ours[who]
    tree = cKDTree(p)
    free = 0
    for q, f in zip(p[on], who[on]):
        n = np.array(tree.query_ball_point(q, 1.02))
        free += not (who[n] != f).any()
    return float(np.mean(out)) / unit, share / total, free / int(on.sum())


def found(kind: str) -> list[tuple[fr.Shape, dict]]:
    """Task 103's silks too, where this task has none of that name."""
    at = wk.solves() if kind == "silks" else {nm: os.path.join(wk.RUNS, nm) for nm in os.listdir(wk.RUNS) if nm.startswith(kind + "_")}
    return [(sh, dict(g, file=nm)) for nm, path in sorted(at.items()) for sh, g in (fr.load(path),)]


def table(kind: str, keep) -> None:
    print("| λ / D | w |" + (" 敷き方 |" if kind == "silks" else " どの w の解から |" if kind == "best" else "") + " Σwℓ ÷（Σw・λ） | Σℓ ÷（16 λ） | めり込み・違う組 | " + rb.HEADER + " | 黄だけの張り出し（D） | 黄の後戻り | 黄の触れない所 | 回・時間 |\n|" + "---|" * (11 + (kind != "tubes") + rb.HEADER.count("|")))
    for sh, g in sorted((t for t in found(kind) if keep(t[1])), key=lambda t: (-t[1]["lam"], str(t[1].get("way", "")), -t[1]["w"])):
        unit, yarn_of = float(g["unit"]), g["yarn_of"]
        weight, r, m = tu.tension(g["w"], yarn_of), json.loads(g["rounds"]), rb.measured(sh, unit, yarn_of)
        a, b, c = loose(sh, unit, yarn_of, m.angle)
        way = f" {dict(own='ねじる', least='ねじらない')[g['way']]}・{wk.began(g['file'])} |" if kind == "silks" else f" {g['from_w']:g} |" if kind == "best" else ""
        print(f"| {g['lam']:g} | {g['w']:g} |{way} {pu.energy(sh, weight) / (weight.sum() * sh.L):.5f} | {sh.lengths().sum() / (sh.silks * sh.L):.5f} | {r[-1]['overlap']:.1e}・{r[-1]['twist']} | {rb.row(m)} | {a:.2f} | {b:.0%} | {c:.0%} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


def shortest(most: float) -> None:
    print("| w | λ / D | 始めた所 | Σwℓ ÷（Σw・λ） | いちばん短い解より | 幅 ÷ 厚さ | 1 回転 ÷ 幅 | 横 ÷ ほか | ファイル |\n|---|---|---|---|---|---|---|---|---|")
    for (w, way, lam), rows in sorted(wk.shortest().items(), key=lambda t: (-t[0][0], -t[0][2])):
        if way == "least" and w <= 1 and lam <= most:
            for e, path in rows:
                sh, g = fr.load(path)
                r = rb.measured(sh, float(g["unit"]), g["yarn_of"])
                print(f"| {w:g} | {lam:g} | {wk.began(path)} | {e:.5f} | {100 * (e / rows[0][0] - 1):+.2f}% | {r.flat:.2f} | {r.helix:.2f} | {rb.others(r):.2f} | {os.path.basename(path)[:-4]} |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, more = sys.argv[1], sys.argv[2:]
    if what in ("tubes", "best"):
        lams = [float(v) for v in more[0].split(",")] if more else None
        table(what, lambda g: lams is None or g["lam"] in lams)
    elif what == "shortest":
        shortest(float(more[0]) if more else 1.75)
    else:
        table("silks", lambda g: g["lam"] <= (float(more[0]) if more else 1.75) and g["w"] <= 1.5)
