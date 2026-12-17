"""Task 112, stage one: 八つ金剛返し組 with a yarn as one tube of D, one round (S 6, hand-over, Z 6, hand-over) as the repeat, every node free.

    .build/task075/venv/bin/python Scripts/task112/one.py solve --lam 2.67 [--turn free|zero] [--turned -26] [--word gaeshi|s|z|long] [--threads 2]      # laid from the hands
    .build/task075/venv/bin/python Scripts/task112/one.py ladder 4.005 3.6 3.2 2.9 2.67 [--turn ...] [--turned ...]      # the first from the hands, each next from the one before
    .build/task075/venv/bin/python Scripts/task112/one.py table      # every solve: its length, its turn, its overlap, the windings
    .build/task075/venv/bin/python Scripts/task112/one.py check      # the gradient with the turn held

Task 105's problem (`wide.Wide`: Task 095's free nodes, contacts with as many sections on as the silks reach) with every tension 1. lambda is a cycle, two dan, as in the app's
八つ金剛; a round is six cycles. `--turned`: the first shape is given the cord's own turn, deg a dan of S and back in Z (the app's S turns by -26 a dan more than the disk's slits do):
another beginning, the same braid.

**The check on passing through.** Pairs' windings over a whole round are blind to what S and Z undo (`hands.halves`), so beside the solver's own stop (the least distance less twice
the move over 0 at every update) every solve's two halves are counted against the hands'.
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
BUILD = os.path.join(fa.REPO, ".build", "task112")
RUNS = os.path.join(BUILD, "runs")
S_MAX, THIN = 0.2, 0.35
WORDS = {"gaeshi": hd.WORD, "s": "SSSS", "z": "ZZZZ", "long": "S" * 12 + "o" + "Z" * 12 + "b"}
APP_LAM = 2.67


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


def path_of(word: str, lam: float, turn: str, began: str) -> str:
    return os.path.join(RUNS, f"tubes_{word}_{turn}_lam{lam:g}_{began}.npz")


def planes(word: str) -> tuple[float, ...] | None:
    return hd.HALVES if word in ("gaeshi", "long") else None


def otherwise(sh: fr.Shape, word: str, lam: float) -> str:
    """Pairs of yarns' middles wound otherwise than the hands': over the whole section, and (返し組) in its two halves."""
    hand = hd.first_shape(lam, WORDS[word])
    whole = so.twist(sh, hand)[1]
    return f"{whole}" + (f"・{'・'.join(str(v) for v in hd.halves(sh, hand, planes(word)))}" if planes(word) else "")


def finish(sh: fr.Shape, first: fr.Shape, word: str, lam: float, turn: str, began: str, log, limit: float, threads: int, clock: float, grown: list, **more) -> fr.Shape | None:
    path = path_of(word, lam, turn, began)
    meta = dict(word=word, turn=turn, lam=lam, began=began, unit=1.0, yarn_of=np.arange(sh.silks), n=1, s_max=S_MAX, spring=fr.SPRING, first_p=first.p, first_off=first.off,
                first_psi=first.psi, grown=json.dumps(grown), **more)

    def keep(shape, rounds, done="running", **extra):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **extra)
    d = fr.solve(sh, log, limit - (time.perf_counter() - clock), threads, S_MAX, first=first, keep=keep)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, margin=d.margin, torque=Held.last.torque if turn == "zero" else 0.0)
    log(f"  {word} {lam:g} D, turn {turn}, {began}: {d.why}: sum / (tubes x L) {d.shape.lengths().sum() / (d.shape.silks * d.shape.L):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, psi "
        f"{math.degrees(d.shape.psi):+.3f} deg, yarns wound otherwise than the hands {otherwise(d.shape, word, lam)}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def from_hands(word: str, lam: float, turn: str, turned: float, log, limit: float, threads: int, began: str = "") -> fr.Shape | None:
    clock = time.perf_counter()
    began = began or f"hands{turned:g}"
    first = fr.resampled(hd.first_shape(lam, WORDS[word], turned), S_MAX, cubic=False).shape
    use(first.silks, turn)
    prob = wd.Wide(first, S_MAX)
    prob.dia = THIN
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {word}, {lam:g} D a cycle, turn {turn}, {began}: {len(first.p)} nodes, sum {first.lengths().sum():.2f} D, laid at {THIN} D with an "
        f"overlap of {prob.overlap(prob.start()):.3f}, pid {os.getpid()}")
    sh, grown, _ = fa.grow(first, THIN, log, limit, threads, S_MAX, first=first)
    return finish(sh, first, word, lam, turn, began, log, limit, threads, clock, grown, above=0.0)


def squeezed(sh: fr.Shape, k: float) -> fr.Shape:
    """x times k: no silk goes through another by that."""
    return fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)


def ladder(word: str, lams: list[float], turn: str, turned: float, limit: float, threads: int) -> None:
    began = f"down{lams[0]:g}t{turned:g}"
    log = logger(f"tubes_{word}_{turn}_{began}")
    sh = from_hands(word, lams[0], turn, turned, log, limit, threads, began)
    for above, lam in zip(lams[:-1], lams[1:]):
        if sh is None:
            return
        clock = time.perf_counter()
        first = squeezed(sh, lam / above)
        log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tubes, {word}, {above:g} -> {lam:g} D, turn {turn}, {began}, pid {os.getpid()}")
        sh = finish(fr.resampled(first, S_MAX).shape, first, word, lam, turn, began, log, limit, threads, clock, [], above=above)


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


def best(word: str, lam: float, turn: str) -> tuple[str, fr.Shape, dict]:
    got = [t for t in solves() if str(t[2]["word"]) == word and abs(float(t[2]["lam"]) - lam) < 1e-9 and str(t[2]["turn"]) == turn and str(t[2]["done"]) == "settled"]
    return min(got, key=lambda t: ratio(t[1]))


def table() -> None:
    print("| 組み | λ / D | ねじの角 | 始めた所 | Σℓ ÷（8 L） | 区間のねじ | 回ろうとする力（D / rad） | めり込み（D） | 巻き方の違う組: 1 工程・持ち替え [4] を含む半分・[8] を含む半分 | 更新ごとの余裕の最小 | 回・時間 |\n|" + "---|" * 11)
    for _, sh, g in sorted(solves(), key=lambda t: (str(t[2]["word"]), -float(t[2]["lam"]), str(t[2]["turn"]), ratio(t[1]))):
        r = json.loads(str(g["rounds"]))
        word = str(g["word"])
        print(f"| {word} | {float(g['lam']):g} | {'0 に固定' if g['turn'] == 'zero' else '自由'} | {g['began']} | {ratio(sh):.5f} | {math.degrees(sh.psi):+.2f}° | "
              + (f"{float(g['torque']):+.3f}" if g["turn"] == "zero" and "torque" in g else "—") + f" | {r[-1]['overlap']:.1e} | {otherwise(sh, word, float(g['lam']))} | {float(g.get('margin', math.nan)):.2f} | "
              f"{g['done']}、{len(r)} 回・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


def check() -> None:
    _, sh, _ = best("gaeshi", APP_LAM, "zero")
    rng = np.random.default_rng(112)
    use(sh.silks, "zero")
    p = Held(sh, S_MAX, threads=2)
    v = p.start()
    v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
    _, g = p.fun(v)
    worst = 0.0
    for _ in range(4):
        d = np.append(rng.standard_normal(len(v) - 1), 0.0)
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - g @ d) / abs(num))
    p.fun(v)
    held, d = p.torque, np.append(np.zeros(len(v) - 1), 1.0)
    num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5 * p.scale
    print(f"勾配と差分のずれ {worst:.1e}、ねじの成分 {g[-1]:g}、ねじを回そうとする力 {held:.5f}（差分から {num:.5f}）、区間は {p.copies} つ先まで見る")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("solve", "ladder", "table", "check"))
    ap.add_argument("lams", nargs="*", type=float)
    ap.add_argument("--lam", type=float, default=APP_LAM)
    ap.add_argument("--word", choices=tuple(WORDS), default="gaeshi")
    ap.add_argument("--turn", choices=("free", "zero"), default="free")
    ap.add_argument("--turned", type=float, default=0.0)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--limit", type=float, default=1800.0)
    a = ap.parse_args()
    if a.what == "solve":
        from_hands(a.word, a.lam, a.turn, a.turned, logger(os.path.basename(path_of(a.word, a.lam, a.turn, f"hands{a.turned:g}"))[:-4]), a.limit, a.threads)
    elif a.what == "ladder":
        ladder(a.word, a.lams, a.turn, a.turned, a.limit, a.threads)
    elif a.what == "table":
        table()
    else:
        check()
