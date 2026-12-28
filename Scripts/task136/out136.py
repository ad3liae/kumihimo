"""Task 136: the taken solve of 丸唐組, held round in a tube, in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task136/export/ (which is committed), and Task 097's checks:
Task 135's `out.py` with this Task's solve.

    .build/task075/venv/bin/python Scripts/task136/out136.py            # export/marukara-16.json, .f32
    .build/task075/venv/bin/python Scripts/task136/out136.py check      # its parts at once (`check cords` one of them): 135's, and that no silk is beyond the tube

**The solve is one inside a round tube** (`tube136.py`). The tube is a condition of the solve and no part of the file: only `making.rule` says it, as 内記組's says its plates (Task 131).
"""
from __future__ import annotations

import math
import os
import subprocess
import sys

import numpy as np

import base136 as b6
import out as o

one, hd = b6.one, b6.hd
TAKEN = "silks_shaken1_loose_round_H5.4_lam1.775"      # .build/task136/runs/: the shortest: from the wide round ring, opened and back, shaken and solved again
HIGH = 5.4                                             # D: the tube
o.EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
o.TAKEN, o.LADDER = TAKEN, {}
# the side from which the colours lie most as on p.21's photograph b (`front136.py photos`: +0.79 of 1; every 7 deg about it, and every 45 deg all round)
o.FRONT = round(math.radians(172.0), 4)
o.RULE += (f"。絹糸は、紐の軸を中心にした摩擦の無い丸い筒（直径 {HIGH:g} D）の外へ出られない。{HIGH:g} D は、幅 ÷ 厚さが 1.10 以下になり、始め方の違う解が同じ形になる、いちばん太い筒（Task 136）")
_header = o.ex.header


def header(task, sh, g, path, way, ways, number, mirror):
    if float(g["high"]) != HIGH:
        raise RuntimeError(f"{path}: solved in a tube {float(g['high'])} D across")
    ways = ways or {way: one.ratio(sh)}
    return _header(task, sh, g, path, way, ways, number, mirror)


def write() -> None:
    o.ex.header = header
    sh, g = b6.load(TAKEN)
    o.write()
    p = os.path.join(o.EXPORT, o.ID + ".json")
    s = open(p, encoding="utf-8").read()
    if s.count('"task": 135') != 1:
        raise RuntimeError("the file does not say its task once")
    with open(p, "w", encoding="utf-8") as f:
        f.write(s.replace('"task": 135', '"task": 136'))


def tube() -> None:
    """No silk is beyond the tube, from the file alone."""
    s = o.of_file()[2]
    r = np.concatenate([np.hypot(np.asarray(p, float)[:, 1], np.asarray(p, float)[:, 2]) for p in s.lines])
    thick = float(s.head["silkDiameter"])
    far = 2.0 * float(r.max()) + thick
    print(f"筒: いちばん外の絹糸の外側まで {far:.5f} D（筒 {HIGH:g} D、{(far - HIGH) / thick:+.1e} d_f）、筒に触れている点 {(r > 0.5 * (HIGH - thick) - 1e-3 * thick).mean() * 100:.0f}%")


PARTS = {f.__name__: f for f in (o.cords, tube, o.places, o.word, o.spoilt, o.misnumbered, o.weight)}


def check() -> None:
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "check", nm], stdout=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS="1")) for nm in PARTS]
    for nm, run in zip(PARTS, runs):
        print(run.communicate()[0], end="")
        if run.returncode:
            raise RuntimeError(f"{nm}: did not finish")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] != ["check"]:
        write()
    elif sys.argv[2:]:
        PARTS[sys.argv[2]]()
    else:
        check()
