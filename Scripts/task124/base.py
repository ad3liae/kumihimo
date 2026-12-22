"""Task 124: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on this braid's hands. Import this before anything of Task 123's.

Task 123's modules ask for `hands`, `one` and `two` by those names: `hands` is this folder's here, and the solves, logs and starts go to .build/task124/.
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_EDO = os.path.join(_HERE, "..", "task123")
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402,F401   (this braid's: `one` takes the module of this name that is there already)

sys.path.insert(1, _EDO)
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
EDO_RUNS = one.RUNS                     # Task 123's own solves, to put beside
one.BUILD = os.path.join(hd.fa.REPO, ".build", "task124")
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402

two.BRAID = "yatsuse"
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
