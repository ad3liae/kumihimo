"""Task 105: the solves read by the photo's own steps (`Scripts/task103/photo.py`, `picture.py`), the weak tensions beside w = 1, and the pictures.

    .build/task075/venv/bin/python Scripts/task105/compare.py read [most lambda]          # every settled silk solve beside the three photos, and the lambdas that agree
    .build/task075/venv/bin/python Scripts/task105/compare.py sides FILE [...]           # these solves read from twelve sides: how sure a number is
    .build/task075/venv/bin/python Scripts/task105/compare.py beside W:WAY:LAM[:eased|:FILE] [...]      # beside.png
    .build/task075/venv/bin/python Scripts/task105/compare.py pulls LAM                   # pulls.png: the tubes, all the tensions at one lambda
    .build/task075/venv/bin/python Scripts/task105/compare.py cuts W:WAY:LAM [...]        # cuts.png

Pictures go to .build/task105/peek (outside git: the photos are the books').
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weak as wk  # noqa: E402   (first: it says where the files are)
import picture as pc  # noqa: E402

tu, sk, fr, rb, ph = wk.tu, wk.sk, wk.fr, wk.rb, pc.ph
WAY = dict(own="ねじる", least="ねじらない")


def _one(path: str) -> tuple:
    np.seterr(all="ignore")
    sh, g = fr.load(path)
    got, r = pc.read_solve(sh, float(g["unit"]), g["yarn_of"])
    return g["w"], g["way"], g["lam"], got, r, wk.began(path)


def read(most: float) -> None:
    want = ph.read(ph.photo())
    book = {f"教科書 p.{page}": ph.girth(ph.textbook(page)) for page in (88, 89)}
    paths = []
    for nm, path in sorted(wk.solves().items()):
        g = fr.load(path)[1]
        if g["done"] == "settled" and g["lam"] <= most and g["w"] <= 1.0 and g["way"] == "least":
            paths.append(path)
    with ProcessPoolExecutor(4) as pool:
        got = sorted(pool.map(_one, paths), key=lambda t: (-t[0], t[1], -t[2]))
    print("| w | 敷き方 | λ / D | " + ph.HEADER + " | 解そのものの 幅 ÷ 厚さ・1 回転 ÷ 幅 | 横 ÷ ほか |\n|" + "---|" * (ph.HEADER.count("|") + 6))
    print(f"| p.20 | | | {ph.row(want)} | | |")
    for nm, g in book.items():
        print(f"| {nm} | | | | {2 * g[2]:.1f}・{2 * g[3]:.1f} | {g[2] / g[3]:.2f} | {g[0] / g[2]:.2f} |")
    for w, way, lam, p, r, pulled in got:
        print(f"| {w:g} | {WAY[way]}・{pulled} | {lam:g} | {ph.row(p)} | {r.flat:.2f}・{r.helix:.2f} | {rb.others(r):.2f} |")
    goals = {"p.20": want.helix, **{nm: g[0] / g[2] for nm, g in book.items()}}
    for w, eased in sorted({(t[0], t[5]) for t in got}, reverse=True):
        rows = sorted((t for t in got if (t[0], t[5]) == (w, eased)), key=lambda t: t[2])
        lam, seen = np.array([t[2] for t in rows]), np.array([t[3].helix for t in rows])
        flat, lean = np.array([t[3].flat for t in rows]), {b: np.array([t[3].lean[b] for t in rows]) for b in ph.BANDS}
        for nm, goal in goals.items():
            at = [a + (goal - u) / (v - u) * (b - a) for a, b, u, v in zip(lam[:-1], lam[1:], seen[:-1], seen[1:]) if (u - goal) * (v - goal) <= 0 and u != v]
            print(f"w {w:g}（{eased}）・1 回転 ÷ 幅 {goal:.2f}（{nm}）: " + ("、".join(f"λ {v:.2f} D（最大 ÷ 最小 {np.interp(v, lam, flat):.2f}、傾き " + "・".join(f"{np.interp(v, lam, q):+.0f}°" for q in lean.values()) + "）" for v in at)
                  if at else (f"解けた範囲に無い（{seen.min():.2f}〜{seen.max():.2f}）" if len(seen) else "—")))


def named(text: str) -> tuple[float, str, float]:
    """`picture.named`; `W:WAY:LAM:eased` is the solve `weak.py silks lower` made (and what `rung --eased` made of it), `W:WAY:LAM:FILE` that solve."""
    w, way, lam, *more = text.split(":")
    sk.path_of = (lambda w_, way_, lam_: wk.solves()[more[0] + ".npz"]) if more and more[0] != "eased" else wk.eased if more else wk.silk
    return float(w), way, float(lam)


pc.named = named


def _turned(job: tuple) -> tuple:
    np.seterr(all="ignore")
    path, deg = job
    sh, g = fr.load(path)
    unit = float(g["unit"])
    r = rb.measured(sh, unit, g["yarn_of"])
    half, stitch = 0.5 * r.helix, sh.L / unit / r.wide
    img, on = pc.upright(sh, g["yarn_of"], r.wide * unit, 100.0, int(5.5 * half * 100.0), deg)
    p = ph.read(ph.outline(img, on), (0.75 * half, 1.3 * half), 1.5 * stitch)
    return p.flat, p.helix, 360 / p.turn, *p.lean.values()


def sides(files: list[str]) -> None:
    """The same cord photographed from twelve sides: how far each number moves with where the picture happens to begin."""
    print("| 解 | 最大 ÷ 最小 | 1 回転 ÷ 幅 | 1 目で回る角 | 傾き 桃 | 傾き 水色 |  （12 の向きの中央値、かっこは 4 分の 1 と 4 分の 3 の所）\n|---|---|---|---|---|---|")
    with ProcessPoolExecutor(4) as pool:
        for nm in files:
            path = next(os.path.join(d, nm + ".npz") for d in (wk.RUNS, wk.OLD) if os.path.exists(os.path.join(d, nm + ".npz")))
            got = np.array(list(pool.map(_turned, [(path, 270.0 + 30.0 * k) for k in range(12)])))
            q = np.percentile(got, (25, 50, 75), axis=0)
            print(f"| {nm} | " + " | ".join(f"{q[1, k]:{f}}（{q[0, k]:{f}}〜{q[2, k]:{f}}）" for k, f in enumerate((".2f", ".2f", ".1f", "+.0f", "+.0f"))) + " |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, more = sys.argv[1], sys.argv[2:]
    if what == "read":
        read(float(more[0]) if more else 2.0)
    elif what == "sides":
        sides(more)
    elif what == "pulls":
        tu.path_of = wk.best
        pc.pulls(float(more[0]))
    else:
        dict(beside=pc.beside, cuts=pc.cuts)[what](more)
