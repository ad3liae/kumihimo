"""Task 125: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on this braid's hands. Import this before anything of Task 123's.

Task 123's modules ask for `hands`, `one` and `two` by those names: `hands` is this folder's here, and the solves, logs and starts go to .build/task125/. With KARA_ORDER=swap in the
environment everything is of the dan with figure 4 before figure 3, in .build/task125/swap/.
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
EDO_RUNS = one.RUNS                     # Task 123's and Task 124's own solves, to put beside
YATSUSE_RUNS = os.path.join(hd.fa.REPO, ".build", "task124", "runs")
HOME = os.path.join(hd.fa.REPO, ".build", "task125")
BOOK_RUNS, SWAP_RUNS = os.path.join(HOME, "runs"), os.path.join(HOME, "swap", "runs")
one.BUILD = HOME if hd.ORDER == "book" else os.path.join(HOME, hd.ORDER)
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402

two.BRAID = "kara"
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
