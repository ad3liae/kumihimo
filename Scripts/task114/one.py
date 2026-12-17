"""Task 114, stage one: ねじり三角組 with a yarn as one tube of D, one dan as the repeat, every node free and the section's turn free.

    .build/task075/venv/bin/python Scripts/task114/one.py solve --lam 5 [--turn free|zero] [--turned 0] [--threads 2]      # laid from the hands
    .build/task075/venv/bin/python Scripts/task114/one.py ladder 5 4 3.5 3 ... [--turn ...] [--turned ...]      # the first from the hands, each next from the one before
    .build/task075/venv/bin/python Scripts/task114/one.py table      # every solve: its length, its turn, its overlap, the windings
    .build/task075/venv/bin/python Scripts/task114/one.py check      # the gradient, the turn free

Task 105's problem (`wide.Wide`: Task 095's free nodes, contacts with as many sections on as the silks reach) with every tension 1. lambda is a dan (the book's six moves);
the section is one dan, its end its start turned by psi with every thread going on as another (`hands.permutation`). **The turn is free** (the answer is a twisting cord):
psi is solved for with the nodes. `--turn zero` holds it at the disk's own 11.25 deg a dan, only to compare.

Passing through: the solver stops on any pair of threads wound otherwise than the hands' (Task 105's count over the 18 dan until every thread is home).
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
BUILD = os.path.join(fa.REPO, ".build", "task114")
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")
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
    if turn == "zero":
        fr.Free = fa.Fast = Held


def logger(stem: str):
    for d in ("logs", "runs"):
        os.makedirs(os.path.join(BUILD, d), exist_ok=True)
    f = open(os.path.join(BUILD, "logs", stem + ".log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()
    return log


def path_of(lam: float, turn: str, began: str) -> str:
    return os.path.join(RUNS, f"tubes_{turn}_lam{lam:g}_{began}.npz")


def otherwise(sh: fr.Shape, lam: float) -> int:
    """Pairs of yarns' middles wound otherwise than the hands' (until all are home)."""
    return so.twist(sh, hd.first_shape(lam))[1]


def finish(sh: fr.Shape, first: fr.Shape, lam: float, turn: str, began: str, log, limit: float, threads: int, clock: float, grown: list, **more) -> fr.Shape | None:
    path = path_of(lam, turn, began)
    meta = dict(turn=turn, lam=lam, began=began, unit=1.0, yarn_of=np.arange(sh.silks), n=1, s_max=S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off,
                first_psi=first.psi, grown=json.dumps(grown), **more)

    def keep(shape, rounds, done="running", **extra):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **extra)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, S_MAX, first=first, keep=keep)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, margin=d.margin, torque=Held.last.torque if turn == "zero" else 0.0)
    log(f"  {lam:g} D, turn {turn}, {began}: {d.why}: sum / (tubes x L) {ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi "
        f"{math.degrees(d.shape.psi):+.3f} deg, yarns wound otherwise than the hands {otherwise(d.shape, lam)}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def from_hands(lam: float, turn: str, turned: float, log, limit: float, threads: int, began: str = "") -> fr.Shape | None:
    clock = time.perf_counter()
    began = began or f"hands{turned:g}"
    first = fr.resampled(hd.first_shape(lam, turned), S_MAX, cubic=False).shape
    use(first.silks, turn)
    prob = wd.Wide(first, S_MAX)
    prob.dia = THIN
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {lam:g} D a dan, turn {turn}, {began}: {len(first.p)} nodes, sum {first.lengths().sum():.2f} D, laid at {THIN} D with an "
        f"overlap of {prob.overlap(prob.start()):.3f}, pid {os.getpid()}")
    sh, grown, _ = fa.grow(first, THIN, log, limit, threads, S_MAX, first=first)
    return finish(sh, first, lam, turn, began, log, limit, threads, clock, grown, above=0.0)


def squeezed(sh: fr.Shape, k: float) -> fr.Shape:
    """x times k: no silk goes through another by that."""
    return fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)


def ladder(lams: list[float], turn: str, turned: float, limit: float, threads: int, frm: str | None = None) -> None:
    if frm:
        _, sh, g = next(t for t in solves() if t[0] == frm)
        began = f"from{float(g['lam']):g}{str(g['began'])}"
        lams = [float(g["lam"])] + lams
        use(sh.silks, turn)
    else:
        began = f"down{lams[0]:g}t{turned:g}"
    log = logger(f"tubes_{turn}_{began}")
    if not frm:
        sh = from_hands(lams[0], turn, turned, log, limit, threads, began)
    for above, lam in zip(lams[:-1], lams[1:]):
        if sh is None:
            return
        clock = time.perf_counter()
        first = squeezed(sh, lam / above)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {above:g} -> {lam:g} D, turn {turn}, {began}, pid {os.getpid()}")
        sh = finish(fr.resampled(first, S_MAX).shape, first, lam, turn, began, log, limit, threads, clock, [], above=above)


def ratio(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (sh.silks * sh.L))


def solves(prefix: str = "tubes_") -> list[tuple[str, fr.Shape, dict]]:
    out = []
    if not os.path.isdir(RUNS):
        return out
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


def best(lam: float, turn: str = "free", prefix: str = "tubes_") -> tuple[str, fr.Shape, dict]:
    got = [t for t in solves(prefix) if abs(float(t[2]["lam"]) - lam) < 1e-9 and str(t[2]["turn"]) == turn and str(t[2]["done"]) == "settled"]
    return min(got, key=lambda t: ratio(t[1]))


def table() -> None:
    print("| λ / D | ねじの角 | 始めた所 | Σℓ ÷（15 L） | 1 段のねじ（台の 11.25° を含む） | 回ろうとする力（D / rad） | めり込み（D） | 巻き方の違う組 | 更新ごとの余裕の最小 | 回・時間 |\n|" + "---|" * 10)
    for _, sh, g in sorted(solves(), key=lambda t: (-float(t[2]["lam"]), str(t[2]["turn"]), ratio(t[1]))):
        r = json.loads(str(g["rounds"]))
        print(f"| {float(g['lam']):g} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {g['began']} | {ratio(sh):.5f} | {math.degrees(sh.psi):+.2f}° | "
              + (f"{float(g['torque']):+.3f}" if g["turn"] == "zero" and "torque" in g else "—") + f" | {r[-1]['overlap']:.1e} | {otherwise(sh, float(g['lam']))} | {float(g.get('margin', math.nan)):.2f} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


def check() -> None:
    nm, sh, _ = min((t for t in solves() if str(t[2]["done"]) == "settled" and str(t[2]["turn"]) == "free"), key=lambda t: float(t[2]["lam"]))
    rng = np.random.default_rng(114)
    use(sh.silks, "free")
    p = wd.Wide(sh, S_MAX, threads=2)
    v = p.start()
    v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
    _, g = p.fun(v)
    worst = 0.0
    for k in range(5):
        d = rng.standard_normal(len(v)) if k else np.eye(1, len(v), len(v) - 1)[0]
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - g @ d) / abs(num))
    print(f"{nm}: 勾配と差分のずれ {worst:.1e}（ねじの向きを含む 5 方向）、区間は {p.copies} つ先まで見る")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "ladder", "table", "check"))
    ap.add_argument("lams", nargs="*", type=float)
    ap.add_argument("--lam", type=float, default=5.0)
    ap.add_argument("--turn", choices=("free", "zero"), default="free")
    ap.add_argument("--turned", type=float, default=0.0)
    ap.add_argument("--frm")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=2700.0)
    a = ap.parse_args()
    if a.what == "solve":
        from_hands(a.lam, a.turn, a.turned, logger(os.path.basename(path_of(a.lam, a.turn, f"hands{a.turned:g}"))[:-4]), a.limit, a.threads)
    elif a.what == "ladder":
        ladder(a.lams, a.turn, a.turned, a.limit, a.threads, a.frm)
    elif a.what == "table":
        table()
    else:
        check()
