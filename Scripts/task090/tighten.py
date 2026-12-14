"""Task 090: 八つ金剛組's stage two (the silks, N = 10, d_f) as a repeat, tightened down a ladder of lambda.

    .build/task075/venv/bin/python Scripts/task090/tighten.py run [--threads 4] [--ladder 3.5,3,...] [--total MIN]
    .build/task075/venv/bin/python Scripts/task090/tighten.py table [--no-pictures] [--no-wt]
    .build/task075/venv/bin/python Scripts/task090/tighten.py mirror --lam L [--threads 4]

`run` goes on from the smallest lambda solved (`runs/tighten_8S_lam*.npz`); `--ladder` names the rungs still to go, and
no rung is started after `--total` minutes of the run.

**The ladder** starts from Task 089's solve (4 D, two settled cycles solved as a repeat) and goes down LADDER. A rung's
first shape is the rung before's solve with x squeezed by lambda_new / lambda_old (y and z as they are: every plane
keeps its silks where they were). It is solved as Task 089's repeat (the last plane the first turned by psi, psi
free, the overlaps counted to the next section beside it), the silks d_f from the start (Task 078's rounds and
jammed rule at d_f, through Task 088's `grow` with the one size 1.0). 45 minutes a rung. A rung that jams is tried
again from the rung before with half the step (down to MIN_STEP); a rung out of time, or whose solve took a silk
through another, stops the ladder (kept as `*_stopped.npz`).

The next section beside the section is longer as lambda falls: a capsule reaches 1 / h planes along x, and h falls
with lambda (Task 089 kept 8 planes, enough at 4 D's h = 0.238 d_f but not below 2 D). Task 089's measures, which make
their problem with the default, are pointed at `problem_at` here.

**Measures** (each rung): Task 089's per cycle (sum of lengths, W/T on the middle of three copies, thrown silks,
the yarns' turn), psi, the outline's width; the band and the colour period over width read (Task 086's way, Task
087's `read_section`) on the section copied to about READ_LENGTH D; Task 089's checks, the meetings compared up to
where in the section they fall (a meeting that moves across the seam comes back at the section's start), the yarns'
windings against the rung before's. **Mirror**: a rung's solve reflected (y to -y, psi to -psi) and solved again as
8Z, its band read.

Units: d_f = 1; x along the section from its first plane.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from dataclasses import dataclass, replace
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_SCRIPTS, "task089"))
import periodic as pd  # noqa: E402  (Task 089; through it Tasks 088, 087)

w, sw, two87, ft, br, pp, oi, sv1 = pd.w, pd.sw, pd.two87, pd.ft, pd.br, pd.pp, pd.oi, pd.sv1

METHOD = "8S"
YARNS = 8
START = 4.0                             # D: Task 089's solve
LADDER = (3.5, 3.0, 2.5, 2.0, 1.75, 1.5)
MIN_STEP = 0.125                        # D: the smallest step a jammed rung is halved to
LIMIT = 45 * 60                         # s: a rung
TOTAL = 135 * 60                        # s: no rung is started after this much of the ladder (3 hours in all)
MIRROR_LIMIT = 15 * 60                  # s: the mirror's solve (its first shape is already a solve: the mirror of one)
MU_RUNG = 640.0                         # a rung's first stiffness: where Task 088/089 started every size after the first
TOLERANCE = 1e-3                        # d_f
READ_LENGTH = 40.0                      # D: the braid read for the band and the colour period (Task 089: 10 cycles of 4 D)
LADDER_LENGTH = 16.0                    # D: each rung's piece in the ladder picture
BUILD = os.path.join(ft.REPO, ".build", "task090")
oi.BUILD = BUILD
oi.use(w.READING)                       # logs to .build/task090/logs/inside
RUNS = os.path.join(BUILD, "runs")
PEEK = os.path.join(BUILD, "peek")
pd.PEEK = PEEK                          # Task 089's pictures, drawn for this task
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"


def copy_planes(h: float) -> int:
    """Planes of the next section beside the section: a capsule reaches 1 / h planes along x, and a few spare."""
    return int(math.ceil(1.0 / h)) + 3


def problem_at(t: np.ndarray, yz: np.ndarray, psi: float, size: float = 1.0):
    prob = pd.Periodic(t, yz, psi, copy=copy_planes(float(t[1] - t[0])))
    prob.dia = size
    return prob, prob.positions(prob.initial())


pd.problem_at = problem_at              # Task 089's seam and cycle_rows use it


# ----------------------------------------------------------------------------- a rung

def rung_path(lam: float, tag: str = "") -> str:
    return os.path.join(RUNS, f"tighten_{METHOD}_lam{lam:g}{'_' + tag if tag else ''}.npz")


def start() -> pd.Solved:
    return pd.load(START)


def as_solved(f: dict) -> pd.Solved:
    """A rung's file as Task 089's Solved (the fields Task 089's measures read)."""
    s = start()
    return replace(s, lam=float(f["lam"]), psi=float(f["psi"]), t=f["t"], nodes=f["nodes"], first=f["first"],
                   seconds=float(f["seconds"]), rounds=int(f["rounds"]), overlap=float(f["overlap"]),
                   passed=int(f["passed"]), twist_first=0, psi087=float(f["psi_start"]))


def load(lam: float) -> pd.Solved:
    with np.load(rung_path(lam)) as f:
        return as_solved({k: f[k] for k in f.files})


def solved_rungs() -> list[float]:
    out = []
    if not os.path.isdir(RUNS):
        return out
    for name in os.listdir(RUNS):
        if name.startswith(f"tighten_{METHOD}_lam") and name.endswith(".npz") and "_stopped" not in name:
            out.append(float(name[len(f"tighten_{METHOD}_lam"):-4]))
    return sorted(out, reverse=True)


def squeezed(s: pd.Solved, lam: float) -> tuple[np.ndarray, np.ndarray]:
    """(x, yz): the section with x squeezed by lam / s.lam, y and z as they are."""
    return s.t * (lam / s.lam), s.nodes.copy()


def solve_rung(prev: pd.Solved, lam: float, log, threads: int):
    """Solve the rung lam from the rung before. Returns (file dict, None) or (None, (kind, message))."""
    clock = time.perf_counter()
    t, first = squeezed(prev, lam)
    prob = pd.Periodic(t, first, prev.psi, deadline=clock + LIMIT, threads=threads, copy=copy_planes(float(t[1] - t[0])))
    prob.mu = MU_RUNG
    p3 = prob.positions(prob.initial())
    at = two87.placed(prob, p3, prev.yarn_of, 1.0, lam * prev.unit, prev.unit)
    log(f"  rung {lam:g} D from {prev.lam:g} D: h {t[1] - t[0]:.4f} d_f, {prob.copy} planes beside; squeezed: {two87.said(at)}")
    meta = dict(lam=lam, from_lam=prev.lam, t=t, first=first, psi_start=prev.psi, squeezed_same=at.same_deepest,
                squeezed_other=at.other_deepest, squeezed_same_n=at.same, squeezed_other_n=at.other,
                copy=prob.copy)
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), [1.0], log)
    except (sv1.OutOfTime, br.Jammed) as e:
        xl = prob.last_x if prob.last_x is not None else prob.initial()
        kind = "jammed" if isinstance(e, br.Jammed) else "time"
        os.makedirs(RUNS, exist_ok=True)
        np.savez(rung_path(lam, "stopped"), nodes=prob.section(xl), psi=prob.psi_of(xl), kind=kind,
                 seconds=time.perf_counter() - clock, last_pen=e.pens[-1] if e.pens else math.nan,
                 pens=np.array(e.pens), **meta)
        msg = (f"{'詰まった' if kind == 'jammed' else '時間切れ'}（{time.perf_counter() - clock:.0f} 秒、"
               f"最後のめり込み {e.pens[-1] if e.pens else math.nan:.3f} d_f）")
        return None, (kind, msg)
    yz = prob.section(xs)
    passed = pd.twist(yz, first)
    out = dict(nodes=yz, psi=prob.psi_of(xs), seconds=time.perf_counter() - clock, rounds=rounds,
               history=np.array(history), pens=np.array(pens), overlap=pens[-1], passed=passed[1], **meta)
    if passed[1]:
        os.makedirs(RUNS, exist_ok=True)
        np.savez(rung_path(lam, "stopped"), kind="passed", last_pen=pens[-1], **{k: v for k, v in out.items()})
        return None, ("passed", f"解きで絹糸が絹糸を通った（{passed[1]} 組）")
    return out, None


def run(threads: int, ladder: tuple = LADDER, total: float = TOTAL) -> str:
    log, f = ft._logger(f"tighten_{METHOD}.log")
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} tighten {METHOD} from {START:g} D down {ladder} "
        f"(pid {os.getpid()}, {threads} threads, {LIMIT} s a rung)")
    os.makedirs(RUNS, exist_ok=True)
    done = solved_rungs()
    prev = load(min(done)) if done else start()
    if done:
        log(f"  went on from {prev.lam:g} D")
    msg = "done"
    begun = time.perf_counter()
    for target in ladder:
        if target >= prev.lam:
            continue
        lam = target
        while True:
            if time.perf_counter() - begun > total:
                msg = f"stopped before {lam:g} D: the ladder's {total / 60:.0f} minutes are used"
                break
            out, fail = solve_rung(prev, lam, log, threads)
            if fail is None:
                np.savez(rung_path(lam), **out)
                prev = load(lam)
                log(f"  solved {lam:g} D: overlap {out['overlap']:.1e} d_f, psi {math.degrees(out['psi']):+.3f} deg, "
                    f"{out['rounds']} rounds, {out['seconds']:.0f} s")
                if lam == target:
                    break
                lam = target
                continue
            kind, said = fail
            log(f"  {lam:g} D: {said}")
            step = prev.lam - lam
            if kind == "jammed" and step / 2.0 >= MIN_STEP - 1e-9:
                lam = prev.lam - step / 2.0
                log(f"  the step halved: {lam:g} D")
                continue
            msg = f"stopped at {lam:g} D ({kind}): {said}"
            break
        if msg != "done":
            break
    log(f"  {msg}; the smallest lambda solved: {prev.lam:g} D")
    f.close()
    return f"tighten: {msg}; smallest {prev.lam:g} D"


# ---------------------------------------------------------------------------- measures

def meetings_cyclic(s: pd.Solved, r: w.Run) -> tuple[int, int, int, int]:
    """Task 089's meetings, each pair and level's sequence of orders compared with stage one's up to a turn of the
    sequence (in a repeat, a meeting that moves across the seam comes back at the section's start, the same pair at
    the same level). (pairs and levels that agree, pairs and levels, meetings here, meetings in stage one)."""
    planes = r.nodes.shape[1]
    b = w.braid_of(METHOD, START, (planes - 1) // r.k1)
    t = np.arange(planes) * r.h - b.length / 2.0
    pl = ft.plan_of(b, w.PSI, t)
    ang = w.angles(r)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    sl = slice(s.a * r.k1, (s.a + pd.CYCLES) * r.k1 + 1)
    one = oi.meetings(t[sl], ang[:, sl], np.linalg.norm(r.nodes[:, sl], axis=-1), pl)
    c = pd.centroids(s.nodes, s.yarn_of)
    a2 = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    a2 += 2.0 * math.pi * np.round((ang[:, sl][:, :1] - a2[:, :1]) / (2.0 * math.pi))
    two = oi.meetings(t[sl], a2, np.linalg.norm(c, axis=-1), pl)
    seen, pairs = set(), []
    for cr_, x, y in zip(pl.crossings, one, two):
        lo, hi = sorted((cr_.over, cr_.under))
        key = (lo, hi, cr_.level if cr_.over == lo else -cr_.level)
        if key in seen or not (len(x) or len(y)):
            continue
        seen.add(key)
        flip = 1 if cr_.over == lo else -1
        pairs.append((tuple(flip * v for v in x), tuple(flip * v for v in y)))

    def same(x: tuple, y: tuple) -> bool:
        return len(x) == len(y) and any(x[k:] + x[:k] == y for k in range(max(1, len(x))))
    return sum(same(x, y) for x, y in pairs), len(pairs), sum(len(y) for _, y in pairs), sum(len(x) for x, _ in pairs)


def checks(s: pd.Solved, before: pd.Solved, r: w.Run) -> list[tuple[str, bool, str]]:
    out = []
    end, deepest, deep_seam, step_seam, step_else = pd.seam(s)
    out.append(("継ぎ目で絹糸が切れていない", end <= 1e-9,
                f"{end:.1e} d_f。継ぎ目をまたぐ一歩は最大 {step_seam:.3f} d_f（ほかは最大 {step_else:.3f}）"))
    out.append(("最大めり込み ≤ 1e-3 d_f（隣の区間とのあいだも。解いた形で測り直す）", deepest <= TOLERANCE,
                f"{deepest:.1e} d_f（継ぎ目をまたぐ組だけで {deep_seam:.1e}）"))
    out.append(("初めの形を作る段で絹糸が絹糸を通っていない（縮めただけで y・z は前の段のまま）", True, "0 組（作りの上で）"))
    out.append(("解きで絹糸が絹糸を通っていない（解いた形と初めの形。両端の回りも数える）", s.passed == 0, f"{s.passed} 組"))
    same, n, m2, m1 = meetings_cyclic(s, r)
    out.append(("交差で出会う所の順と上下が、一段目の同じ区間と同じ（区間の中の並びは継ぎ目をまたいで回してよい）",
                same == n and m2 == m1, f"{same} / {n}（2 本と段の組）、出会い {m2}（一段目 {m1}）"))
    cent = pd.centroids(s.nodes, s.yarn_of)
    ang = np.unwrap(np.arctan2(cent[..., 1], cent[..., 0]), axis=1)
    turn = np.degrees(ang[:, -1] - ang[:, 0])
    out.append(("8本とも同じ向きに回る（区間の端から端まで）", bool(np.all(turn > 0) or np.all(turn < 0)),
                " ".join(f"{v:+.1f}" for v in turn) + "°"))
    tw = pd.twist(cent, pd.centroids(before.nodes, before.yarn_of))
    out.append((f"糸（重心）どうしの巻き合いが前の段（{before.lam:g} D）と同じ", tw[1] == 0,
                f"最大の差 {tw[0]:.2f} 回、{tw[1]} 組"))
    return out


@dataclass
class Rung:
    lam: float
    s: pd.Solved
    rows: list
    wt: np.ndarray
    read: object
    sections: int
    flat: str


def sections_for(lam: float, length: float) -> int:
    return max(1, int(math.ceil(length / (pd.CYCLES * lam))))


def where_flat(s: pd.Solved) -> str:
    """Where the bundles are flattest: W/T on the middle of three copies, against the yarn's distance from the axis and
    its lean there (from the silks' centroid)."""
    x3, n3 = pd.copied(s, 3)
    solved3 = SimpleNamespace(stations=x3, nodes=sw.p3_of(x3, n3), yarn_of=s.yarn_of, ply_of=s.ply_of,
                              braid=SimpleNamespace(yarns=range(YARNS)))
    n = s.n
    cent = pd.centroids(n3, s.yarn_of)
    lean = two87.lean_of(cent, x3)
    rad = np.linalg.norm(cent, axis=-1) / s.unit
    ratio = np.array([[br.yarn_section(solved3, i, x3[n + j]).ratio for j in range(n)] for i in range(YARNS)])
    lr, rr = lean[:, n:2 * n], rad[:, n:2 * n]
    top = ratio >= np.percentile(ratio, 90)
    low = ratio <= np.percentile(ratio, 10)
    corr = float(np.corrcoef(ratio.ravel(), rr.ravel())[0, 1])
    return (f"W/T の上位 1 割（≥ {np.percentile(ratio, 90):.2f}）の所: 軸から 中央値 {np.median(rr[top]):.2f} D、傾き 中央値 "
            f"{np.median(lr[top]):.0f}°。下位 1 割（≤ {np.percentile(ratio, 10):.2f}）: 軸から {np.median(rr[low]):.2f} D、傾き "
            f"{np.median(lr[low]):.0f}°。全体: 軸から {np.median(rr):.2f} D（{rr.min():.2f}〜{rr.max():.2f}）、傾き {np.median(lr):.0f}°。"
            f"W/T と軸からの距離の相関 {corr:+.2f}")


def measure(lam: float, s: pd.Solved | None = None, wt: bool = True) -> Rung:
    s = s if s is not None else (start() if lam == START else load(lam))
    rows = pd.cycle_rows(s, wt)
    allwt = np.concatenate([c.wt for c in rows])
    k = sections_for(lam, READ_LENGTH)
    x, nodes = pd.copied(s, k)
    rd = w.read_section(pd.drawn(x, nodes, s), s.lam * s.unit, s.unit, pp.photographs()["S"][0].width)
    return Rung(lam=lam, s=s, rows=rows, wt=allwt, read=rd, sections=k, flat=where_flat(s) if wt else "")


def reach_of(s: pd.Solved) -> tuple[float, int]:
    """(the farthest any silk goes from the axis, D; silks going beyond Task 089's THROWN, 2 D)."""
    rad = np.linalg.norm(s.nodes, axis=-1).max(axis=1) / s.unit
    return float(rad.max()), int((rad > pd.THROWN).sum())


def steps_of(s: pd.Solved) -> str:
    """How far the silks go from a plane to the next (d_f): the steps across the braid, longer than d_f."""
    p3 = sw.p3_of(s.t, s.nodes)
    step = np.linalg.norm(np.diff(p3, axis=1), axis=2)
    i, k = np.unravel_index(np.argmax(step), step.shape)
    rad = np.linalg.norm(s.nodes, axis=-1) / s.unit
    big = step > 1.0
    return (f"面から次の面への一歩（面の間隔 {s.h:.3f} d_f）: 中央値 {np.median(step):.3f}、99% {np.percentile(step, 99):.2f}、最大 "
            f"{step.max():.2f} d_f（糸 {s.yarn_of[i]}、面 {k}、軸から {rad[i, k]:.2f} → {rad[i, k + 1]:.2f} D）。d_f より長い一歩 "
            f"{int(big.sum())}（{int(big.any(axis=1).sum())} 本の絹糸に）")


def crossing_lam(rungs: list[Rung], value, target: float) -> str:
    """The lambda where value(rung) meets target, straight between the neighbouring rungs."""
    pts = sorted((r.lam, value(r)) for r in rungs)
    hits = []
    for (l0, v0), (l1, v1) in zip(pts[:-1], pts[1:]):
        if (v0 - target) * (v1 - target) <= 0 and v0 != v1:
            hits.append(l0 + (target - v0) * (l1 - l0) / (v1 - v0))
    hits = sorted({round(h, 9) for h in hits}, reverse=True)
    if hits:
        exact = {l for l, v in pts if v == target}
        return " と ".join(f"{h:.2f} D" + ("（その段でちょうど）" if h in exact else "") for h in hits)
    near = min(pts, key=lambda p: abs(p[1] - target))
    return f"梯子の範囲（{pts[0][0]:g}〜{pts[-1][0]:g} D）では届かない（最も近いのは {near[0]:g} D の {near[1]:.3f}）"


# ---------------------------------------------------------------------------- pictures

def side_strip(s: pd.Solved, width_px: float) -> Image.Image:
    k = sections_for(s.lam, LADDER_LENGTH)
    x, nodes = pd.copied(s, k)
    ns = pd.drawn(x, nodes, s)
    w.check_colours(ns)
    img, _ = w.render(ns, width_px, height_widths=1.6)
    return img


def ladder_picture(rungs: list[Rung], width_px: float = 70.0) -> str:
    strips = [(f"λ = {r.lam:g} D", side_strip(r.s, width_px)) for r in rungs]
    font = ImageFont.truetype(FONT, 16) if os.path.exists(FONT) else ImageFont.load_default()
    label_w = 110
    out = Image.new("RGB", (label_w + max(im.width for _, im in strips), sum(im.height for _, im in strips) + 4 * len(strips)),
                    "white")
    draw = ImageDraw.Draw(out)
    y = 0
    for label, im in strips:
        out.paste(im, (label_w, y))
        draw.text((6, y + im.height // 2 - 9), label, fill="black", font=font)
        y += im.height + 4
    os.makedirs(PEEK, exist_ok=True)
    path = os.path.join(PEEK, f"ladder-{METHOD}.png")
    out.save(path)
    return path


def standing_of(s: pd.Solved) -> Image.Image:
    x, nodes = pd.copied(s, sections_for(s.lam, READ_LENGTH))
    ns = pd.drawn(x, nodes, s)
    w.check_colours(ns)
    return pd.standing(ns, pp.photographs()["S"][0].width)


# ---------------------------------------------------------------------------- mirror

def mirror(lam: float, threads: int) -> str:
    """The rung lam reflected (y to -y: 8Z), solved again as a repeat (psi to -psi), and kept."""
    log, f = ft._logger(f"tighten_8Z_lam{lam:g}.log")
    s = start() if lam == START else load(lam)
    yz = s.nodes.copy()
    yz[..., 0] *= -1.0
    clock = time.perf_counter()
    prob = pd.Periodic(s.t, yz, -s.psi, deadline=clock + MIRROR_LIMIT, threads=threads, copy=copy_planes(s.h))
    prob.mu = MU_RUNG
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} 8Z: the 8S rung {lam:g} D reflected (pid {os.getpid()})")
    def deepest(x: np.ndarray) -> float:
        at = two87.placed(prob, prob.positions(x), s.yarn_of, 1.0, lam * s.unit, s.unit)
        return max(at.same_deepest, at.other_deepest)
    log(f"  reflected, before the solve: overlap {deepest(prob.initial()):.1e} d_f")
    try:
        xs, rounds, history, pens = sw.grow(prob, prob.initial(), [1.0], log)
        ended = "solved"
    except (sv1.OutOfTime, br.Jammed) as e:
        xs = prob.last_x if prob.last_x is not None else prob.initial()
        rounds, pens = len(e.pens), list(e.pens) or [math.nan]
        ended = "jammed" if isinstance(e, br.Jammed) else "time"
    pens = list(pens[:-1]) + [deepest(xs)]
    out = prob.section(xs)
    passed = pd.twist(out, yz)
    os.makedirs(RUNS, exist_ok=True)
    np.savez(os.path.join(RUNS, f"tighten_8Z_lam{lam:g}.npz"), nodes=out, psi=prob.psi_of(xs), t=s.t, lam=lam,
             seconds=time.perf_counter() - clock, rounds=rounds, overlap=pens[-1], passed=passed[1], ended=ended,
             moved=float(np.linalg.norm(out - yz, axis=-1).max()))
    msg = (f"8Z {lam:g} D ({ended}): overlap {pens[-1]:.1e} d_f, psi {math.degrees(prob.psi_of(xs)):+.3f} deg, moved "
           f"{np.linalg.norm(out - yz, axis=-1).max():.1e} d_f from the reflection, silks through silks {passed[1]}, "
           f"{rounds} rounds, {time.perf_counter() - clock:.0f} s")
    log(f"  {msg}")
    f.close()
    return msg


def mirror_report(lam: float) -> list[str]:
    path = os.path.join(RUNS, f"tighten_8Z_lam{lam:g}.npz")
    if not os.path.exists(path):
        return [f"8Z（{lam:g} D）は解いていない"]
    with np.load(path) as f:
        g = {k: f[k] for k in f.files}
    s = replace(start(), lam=float(g["lam"]), psi=float(g["psi"]), t=g["t"], nodes=g["nodes"])
    rd = w.read_section(pd.drawn(*pd.copied(s, sections_for(lam, READ_LENGTH)), s), s.lam * s.unit, s.unit,
                        pp.photographs()["S"][0].width)
    za = pp.photographs()["Z-a"][0]
    ended = {"solved": "解けた", "time": f"{MIRROR_LIMIT // 60} 分で打ち切り（形はそこまで）", "jammed": "詰まった"}[str(g["ended"])]
    return [f"8Z（{lam:g} D の 8S を鏡に写して解き直したもの。{ended}）: めり込み {float(g['overlap']):.1e} d_f、ねじ {math.degrees(s.psi):+.3f}°、"
            f"鏡に写した形から動いた最大 {float(g['moved']):.1e} d_f、通り抜け {int(g['passed'])} 組、{float(g['seconds']):.0f} 秒",
            f"  帯 {rd.reading.band:+.1f}°、色の縦周期 ÷ 幅 {rd.ratio:.3f}（{rd.which}）、輪郭の幅 {rd.outline_d:.3f} D",
            f"  写真 Z の a: 帯 {za.band:+.1f}°、色の縦周期 ÷ 幅 {za.ratio:.3f}"]


# ---------------------------------------------------------------------------- the table

def report(pictures: bool, wt: bool) -> list[str]:
    r1 = w.load(METHOD, START)
    lams = [START] + solved_rungs()
    rungs = [measure(lam, wt=wt) for lam in lams]
    photo = pp.photographs()["S"][0]
    out = ["## 梯子（8S、N = 10、1 d_f、2 サイクルの繰り返し）", "",
           "| λ / D | Σℓ / (80λ) | ねじ（2 サイクル） | 1 サイクルに糸が回る角（8 本の平均、幅） | 束の W/T 中央値（幅） | 輪郭の幅 / D | "
           "帯 | 色の縦周期（サイクル） | 色の縦周期 ÷ 幅 | 軸から最も遠い絹糸 / D（2 D より外へ出る本数） | 最大めり込み | 時間 |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rungs:
        turns = np.concatenate([c.turns for c in r.rows])
        out.append(f"| {r.lam:g} | {np.mean([c.sigma for c in r.rows]):.4f} | {math.degrees(r.s.psi):+.2f}° | "
                   f"{turns.mean():+.1f}°（{turns.min():+.1f}〜{turns.max():+.1f}） | {np.median(r.wt):.2f}（{r.wt.min():.2f}〜{r.wt.max():.2f}） | "
                   f"{r.read.outline_d:.3f} | {r.read.reading.band:+.1f}° | {r.read.cycles:.2f} | {r.read.ratio:.3f} | "
                   f"{reach_of(r.s)[0]:.2f}（{reach_of(r.s)[1]} 本） | {max(c.overlap for c in r.rows):.1e} | {r.s.seconds:.0f} 秒 |")
    out.append(f"\n写真（p.8 の 7 S）: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}")
    out.append(f"色の縦周期 ÷ 幅が写真と合う λ: {crossing_lam(rungs, lambda r: r.read.ratio, photo.ratio)}")
    out.append(f"帯が写真と合う λ: {crossing_lam(rungs, lambda r: r.read.reading.band, photo.band)}")
    for r in rungs:
        out.append(f"- {r.lam:g} D: 読み {r.read.which}、写した区間 {r.sections}（{r.sections * pd.CYCLES} サイクル）。"
                   + pp.describe("二段目", r.read.reading))
        per = np.array([c.turns for c in r.rows])
        out.append("  糸の回る角（サイクル 0 / 1）: " + " / ".join(" ".join(f"{v:+.1f}" for v in row) for row in per) + "°")
        if r.flat:
            out.append("  " + r.flat)
        out.append("  " + steps_of(r.s))
    # the rungs' own lines: squeezed overlaps, solve, checks
    prev = start()
    for lam in lams[1:]:
        with np.load(rung_path(lam)) as f:
            g = {k: f[k] for k in f.files}
        s = load(lam)
        out.append(f"### {lam:g} D（{float(g['from_lam']):g} D から）: 縮めた時点 同じ糸 {int(g['squeezed_same_n'])} 組（最も深い "
                   f"{float(g['squeezed_same']):.3f} d_f）、別の糸 {int(g['squeezed_other_n'])} 組（{float(g['squeezed_other']):.3f} d_f）。"
                   f"隣の区間の面 {int(g['copy'])}。解き {int(g['rounds'])} 回・{float(g['seconds']):.0f} 秒、めり込み {float(g['overlap']):.1e} d_f、"
                   f"ねじ {math.degrees(float(g['psi_start'])):+.2f}° → {math.degrees(s.psi):+.2f}°")
        before = start() if float(g["from_lam"]) == START else load(float(g["from_lam"]))
        for name, ok, said in checks(s, before, r1):
            out.append(f"  {'OK' if ok else 'NG'}  {name}: {said}")
        prev = s
    for name in sorted(os.listdir(RUNS)) if os.path.isdir(RUNS) else []:
        if name.startswith(f"tighten_{METHOD}_lam") and "_stopped" in name:
            with np.load(os.path.join(RUNS, name)) as f:
                g = {k: f[k] for k in f.files}
            s0 = start()
            prob, p3 = problem_at(g["t"], g["nodes"], float(g["psi"]))
            at = two87.placed(prob, p3, s0.yarn_of, 1.0, float(g["lam"]) * s0.unit, s0.unit)
            rad = np.linalg.norm(g["nodes"], axis=-1).max(axis=1) / s0.unit
            far = np.argsort(-rad)[:2]
            out.append(f"止まった段 {float(g['lam']):g} D（{float(g['from_lam']):g} D から）: {str(g['kind'])}、"
                       f"{float(g['seconds']):.0f} 秒、縮めた時点 同じ糸 {float(g['squeezed_same']):.3f}・別の糸 "
                       f"{float(g['squeezed_other']):.3f} d_f。止まった形: {two87.said(at)}。軸から最も遠い 2 本 "
                       + "、".join(f"糸 {s0.yarn_of[i]} の {rad[i]:.2f} D" for i in far)
                       + f"。初めの形との通り抜け {pd.twist(g['nodes'], g['first'])[1]} 組")
    if pictures:
        out.append(f"梯子の絵: {ladder_picture(rungs)}")
        def score(r: Rung) -> float:
            return abs(r.read.ratio / photo.ratio - 1.0) + abs(r.read.reading.band / photo.band - 1.0)
        best = min(rungs, key=score)
        items = [(f"二段目 {best.lam:g} D（写真に最も近い段）", standing_of(best.s))]
        by_lam = sorted(rungs, key=lambda r: r.lam)
        for lo, hi in zip(by_lam[:-1], by_lam[1:]):
            if best in (lo, hi) and (lo.read.ratio - photo.ratio) * (hi.read.ratio - photo.ratio) < 0:
                other = hi if best is lo else lo
                items.append((f"二段目 {other.lam:g} D（周期で写真を挟む段）", standing_of(other.s)))
        if best.lam != START:
            items.append((f"二段目 {START:g} D（089）", standing_of(rungs[0].s)))
        out.append(f"写真に最も近い段（帯と周期の相対差の和）: {best.lam:g} D。比較図: {pd.compare_picture(items)}")
    for name in sorted(os.listdir(RUNS)) if os.path.isdir(RUNS) else []:
        if name.startswith("tighten_8Z_lam"):
            out += mirror_report(float(name[len("tighten_8Z_lam"):-4]))
    return out


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("run", "table", "mirror"))
    ap.add_argument("--lam", type=float, default=START)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--total", type=float, default=TOTAL / 60, help="minutes after which no rung is started")
    ap.add_argument("--ladder", default=",".join(f"{v:g}" for v in LADDER),
                    help="the rungs, from the top (a rung out of time is gone round by naming the half step first)")
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--no-wt", action="store_true")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "run":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), run(a.threads, tuple(float(v) for v in a.ladder.split(",")), a.total * 60),
              time.strftime("%H:%M:%S"))
    elif a.what == "mirror":
        print(time.strftime("%Y-%m-%d %H:%M:%S"), mirror(a.lam, a.threads), time.strftime("%H:%M:%S"))
    else:
        print("\n".join(report(not a.no_pictures, not a.no_wt)))


if __name__ == "__main__":
    main(sys.argv[1:])
