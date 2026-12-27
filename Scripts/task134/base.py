"""Task 134: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on 変わり唐八つ組's hands. Import this before anything of Task 123's or 125's.

As Task 125's: `hands` is this folder's here, and the solves, logs and starts go to .build/task134/. With KARA_ORDER=swap in the environment everything is of the dan with figure 4 before
figure 3, in .build/task134/swap/. `KARA_RUNS`: 唐八つ組's own solves (Task 125), to put beside.
"""
from __future__ import annotations

import importlib.util
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402   (this braid's: `one` takes the module of this name that is there already)

sys.path.insert(1, os.path.join(_HERE, "..", "task123"))
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
EDO_RUNS = one.RUNS
YATSUSE_RUNS, KARA_RUNS = (os.path.join(fa.REPO, ".build", t, "runs") for t in ("task124", "task125"))
HOME = os.path.join(fa.REPO, ".build", "task134")
BOOK_RUNS, SWAP_RUNS = os.path.join(HOME, "runs"), os.path.join(HOME, "swap", "runs")
one.BUILD = HOME if hd.ORDER == "book" else os.path.join(HOME, hd.ORDER)
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402

two.BRAID = "kawari"
two.LIMIT, two.ALL = 3600.0, 3 * 3600.0                                 # the instructions: an hour a solve, three hours in all


def by_path(name: str, *where: str):
    """Another task's module by its file (many share a name)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *where))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
