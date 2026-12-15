"""Task 092: stage one (the tubes) solved as the repeat of one dan, and down a ladder of lambda.

    .build/task075/venv/bin/python Scripts/task092/tube_repeat.py solve --source RUN.npz --dan D [--threads 3]
    .build/task075/venv/bin/python Scripts/task092/tube_repeat.py ladder --to 2 [--threads 3]
    .build/task075/venv/bin/python Scripts/task092/tube_repeat.py table [--pictures]

**Why** (the results say more): a yarn pulled straight between two ends is pulled by both all along it, so the dans
of a window that ends in the packings are not their own copies (the 4-dan window 0 at 16 D: its middle two dans 1.06 D
apart at the most, 0.10 D at the median), and Task 087's windows did not go on from them at 4 D (window 1 jammed).
The silks need a dan that is its own copy (Task 089's section). Here the dan is made so: **one dan of tubes with the
repeat condition** of `dan_silks.Relabelled` (the last plane of the yarn at place p after the dan is the first plane of
the yarn at place p before it, turned by psi; psi free), each pair's contact distance the sum of its two tubes' radii
(`tubes.Mixed`'s). Nothing is held: there are no ends.

**The first shape**: a dan of stage one's window 0 (the dan given), its last plane's misfit from its first
(relabelled, turned) shared out along it in a straight line, yarn by yarn, and checked to wind no pair otherwise than
that dan (Task 089's twist). **The ladder**: each rung the rung before's solve with x squeezed (Task 090's), the tube
lambda / TUBE_LAM below 5.75 D (Task 082's).

Units: D; the problems in units of the vertical tube.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genji as gj  # noqa: E402
import tubes as tb  # noqa: E402
import dans as dn  # noqa: E402
import dan_silks as ds  # noqa: E402

ft, br, sv1, pd = tb.ft, tb.br, tb.sv1, ds.pd
LIMIT = 15 * 60
TOLERANCE = 1e-3                 # of the tube
LADDER = (16.0, 13.0, 10.5, 8.5, 7.0, 5.75, 4.75, 4.0, 3.5, 3.0, 2.5, 2.0)


class TubeRepeat(ds.Relabelled):
    """dan_silks.Relabelled for the 16 tubes, each pair's contact distance the sum of its radii (tubes.Mixed's)."""

    def __init__(self, stations, first, psi0, src, rad, deadline=math.inf, threads=1, copy=8):
        super().__init__(stations, first, psi0, src, deadline, threads, copy)
        self.rad = np.asarray(rad, dtype=float)
        self.dia = 1.0

    pair_dia = tb.Mixed.pair_dia
    _piece = tb.Mixed._piece

    def overlaps(self, p):
        ij, dist = ds.Relabelled.overlaps(self, p)
        if not len(ij):
            return ij, dist
        return ij, dist + (self.dia - self.pair_dia(ij))


def yarn_source() -> np.ndarray:
    """(16,): the yarn whose first plane (turned) is each yarn's last: src[after[y]] = y."""
    after = gj.dan_permutation()
    src = np.empty(gj.YARNS, dtype=int)
    src[after] = np.arange(gj.YARNS)
    return src


def copy_planes(lam: float) -> int:
    """Planes of the next dan beside the dan: a tube reaches one tube along x."""
    h = lam / tb.HANDS / tb.PER_HAND
    return int(math.ceil(tb.tube_scale(lam) / h)) + 3


def problem(lam: float, t: np.ndarray, yz: np.ndarray, psi: float, deadline=math.inf, threads=1):
    s = tb.tube_scale(lam)
    rad = tb.diameters(lam) / s / 2.0
    prob = TubeRepeat(t / s, yz / s, psi, yarn_source(), rad, deadline, threads, copy_planes(lam))
    return prob, s


def run_path(lam: float) -> str:
    return os.path.join(tb.RUNS, f"repeat_lam{lam:g}.npz")


def first_from(source: str, d: int) -> tuple[float, np.ndarray, np.ndarray, float, float]:
    """(lambda, x, the first shape (16, K1 + 1, 2), psi, the misfit D)."""
    r = tb.load_run(source)
    sec = r.nodes[:, tb.LEAD + tb.K1 * d:tb.LEAD + tb.K1 * (d + 1) + 1].copy()
    # the dan's yarns relabelled to the places at its start: yarn at place p before the dan is at_place_after(d)[p];
    # the repeat is written for the yarns as they are (src), which is the same for every dan
    src = yarn_source()
    psi, _ = ft.end_turn(sec[src, 0], sec[:, -1])
    first, e = ds.periodic_first(sec, psi, src)
    tw = tb.twist(first, sec)
    if tw[1]:
        raise RuntimeError(f"the first shape winds {tw[1]} pairs otherwise than dan {d} ({tw[0]:.2f})")
    return r.lam, np.arange(tb.K1 + 1) * r.h, first, psi, float(np.linalg.norm(e, axis=1).max())


def solve_one(lam, t, first, psi, log, threads) -> dict:
    clock = time.perf_counter()
    prob, s = problem(lam, t, first, psi, clock + LIMIT, threads)
    x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
    yz = prob.section(x) * s
    tw = tb.twist(yz, first)
    return dict(lam=lam, t=t, nodes=yz, first=first, psi=prob.psi_of(x), rounds=rounds, overlap=pens[-1],
                total=history[-1], twisted=tw[1], seconds=time.perf_counter() - clock)


def solve(source: str, d: int, threads: int) -> None:
    log, f = tb.logger("repeat.log")
    lam, t, first, psi, misfit = first_from(source, d)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} repeat of dan {d} of {source} at {lam:g} D (pid {os.getpid()}, "
        f"{threads} threads): psi {math.degrees(psi):+.3f} deg, misfit {misfit:.3f} D shared out")
    out = solve_one(lam, t, first, psi, log, threads)
    log(f"  solved: overlap {out['overlap']:.1e} of the tube, psi {math.degrees(out['psi']):+.3f} deg, "
        f"pairs wound otherwise {out['twisted']}, {out['rounds']} rounds, {out['seconds']:.0f} s")
    np.savez(run_path(lam), source=source, dan=d, misfit=misfit, **out)
    f.close()


def load(lam: float) -> dict:
    return load_path(run_path(lam))


def ladder(to: float, threads: int) -> None:
    log, f = tb.logger("repeat.log")
    done = [q for q in LADDER if os.path.exists(run_path(q))]
    prev = load(min(done))
    for q in LADDER:
        if q >= prev["lam"] or q < to - 1e-9:
            continue
        t = prev["t"] * (q / prev["lam"])
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} repeat rung {q:g} D from {prev['lam']:g} D (tube {tb.tube_scale(q):.3f} D)")
        try:
            out = solve_one(q, t, prev["nodes"], float(prev["psi"]), log, threads)
        except sv1.OutOfTime:
            log(f"  rung {q:g} D: out of time")
            break
        log(f"  rung {q:g} D: overlap {out['overlap']:.1e} of the tube, psi {math.degrees(out['psi']):+.3f} deg, "
            f"pairs wound otherwise {out['twisted']}, {out['rounds']} rounds, {out['seconds']:.0f} s")
        if out["overlap"] > TOLERANCE or out["twisted"]:
            np.savez(run_path(q).replace(".npz", "_stopped.npz"), source=prev["source"], dan=prev["dan"],
                     misfit=prev["misfit"], **out)
            break
        np.savez(run_path(q), source=prev["source"], dan=prev["dan"], misfit=prev["misfit"], **out)
        prev = load(q)
    f.close()


# ------------------------------------------------------------------------------------ measures

def copied(s: dict, dans: int, first: int = 0) -> np.ndarray:
    """(16, dans K1 + 1, 2): the dan followed along each yarn through `dans` copies, the yarns named as in the
    procedure's dan 0 (the solve keeps the names of the source's dan: the yarn at place p at the start of dan d is
    at_place_after(d)[p]; the dan's permutation is the same for every dan, so the repeat holds under the renaming).
    The first copy is the procedure's dan `first` (every yarn is back after PERIOD dans)."""
    nodes = s["nodes"][tb.at_place_after((int(s["dan"]) - first) % gj.period())]
    return ds.copied(nodes, float(s["psi"]), yarn_source(), dans)


def as_run(s: dict, dans: int = 3) -> tb.Run:
    """The repeat copied dans + 2 times, cut to a tubes.Run of `dans` dans whose lead-in and lead-out are the last
    LEAD planes of the copy before and the first LEAD of the copy after (its dan d the procedure's dan d)."""
    nodes = copied(s, dans + 2, first=-1)
    cut = nodes[:, tb.K1 - tb.LEAD:tb.K1 * (dans + 1) + tb.LEAD + 1]
    return tb.Run(lam=float(s["lam"]), nodes=cut, frozen=0, phi=0.0, dans=dans, windows=[])


def load_path(path: str) -> dict:
    with np.load(path) as f:
        return {k: (f[k].item() if f[k].ndim == 0 else f[k]) for k in f.files}


def row(s: dict) -> dn.Dan:
    r = as_run(s)
    return dn.dan_row(r, 1, True)


def senses(s: dict) -> tuple[float, int, int]:
    """Passes against the procedure: three copies against three dans of the ring plan (no lead-in or lead-out):
    (the largest difference of a pair's running winding, turns; pairs over 0.75; pairs wound otherwise at the end)."""
    c = copied(s, 3)
    pl = tb.plan(float(s["lam"]), 3, lead_in=False, lead_out=False).centres()
    sense = dn.pass_senses(c, pl)
    return sense[0], sense[1], tb.twist(c, pl)[1]


HEADER = ("| λ / D | 管（D） | 幅 / D | 厚さ / D | 幅 ÷ 厚さ | λ ÷ 幅 | Σℓ / 段（D） | 輪っか | 中心からの距離 縦 / 横（D） | "
          "広い面の一番外が縦糸 | 縁の一番外が縦糸 | めり込み（管） | 3 段で巻き方の違う組 | 渡りの向き（最大の差、回） | ψ（°/段） | 時間（秒） |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def line(s: dict) -> str:
    d = row(s)
    sn = senses(s)
    return (f"| {float(s['lam']):g} | {tb.tube_scale(float(s['lam'])):.3f} | {d.width:.2f} | {d.thickness:.2f} | "
            f"{d.width / d.thickness:.2f} | {float(s['lam']) / d.width:.3f} | {d.length:.1f} | {d.loops} | "
            f"{d.v_radius:.2f} / {d.h_radius:.2f} | {d.v_faces:.2f} | {d.v_edges:.2f} | {float(s['overlap']):.1e} | "
            f"{sn[2]} | {sn[0]:.2f}（{sn[1]} 組） | {math.degrees(float(s['psi'])):+.2f} | {float(s['seconds']):.0f} |")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "ladder", "table"))
    ap.add_argument("--source", type=str, default="")
    ap.add_argument("--dan", type=int, default=1)
    ap.add_argument("--to", type=float, default=2.0)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--pictures", action="store_true")
    a = ap.parse_args(argv)
    if a.what == "solve":
        solve(a.source, a.dan, a.threads)
    elif a.what == "ladder":
        ladder(a.to, a.threads)
    else:
        print(HEADER)
        for q in LADDER:
            if os.path.exists(run_path(q)):
                s = load(q)
                print(line(s))
                if a.pictures:
                    for p in dn.stage_one_pictures(as_run(s, 4), f"repeat-{q:g}"):
                        print("  picture:", p)


if __name__ == "__main__":
    main(sys.argv[1:])
