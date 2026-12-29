"""Task 138, stage two: 十六金剛組 S and 十二金剛組 S solved at the dan the photos show, by Task 129's and 130's solvers (their hands, their starts, their checks).

    .build/task075/venv/bin/python Scripts/task138/silks.py all [--at 3] [--threads 2]     # every case below, at most `--at` solves side by side
    .build/task075/venv/bin/python Scripts/task138/silks.py one CASE step|loose|tight      # one of them (what `all` runs)
    .build/task075/venv/bin/python Scripts/task138/silks.py table                          # what came out

A case is a braid, a lambda and a turn. **A**: the turn is free, as in every solve before. **B**: the dan's turn is held at a value nearer the photos'; it begins from A's shape, untwisted evenly along
the axis (no silk goes through another by that), and Task 099's `Held` gives the turn no gradient. Three solves a case, as the rule is (Task 111): brought there step by step, opened by 1.25 and
brought back, pressed by 0.9 and brought back; the shortest is taken. 30 minutes a solve, three hours in all, added up from the files.
Everything goes to .build/task138/solves/CASE/; the solves of 129 and 130 are only read.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import subprocess
import sys
import time
import zipfile

import numpy as np

# case: (task, lambda / D, the held turn of a dan or None, the case it begins from or a solve of that task)
CASES = {"16A": (129, 2.13, None, "silks_least_free_lam2.5"), "16B22": (129, 2.13, -22.3, "16A"), "16B19": (129, 2.13, -19.0, "16B22"),
         "12A": (130, 1.85, None, "silks_loose_least_lam2"), "12B26": (130, 1.85, -25.8, "12A"), "12B22": (130, 1.85, -22.3, "12B26")}
WAYS = ("step", "loose", "tight")
LIMIT, ALL = 1800.0, 3 * 3600.0
_HERE = os.path.dirname(os.path.abspath(__file__))
SOLVES = os.path.join(_HERE, "..", "..", ".build", "task138", "solves")


def file_of(case: str, way: str) -> str:
    lam = CASES[case][1]
    return os.path.join(SOLVES, case, "runs", f"silks_{'step' if way == 'step' else way + '_least'}_lam{lam:g}.npz")


def twisted(fr, sh, psi: float):
    """The section turned by `psi` instead, evenly along the axis."""
    a = (psi - sh.psi) * sh.p[:, 0] / sh.L
    c, s = np.cos(a), np.sin(a)
    p = np.stack([sh.p[:, 0], c * sh.p[:, 1] - s * sh.p[:, 2], s * sh.p[:, 1] + c * sh.p[:, 2]], axis=1)
    return fr.Shape(p, sh.off, sh.src, psi, sh.L)


def kept(path: str) -> dict:
    """What a solve's file holds; {} while it is being written."""
    try:
        with np.load(path, allow_pickle=True) as g:
            return {k: g[k] for k in g.files}
    except (zipfile.BadZipFile, EOFError, OSError):
        return {}


def spent() -> float:
    return sum(float(kept(p).get("seconds", 0.0)) for p in glob.glob(os.path.join(SOLVES, "*", "runs", "silks_*.npz")))


def solver(case: str):
    """That task's `two`, writing into the case's folder."""
    task = CASES[case][0]
    sys.path.insert(0, os.path.join(_HERE, "..", f"task{task}"))
    import base
    one, two = base.one, base.two
    theirs = one.RUNS
    one.BUILD = os.path.abspath(os.path.join(SOLVES, case))
    one.RUNS = os.path.join(one.BUILD, "runs")
    os.makedirs(one.RUNS, exist_ok=True)
    two.LIMIT, two.ALL = LIMIT, ALL

    two.spent = spent
    return base, one, two, theirs


def run(case: str, way: str, threads: int) -> None:
    base, one, two, theirs = solver(case)
    fr = base.fr
    task, lam, held, frm = CASES[case]
    if way != "step":
        two.back(way, 1.25 if way == "loose" else 0.9, os.path.basename(file_of(case, "step"))[:-4], LIMIT, threads)
        return
    clock = time.perf_counter()
    was, g = fr.load(file_of(frm, "step") if frm in CASES else os.path.join(theirs, frm + ".npz"))
    if str(g["done"]) != "settled":
        raise SystemExit(f"{frm} is not settled")
    first = two.squeezed(was, lam / float(g["lam"]))
    if held is not None:
        first = twisted(fr, first, math.radians(held))
    log = one.logger("silks_step")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {case}: {frm}, {float(g['lam']):g} -> {lam:g} D, turn {math.degrees(was.psi):+.2f} -> {'free' if held is None else f'{held:+.2f} held'}, pid {os.getpid()}")
    two.solve("step", lam, "free" if held is None else "zero", fr.resampled(first).shape, first, dict(way="least", grown="[]", shrink=1.0, above=float(g["lam"]), began=frm), log,
              min(LIMIT, ALL - two.spent()), threads, clock)


def done(case: str, way: str) -> bool:
    return str(kept(file_of(case, way)).get("done", "")) == "settled"


def every(at: int, threads: int) -> None:
    """`one` for each, the ones it begins from first; those settled are left."""
    todo = [(c, w) for c in CASES for w in WAYS if not done(c, w)]
    running: dict = {}
    failed = set()
    while todo or running:
        for j in [j for j, p in running.items() if p.poll() is not None]:
            code = running.pop(j).returncode
            print(f"{time.strftime('%H:%M:%S')} {j[0]} {j[1]}: {'settled' if done(*j) else f'NOT settled ({code})'}", flush=True)
            if not done(*j):
                failed.add(j)
        for j in list(todo):
            need = (j[0], "step") if j[1] != "step" else (CASES[j[0]][3], "step") if CASES[j[0]][3] in CASES else None
            if need in failed:
                todo.remove(j)
                failed.add(j)
                print(f"{j[0]} {j[1]}: left, {need[0]} is not solved", flush=True)
            elif len(running) < at and (need is None or done(*need)):
                todo.remove(j)
                out = open(os.path.join(SOLVES, f"{j[0]}-{j[1]}.out"), "w")
                env = dict(os.environ, OMP_NUM_THREADS=str(threads), VECLIB_MAXIMUM_THREADS=str(threads))
                running[j] = subprocess.Popen([sys.executable, "-W", "ignore", os.path.abspath(__file__), "one", *j, "--threads", str(threads)], stdout=out, stderr=out, env=env)
        time.sleep(1.0)


def table() -> None:
    print("| 解 | 始め方 | λ / D | 1段の角 | Σℓ ÷（糸 × L） | 回ろうとする力（d_f / rad） | めり込み（d_f） | 済み | 回・時間 |\n|---|---|---|---|---|---|---|---|---|")
    total = 0.0
    for c, (task, lam, held, frm) in CASES.items():
        folder = os.path.join(SOLVES, c, "runs")
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            g = kept(os.path.join(folder, f))
            p, off = g["p"], g["off"]
            r = json.loads(str(g["rounds"]))
            secs = float(g.get("seconds", math.nan))
            total += 0.0 if math.isnan(secs) else secs
            print(f"| {c} {f[6:-4]} | {g['began']} | {float(g['lam']):g} | {math.degrees(float(g['psi'])):+.2f}°{'（固定）' if held else ''} | {r[-1]['sum'] / (len(off) - 1) / float(g['L']):.5f} | "
                  f"{float(g.get('torque', math.nan)) if held else math.nan:+.2f} | {r[-1]['overlap']:.1e} | {g['done']} | {len(r)} 回・{secs:.0f} 秒 |")
    print(f"\n合わせて {total / 60:.0f} 分")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("all", "one", "table"))
    ap.add_argument("case", nargs="?")
    ap.add_argument("way", nargs="?")
    ap.add_argument("--at", type=int, default=3)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(SOLVES, exist_ok=True)
    if a.what == "all":
        every(a.at, a.threads)
    elif a.what == "one":
        run(a.case, a.way, a.threads)
    else:
        table()
