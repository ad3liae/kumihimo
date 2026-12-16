"""Task 111: the six shapes in the app solved again from other beginnings, the rule of each as it is: is there a shorter one?

    .build/task075/venv/bin/python Scripts/task111/again.py check                             # the beginnings, what they come from, the gradient with the turn held
    .build/task075/venv/bin/python Scripts/task111/again.py chain yotsu tight [--threads 2]   # one way of beginning of one braid, its solves one after another
    .build/task075/venv/bin/python Scripts/task111/again.py all yotsu kaku yatsu [--jobs 4] [--until 20:40]      # every chain of these braids, several side by side

**What is solved** is each export's own problem: lambda, N, the tensions, the section's turn (0, or free) as its file says (`BRAIDS`). The solver is Task 105's (`wide.py`,
`sound.py`: contacts with the sections farther on, the winding of threads that run back); for the braids whose turn is 0 its part on the turn is taken out (`HeldWide`,
Task 099's way).

**The beginnings** (`CHAINS`; a file is .build/task111/runs/BRAID_TAG.npz):
- `same`: the shape in the app. The control: it has to stay where it is.
- `other`: the other way of laying the bundles. 丸源氏 has none (both ways are one there): its bundles are laid with one whole turn more and one less on the way home.
- `tight`, `loose`: lambda to 0.9 and 0.8 of its own (1.25 and 1.5), and back from each.
- `noise`: every silk pushed about by itself, by at most 0.3, 0.4, 0.49 of its thickness (`shaken`: less than half, so that no silk can pass through another).
- `pull`: some of the yarns pulled half as hard, then as before again. Task 105 came to its shorter shape that way.
- `turn`: the free turn begun 5 degrees to either side.
- `lap1`, `lap2`, ... (asked for by themselves, not among `all`'s): `tight` and `loose` once more, from the shortest shape there is by then.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task105"))
import wide as wd  # noqa: E402   (first: the solver with Task 105's two checks put right)

so, wk, fa, fr, pu = wd.so, wd.wk, wd.fa, wd.fr, wd.pu
bu, rv = wk.bu, wk.nj.rv
REPO = fa.REPO
BUILD = os.path.join(REPO, ".build", "task111")
RUNS, LOGS, PEEK = (os.path.join(BUILD, d) for d in ("runs", "logs", "peek"))
LIMIT = 2700.0                          # s a solve: the instructions'


def _run(task: int, file: str) -> str:
    return os.path.join(REPO, ".build", f"task{task:03d}", "runs", file + ".npz")


@dataclass(frozen=True)
class Braid:
    title: str
    export: str                         # the app's file: Scripts/{export}.json
    now: str                            # the solve it was written from
    other: str                          # a solve with the bundles laid the other way
    held: bool                          # the section's turn is 0
    half: tuple                         # the yarns (from 0) that `pull` pulls half as hard; closed under the repeat


BRAIDS = {
    "yotsu": Braid("丸四つ組", "task097/export/maru-yotsu-4", _run(99, "yotsu_zero"), _run(97, "yotsu3in_n19_own"), True, (0, 2)),
    "kaku": Braid("角八つ組", "task101/export/kaku-yatsu-8", _run(101, "silks_least_zero_lam1.65"), _run(101, "silks_own_zero_lam1.65"), True, (0, 3, 4, 7)),
    "yatsu": Braid("八つ金剛組 S", "task097/export/yatsu-kongo-s-8", _run(97, "yatsu2.75_n10_lam2.67_least"), _run(97, "yatsu2.75_n10_lam2.67_own"), False, (0, 2, 4, 6)),
    "hira": Braid("平源氏組", "task097/export/hira-genji-16", _run(99, "hira_zero"), _run(97, "hira2.5_n10_lam2.6_least"), True, ()),
    "maru": Braid("丸源氏組", "task097/export/maru-genji-16", _run(99, "maru_zero"), "", True, ()),
    "neji": Braid("十六金剛ねじり組 Z", "task110/export/jyuroku-kongo-nejiri-16", _run(105, "lap_w0.5_least_lam1.65_h"), _run(103, "silks_w1_own_lam1.75"), False, (4, 5, 12, 13)),
}
CHAINS = ("same", "other", "tight", "loose", "noise", "pull", "turn")
NOISE = {"noise1": (0.3, 1), "noise2": (0.4, 2), "noise3": (0.49, 3)}


class HeldWide(wd.Wide):
    """Task 105's problem with the turn no variable (Task 099's `Held`)."""
    torque = math.nan

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        out = super()._back(g, q, psi)
        self.torque = float(out[-1]) * self.scale
        out[-1] = 0.0
        return out


def use(weight: np.ndarray, held: bool) -> None:
    pu.use(weight)
    if held:
        fr.Free = fa.Fast = HeldWide


def header(name: str) -> dict:
    with open(os.path.join(REPO, "Scripts", BRAIDS[name].export + ".json"), encoding="utf-8") as f:
        return json.load(f)


def weights(name: str, yarn_of: np.ndarray) -> np.ndarray:
    """(F,): every silk's tension, as the export says it."""
    t = header(name).get("tension")
    return np.ones(len(yarn_of)) if t is None else np.array([t["yarns"][str(y + 1)] for y in yarn_of])


def path_of(name: str, tag: str) -> str:
    return os.path.join(RUNS, f"{name}_{tag}.npz")


def now(name: str) -> tuple[fr.Shape, dict]:
    return fr.load(BRAIDS[name].now)


def untwisted(sh: fr.Shape) -> fr.Shape:
    return rv_zero().untwisted(sh)


def rv_zero():
    if "zero099" not in sys.modules:
        rv.ss.by_path("zero099", "task099", "zero.py")
    return sys.modules["zero099"]


# ------------------------------------------------------------------------------------------- the beginnings

def squeezed(sh: fr.Shape, k: float) -> fr.Shape:
    return fr.Shape(sh.p * np.array([k, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L * k)


def turned(sh: fr.Shape, deg: float) -> fr.Shape:
    """The section turned by so much more, evenly along the axis."""
    d = math.radians(deg)
    a = d * sh.p[:, 0] / sh.L
    c, s = np.cos(a), np.sin(a)
    p = np.stack([sh.p[:, 0], c * sh.p[:, 1] - s * sh.p[:, 2], s * sh.p[:, 1] + c * sh.p[:, 2]], axis=1)
    return fr.Shape(p, sh.off, sh.src, sh.psi + d, sh.L)


def shaken(sh: fr.Shape, most: float, seed: int, smooth: float = 1.5) -> fr.Shape:
    """Every endless silk pushed about by itself: along the axis, outward and round it (so that the repeat's turn is no matter), each a random line smoothed over `smooth`
    thicknesses along it, its usual size 0.6 x most, no push over `most`. Two silks that touch stay 1 - 2 x most apart at least: none passes through another."""
    rng = np.random.default_rng(1110 + seed)
    push, done = np.zeros_like(sh.p), np.zeros(sh.silks, dtype=bool)
    step = float(np.median(sh.spacings()))
    for f in range(sh.silks):
        loop, g = [], f
        while not done[g]:
            done[g] = True
            loop.append(g)
            g = int(sh.src[g])
        if loop:
            at = np.concatenate([np.arange(sh.off[g], sh.off[g + 1]) for g in loop])
            push[at] = gaussian_filter1d(rng.standard_normal((len(at), 3)), smooth / step, axis=0, mode="wrap")
    push *= 0.6 * most / math.sqrt(float((push ** 2).sum(axis=1).mean()))
    size = np.linalg.norm(push, axis=1)
    push *= np.minimum(1.0, most / np.maximum(size, 1e-12))[:, None]
    mid = sh.p[:, 1:].mean(axis=0) if sh.psi == 0.0 else np.zeros(2)
    out = sh.p[:, 1:] - mid
    out = out / np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    p = sh.p.copy()
    p[:, 0] += push[:, 0]
    p[:, 1:] += push[:, 1:2] * out + push[:, 2:] * np.column_stack([-out[:, 1], out[:, 0]])
    return fr.Shape(p, sh.off, sh.src, sh.psi, sh.L)


def relaid(turns: int, log, threads: int) -> tuple[fr.Shape, fr.Shape]:
    """丸源氏's bundles laid with so many whole turns more on the way home than the way in the app: grown, its slow turn taken off."""
    b = rv.use("maru")
    co = bu.cores(b.start, lam=b.lam)
    fm, plain = bu.frames(co, False), bu.frames(co, True)
    log("  own and least laying, taken out on the way home (deg): " + " ".join(f"{math.degrees(u):+.0f}/{math.degrees(v):+.0f}" for u, v in zip(fm.off, plain.off)))
    for i in range(len(fm.off)):
        n = len(fm.n[i])
        size = np.linalg.norm(np.diff(fm.c[i], axis=0), axis=1)
        u = np.concatenate([[0.0], np.cumsum(size)])
        a = 2 * math.pi * turns * u / u[-1]
        c, s = np.cos(a)[:, None], np.sin(a)[:, None]
        fm.n[i], fm.w[i] = c * fm.n[i] + s * fm.w[i], c * fm.w[i] - s * fm.n[i]
        assert n == len(u)
    shrink = bu.shrink_for(co, fm)
    la = bu.lay(co, fm, b.n, shrink)
    if fr.twist(la.shape, bu.lay(co, fm, b.n, 0.05).shape)[1]:
        raise SystemExit("the laid silks go through one another")
    use(np.ones(la.shape.silks), False)
    sh, _, _ = fa.grow(la.shape, shrink, log, 1200.0, threads, first=la.shape)
    sh = untwisted(sh)
    return fr.resampled(sh).shape, sh


# ------------------------------------------------------------------------------------------------ one solve

def logger(stem: str):
    for d in (RUNS, LOGS, PEEK):
        os.makedirs(d, exist_ok=True)
    f = open(os.path.join(LOGS, stem + ".log"), "a")

    def log(line: str) -> None:
        print(line, flush=True)
        f.write(line + "\n")
        f.flush()
    return log


def solve(name: str, tag: str, sh: fr.Shape, first: fr.Shape, lam: float, weight: np.ndarray, frm: str, log, threads: int) -> fr.Shape | None:
    """Solved and kept; None where it did not settle. One that is there already is read."""
    path = path_of(name, tag)
    if os.path.exists(path):
        got, g = fr.load(path)
        if g["done"] == "settled":
            return got
    b, (was, g0) = BRAIDS[name], now(name)
    clock = time.perf_counter()
    use(weight, b.held)
    meta = dict(braid=name, tag=tag, lam=lam, n=g0["n"], unit=g0["unit"], yarn_of=g0["yarn_of"], s_max=fr.S_MAX, spring=fr.SPRING, weight=weight, began=frm, first_p=first.p, first_off=first.off,
                first_psi=first.psi)
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {name} {tag}: {lam:g} D from {frm}, psi {math.degrees(sh.psi):+.2f} deg, E {pu.energy(sh, weight):.3f}, pid {os.getpid()}, {threads} threads")

    def keep(shape, rounds, done="running", **more):
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), **meta, **more)
    d = fr.solve(sh, log, LIMIT, threads, first=first, keep=keep, max_rounds=80)
    secs, e = time.perf_counter() - clock, pu.energy(d.shape, weight)
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin, energy=e)
    base = pu.energy(was, weights(name, g0["yarn_of"]))
    same = abs(lam - g0["lam"]) < 1e-9 and np.array_equal(weight, weights(name, g0["yarn_of"]))
    log(f"  {name} {tag}: {d.why}: E {e:.3f}" + (f" ({100 * (e / base - 1):+.4f}% of the app's)" if same else "") + f", / (sum of w x L) {e / (weight.sum() * d.shape.L):.5f}, overlap "
        f"{d.rounds[-1]['overlap']:.1e}, psi {math.degrees(d.shape.psi):+.3f} deg, wound otherwise {d.rounds[-1]['twist']}, {len(d.rounds)} rounds, {secs:.0f} s, least margin {d.margin:.2f}")
    return d.shape if d.why == "settled" else None


def rungs(name: str, tags: list[tuple[str, float]], sh: fr.Shape, lam: float, weight: np.ndarray, frm: str, log, threads: int) -> None:
    """From this solve along these lambdas (shares of the braid's own), one after another."""
    own = now(name)[1]["lam"]
    for tag, share in tags:
        to = round(own * share, 4)
        first = squeezed(sh, to / lam)
        sh = solve(name, tag, fr.resampled(first).shape, first, to, weight, f"{frm} ({lam:g} D)", log, threads)
        if sh is None:
            return
        lam, frm = to, tag


def shortest(name: str) -> tuple[str, fr.Shape]:
    """The settled solve of the braid's own problem with the least E, this task's and the app's."""
    was, g0 = now(name)
    w = weights(name, g0["yarn_of"])
    got = [(pu.energy(was, w), "the app's", was)]
    for nm in sorted(os.listdir(RUNS)):
        if nm.startswith(name + "_") and nm != f"{name}_app.npz":
            sh, g = fr.load(os.path.join(RUNS, nm))
            if g["done"] == "settled" and abs(g["lam"] - g0["lam"]) < 1e-9 and np.array_equal(g["weight"], w):
                got.append((pu.energy(sh, w), g["tag"], sh))
    return min(got, key=lambda t: t[0])[1:]


def there_and_back(name: str, at: str, sh: fr.Shape, frm: str, lam: float, weight: np.ndarray, log, threads: int) -> None:
    """`tight` and `loose` in one, their files' names begun with `at`."""
    for near, far, word in ((0.9, 0.8, "tight"), (1.25, 1.5, "loose")):
        a, b = (f"{at}{word}_{round(100 * v)}" for v in (near, far))
        rungs(name, [(a, near), (at + word, 1.0)], sh, lam, weight, frm, log, threads)
        if os.path.exists(path_of(name, a)) and fr.load(path_of(name, a))[1]["done"] == "settled":
            rungs(name, [(b, far), (f"{at}{word}2_{round(100 * near)}", near), (at + word + "2", 1.0)], fr.load(path_of(name, a))[0], round(near * lam, 4), weight, a, log, threads)


def chain(name: str, kind: str, threads: int) -> None:
    b, log = BRAIDS[name], logger(f"{name}_{kind}")
    sh, g = now(name)
    lam, weight = float(g["lam"]), weights(name, g["yarn_of"])
    if kind.startswith("lap"):
        frm, sh = shortest(name)
        there_and_back(name, kind + "_", sh, frm, lam, weight, log, threads)
        return
    run = lambda tag, start, first, frm, w=weight: solve(name, tag, start, first, lam, w, frm, log, threads)  # noqa: E731
    if kind == "same":
        run("same", sh, sh, "the app's")
    elif kind == "other":
        if name == "maru":
            for tag, k in (("more", 1), ("less", -1)):
                if not os.path.exists(path_of(name, tag)):
                    start, first = relaid(k, log, threads)
                    run(tag, start, first, f"laid with {k:+d} whole turn")
            return
        was, gw = fr.load(b.other)
        if b.held and was.psi != 0.0:
            was = fr.resampled(untwisted(was)).shape
        if name == "neji":                                              # solved with w = 1 and at 1.75 D only: the tension let down there first, then lambda
            mid = solve(name, "other_175", was, was, float(gw["lam"]), weight, os.path.basename(b.other), log, threads)
            if mid is not None:
                rungs(name, [("other", 1.0)], mid, float(gw["lam"]), weight, "other_175", log, threads)
            return
        run("other", was, was, os.path.basename(b.other))
    elif kind == "tight":
        rungs(name, [("tight_90", 0.9), ("tight", 1.0)], sh, lam, weight, "the app's", log, threads)
        if os.path.exists(path_of(name, "tight_90")) and fr.load(path_of(name, "tight_90"))[1]["done"] == "settled":
            rungs(name, [("tight2_80", 0.8), ("tight2_90", 0.9), ("tight2", 1.0)], fr.load(path_of(name, "tight_90"))[0], round(0.9 * lam, 4), weight, "tight_90", log, threads)
    elif kind == "loose":
        rungs(name, [("loose_125", 1.25), ("loose", 1.0)], sh, lam, weight, "the app's", log, threads)
        if os.path.exists(path_of(name, "loose_125")) and fr.load(path_of(name, "loose_125"))[1]["done"] == "settled":
            rungs(name, [("loose2_150", 1.5), ("loose2_125", 1.25), ("loose2", 1.0)], fr.load(path_of(name, "loose_125"))[0], round(1.25 * lam, 4), weight, "loose_125", log, threads)
    elif kind == "noise":
        for tag, (most, seed) in NOISE.items():
            run(tag, shaken(sh, most, seed), sh, f"the app's, shaken by {most:g}")
    elif kind == "pull":
        on = np.isin(g["yarn_of"], halved(name))
        for tag, k in (("pull", 0.5),) if name != "neji" else (("pull", 0.5), ("push", 2.0)):      # 十六金剛ねじり: its own w = 0.5 to 0.25, and to 1
            mid = run(tag + "_there", sh, sh, "the app's", np.where(on, k * weight, weight))
            if mid is not None:
                run(tag, mid, mid, tag + "_there")
    elif kind == "turn" and not b.held:
        for tag, deg in (("turn+5", 5.0), ("turn-5", -5.0)):
            start = turned(sh, deg)
            run(tag, start, start, f"the app's, turned by {deg:+g} deg")


def halved(name: str) -> np.ndarray:
    """The yarns `pull` is for: named in BRAIDS, else the thinner yarns (平源氏's 横), else every other loop of yarns."""
    if BRAIDS[name].half:
        return np.array(BRAIDS[name].half)
    sh, g = now(name)
    y = np.asarray(g["yarn_of"])
    many = np.bincount(y)
    if many.min() < many.max():
        return np.nonzero(many < many.max())[0]
    return np.concatenate(loops(name)[::2])


def loops(name: str) -> list[list[int]]:
    sh, g = now(name)
    y = np.asarray(g["yarn_of"])
    to = [int(y[sh.src[np.nonzero(y == k)[0][0]]]) for k in range(int(y.max()) + 1)]
    out, seen = [], set()
    for k in range(len(to)):
        if k not in seen:
            one = []
            while k not in seen:
                seen.add(k)
                one.append(k)
                k = to[k]
            out.append(one)
    return out


def every(names: list[str], jobs: int, threads: int, until: str) -> None:
    """Every chain of these braids, `jobs` at a time, none begun after `until` (HH:MM)."""
    left = [(n, k) for n in names for k in CHAINS if not (k == "turn" and BRAIDS[n].held)]
    running, began = {}, time.perf_counter()
    os.makedirs(LOGS, exist_ok=True)
    while left or running:
        while left and len(running) < jobs and (not until or time.strftime("%H:%M") < until):
            n, k = left.pop(0)
            out = open(os.path.join(LOGS, f"{n}_{k}.out"), "a")
            running[(n, k)] = subprocess.Popen([sys.executable, os.path.abspath(__file__), "chain", n, k, "--threads", str(threads)], stdout=out, stderr=subprocess.STDOUT)
        for job, p in list(running.items()):
            if p.poll() is not None:
                del running[job]
                print(f"{time.strftime('%H:%M:%S')} {job[0]} {job[1]}: exit {p.returncode}, {time.perf_counter() - began:.0f} s since the first", flush=True)
        if not running and left:
            print("not begun: " + ", ".join(f"{n} {k}" for n, k in left))
            return
        time.sleep(1.0)


def check() -> None:
    rng = np.random.default_rng(111)
    for name, b in BRAIDS.items():
        sh, g = now(name)
        h = header(name)
        w = weights(name, g["yarn_of"])
        ours = h["making"]["solve"]["file"]
        print(f"{b.title}: {os.path.basename(b.now)}" + ("" if ours == os.path.basename(b.now) else f" (THE FILE SAYS {ours})") + f", pitch {h['pitch']:g} / {g['lam']:g} D, turn "
              f"{math.degrees(h['section']['turn']):+.2f} / {math.degrees(sh.psi):+.2f} deg, silks {[y['silks'] for y in h['yarns']]}, laid {h['making']['laying']}, w {sorted(set(w.tolist()))}, "
              f"E / (sum of w x L) {pu.energy(sh, w) / (w.sum() * sh.L):.5f} (the file, plain {h['making']['lengthOverAxis']}), loops {loops(name)}, half on {halved(name).tolist()}")
        use(w, b.held)
        p = fr.Free(sh, threads=4)
        v = p.start()
        v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
        _, gr = p.fun(v)
        worst = 0.0
        for _ in range(3):
            d = rng.standard_normal(len(v))
            d[-1] = 0.0 if b.held else d[-1]
            d /= np.linalg.norm(d)
            num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
            worst = max(worst, abs(num - gr @ d) / abs(num))
        for tag, (most, seed) in NOISE.items():
            s = shaken(sh, most, seed)
            size = np.linalg.norm(s.p - sh.p, axis=1)
            print(f"  {tag}: pushed {np.sqrt((size ** 2).mean()):.2f} (rms), {size.max():.2f} at most; wound otherwise {so.twist(s, sh)[1]}, nearest {min(so.apart(s)):.2f}")
        print(f"  gradient off by {worst:.1e}, its part on the turn {gr[-1]:.2g}; nearest silks 0..4 sections on " + " ".join(f"{q:.4f}" for q in so.apart(sh)), flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("check", "chain", "all"))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--until", default="")
    a = ap.parse_args()
    if a.what == "check":
        check()
    elif a.what == "chain":
        chain(a.names[0], a.names[1], a.threads)
    else:
        every(a.names, a.jobs, a.threads, a.until)
