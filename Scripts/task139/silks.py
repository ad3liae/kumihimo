"""Task 139, stage one: 十六金剛返し組 at the dan of Task 138's 十六金剛組 (2.13 D), its plain part held at 19.0 deg a dan (`turned.py`).

    .build/task075/venv/bin/python Scripts/task139/silks.py free|step|loose|tight [--threads 3]      # one solve (loose and tight are two: out and back)
    .build/task075/venv/bin/python Scripts/task139/silks.py on NAME                  # a solve stopped on its way, taken up where it was
    .build/task075/venv/bin/python Scripts/task139/silks.py let-go                                    # Task 137's solve twisted by 2 deg a dan and solved with no hold: does it come back?
    .build/task075/venv/bin/python Scripts/task139/silks.py table

`step`: Task 137's taken solve pressed from 2.6 to 2.13 D, S untwisted evenly to 19 deg and held. `loose`, `tight`: `step` opened by 1.25 (pressed by 0.9) and brought back, held all the way (Task 111's
three). `free`: as `step` with nothing held. 75 minutes a solve, four hours in all, added up from the files. Files: .build/task139/runs/
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base139 as b9  # noqa: E402
import turned as tn  # noqa: E402

fr, gl, one = b9.fr, b9.gl, b9.one
FROM = os.path.join(b9.THEIRS, "silks_textbook6_tight_lam2.6.npz")
LIMIT, ALL = 75 * 60.0, 4 * 3600.0
b9.ours()


def path_of(how: str, lam: float) -> str:
    return os.path.join(one.RUNS, f"silks_{how}_lam{lam:g}.npz")


def spent() -> float:
    out = 0.0
    for nm in os.listdir(one.RUNS):
        try:
            g = fr.load(os.path.join(one.RUNS, nm))[1]
        except Exception:                                               # being written
            continue
        out += float(g["seconds"]) if "seconds" in g else float(json.loads(str(g["rounds"]))[-1]["seconds"])
    return out


def solve(how: str, lam: float, began: str, goal: float | None, threads: int, more: float = 0.0, limit: float = LIMIT, start: float = 0.0) -> str | None:
    """From the solve in the file `began`, pressed or drawn out to `lam` and, held, untwisted to the goal. `more`: twisted by so many deg a dan first."""
    was, g = fr.load(began)
    if str(g["done"]) not in ("settled", "rounds"):
        raise SystemExit(f"{began} is not solved")
    ys = np.asarray(g["yarn_of"]).astype(int)
    first = one.squeezed(was, lam / float(g["lam"]))
    now = math.degrees(tn.reading(first, ys))
    by = more if goal is None else goal - now
    first = tn.untwisted(first, math.radians(by)) if by else first
    one.logger(f"silks_{how}_lam{lam:g}")(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {how}: {os.path.basename(began)[:-4]}, {float(g['lam']):g} -> {lam:g} D, a dan's turn {now:+.2f} -> {now + by:+.2f} deg")
    return run(how, lam, fr.resampled(first).shape, first, goal, dict(above=float(g["lam"]), began=os.path.basename(began)[:-4]), float(g["unit"]), ys, threads, limit, start)


def run(how: str, lam: float, sh: fr.Shape, first: fr.Shape, goal: float | None, frm: dict, unit: float, ys: np.ndarray, threads: int, limit: float, start: float, had: float = 0.0) -> str | None:
    """`had`: seconds spent on it before."""
    clock = time.perf_counter() - had
    log = one.logger(f"silks_{how}_lam{lam:g}")
    log(f"    {time.strftime('%H:%M:%S')} {'nothing held' if goal is None else f'held at {goal:+.1f} deg, beginning with {start:+.0f} d_f'}, pid {os.getpid()}, {threads} threads" + (f", after {had:.0f} s" if had else ""))
    tn.use(ys, goal, start)
    path = path_of(how, lam)
    meta = dict(frm, tag="textbook6", how=how, turn="glide", way="least", lam=lam, n=b9.b137.N, unit=unit, yarn_of=ys, s_max=fr.S_MAX, spring=fr.SPRING, grown="[]", shrink=1.0,
                goal=math.nan if goal is None else goal, first_p=first.p, first_off=first.off, first_psi=first.psi)

    def keep(shape, rounds, done="running", **k):
        last = tn.Turned.last
        now = math.degrees(tn.reading(shape, ys))
        fr.save(path, shape, done=done, rounds=json.dumps(rounds), pull=0.0 if goal is None else last.pull, dan_turn=now, **{"seconds": time.perf_counter() - clock, **meta, **k})
        log(f"      a dan's turn {now:+.3f} deg" + ("" if goal is None else f", held by {last.pull:+.1f} d_f"))
    d = fr.solve(sh, log, min(limit - had, ALL - spent()), threads, first=first, keep=keep, max_rounds=80)
    secs = time.perf_counter() - clock
    keep(d.shape, d.rounds, d.why, seconds=secs, evaluations=d.evaluations, margin=d.margin)
    log(f"  {how} {lam:g} D: {d.why}: sum / (silks x L) {one.ratio(d.shape):.5f}, overlap {d.rounds[-1]['overlap']:.1e}, wound otherwise {fr.twist(d.shape, first)[:2]}, {len(d.rounds)} rounds, "
        f"{secs:.0f} s, least margin {d.margin:.2f}")
    return path if d.why == "settled" or one.steady(d) else None


def on(name: str, threads: int) -> None:
    """The time it has had is counted in."""
    path = os.path.join(one.RUNS, name + ".npz")
    sh, g = fr.load(path)
    if str(g["done"]) == "settled":
        raise SystemExit(f"{name} is settled")
    had = float(g.get("seconds", json.loads(str(g["rounds"]))[-1]["seconds"]))
    run(str(g["how"]), float(g["lam"]), sh, fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L), None if math.isnan(float(g["goal"])) else float(g["goal"]),
        dict(above=float(g["above"]), began=str(g["began"])), float(g["unit"]), np.asarray(g["yarn_of"]).astype(int), threads, LIMIT, float(g["pull"]), had)


def back(way: str, threads: int) -> None:
    lam, by = b9.LAM, dict(loose=1.25, tight=0.9)[way]
    away = round(lam * by, 4)
    pull = float(fr.load(path_of("step", lam))[1]["pull"])
    got = path_of(f"{way}{by:g}", away)
    if not (os.path.exists(got) and str(fr.load(got)[1]["done"]) == "settled"):
        got = solve(f"{way}{by:g}", away, path_of("step", lam), b9.TURN, threads, start=pull)
    if got:
        solve(way, lam, got, b9.TURN, threads, start=pull)


def arcs(sh: fr.Shape) -> float:
    """`one.ratio` with every bend's chord made its arc: free of how far apart the nodes are (Task 112)."""
    out = 0.0
    for f in range(sh.silks):
        p = sh.followed(f, 2)
        n = sh.count[f]
        s = np.diff(p, axis=0)
        l = np.linalg.norm(s, axis=1)
        c = np.clip((s[:-1] * s[1:]).sum(axis=1) / (l[:-1] * l[1:]), -1.0, 1.0)
        a = np.arccos(c)
        t = np.concatenate([a[n - 1:n], a[:n]])                         # the bend before a piece and the one after
        h = 0.5 * (t[:-1] + t[1:])
        out += float((l[:n] * (1.0 + h[:n] ** 2 / 24.0)).sum())
    return out / (sh.silks * sh.L)


def table() -> None:
    print("| 解 | 始めた所 | λ / D | 中ほどの1段の角 | 保つ力（d_f） | Σℓ ÷（160 L） | 弧に直した長さ | めり込み（d_f） | 始めた形と巻き方の違う組 | 回・時間 |\n|" + "---|" * 10)
    for nm in sorted(os.listdir(one.RUNS), key=lambda n: os.path.getmtime(os.path.join(one.RUNS, n))):
        sh, g = fr.load(os.path.join(one.RUNS, nm))
        r = json.loads(str(g["rounds"]))
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        print(f"| {g['how']} | {g['began']} | {float(g['lam']):g} | {float(g['dan_turn']):+.2f}°{'（保つ）' if not math.isnan(float(g['goal'])) else '（自由）'} | {float(g['pull']):.0f} | {one.ratio(sh):.5f} | {arcs(sh):.5f} | "
              f"{r[-1]['overlap']:.1e} | {fr.twist(sh, first)[1]} | {g['done']}、{len(r)} 回・{float(g.get('seconds', r[-1]['seconds'])):.0f} 秒 |", flush=True)
    print(f"\n合わせて {spent() / 60:.0f} 分")


if __name__ == "__main__":
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("free", "step", "loose", "tight", "let-go", "on", "table"))
    ap.add_argument("name", nargs="?")
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args()
    if a.what in ("free", "step"):
        solve(a.what, b9.LAM, FROM, b9.TURN if a.what == "step" else None, a.threads)
    elif a.what == "let-go":
        solve("let-go", 2.6, FROM, None, a.threads, more=2.0)
    elif a.what == "on":
        on(a.name, a.threads)
    elif a.what == "table":
        table()
    else:
        back(a.what, a.threads)
