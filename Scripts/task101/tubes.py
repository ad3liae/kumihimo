"""Task 101, stage one: 角八つ組 with a yarn as one tube of D, one dan as the repeat, every node free.

    .build/task075/venv/bin/python Scripts/task101/tubes.py solve [--lam 5] [--reading inside|outside] [--turn zero|free] [--threads 2]
    .build/task075/venv/bin/python Scripts/task101/tubes.py table      # every solve: its length, its turn, its section, where the four threads of the 特徴 are
    .build/task075/venv/bin/python Scripts/task101/tubes.py same       # the two readings laid on each other

Task 095's solver (Task 096's C kernel) on eight "silks" of thickness 1 = D: the hands' own shape (`kaku.first_shape`) laid thin, grown (`fast.grow`), then solved to the
rule every solve since Task 095 stops by. `zero`: the section's turn held at 0 (Task 099's `Held`); `free`: a variable. Nodes 0.2 D apart (the silks' 0.5 d_f
is 0.13 D).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaku as kk  # noqa: E402
import square as sq  # noqa: E402

fa, fr, sv = kk.fa, kk.fr, kk.sv
BUILD = os.path.join(fa.REPO, ".build", "task101")
RUNS = os.path.join(BUILD, "runs")
S_MAX, THIN = 0.2, 0.35
PLAIN = fa.Fast


def path_of(lam: float, reading: str, turn: str) -> str:
    return os.path.join(RUNS, f"tubes_{reading}_{turn}_lam{lam:g}.npz")


def logger(stem: str):
    os.makedirs(os.path.join(BUILD, "logs"), exist_ok=True)
    os.makedirs(RUNS, exist_ok=True)
    f = open(os.path.join(BUILD, "logs", stem + ".log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()
    return log


def solve(lam: float, reading: str, turn: str, threads: int, limit: float) -> None:
    clock = time.perf_counter()
    path = path_of(lam, reading, turn)
    log = logger(os.path.basename(path)[:-4])
    fr.Free = fa.Fast = sv.Held if turn == "zero" else PLAIN
    first = fr.resampled(kk.first_shape(lam, reading), S_MAX, cubic=False).shape
    prob = PLAIN(first, S_MAX)
    prob.dia = THIN
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {reading}, turn {turn}, lambda {lam:g} D: {len(first.p)} nodes, sum {first.lengths().sum():.2f} D, laid at {THIN} D "
        f"with an overlap of {prob.overlap(prob.start()):.3f}, pid {os.getpid()}")
    sh, grown, _ = fa.grow(first, THIN, log, limit, threads, S_MAX, first=first)
    meta = dict(name="kaku", reading=reading, turn=turn, lam=lam, unit=1.0, yarn_of=np.arange(8), n=1, s_max=S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off,
                first_psi=first.psi, grown=json.dumps(grown))

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, S_MAX, first=first, keep=keep)
    secs = time.perf_counter() - clock
    torque = sv.Held.last.torque if turn == "zero" else 0.0
    keep(d.shape, d.rounds, d.why, seconds=secs, margin=d.margin, torque=torque)
    log(f"  {d.why}: sum / (tubes x L) {d.shape.lengths().sum() / (8 * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.4f} deg, "
        f"wound otherwise than the hands {d.rounds[-1]['twist']}, {len(d.rounds)} rounds, {secs:.0f} s")


def solves() -> list[tuple[str, fr.Shape, dict]]:
    out = []
    for nm in sorted(os.listdir(RUNS)):
        if nm.startswith("tubes_"):
            sh, g = fr.load(os.path.join(RUNS, nm))
            out.append((nm[:-4], sh, g))
    return sorted(out, key=lambda t: (-t[2]["lam"], t[2]["reading"], t[2]["turn"]))


def table() -> None:
    print("| λ / D | 読み | ねじの角 | Σℓ ÷（8 λ） | 区間の回り | 回ろうとする力（D / rad） | めり込み（D） | 手順と巻き方の違う組 | " + sq.HEADER + " | 回・時間 |\n|" + "---|" * (8 + sq.HEADER.count("|") + 2))
    for _, sh, g in solves():
        s = sq.Section(sh, 1.0, np.asarray(g["yarn_of"]))
        r = json.loads(g["rounds"])
        print(f"| {g['lam']:g} | {g['reading']} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {sh.lengths().sum() / (8 * sh.L):.5f} | {math.degrees(sh.psi):+.3f}° | "
              + (f"{g['torque']:+.3f}" if g["turn"] == "zero" else "—") + f" | {r[-1]['overlap']:.1e} | {r[-1]['twist']} | {s.row()} | {g['done']}、{len(r)} 回・{g['seconds']:.0f} 秒 |", flush=True)


def fine(sh: fr.Shape, f: int, copies: int, step: float = 0.01) -> np.ndarray:
    """The thread followed through `copies` sections, a point every `step` D."""
    p = sh.followed(f, copies)
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0.0, u[-1], int(u[-1] / step) + 1), u, p[:, k]) for k in range(3)], axis=1)


def laid_on(a: fr.Shape, b: fr.Shape, flip: tuple[float, float, float] = (1.0, 1.0, 1.0)) -> tuple[float, float, np.ndarray, list[list[int]]]:
    """a (first multiplied by `flip`) turned about the axis and moved along it to lie on b as near as it will, whatever thread on whatever: (the turn, rad; the shift; every
    point's distance to b's nearest thread; for each thread of a, the threads of b it lies on)."""
    per = 5
    lines = [fine(b, f, per) for f in range(b.silks)]
    of, tree = np.repeat(np.arange(b.silks), [len(p) for p in lines]), cKDTree(np.concatenate(lines))
    mine = np.concatenate([a.followed(f, 1)[:-1] * np.array(flip) for f in range(a.silks)])
    own = np.repeat(np.arange(a.silks), [len(a.followed(f, 1)) - 1 for f in range(a.silks)])
    mine -= mine.mean(axis=0)
    beside = np.concatenate([b.followed(f, 1)[:-1] for f in range(b.silks)]).mean(axis=0)[1:]      # a section with no turn may stand beside x's axis

    def near(v):
        p = fr.rotated(mine, float(v[0]))
        p[:, 0] += 0.5 * per * b.L + v[1]
        p[:, 1:] += beside + (v[2:] if len(v) > 2 else 0.0)
        return tree.query(p)

    cost = lambda v: float((near(v)[0] ** 2).mean())  # noqa: E731
    first = min(((t, x) for t in np.radians(np.arange(-180.0, 180.0, 7.5)) for x in np.linspace(-0.5, 0.5, 25) * b.L), key=cost)
    best = minimize(cost, (*first, 0.0, 0.0), method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-10, maxiter=4000)).x
    e, k = near(best)
    return float(best[0]), float(best[1]), e, [sorted(set(of[k][own == y].tolist())) for y in range(a.silks)]


def same(lam: float) -> None:
    load = lambda reading: fr.load(path_of(lam, reading, "zero"))[0]  # noqa: E731
    a, b = load("inside"), load("outside")
    print("| 何を | 何に重ねる | 回した角 | 糸の芯の離れ 中央値 / 最大（D） |\n|---|---|---|---|")
    for what, p, q, flip in (("outside の解", b, a, (1, 1, 1)), ("inside の解を左右の鏡に写したもの", a, a, (1, -1, 1)), ("inside の解の天と地を入れかえたもの（横の軸で半回転）", a, a, (-1, -1, 1)),
                             ("inside の解そのもの、90° 回して", a, a, None)):
        if flip is None:                                                # a quarter turn and nothing else: is the braid itself four-fold
            qt = min((laid_turned(p, q, math.pi / 2, s) for s in np.linspace(-0.5, 0.5, 201) * q.L), key=lambda e: float(np.median(e)))
            print(f"| {what} | inside の解 | +90°（固定） | {np.median(qt):.4f} / {qt.max():.4f} |")
            continue
        t, s, e, on = laid_on(p, q, flip)
        print(f"| {what} | inside の解 | {math.degrees(t):+.2f}° | {np.median(e):.4f} / {e.max():.4f} |", flush=True)


def laid_turned(a: fr.Shape, b: fr.Shape, turn: float, shift: float) -> np.ndarray:
    tree = cKDTree(np.concatenate([fine(b, f, 5) for f in range(b.silks)]))
    p = np.concatenate([a.followed(f, 1)[:-1] for f in range(a.silks)])
    mid = p.mean(axis=0) * np.array([0.0, 1.0, 1.0])
    p = fr.rotated(p - mid, turn) + mid
    p[:, 0] += 2.0 * b.L + shift
    return tree.query(p)[0]


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "table", "same"))
    ap.add_argument("--lam", type=float, default=5.0)
    ap.add_argument("--reading", choices=("inside", "outside"), default="inside")
    ap.add_argument("--turn", choices=sv.HOWS, default="zero")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=900.0)
    a = ap.parse_args()
    if a.what == "solve":
        solve(a.lam, a.reading, a.turn, a.threads, a.limit)
    elif a.what == "table":
        table()
    else:
        same(a.lam)
