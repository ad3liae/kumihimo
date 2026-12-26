"""Task 131: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on the sixteen like threads of 内記組. Import this before anything of Task 123's.

As Task 129's: `hands` is this folder's here and everything goes to .build/task131/. Ten silks a yarn, every one pulled alike, no bending. `two.py` was written for eight yarns: where it
says 8, it is told 16 here. **What is new is where a solve begins from**: a round ring or one pressed flat (`hands.SHAPES`). `use_shape` says which; the solves of each are kept apart, in
.build/task131/runs/<shape>/, and elsewhere a solve is named with its folder, `flat/silks_least_free_lam2.5`.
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
HOME = one.BUILD = os.path.join(fa.REPO, ".build", "task131")
ALL_RUNS = one.RUNS = os.path.join(HOME, "runs")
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
MANY = np.full(hd.YARNS, N)             # (16,): silks in each yarn
YARN_OF = np.repeat(np.arange(hd.YARNS), N)
D = bu.outer(N)                         # d_f
two.BRAID, two.YARNS = "naiki", YARN_OF
two.LIMIT, two.ALL = 3600.0, 4 * 3600.0
two.range = lambda *a: builtins.range(*((hd.YARNS,) if a == (8,) else a))
two.start.__defaults__ = ("zero",)     # the cores of a cord that does not turn: the braid is its own mirror, moved on half a dan
_use = one.use
one.use = lambda silks, turn: _use(len(YARN_OF) if silks == 8 * N else silks, turn)
_logger = one.logger


def shapes() -> list[str]:
    """The folders of solves there are."""
    return sorted(d for d in os.listdir(ALL_RUNS) if os.path.isdir(os.path.join(ALL_RUNS, d)))


def every(prefix: str = "silks_") -> list[tuple[str, fr.Shape, dict]]:
    """Every solve of every shape, named with its folder."""
    was, out = one.RUNS, []
    for s in shapes():
        one.RUNS = os.path.join(ALL_RUNS, s)
        out += [(f"{s}/{n}", sh, g) for n, sh, g in one.solves(prefix)]
    one.RUNS = was
    return out


def use_shape(shape: str) -> None:
    """Every solve of this process begins from this shape, and is kept in its folder. `<shape>-full`: laid wide at full size, not thin and grown."""
    hd.SHAPE = shape.split("-")[0]
    if shape.endswith("-full"):
        hd.full()
        one.THIN = 1.0
    one.RUNS = os.path.join(ALL_RUNS, shape)
    two.STARTS = bu.RUNS095 = os.path.join(HOME, "starts", shape)
    os.makedirs(one.RUNS, exist_ok=True)
    one.logger = lambda stem: _logger(f"{shape}_{stem}")


two.spent = lambda: sum(float(g.get("seconds", 0.0)) for _, _, g in every())     # the four hours are for all of them


def energy(sh: fr.Shape) -> float:
    """The sum of the lengths over the straight one."""
    return one.ratio(sh)
