"""Task 130: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on the twelve like threads of 十二金剛組 S. Import this before anything of Task 123's.

As Task 129's: `hands` is this folder's here and everything goes to .build/task130/. Ten silks a yarn, every one pulled alike, no bending. `two.py` was written for eight yarns: where it
says 8, it is told 12 here. **The turn of the section is free**: say `--turn free` to every solve. A "dan" is the book's, **six threads carried** (八つ金剛's has four and its 2.67 D counts two of
them, 十六金剛's eight in 2.6 D).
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
import hands as hd  # noqa: E402   (this braid's: `one` takes the module of this name that is there already)

sys.path.insert(1, _EDO)
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
EDO_RUNS = one.RUNS
YATSUSE_RUNS = os.path.join(fa.REPO, ".build", "task124", "runs")
HOME = one.BUILD = os.path.join(fa.REPO, ".build", "task130")
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402


def by_path(name: str, *where: str):
    """Another task's module by its file (many share a name)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *where))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hd._by_path = lambda name, path: by_path(name, os.path.abspath(path))   # Task 125's modules ask the hands for it
bu, N = two.bu, two.N
MANY = np.full(hd.YARNS, N)             # (12,): silks in each yarn
YARN_OF = np.repeat(np.arange(hd.YARNS), N)
D = bu.outer(N)                         # d_f
two.BRAID, two.YARNS = "juni", YARN_OF
two.LIMIT, two.ALL = 3600.0, 4 * 3600.0
two.STARTS = bu.RUNS095 = os.path.join(one.BUILD, "starts")
two.range = lambda *a: builtins.range(*((hd.YARNS,) if a == (8,) else a))
two.start.__defaults__ = ("free",)     # `laid` asks for no turn
_use = one.use
one.use = lambda silks, turn: _use(len(YARN_OF) if silks == 8 * N else silks, turn)


def energy(sh: fr.Shape) -> float:
    """The sum of the lengths over the straight one."""
    return one.ratio(sh)
