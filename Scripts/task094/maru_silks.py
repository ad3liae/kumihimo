"""Task 094: the silks laid on stage one's repeat without turning the bundles, and the first solve of stage two.

    .build/task075/venv/bin/python Scripts/task094/maru_silks.py lay    [--lam 5.75]                 # the first shape's checks
    .build/task075/venv/bin/python Scripts/task094/maru_silks.py solve  [--lam 5.75] [--threads 4]

The ladder after it is Task 092's (`maru_kit.py silks tighten --start 5.75 --factor 1 --ladder ...`): the run is saved
in its form and under its name (silks_lam5.75_p48.npz).

**Why not 092's laying.** Task 078's `lay_on_paths` keeps a yarn's section turned with the direction out from the
braid's axis. In this braid every yarn crosses from a face to the face opposite close by the axis (1/2 D), where that
direction swings half round in a few planes: the section is wrung half a turn there and silks of one yarn land on one
another (0.997 d_f deep at 5.75 D; after the first round still 0.92, stopped). **Here the section is carried along the
yarn's path without turning about it** (parallel transport: an untwisted bundle laid along the path). A yarn is back at
its own place after four dan (turned by 4 psi); what the carried section is then off by is taken out evenly over the four dan, so the
repeat's condition holds exactly and no yarn gains a turn.

Units: d_f.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time

import numpy as np
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maru_kit as mk  # noqa: E402

mg, tb, ds, tr = mk.mg, mk.tb, mk.ds, mk.tr
ft, pd, sw, two87, br, sv1 = ds.ft, ds.pd, ds.sw, ds.two87, ds.br, ds.sv1
FINE = 12                                # samples of the path a plane
DAN = 1                                  # the dan of `tube_repeat.as_run` the section is named after, as 092's


def carried_frame(c: np.ndarray, tan: np.ndarray) -> np.ndarray:
    """(G, 3): a unit vector square to the path carried along it without turning about it (double reflection)."""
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


def lay(lam: float) -> dict:
    """The section (160 silks, 48 planes and the last) laid on the repeat at lam."""
    s = tr.load(lam)
    psi = float(s["psi"])
    run = tr.as_run(s, 3)
    one = run.nodes[:, tb.LEAD + tb.K1 * DAN:tb.LEAD + tb.K1 * (DAN + 1) + 1] * ds.UNIT
    a, b = tb.at_place_after(DAN), tb.at_place_after(DAN + 1)
    src1 = np.empty(mg.YARNS, dtype=int)
    src1[b] = a
    per = mg.period()
    k1 = tb.K1
    h = lam * ds.UNIT / k1
    lines = ds.copied(one, psi, src1, per + 2)
    x = np.arange(lines.shape[1]) * h
    yarn = ds.silk_yarns()[0]
    shrink = min(1.0, tb.tube_scale(lam) * ds.UNIT / yarn.diameter)
    sec = yarn.section(0.0) * shrink
    nf = len(sec)
    out = np.full((mg.YARNS, nf, k1 + 1, 2), np.nan)
    turns, done = [], set()
    for y0 in range(mg.YARNS):
        if y0 in done:
            continue
        p = np.column_stack([x, lines[y0]])
        arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        curve = PchipInterpolator(arc, p, axis=0)
        g = np.concatenate([np.linspace(arc[i], arc[i + 1], FINE, endpoint=False) for i in range(len(arc) - 1)] + [arc[-1:]])
        c = curve(g)
        tan = np.gradient(c, g, axis=0)
        tan /= np.linalg.norm(tan, axis=1)[:, None]
        n = carried_frame(c, tan)
        w = np.cross(tan, n)
        i1, i2 = k1 * FINE, (per + 1) * k1 * FINE                  # the starts of copy 1 and of copy 1 + period
        back = n[i1].copy()
        back[1:] = ft.turned(n[i1][None, 1:], per * psi)[0]         # where the section has to be after the period
        off = math.atan2(float(back @ w[i2]), float(back @ n[i2]))
        turn = off * (g - g[i1]) / (g[i2] - g[i1])
        turns.append(math.degrees(off))
        n2 = np.cos(turn)[:, None] * n + np.sin(turn)[:, None] * w
        w2 = np.cross(tan, n2)
        cut = np.empty((nf, per * k1 + 1, 2))
        want = x[k1:(per + 1) * k1 + 1]
        for j, (r, q) in enumerate(sec):
            line = c + r * n2 + q * w2
            xs = np.maximum.accumulate(line[:, 0] + 1e-9 * np.arange(len(line)))
            for d in (0, 1):
                cut[j, :, d] = np.interp(want, xs, line[:, 1 + d])
        y = y0
        for m in range(1, per + 1):
            y = int(src1[y])
            out[y] = ft.turned(cut[:, (m - 1) * k1:m * k1 + 1], -m * psi)
            done.add(y)
    if np.isnan(out).any():
        raise RuntimeError("a yarn was not laid")
    yarn_of, _ = ds.filaments()
    return dict(nodes=out.reshape(-1, k1 + 1, 2), t=np.arange(k1 + 1) * h, psi=psi, yarn_of=yarn_of,
                src=ds.silk_source(DAN), shrink=shrink, turns=turns, source=tr.run_path(lam))


def bundle_turns(nodes: np.ndarray, yarn_of: np.ndarray, src: np.ndarray, psi: float) -> np.ndarray:
    """(16,): each bundle's turns about its own centre line over the four dan that bring the yarn home, seen along the
    axis (the mean of its silks' winding about its centre, the braid's own turn 4 psi taken off)."""
    per = mg.period()
    c = ds.copied(nodes, psi, src, per)
    out = []
    for y in range(mg.YARNS):
        q = c[yarn_of == y]
        q = q - q.mean(axis=0)
        a = np.unwrap(np.arctan2(q[..., 1], q[..., 0]), axis=1)
        size = np.linalg.norm(q, axis=2).min(axis=1)
        keep = size > 0.15                                      # a silk that comes to the centre has no angle there
        out.append(float(np.mean((a[:, -1] - a[:, 0])[keep]) - per * psi) / (2.0 * math.pi) if keep.any() else math.nan)
    return np.array(out)


def describe(f: dict, lam: float) -> list[str]:
    psi, src, yarn_of = f["psi"], f["src"], f["yarn_of"]
    sec = f["nodes"]
    e = sec[:, -1] - ft.turned(sec[src, 0], psi)
    prob, p3 = ds.problem_at(f["t"], sec, psi, src)
    at = two87.placed(prob, p3, yarn_of, 1.0, lam * ds.UNIT, ds.UNIT)
    tu = bundle_turns(sec, yarn_of, src, psi)
    return [f"  laid without turning the bundles: the section's last plane off its first (relabelled, turned) {np.abs(e).max():.1e} d_f; "
            f"taken out over {mg.period()} dan: " + " ".join(f"{v:+.1f}" for v in f["turns"]) + " deg (one a round of four yarns)",
            f"  at full size: {two87.said(at)}",
            "  each bundle's own turns over four dan: " + " ".join(f"{v:+.2f}" for v in tu)]


def solve(lam: float, threads: int) -> str:
    ds.FACTOR = 1
    tag = ds.plane_tag()
    log, f = tb.logger(f"silks_lam{lam:g}_{tag}.log")
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} silks N = {mk.N}, lambda {lam:g} D, one dan relabelled, the bundles laid "
        f"without turning (pid {os.getpid()}, {threads} threads, {ds.LIMIT} s)")
    lf = lay(lam)
    for q in describe(lf, lam):
        log(q)
    first, psi0, src, yarn_of, t = lf["nodes"], lf["psi"], lf["src"], lf["yarn_of"], lf["t"]
    meta = dict(lam=lam, dan=DAN, source=lf["source"], psi0=psi0, t=t, first=first, laid=first, yarn_of=yarn_of, src=src,
                shrink=lf["shrink"], factor=1, misfit=0.0, twist_first=0)
    prob, _ = ds.problem_at(t, first, psi0, src, deadline=clock + ds.LIMIT, threads=threads)
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), sw.sizes_from(lf["shrink"]), log)
    except (sv1.OutOfTime, br.Jammed) as e:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        np.savez(ds.run_path(lam, f"{tag}_stopped"), nodes=prob.section(xl), psi=prob.psi_of(xl), size=e.size,
                 seconds=time.perf_counter() - clock, last_pen=e.pens[-1] if e.pens else math.nan, **meta)
        log(f"  {type(e).__name__} at {e.size:.3f} d_f ({time.perf_counter() - clock:.0f} s)")
        return "stopped"
    yz, psi = prob.section(xs), prob.psi_of(xs)
    passed = pd.twist(yz, first)
    np.savez(ds.run_path(lam, tag), nodes=yz, psi=psi, seconds=time.perf_counter() - clock, rounds=rounds,
             history=np.array(history), pens=np.array(pens), overlap=pens[-1], passed=passed[1], from_lam=lam, **meta)
    log(f"  solved: overlap {pens[-1]:.1e} d_f, psi {math.degrees(psi):+.3f} deg, silks through silks {passed[1]} pairs "
        f"({passed[0]:.2f}), {rounds} rounds, {time.perf_counter() - clock:.0f} s")
    f.close()
    return "solved"


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("lay", "solve"))
    ap.add_argument("--lam", type=float, default=5.75)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args(argv)
    if a.what == "lay":
        print("\n".join(describe(lay(a.lam), a.lam)))
    else:
        print(solve(a.lam, a.threads))


if __name__ == "__main__":
    main(sys.argv[1:])
