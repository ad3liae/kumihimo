"""Task 099: the braids whose procedure goes round neither way solved again with the section's turn held at 0.

    .build/task075/venv/bin/python Scripts/task099/zero.py yotsu|hira|maru zero|free [--threads 3] [--limit 3600]
    .build/task075/venv/bin/python Scripts/task099/zero.py check          # the gradient with the turn held, against central differences

The start is the solve Task 097 exported (the way of laying it took), **untwisted**: every node turned back by psi x / L, which closes with a turn of 0 exactly and
takes no silk through another. The solver is Task 096's (Task 095's free nodes), as it is.

- `zero`: psi is no variable. It stays 0.0 to the last bit; the pull of the silks on it is kept (`torque`, d(sum of lengths)/d psi in d_f a rad: 0 for a braid
  that does not want to turn).
- `free`: psi free again, from the same untwisted start and as many rounds as it wants. Without it a shorter sum of the `zero` solve could be only the
  further rounds, not the turn.

Saved to .build/task099/runs/{name}_{zero|free}.npz with the fields of Task 097's runs.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task097"))
import resolve as rv  # noqa: E402

fa, fr = rv.fa, rv.fr
BUILD = os.path.join(fa.REPO, ".build", "task099")
RUNS = os.path.join(BUILD, "runs")
TAKEN = {"yotsu": "least", "hira": "own", "maru": "own"}      # the way of laying that Task 097 exported
NAMES = tuple(TAKEN)
HOWS = ("zero", "free")


class Held(fa.Fast):
    """The same problem with psi no variable: its part of the gradient is 0, so no update has any of it."""
    torque = math.nan
    last: "Held | None" = None

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        Held.last = self

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        out = super()._back(g, q, psi)
        self.torque = float(out[-1]) * self.scale
        out[-1] = 0.0
        return out


def exported(name: str) -> tuple[str, fr.Shape, dict]:
    """(the file, the shape, the rest) of the solve Task 097 exported."""
    path = os.path.join(rv.RUNS, rv.stem(name, TAKEN[name]) + ".npz")
    sh, g = fr.load(path)
    return path, sh, g


def run_path(name: str, how: str) -> str:
    return os.path.join(RUNS, f"{name}_{how}.npz")


def untwisted(sh: fr.Shape) -> fr.Shape:
    """The shape with its slow turn taken off evenly along the axis: the section closes with a turn of 0."""
    a = -sh.psi * sh.p[:, 0] / sh.L
    c, s = np.cos(a), np.sin(a)
    p = np.stack([sh.p[:, 0], c * sh.p[:, 1] - s * sh.p[:, 2], s * sh.p[:, 1] + c * sh.p[:, 2]], axis=1)
    return fr.Shape(p, sh.off, sh.src, 0.0, sh.L)


def check() -> None:
    rng = np.random.default_rng(99)
    for name in NAMES:
        _, sh, g = exported(name)
        sh = untwisted(sh)
        prob = Held(sh, threads=3)
        v = prob.start()
        v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)                    # off the solve, so that the silks press
        _, grad = prob.fun(v)
        worst = 0.0
        for _ in range(3):
            d = rng.standard_normal(len(v))
            d[-1] = 0.0
            d /= np.linalg.norm(d)
            h = 1e-5
            num = (prob.fun(v + h * d)[0] - prob.fun(v - h * d)[0]) / (2 * h)
            worst = max(worst, abs(num - grad @ d) / max(1e-12, abs(num)))
        d = np.zeros(len(v))
        d[-1] = 1.0
        prob.fun(v)
        held, h = prob.torque, 1e-5
        num = (prob.fun(v + h * d)[0] - prob.fun(v - h * d)[0]) / (2 * h) * prob.scale
        print(f"{name}: gradient off by {worst:.1e} at most, its part on psi {grad[-1]:.1f}; the torque {held:.5f} against {num:.5f}")


def solve(name: str, how: str, threads: int, limit: float) -> None:
    clock = time.perf_counter()
    path, was, g = exported(name)
    start = fr.resampled(untwisted(was)).shape
    laid = fr.Shape(g["first_p"], g["first_off"], was.src, float(g["first_psi"]), was.L)
    fr.Free = Held if how == "zero" else fa.Fast
    os.makedirs(RUNS, exist_ok=True)
    os.makedirs(os.path.join(BUILD, "logs"), exist_ok=True)
    log_file = open(os.path.join(BUILD, "logs", f"{name}_{how}.log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        log_file.write(line + "\n")
        log_file.flush()
    total0 = float(was.lengths().sum())
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} {how}: from {os.path.basename(path)} (psi {math.degrees(was.psi):+.3f} deg, sum {total0:.3f}) untwisted, "
        f"sum {start.lengths().sum():.3f}, pid {os.getpid()}, {threads} threads, {limit:.0f} s")
    keep_of = ("name", "n", "lam", "unit", "yarn_of", "s_max", "spring", "shrink", "smooth", "grown")
    meta = {k: g[k] for k in keep_of} | dict(first_p=laid.p, first_off=laid.off, first_psi=laid.psi, how=how, start=os.path.basename(path), start_sum=total0, start_psi=was.psi)

    def keep(shape, rounds, done="running", **more):
        fr.save(run_path(name, how), shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(start, log, limit, threads, float(g["s_max"]), float(g["spring"]), first=laid, keep=keep)
    secs = time.perf_counter() - clock
    total = float(d.shape.lengths().sum())
    torque = Held.last.torque if how == "zero" else 0.0                     # the last look at the function is the last round's end (`cut_force`), presses and all
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, torque=torque)
    tw = fr.twist(d.shape, was)
    log(f"  {d.why}: sum {total:.3f} ({100 * (total / total0 - 1):+.4f}% of the exported solve's), / (silks x L) {total / (d.shape.silks * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, "
        f"psi {math.degrees(d.shape.psi):+.4f} deg, torque {torque:+.3f}, wound otherwise than the exported solve {tw[1]} ({tw[0]:.2f}), {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    log_file.close()


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "check":
        check()
    else:
        ap = argparse.ArgumentParser()
        ap.add_argument("name", choices=NAMES)
        ap.add_argument("how", choices=HOWS)
        ap.add_argument("--threads", type=int, default=3)
        ap.add_argument("--limit", type=float, default=3600.0)
        a = ap.parse_args()
        solve(a.name, a.how, a.threads, a.limit)
