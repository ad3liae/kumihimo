"""Task 097: the five braids solved again, all the same way (Task 095's free nodes, no bending, the repeat), each with its bundles laid both ways.

    .build/task075/venv/bin/python Scripts/task097/resolve.py laid                       # what each way of laying turns the bundles by; no solve
    .build/task075/venv/bin/python Scripts/task097/resolve.py solve yotsu|yotsuOut|yatsu|hira|maru|yatsuZ own|least [--threads 3] [--limit 3600]

The solver, the laying and the growing are Task 096's (`solve.py`, `bundles.py`, `fast.py`), as they are; here only

- where they write: .build/task097/ instead of .build/task096/ (the C kernel is 096's, already built there),
- three starts that Task 095 has no solve of (`starts.py`),
- how many silks the cores come from: 096 reads ten; 丸四つ組's come from 19.

`own`: the bundles turn as the start's do (096's `--no-least`); `least`: the least turn that closes (`--least`). The one with the shorter sum of lengths is kept (096's rule).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import starts as ss  # noqa: E402

fa, fr, BUILD = ss.fa, ss.fr, ss.BUILD
s096 = ss.by_path("solve096", "task096", "solve.py")
bu = s096.bu
RUNS = os.path.join(BUILD, "runs")


@dataclass(frozen=True)
class Braid:
    start: str                          # the run the cores come from
    lam: float                          # D
    n: int                              # silks in a yarn (平源氏: in its 縦 yarns; the 横 ones 7)


BRAIDS = {
    "yotsu": Braid("yotsu3in", 3.0, 19),            # the carried threads inside, as in the other four (the author, 2026-12-16)
    "yotsuOut": Braid("yotsu3", 3.0, 19),           # outside, as Task 081 solved it: only to be compared with `yotsu`
    "yatsu": Braid("yatsu2.75", 2.67, 10),
    "hira": Braid("hira2.5", 2.6, 10),
    "maru": Braid("maru2.4", 2.5, 10),
    "yatsuZ": Braid("yatsuZ3", 2.67, 10),           # only to check the mirror of `yatsu`
}
OURS = ("yotsu3in", "yotsu3", "yatsuZ3")           # `starts.py` makes them
WAYS = ("own", "least")


def _counts(co: bu.Cores, n: int) -> np.ndarray:
    """096's `counts` with the cores' own number of silks in place of ten."""
    had = np.bincount(co.yarn_of)
    return np.round(had * n / had.max()).astype(int)


def use(name: str) -> Braid:
    """Task 096's modules turned to this task's files for this braid."""
    b = BRAIDS[name]
    fa.BUILD, s096.RUNS, bu.counts = BUILD, RUNS, _counts
    bu.RUNS095 = ss.STARTS if b.start in OURS else os.path.join(fa.REPO, ".build", "task095", "runs")
    return b


def stem(name: str, way: str) -> str:
    """The name Task 096's `solve` saves under."""
    b = BRAIDS[name]
    lam = "" if abs(b.lam - 3.0) < 1e-9 and b.start.startswith("yotsu3") else f"lam{b.lam:g}_"
    return f"{b.start}_n{b.n}_{lam}" + ("least" if way == "least" else "own")


def laid() -> None:
    for name in BRAIDS:
        b = use(name)
        co = bu.cores(b.start, lam=b.lam)
        near, own = bu.apart(co)
        print(f"{name}: {b.start} at {b.lam:g} D, {len(co.src1)} yarns home after {co.per} sections, cores {near / co.unit:.2f} D apart at least")
        for way in WAYS:
            fm = bu.frames(co, way == "least")
            shrink = bu.shrink_for(co, fm)
            la = bu.lay(co, fm, b.n, shrink)
            thin = fr.twist(la.shape, bu.lay(co, fm, b.n, 0.05).shape)[1]
            two, one, left = bu.wound(la.shape, co.source, la.yarn_of)
            print(f"  {way}: turned by " + " ".join(f"{math.degrees(v):+.0f}" for v in fm.off) + f" deg on the way home; from {shrink:.2f} of full size; {la.shape.silks} silks; wound otherwise "
                  f"than laid thin {thin}, than the start {two} of two yarns, {one} of one yarn" + (f", {left} not cut" if left else ""), flush=True)


def solve(name: str, way: str, more: list[str]) -> None:
    b = use(name)
    argv = [b.start, str(b.n), "--least" if way == "least" else "--no-least"]
    if stem(name, way).find("lam") >= 0:
        argv += ["--lam", f"{b.lam:g}"]
    if way == "own":
        argv += ["--tag", "own"]
    s096.main(argv + more)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "laid":
        laid()
    else:
        solve(sys.argv[2], sys.argv[3], sys.argv[4:])
