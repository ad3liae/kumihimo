"""Task 084: yatsu kongo with the disk's "over" read as inside the braid, stage one only (Python).

Tasks 078-083 read a yarn passing over another on the disk as passing **outside** it in the braid (further from
the axis): within a move the mover goes out while the others go in. Here that reading is a switch, `reading`:
"outside" (as before) or "inside" (the mover goes in, towards the axis, while the others make room outside it).
Everything else is Task 083's: the procedure, the frame psi, the right end free to turn (phi solved with the
nodes), the ends' ring, the ladder from 16 D, the shortest sum of lengths. Only stage one (the yarns as tubes,
in units of the yarn's diameter D, so independent of N) is solved.

    .build/task075/venv/bin/python Scripts/task084/overin.py psi --reading inside --jobs 3 --threads 2
    .build/task075/venv/bin/python Scripts/task084/overin.py psi --reading outside --psis 45 --threads 2
    .build/task075/venv/bin/python Scripts/task084/overin.py maru --reading inside
    .build/task075/venv/bin/python Scripts/task084/overin.py list --list inside:8S:45,outside:maru:0 --jobs 3

**The first shape within a move** keeps Task 078's easing and its in-and-out bump sin(pi u), and moves only the
distances from the axis (the angles, so who passes whom, where and at what level, are the same in both readings):

  outside: the mover r0 -> R_in + D(1 + m), the others r0 -> R_in      (Task 082's kongo.plan, Task 078's plan)
  inside:  the mover(s) r0 -> R_m, the others r0 -> R_s = max(R_in, R_m + D(1 + m))

with m the margin, R_in the least radius at which the others clear each other (Task 078's and 082's), and R_m
the least radius at which the movers clear each other all through the move, at least D(1 + m) / 2 (one mover,
as in kongo: it goes in to half a yarn's width, with room, from the axis). The "outside" shape is built by the
same code and is checked to equal Task 083's bit for bit (`check_overin.py`).

**Loading**: Task 083's `freeturn` is loaded by path under that name (it loads Task 082's and 081's modules
by path in its turn: the mix-up of Task 082, which picked up Task 081's solve.py by the import order, cannot
happen). This folder's modules have names of their own (`overin`, `check_overin`, `table_overin`).
Task 083's `stage_one` looks up `plan_of` and `CACHE` in its module when it runs; `use(reading)` points them
at this task's (the reading's first shape, `.build/task084/cache/<reading>/`) for the process.

Units: d_f = 1. Axes as Task 078's: x along the braid from 地 (-L/2) to 天 (+L/2), an angle about x
counter-clockwise seen from above (from +x) positive.
"""
from __future__ import annotations

import argparse
import dataclasses
import importlib.util
import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.abspath(os.path.join(_HERE, ".."))


def _load(name: str, path: str):
    """The module `name` from `path`, registered under that name; refuses one already loaded from elsewhere."""
    path = os.path.abspath(path)
    if name in sys.modules:
        have = os.path.abspath(getattr(sys.modules[name], "__file__", "") or "")
        if have != path:
            raise ImportError(f"module {name!r} is already {have}, not {path}")
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ft = _load("freeturn", os.path.join(_SCRIPTS, "task083", "freeturn.py"))
kg, sv1, sv2, br, st, sk = ft.kg, ft.sv1, ft.sv2, ft.br, ft.st, ft.sk

READINGS = ("outside", "inside")
TIME_LIMIT = 15 * 60                 # seconds: one solve (a whole ladder), the instructions
PSIS_DEG = ft.PSIS_DEG               # 0, 45, 90, 135, 157.5 (Task 083's)
LAM = 4.0                            # D, kongo (the instructions, 1. 2.)
MARU_LAM = 3.0                       # D, maru-yotsu (the instructions, 1. 5.)
N = 10                               # stage one is in units of D: N only names the braid (Task 083's choice)
BUILD = os.path.join(ft.REPO, ".build", "task084")
_CACHE_083, _LOGS_083, _PLAN_OF_083 = ft.CACHE, ft.LOGS, ft.plan_of


# ------------------------------------------------------------------- the first shape

def _moves_kongo(braid: st.Braid, margin: float) -> list[tuple[list[int], float, float]]:
    """Every move's (movers, R_in, R_m) for kongo: one mover, R_in as Task 082's kongo.plan."""
    m = braid.method
    dy = max(y.diameter for y in braid.yarns)
    out = []
    for rm in kg.ring_moves(m, braid.cycles):
        stayers = [i for i in range(m.yarns) if i != rm.disk.mover]
        hin = max(kg.ring_radius(dy * (1.0 + margin), rm.start[stayers]),
                  kg.ring_radius(dy * (1.0 + margin), (rm.start + rm.change)[stayers]),
                  dy * (1.0 + margin) / 2.0)
        out.append(([rm.disk.mover], hin, dy * (1.0 + margin) / 2.0))
    return out


def _moves_maru(braid: st.Braid, margin: float, samples: int = 129) -> list[tuple[list[int], float, float]]:
    """Every hand's (movers, R_in, R_m) for Task 078's methods: R_in as Task 078's plan (the stayers' slots),
    R_m the least radius at which the movers clear each other at every point of the hand."""
    m = braid.method
    dy = max(y.diameter for y in braid.yarns)
    k = m.yarns
    slot = list(range(k))
    angle = [m.slots[i] for i in range(k)]
    u = np.linspace(0.0, 1.0, samples)
    out = []
    for j in range(len(m.hands) * braid.cycles):
        moves = {mv.start: mv for mv in m.hands[j % len(m.hands)]}
        movers = [i for i in range(k) if slot[i] in moves]
        stayers = [i for i in range(k) if slot[i] not in moves]
        hin = max(br.ring_radius(dy * (1.0 + margin), [m.slots[slot[i]] for i in stayers]),
                  dy * (1.0 + margin) / 2.0) if stayers else 0.0
        paths = np.array([angle[i] + m.sweep(moves[slot[i]]) * br.ease(u) for i in movers])
        r_m = max([dy * (1.0 + margin) / 2.0]
                  + [br.ring_radius(dy * (1.0 + margin), paths[:, q]) for q in range(samples)])
        out.append((movers, hin, r_m))
        for i in movers:
            mv = moves[slot[i]]
            angle[i] += m.sweep(mv)
            slot[i] = mv.end
    return out


def read_plan(pl: br.Plan, braid: st.Braid, moves: list[tuple[list[int], float, float]], margin: float,
              reading: str) -> br.Plan:
    """The plan pl (its angles and crossings kept) with every yarn's distance from the axis set by the reading."""
    if reading not in READINGS:
        raise ValueError(f"reading {reading!r} is not one of {READINGS}")
    t = pl.stations
    k = braid.method.yarns
    dy = max(y.diameter for y in braid.yarns)
    hands = len(moves)
    h_len = braid.length / hands
    r0 = pl.r0
    rho = np.zeros((k, len(t)))
    r_in = r_out = r0
    for j, (movers, hin, r_m) in enumerate(moves):
        if reading == "outside":
            to_mover, to_other = hin + dy * (1.0 + margin), hin
            lo, hi = to_other, to_mover
        else:
            to_mover = r_m
            to_other = max(hin, r_m + dy * (1.0 + margin))
            lo, hi = to_mover, to_other
        r_in, r_out = (lo, hi) if j == 0 else (max(r_in, lo), max(r_out, hi))
        x0 = -braid.length / 2.0 + j * h_len
        last = j == hands - 1
        sel = (t >= x0 - 1e-9) & ((t <= x0 + h_len + 1e-9) if last else (t < x0 + h_len - 1e-9))
        u = np.clip((t[sel] - x0) / h_len, 0.0, 1.0)
        bump = np.sin(math.pi * u)
        for i in range(k):
            if i in movers:
                rho[i, sel] = r0 + (to_mover - r0) * bump
            else:
                rho[i, sel] = r0 - (r0 - to_other) * bump
    return dataclasses.replace(pl, rho=rho, r_in=r_in, r_out=r_out)


def plan_for(reading: str):
    """Task 083's `plan_of` with the reading's distances from the axis."""
    def plan_of(braid: st.Braid, psi: float, stations: np.ndarray | None = None,
                margin: float | None = None) -> br.Plan:
        if ft.is_kongo(braid):
            mg = kg.MARGIN if margin is None else margin
            return read_plan(ft.frame_plan(braid, psi, stations, mg), braid, _moves_kongo(braid, mg), mg, reading)
        mg = br.MARGIN if margin is None else margin
        return read_plan(ft.maru_plan(braid, stations, mg), braid, _moves_maru(braid, mg), mg, reading)
    return plan_of


def use(reading: str) -> None:
    """Point Task 083's stage one at this reading's first shape and at this task's cache, for this process."""
    if reading not in READINGS:
        raise ValueError(f"reading {reading!r} is not one of {READINGS}")
    ft.plan_of = plan_for(reading)
    ft.CACHE = os.path.join(BUILD, "cache", reading)
    ft.LOGS = os.path.join(BUILD, "logs", reading)


def make(method: str, lam: float) -> st.Braid:
    return ft.make(N, lam, method)


def load(reading: str, method: str, psi_deg: float = 0.0, lam: float | None = None) -> tuple[br.YarnStage, float]:
    """A solved stage one: (the stage, phi). FileNotFoundError if not solved. method "maru-ladder": maru-yotsu
    down the ladder from 16 D."""
    use(reading)
    if method == "maru-ladder":
        return maru_ladder(reading, MARU_LAM if lam is None else lam, solve_missing=False)
    lam = (LAM if method != "maru" else MARU_LAM) if lam is None else lam
    braid = make(method, lam)
    return ft.stage_one(braid, math.radians(psi_deg), solve_missing=False,
                        ladder_from=16.0 if method != "maru" else None)


# ------------------------------------------------------------------- crossings, read either way

def crossing_orders(t: np.ndarray, psi: np.ndarray, rho: np.ndarray, plan: br.Plan, reading: str) -> tuple[int, int]:
    """Task 082's `check.crossing_orders` with the reading: for every pair the procedure crosses, the solved
    crossings (zeros of psi_A - psi_B - 2 pi L) in order along x, and at each the yarn that is over: the one
    further from the axis (outside) or nearer it (inside), against the procedure's. (pairs that agree, pairs)."""
    pairs: dict[tuple[int, int], list] = {}
    for c in plan.crossings:
        a, b = sorted((c.over, c.under))
        level = c.level if c.over == a else -c.level
        pairs.setdefault((a, b), []).append((c.x, c.over, level))
    ok = 0
    for (a, b), planned in pairs.items():
        levels = {lv for _, _, lv in planned}
        if len(levels) != 1:
            continue
        g = psi[a] - psi[b] - 2.0 * math.pi * levels.pop()
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) < 0)[0]
        xs = t[j] + (t[j + 1] - t[j]) * g[j] / (g[j] - g[j + 1])
        further = [np.interp(x, t, rho[a]) > np.interp(x, t, rho[b]) for x in xs]
        solved = [(a if f else b) if reading == "outside" else (b if f else a) for f in further]
        ok += solved == [o for _, o, _ in sorted(planned)]
    return ok, len(pairs)


def crossing_checks(t: np.ndarray, psi: np.ndarray, rho: np.ndarray, plan: br.Plan, reading: str) -> tuple[int, int]:
    """Task 078's `crossing_checks` with the reading: for every crossing the procedure makes, the solved one
    nearest its planned place (psi_over - psi_under = 2 pi level), and whether the yarn that passed over is the
    further from the axis (outside) or the nearer (inside) there. Task 078's methods cross a pair at different
    levels, which `crossing_orders` leaves out, so maru-yotsu is read this way. (crossings that agree, crossings)."""
    ok = 0
    for c in plan.crossings:
        g = psi[c.over] - psi[c.under] - 2.0 * math.pi * c.level
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) <= 0)[0]
        if not len(j):
            continue
        xs = t[j] + (t[j + 1] - t[j]) * g[j] / np.where(g[j] == g[j + 1], 1.0, g[j] - g[j + 1])
        x = float(xs[np.argmin(np.abs(xs - c.x))])
        further = np.interp(x, t, rho[c.over]) > np.interp(x, t, rho[c.under])
        ok += further if reading == "outside" else not further
    return ok, len(plan.crossings)


def meetings(t: np.ndarray, psi: np.ndarray, rho: np.ndarray, plan: br.Plan) -> list[tuple[int, ...]]:
    """For every crossing the procedure makes, **every** place along x where its two yarns meet seen along the axis
    (psi_over - psi_under = 2 pi level), in order, and which was further from the axis there (+1 the yarn that
    passed over, -1 the other)."""
    out = []
    for c in plan.crossings:
        g = psi[c.over] - psi[c.under] - 2.0 * math.pi * c.level
        # A meeting exactly on a node plane (the first shape of maru-yotsu has them) is one meeting, not the two
        # that `sign * sign <= 0` finds on its either side: an exact zero counts as just above.
        g = np.where(g == 0.0, np.finfo(float).tiny, g)
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) < 0)[0]
        xs = t[j] + (t[j + 1] - t[j]) * g[j] / (g[j] - g[j + 1])
        out.append(tuple(int(np.sign(np.interp(x, t, rho[c.over]) - np.interp(x, t, rho[c.under]))) for x in xs))
    return out


def meeting_orders(t: np.ndarray, psi: np.ndarray, rho: np.ndarray, plan: br.Plan) -> tuple[int, int, int, int]:
    """The solve's meetings against its own first shape's (the plan, which carries the reading): (crossings whose
    whole sequence of meetings and their orders is the first shape's, crossings, meetings solved, meetings planned).

    **Why this and not `crossing_checks` for kongo**: `crossing_checks` takes, for each crossing, the solved meeting
    nearest the planned place. On kongo the same two yarns meet again at the same level 0.4-0.9 D away (the next
    hand) in the other order, and when the solve moves a meeting by half a D the nearest is the other one: Task 083's
    solve (psi = 45, 4 D) reads 60 / 64 that way although all its 512 meetings come in the plan's order."""
    planned = meetings(plan.stations, plan.psi, plan.rho, plan)
    solved = meetings(t, psi, rho, plan)
    same = sum(a == b for a, b in zip(planned, solved))
    return same, len(planned), sum(map(len, solved)), sum(map(len, planned))


def yarn_crossings(ys: br.YarnStage, plan: br.Plan, reading: str) -> tuple[tuple[int, int], tuple[int, int]]:
    """Stage one's tubes read both ways (angles unwound to the plan's at the left end):
    (crossing_orders, pairs; crossing_checks, crossings)."""
    c = ys.solved
    psi = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    psi += 2.0 * math.pi * np.round((plan.psi[:, :1] - psi[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(c, axis=-1)
    return (crossing_orders(ys.stations, psi, rho, plan, reading),
            crossing_checks(ys.stations, psi, rho, plan, reading))


# ------------------------------------------------------------------- maru-yotsu down a ladder

def maru_ladder_path(reading: str, lam: float, top: float) -> str:
    b = make("maru", lam)
    ka = len(ft.yarn_stations(b)) - 1
    return os.path.join(BUILD, "cache", reading, f"maru-yotsu_text_from{top:g}_free_lam{lam:g}_c{b.cycles}_ka{ka}.yarns.npz")


def maru_ladder(reading: str, lam: float = MARU_LAM, top: float = 16.0, log=None, deadline: float = math.inf,
                threads: int = 1, solve_missing: bool = True) -> tuple[br.YarnStage, float]:
    """Maru-yotsu's stage one down Task 082's ladder (as kongo's; Task 083 solved it at lambda directly): the
    first shape at `top` (margin START_MARGIN), then every rung from the last's solve with x shrunk, phi free.
    Every rung kept. (the stage, phi)."""
    use(reading)
    rungs = ft.LADDER[ft.LADDER.index(top):ft.LADDER.index(lam) + 1]
    if os.path.exists(maru_ladder_path(reading, lam, top)):
        return ft._assemble_one(make("maru", lam), 0.0, maru_ladder_path(reading, lam, top))
    if not solve_missing:
        raise FileNotFoundError(f"not solved yet: {maru_ladder_path(reading, lam, top)}")
    os.makedirs(os.path.dirname(maru_ladder_path(reading, lam, top)), exist_ok=True)
    prev, spent = None, 0.0
    for q in rungs:
        p = maru_ladder_path(reading, q, top)
        rb = make("maru", q)
        if os.path.exists(p):
            with np.load(p) as f:
                prev, spent = (f["solved_D"].copy(), float(f["phi"]), q), float(f["a_seconds"])
            continue
        tube = ft.tube_of(rb)
        t = ft.yarn_stations(rb)
        if prev is None:
            first, phi0, how = br.plan_centres(ft.plan_of(rb, 0.0, t, ft.START_MARGIN)), 0.0, \
                f"the first shape (margin {ft.START_MARGIN:g})"
        else:
            first, phi0, how = prev[0] * rb.unit, prev[1], f"lambda = {prev[2]:g} D's solve, x shrunk"
        prob = ft.FreeTurn(t / tube, first / tube, deadline, threads)
        if log is not None:
            log(f"  stage one, lambda = {q:g} D: {len(t) - 1} planes, tubes of {tube / rb.unit:.3f} D, from {how}, "
                f"phi {math.degrees(phi0):.2f} deg")
        clock = time.perf_counter()
        x, rounds, iters, history, pens = prob.solve(prob.initial(), log=log, max_rounds=br.YARN_ROUNDS)
        spent += time.perf_counter() - clock
        phi = phi0 + prob.turn_of(x)
        solved = prob.positions(x)[:, :, 1:] * tube
        done = dict(rounds=rounds, iterations=iters, evaluations=prob.evaluations, seconds=spent,
                    history=history, penetrations=pens)
        keep = {"solved_D": solved / rb.unit, "phi": phi, "phi_start": phi0, "psi": 0.0}
        for k in br._COUNTS:
            v = done[k]
            keep["a_" + k] = np.array(v) if k in ("history", "penetrations") else v
        np.savez(p, **keep)
        prev = (solved / rb.unit, phi, q)
        if log is not None:
            log(f"    rung lambda = {q:g} D: overlap {pens[-1]:.1e} of the tube, sum {history[-1]:.3f} tubes, "
                f"phi {math.degrees(phi0):.2f} -> {math.degrees(phi):.2f} deg, "
                f"{time.perf_counter() - clock:.0f} s (the ladder so far {spent:.0f} s)")
    return ft._assemble_one(make("maru", lam), 0.0, maru_ladder_path(reading, lam, top))


# ------------------------------------------------------------------- solving

def _job(job: tuple) -> str:
    """Stage one for (reading, method, lambda, psi deg, threads), within TIME_LIMIT."""
    reading, method, lam, psi_deg, threads = job
    use(reading)
    ladder = method == "maru-ladder"
    method = "maru" if ladder else method
    braid = make(method, lam)
    psi = math.radians(psi_deg)
    top = 16.0 if (method != "maru" or ladder) else None
    name = os.path.basename(maru_ladder_path(reading, lam, top) if ladder else
                            ft.yarns_path(braid, psi, lam, top or lam)).replace(".yarns.npz", ".log")
    log, f = ft._logger(name)
    clock = time.perf_counter()
    log(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {method} stage one, over = {reading}, psi = {psi_deg:g} deg, "
        f"lambda = {lam:g} D (pid {os.getpid()}, {threads} threads, limit {TIME_LIMIT} s)")
    try:
        if ladder:
            ys, phi = maru_ladder(reading, lam, top, log, deadline=clock + TIME_LIMIT, threads=threads)
        else:
            ys, phi = ft.stage_one(braid, psi, log, deadline=clock + TIME_LIMIT, threads=threads, ladder_from=top)
        tube = ys.tube
        msg = (f"done: sum {ys.report.total_length / tube:.3f} tubes ({ys.report.total_length / braid.unit:.3f} D), "
               f"overlap {ys.report.max_penetration / tube:.1e} of the tube, phi {math.degrees(phi):.2f} deg, "
               f"{ys.report.seconds:.0f} s")
    except sv1.OutOfTime:
        msg = f"OutOfTime: 時間切れ（{TIME_LIMIT} 秒）"
    except br.Jammed as e:
        msg = f"Jammed: {e}"
    log(f"  {msg} ({time.perf_counter() - clock:.0f} s in this process)")
    f.close()
    return f"{method} over = {reading}, psi = {psi_deg:g} deg, lambda = {lam:g} D: {msg}"


def control(threads: int = 1, log=print) -> bool:
    """The control (the instructions, 1. 3.): Task 083's psi = 45 deg stage one read "outside" with this task's
    code, as Task 083 ran it (1 thread). The whole ladder does not fit the time limit (Task 083's took 32 min), so:
    (a) the top rung (16 D) from the first shape, into cache/control/, against Task 083's, bit for bit;
    (b) Task 083's rungs 16 ... 4.75 D copied into cache/outside/, the last rung (4 D) solved from its 4.75 D,
        against Task 083's 4 D, bit for bit. True if both agree."""
    import shutil
    psi = math.radians(45.0)
    ok = True
    use("outside")
    ft.CACHE = os.path.join(BUILD, "cache", "control")
    b16 = make("8S", 16.0)
    clock = time.perf_counter()
    ys, phi = ft.stage_one(b16, psi, log=lambda line: log("  [16 D] " + line), deadline=clock + TIME_LIMIT,
                           threads=threads, ladder_from=16.0)
    mine, theirs = ft.yarns_path(b16, psi, 16.0, 16.0), os.path.join(_CACHE_083, os.path.basename(ft.yarns_path(b16, psi, 16.0, 16.0)))
    for name, (a, b) in (("16 D", (mine, theirs)),):
        with np.load(a) as f, np.load(b) as g:
            d, dp = float(np.abs(f["solved_D"] - g["solved_D"]).max()), abs(float(f["phi"]) - float(g["phi"]))
        ok &= d == 0.0 and dp == 0.0
        log(f"control {name}: nodes differ by {d:.1e} D at most, phi by {math.degrees(dp):.1e} deg")
    use("outside")
    b4 = make("8S", LAM)
    for q in ft.LADDER[:ft.LADDER.index(LAM)]:
        src = os.path.join(_CACHE_083, os.path.basename(ft.yarns_path(make("8S", q), psi, q, 16.0)))
        dst = ft.yarns_path(make("8S", q), psi, q, 16.0)
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    clock = time.perf_counter()
    ys, phi = ft.stage_one(b4, psi, log=lambda line: log("  [4 D] " + line), deadline=clock + TIME_LIMIT,
                           threads=threads, ladder_from=16.0)
    mine, theirs = ft.yarns_path(b4, psi, LAM, 16.0), os.path.join(_CACHE_083, os.path.basename(ft.yarns_path(b4, psi, LAM, 16.0)))
    with np.load(mine) as f, np.load(theirs) as g:
        d, dp = float(np.abs(f["solved_D"] - g["solved_D"]).max()), abs(float(f["phi"]) - float(g["phi"]))
    ok &= d == 0.0 and dp == 0.0
    log(f"control 4 D: nodes differ by {d:.1e} D at most, phi by {math.degrees(dp):.1e} deg")
    return ok


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("psi", "maru", "list", "control"))
    ap.add_argument("--reading", default=None, choices=READINGS)
    ap.add_argument("--list", default="", help="reading:method:psi,... (method 8S or maru), solved in this order")
    ap.add_argument("--lam", type=float, default=None)
    ap.add_argument("--psis", default=",".join(f"{p:g}" for p in PSIS_DEG))
    ap.add_argument("--jobs", type=int, default=1, help="solves at once (processes; at most 3)")
    ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args(argv)
    if a.jobs > 3:
        raise SystemExit("at most 3 solves at once (the instructions)")
    if a.what == "control":
        print("control: agrees with Task 083" if control(a.threads) else "control: DIFFERS from Task 083", flush=True)
        return
    if a.what == "list":
        jobs = []
        for q in a.list.split(","):
            # reading:method:psi[:lambda]; method 8S, maru (at lambda directly, as 083) or maru-ladder.
            # A kongo lambda above LAM stops the ladder there (16: the top rung only).
            reading, method, p, *lam = q.split(":")
            lam = float(lam[0]) if lam else (a.lam or (LAM if method == "8S" else MARU_LAM))
            jobs.append((reading, method, lam, float(p), a.threads))
    elif a.reading is None:
        raise SystemExit("--reading is needed")
    elif a.what == "psi":
        jobs = [(a.reading, "8S", a.lam or LAM, float(p), a.threads) for p in a.psis.split(",")]
    else:
        jobs = [(a.reading, "maru", a.lam or MARU_LAM, 0.0, a.threads)]
    ft.run(_job, jobs, a.jobs)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
