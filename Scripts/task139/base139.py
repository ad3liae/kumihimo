"""Task 139: Task 137's solver of 十六金剛返し組 (half a round as the section, its end in the mirror), its files going to .build/task139/. Import this before anything of Task 137's."""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task137"))
_mine = sys.modules.pop("base", None)
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("base", os.path.join(_HERE, "..", "task137", "base.py"))
b137 = importlib.util.module_from_spec(_spec)
sys.modules["base"] = b137                                              # what Task 137's modules find under this name
_spec.loader.exec_module(b137)
one, two, fr, fa, so, wd, gl, hd = b137.one, b137.two, b137.fr, b137.fa, b137.so, b137.wd, b137.gl, b137.hd
REPO = fa.REPO
THEIRS = one.RUNS                                                       # Task 137's solves, only read
HOME = os.path.join(REPO, ".build", "task139")
SOLVES138 = os.path.join(REPO, ".build", "task138", "solves")
EVEN = os.path.join(SOLVES138, "16B19", "runs", "silks_tight_least_lam2.13.npz")          # the uniform cord the turns are held like: Task 138's B
LAM, DANS, TURN = 2.13, 6, -19.0                                        # D; dan each way; deg a dan of S
by_path = b137.by_path


def ours() -> None:
    """From here on solves are written to this task's folder."""
    b137.HOME = one.BUILD = HOME
    one.RUNS = os.path.join(HOME, "runs")
    os.makedirs(one.RUNS, exist_ok=True)
