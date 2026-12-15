"""Task 081: the self-check. One command; nothing heavy is solved (the rows are read from the cache).

    .build/task075/venv/bin/python Scripts/task081/check.py          # exit code 0 when everything holds

[0] The packings of 37 and 61 (packings.json, Packomania): the ratio is Packomania's, no two circles
    overlap, every circle is inside the container, every circle is held by a contact.
[1] Stage one does not depend on N: the procedure's first shape in units of the tube is Task 078's
    (N = 10) for N = 19, 37 and 61 at lambda = 2, 3, 4 D; the planes of stage two at s = d_f are Task 078's,
    and at s = 0.5 d_f twice as many.
[2] The objective is Task 078's: at the first shape of stage two (N = 19, lambda = 3 D, the silks at 0.9
    d_f) the value and the gradient agree with Task 078's _Problem.fun to rounding, and are the same to the
    last bit with 1, 2 and 4 threads.
[3] The time limit stops a solve and keeps what it had (OutOfTime with its partial state).
[4] Task 080's readings come out as Task 080 wrote them (N = 10, lambda = 2 D: the text's way -43.4 / -27.5
    deg, the photo's way +49.6 / +47.1 deg; the textbook photo's 紫 -57.2 deg), and the default orientation
    is the text's.
[5] Every row in the cache: the instructions' checks (Task 078's): the ends did not move, the largest
    overlap is at most 1e-3 d_f, the right yarn is outside at 16 / 16 crossings, no silk passed through
    another, and over the middle two cycles the vertical pair turned clockwise and the horizontal pair
    counter-clockwise about once (|turns| > 0.5).
"""
from __future__ import annotations

import math
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import measure as ms  # noqa: E402
import silks as sk  # noqa: E402
import solve as sv  # noqa: E402

br, st, hd, ph = sk.br, sk.st, sk.hd, ms.ph
FAILED: list[str] = []


def check(ok: bool, line: str) -> None:
    print(("" if ok else "FAILED ") + line, flush=True)
    if not ok:
        FAILED.append(line)


def packings() -> None:
    for n in (37, 61):
        p = sk.known_packing(n)
        c, moved = sk.packed_centres(n)
        d = np.linalg.norm(c[:, None] - c[None], axis=-1) + np.eye(n) * 9
        outside = float(np.linalg.norm(c, axis=1).max() + 0.5 - p.ratio / 2.0)
        groups = len(sk.b075._contact_groups(c))
        ok = (abs(p.ratio - p.known_ratio) <= 1e-5 * p.known_ratio and d.min() >= 1.0 - 1e-12 and outside <= 1e-9
              and groups == 1)
        check(ok, f"[0] N = {n}: D/d_f {p.ratio:.9f} (Packomania {p.known_ratio}), closest pair {d.min():.10f} d_f, "
                  f"furthest rim {outside:+.1e} d_f from the container, {groups} contact group(s), {moved} slid")


def stage_one() -> None:
    worst = 0.0
    for lam in (2.0, 3.0, 4.0):
        b10 = st.make_braid(10, st.UNTWISTED, lam)
        p10 = br.plan(b10, br.stations_of(b10, br.PER_HAND_YARNS))
        t10 = br.tube_of(b10)
        for n in (10, 19, 37, 61):
            b = sk.make_braid(n, lam)
            pl = br.plan(b, sk.yarn_stations(b))
            tube = br.tube_of(b)
            worst = max(worst, float(np.abs(pl.stations / tube - p10.stations / t10).max()),
                        float(np.abs(br.plan_centres(pl) / tube - br.plan_centres(p10) / t10).max()))
    check(worst < 1e-12, f"[1] stage one's first shape in units of the tube, N = 10, 19, 37, 61 against Task 078's N = 10, "
                         f"lambda = 2, 3, 4 D: largest difference {worst:.1e}")
    same = all(np.array_equal(sk.silk_stations(sk.make_braid(10, lam)), br.stations_of(st.make_braid(10, st.UNTWISTED, lam), br.PER_HAND))
               for lam in (2.0, 3.0, 4.0))
    double = all(len(sk.silk_stations(sk.make_braid(n, lam, 0.5))) - 1 == 2 * (len(sk.silk_stations(sk.make_braid(n, lam))) - 1)
                 for n in (10, 19, 37) for lam in (2.0, 3.0, 4.0))
    ks = {n: [len(sk.silk_stations(sk.make_braid(n, lam, s))) - 1 for s in (1.0, 0.5) for lam in (2.0, 3.0, 4.0)]
          for n in (10, 19, 37)}
    check(same and double, f"[1] stage two's planes: s = d_f the same as Task 078's for N = 10 ({same}); "
                           f"s = 0.5 d_f twice as many for N = 10, 19, 37 ({double}). K (s = 1 at 2, 3, 4 D; s = 0.5 at 2, 3, 4 D): {ks}")


def objective() -> None:
    b = sk.make_braid(19, 3.0)
    ys = sv.stage_one(b)
    prob, first, _, _ = sv.silk_problem(b, ys)
    old = br._Problem(prob.t, first)
    x = prob.initial()
    prob.dia = old.dia = 0.9
    v0, g0 = old.fun(x)
    out = []
    for th in (1, 2, 4):
        prob.threads = th
        prob._verlet = None
        out.append(prob.fun(x))
    dv = abs(out[0][0] - v0) / abs(v0)
    dg = float(np.abs(out[0][1] - g0).max() / np.abs(g0).max())
    bits = all(o[0] == out[0][0] and np.array_equal(o[1], out[0][1]) for o in out[1:])
    check(dv < 1e-12 and dg < 1e-12 and bits,
          f"[2] the objective at stage two's first shape (N = 19, lambda = 3 D, silks 0.9 d_f): against Task 078's "
          f"value {dv:.1e}, gradient {dg:.1e} (relative); 1, 2, 4 threads the same to the bit: {bits}")


def time_limit() -> None:
    """A row that is not in the table (N = 10, lambda = 3 D, s = 0.25 d_f) solved into a scratch cache with
    a limit of 0.5 s: it stops, is kept as out of time, and is read back as out of time."""
    import tempfile
    saved = sv.CACHE
    with tempfile.TemporaryDirectory() as scratch:
        sv.CACHE = scratch
        try:
            clock = time.perf_counter()
            try:
                sv.load(10, 3.0, 0.25, solve_missing=True, limit=0.5)
                check(False, "[3] the time limit did not stop the solve")
                return
            except sv.OutOfTime as e:
                p = e.partial
            kept = os.listdir(scratch)
            try:
                sv.load(10, 3.0, 0.25)
                again = None
            except sv.OutOfTime as e:
                again = e.partial
            check(p.seconds >= 0.5 and len(p.x) > 0 and kept and kept[0].endswith(".timeout.npz") and again is not None
                  and np.array_equal(again.x, p.x),
                  f"[3] a limit of 0.5 s stopped stage two after {p.seconds:.1f} s ({time.perf_counter() - clock:.1f} s with "
                  f"laying the silks), kept {kept} with {len(p.x)} free coordinates, read back as out of time")
        finally:
            sv.CACHE = saved


def readings() -> None:
    check(sk.make_braid(10, 2.0).method == st.MARU_YOTSU,
          "[4] the default orientation is the text's (Task 078's MARU_YOTSU: the vertical pair clockwise from above)")
    s = sv.load(10, 2.0)
    r = ms.read(s)
    want = dict(fuji_fine=-43.4, fuji_coarse=-27.5, photo_fine=49.6, photo_coarse=47.1)
    worst = max(abs(round(r[k], 1) - v) for k, v in want.items())
    check(worst < 0.051, f"[4] N = 10, lambda = 2 D read as Task 080 did: text {r['fuji_fine']:+.2f} / {r['fuji_coarse']:+.2f}, "
                         f"photo {r['photo_fine']:+.2f} / {r['photo_coarse']:+.2f} deg (Task 080: -43.4 / -27.5, +49.6 / +47.1)")
    tb = ms.textbook_reading().get("紫・中心の帯", ph.COARSE).mean
    tp = ms.textbook_period()
    check(abs(round(tb, 1) + 57.2) < 0.051 and 0.9 < tp.ratio < 1.1,
          f"[4] the textbook photo: 紫 in the centre strip {tb:+.2f} deg (Task 080: -57.2); one cycle {tp.period:.2f} px / "
          f"width {tp.width:.1f} px = {tp.ratio:.3f} (widths {', '.join(f'{w:.1f}' for w in tp.widths)} px)")


def rows() -> None:
    seen = 0
    for n, s_, lam in sv.ROWS:
        r = ms.row(n, s_, lam, pictures=False)
        if r.status != "solved":
            print(f"[5] N = {n}, s = {s_:g}, lambda = {lam:g} D: {r.status} ({r.message[:120]})")
            continue
        seen += 1
        bad = ms.checks_ok(r)
        check(not bad, f"[5] N = {n}, s = {s_:g}, lambda = {lam:g} D: ends moved {r.ends_moved:.1e} d_f, overlap {r.pen:.1e} d_f, "
                       f"crossings {r.crossings[0]} / {r.crossings[1]}, passed through {r.passed}, turns "
                       f"{' '.join(f'{t:+.3f}' for t in r.turns)}" + (f": {'; '.join(bad)}" if bad else ""))
    check(seen > 0, f"[5] {seen} rows solved and checked")


def main() -> None:
    np.seterr(all="ignore")
    clock = time.perf_counter()
    packings()
    stage_one()
    objective()
    time_limit()
    readings()
    rows()
    print(f"{'すべて通った' if not FAILED else f'{len(FAILED)} 件が落ちた'}（{time.perf_counter() - clock:.0f} 秒）")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
