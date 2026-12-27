"""Task 133: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on 鎖つなぎ組 or 八つ土筆組 (TASK133=kusari | tsukushi in the environment). Import this before anything of Task 123's.

As Task 129's and 130's: `hands` is this folder's here and everything goes to .build/task133/<kusari|tsukushi>/. Ten silks a yarn, every one pulled alike, no bending.
八つ土筆組 carries half as many threads again a dan, so its ladder begins at half as long a dan again.
"""
from __future__ import annotations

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
HOME = os.path.join(fa.REPO, ".build", "task133")
one.BUILD = os.path.join(HOME, hd.ORDER)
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
MANY = np.full(hd.YARNS, N)             # (8,): silks in each yarn
YARN_OF = np.repeat(np.arange(hd.YARNS), N)
D = bu.outer(N)                         # d_f
two.BRAID = hd.ORDER
two.TOP = {"kusari": 5.0, "tsukushi": 7.5}[hd.ORDER]
two.LIMIT, two.ALL = 3600.0, 2 * 3600.0                                 # the instructions: an hour a solve, four hours for the two braids
two.STARTS = bu.RUNS095 = os.path.join(one.BUILD, "starts")


def energy(sh: fr.Shape) -> float:
    """The sum of the lengths over the straight one."""
    return one.ratio(sh)
