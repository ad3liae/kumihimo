"""Task 123, stage one: 江戸八つ組 with a yarn as one tube of D, one dan (or two) as the repeat, every node free.

    .build/task075/venv/bin/python Scripts/task123/one.py solve --lam 5 [--turn free|zero] [--dans 1|2] [--turned 0]      # laid from the hands
    .build/task075/venv/bin/python Scripts/task123/one.py ladder 5 4 3.5 3 2.5 2 1.75 1.5 [--turn ...] [--dans ...]      # the first from the hands, each next from the one before
    .build/task075/venv/bin/python Scripts/task123/one.py table      # every solve: its length, its turn, its overlap, the windings

Task 112's stage one (Task 105's `wide.Wide`, every tension 1) with this braid's hands. lambda is a dan, every thread carried once. `--dans 2`: two dans as the repeat (the colours of
the textbook's figure come back after two): what a repeat of one cannot do, its dans unlike, it can. `--turned`: the first shape given the cord's own turn, deg a dan.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hands as hd  # noqa: E402

wd, so, fr, fa = hd.wd, hd.so, hd.fr, hd.fa
BUILD = os.path.join(fa.REPO, ".build", "task123")
RUNS = os.path.join(BUILD, "runs")
S_MAX, THIN = 0.2, 0.35


class Held(wd.Wide):
    """The turn of the section no variable (Task 099): its part of the gradient is 0; what pulls on it is kept."""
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


def use(silks: int, turn: str) -> None:
    wd.use(np.ones(silks))
    fr.Free = fa.Fast = Held if turn == "zero" else wd.Wide


def logger(stem: str):
    for d in ("logs", "runs"):
        os.makedirs(os.path.join(BUILD, d), exist_ok=True)
    f = open(os.path.join(BUILD, "logs", stem + ".log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()
    return log


def path_of(dans: int, lam: float, turn: str, began: str) -> str:
    return os.path.join(RUNS, f"tubes_d{dans}_{turn}_lam{lam:g}_{began}.npz")


def otherwise(sh: fr.Shape, dans: int, lam: float) -> int:
    """Pairs of yarns' middles wound otherwise than the hands'."""
    return so.twist(sh, hd.first_shape(lam, dans))[1]


def finish(sh: fr.Shape, first: fr.Shape, dans: int, lam: float, turn: str, began: str, log, limit: float, threads: int, clock: float, grown: list, **more) -> fr.Shape | None:
    path = path_of(dans, lam, turn, began)
    meta = dict(dans=dans, turn=turn, lam=lam, began=began, unit=1.0, yarn_of=np.arange(sh.silks), n=1, s_max=S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off,
                first_psi=first.psi, grown=json.dumps(grown), **more)

    def keep(shape, rounds, done="running", **extra):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **extra)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, S_MAX, first=first, keep=keep)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, margin=d.margin, torque=Held.last.torque if turn == "zero" else 0.0)
    log(f"  {dans} dan, {lam:g} D, turn {turn}, {began}: {d.why}: sum / (tubes x L) {d.shape.lengths().sum() / (d.shape.silks * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi "
        f"{math.degrees(d.shape.psi):+.3f} deg, yarns wound otherwise than the hands {otherwise(d.shape, dans, lam)}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}"
        + (f", the last {STEADY} rounds' sums {swing(d.rounds):.1e} apart" if d.why == "rounds" else ""))
    return d.shape if d.why == "settled" or steady(d) else None


STEADY = 10


def swing(rounds: list) -> float:
    s = [r["sum"] for r in rounds[-STEADY:]]
    return (max(s) - min(s)) / max(s)


def steady(d) -> bool:
    """Out of rounds with the overlap under the target and the sum swinging by less than 1e-4 of itself over the last rounds: the respacing moves it back and forth (one dan of 4 D,
    stage one). The shape is taken, and its `done` says "rounds"."""
    return d.why == "rounds" and len(d.rounds) >= STEADY and d.rounds[-1]["overlap"] <= fr.TARGET / 2.0 and swing(d.rounds) < 1e-4


def from_hands(dans: int, lam: float, turn: str, turned: float, log, limit: float, threads: int, began: str = "") -> fr.Shape | None:
    clock = time.perf_counter()
    began = began or f"hands{turned:g}"
    first = fr.resampled(hd.first_shape(lam, dans, turned=turned), S_MAX, cubic=False).shape
    use(first.silks, turn)
    prob = wd.Wide(first, S_MAX)
    prob.dia = THIN
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {dans} dan, {lam:g} D a dan, turn {turn}, {began}: {len(first.p)} nodes, sum {first.lengths().sum():.2f} D, laid at {THIN} D with an "
        f"overlap of {prob.overlap(prob.start()):.3f}, pid {os.getpid()}")
    sh, grown, _ = fa.grow(first, THIN, log, limit, threads, S_MAX, first=first)
    return finish(sh, first, dans, lam, turn, began, log, limit, threads, clock, grown, above=0.0)


def squeezed(sh: fr.Shape, k: float) -> fr.Shape:
    """x times k: no silk goes through another by that."""
    return fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)


def ladder(dans: int, lams: list[float], turn: str, turned: float, limit: float, threads: int) -> None:
    began = f"down{lams[0]:g}t{turned:g}"
    log = logger(f"tubes_d{dans}_{turn}_{began}")
    sh = from_hands(dans, lams[0], turn, turned, log, limit, threads, began)
    for above, lam in zip(lams[:-1], lams[1:]):
        if sh is None:
            return
        clock = time.perf_counter()
        first = squeezed(sh, lam / above)
        use(first.silks, turn)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {dans} dan, {above:g} -> {lam:g} D, turn {turn}, {began}, pid {os.getpid()}")
        sh = finish(fr.resampled(first, S_MAX).shape, first, dans, lam, turn, began, log, limit, threads, clock, [], above=above)


def ratio(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (sh.silks * sh.L))


def solves(prefix: str = "tubes_") -> list[tuple[str, fr.Shape, dict]]:
    out = []
    for nm in sorted(os.listdir(RUNS)):
        if nm.startswith(prefix) and nm.endswith(".npz"):
            for _ in range(20):                                         # another process may be writing it
                try:
                    sh, g = fr.load(os.path.join(RUNS, nm))
                    break
                except (EOFError, ValueError, OSError, zipfile.BadZipFile):
                    time.sleep(0.3)
            else:
                raise RuntimeError(f"{nm} cannot be read")
            out.append((nm[:-4], sh, g))
    return out


def best(lam: float, turn: str, dans: int = 1) -> tuple[str, fr.Shape, dict]:
    got = [t for t in solves() if int(t[2]["dans"]) == dans and abs(float(t[2]["lam"]) - lam) < 1e-9 and str(t[2]["turn"]) == turn and str(t[2]["done"]) == "settled"]
    return min(got, key=lambda t: ratio(t[1]))


def table() -> None:
    print("| 区間 | λ / D | ねじの角 | 始めた所 | Σℓ ÷（8 L） | 1 段のねじ | 回ろうとする力（D / rad） | めり込み（D） | 手順と巻き方の違う組 | 余裕の最小 | 回・時間 |\n|" + "---|" * 11)
    for _, sh, g in sorted(solves(), key=lambda t: (int(t[2]["dans"]), -float(t[2]["lam"]), str(t[2]["turn"]), ratio(t[1]))):
        r = json.loads(str(g["rounds"]))
        dans = int(g["dans"])
        print(f"| {dans} 段 | {float(g['lam']):g} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {g['began']} | {ratio(sh):.5f} | {math.degrees(sh.psi) / dans:+.3f}° | "
              + (f"{float(g['torque']):+.4f}" if g["turn"] == "zero" and "torque" in g else "—") + f" | {r[-1]['overlap']:.1e} | {otherwise(sh, dans, float(g['lam']))} | "
              f"{float(g.get('margin', math.nan)):.2f} | {g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


def main() -> None:
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "ladder", "table"))
    ap.add_argument("lams", nargs="*", type=float)
    ap.add_argument("--lam", type=float, default=5.0)
    ap.add_argument("--dans", type=int, default=1)
    ap.add_argument("--turn", choices=("free", "zero"), default="free")
    ap.add_argument("--turned", type=float, default=0.0)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=2700.0)
    a = ap.parse_args()
    if a.what == "solve":
        from_hands(a.dans, a.lam, a.turn, a.turned, logger(os.path.basename(path_of(a.dans, a.lam, a.turn, f"hands{a.turned:g}"))[:-4]), a.limit, a.threads)
    elif a.what == "ladder":
        ladder(a.dans, a.lams, a.turn, a.turned, a.limit, a.threads)
    else:
        table()


if __name__ == "__main__":
    main()
