"""Task 135: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on the sixteen like threads of 丸唐組 or 平唐組 (TASK135=maru | hira in the environment). Import this before anything of
Task 123's. TASK135_START=full: laid wide at full size, not thin and grown.

As Task 129's (sixteen threads; `two.py` was written for eight: where it says 8, it is told 16 here) and Task 133's (two braids in one folder): `hands` is this folder's here and everything goes to
.build/task135/<maru|hira>/. Ten silks a yarn, every one pulled alike, no bending. The turn of the section is 0 unless `--turn free` is said.
"""
from __future__ import annotations

import builtins
import importlib.util
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EDO = os.path.join(_HERE, "..", "task123")
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402   (this Task's: `one` takes the module of this name that is there already)

sys.path.insert(1, _EDO)
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
EDO_RUNS = one.RUNS
YATSUSE_RUNS = os.path.join(fa.REPO, ".build", "task124", "runs")
HOME = os.path.join(fa.REPO, ".build", "task135")
START = os.environ.get("TASK135_START", "")                             # "full": laid wide at full size and drawn in by the pull alone (Task 131's), kept apart in <braid>-full
if START not in ("", "full"):
    raise ValueError(f"TASK135_START={START}: full, or nothing")
one.BUILD = os.path.join(HOME, hd.ORDER + ("-" + START if START else ""))
if START:
    hd.OUT, hd.IN, hd.FAR, one.THIN = 4.4, 3.1, 5.7, 1.0
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402


def by_path(name: str, *where: str):
    """Another task's module by its file (many share a name)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *where))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ORDER = hd.ORDER
hd._by_path = lambda name, path: by_path(name, os.path.abspath(path))   # Task 125's modules ask the hands for it
bu, N = two.bu, two.N
MANY = np.full(hd.YARNS, N)             # (16,): silks in each yarn
YARN_OF = np.repeat(np.arange(hd.YARNS), N)
D = bu.outer(N)                         # d_f
two.BRAID, two.YARNS = hd.ORDER, YARN_OF
two.LIMIT, two.ALL = 3600.0, 2.5 * 3600.0                               # the instructions: an hour a solve, five hours for the two braids
if START:
    two.TOP = 3.5                                                       # its silks are laid on the tubes of 3.5 D: from there down the two starts are different shapes (丸唐組)
two.STARTS = bu.RUNS095 = os.path.join(one.BUILD, "starts")
two.range = lambda *a: builtins.range(*((hd.YARNS,) if a == (8,) else a))
_use = one.use
one.use = lambda silks, turn: _use(len(YARN_OF) if silks == 8 * N else silks, turn)


def energy(sh: fr.Shape) -> float:
    """The sum of the lengths over the straight one."""
    return one.ratio(sh)
