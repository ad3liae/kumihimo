"""Task 136: Task 135's tools on 丸唐組, its solves kept in .build/task136/. Import this before anything of Task 135's (`base`, `peek`, `shapes`, `read_photos`, `columns`, `wound`).

A solve's NAME is read from .build/task136/runs/, or, as `maru/NAME` or `full/NAME`, from Task 135's two ways of beginning (`maru`: laid thin and grown, the flat shape; `maru-full`: laid
wide at full size, the three-lobed one).

This folder's files have 136 in their names: the older tasks' folders are on the path before it in a pool's workers, and have a `maru.py` and a `measure.py` of their own.
"""
from __future__ import annotations

import os
import sys

os.environ["TASK135"] = "maru"
if os.environ.get("TASK135_START"):
    raise ValueError("TASK135_START is for Task 135's own solves")
HERE = os.path.dirname(os.path.abspath(__file__))
_IN = os.path.join(HERE, "..", "task135")
sys.path.insert(0, _IN)
import base  # noqa: E402

sys.path.insert(0, _IN)                                # before the older tasks' folders again: `shapes`, `columns` and `peek` are 135's

one, two, fr, fa, hd, bu = base.one, base.two, base.fr, base.fa, base.hd, base.bu
BUILD = os.path.join(fa.REPO, ".build", "task136")
WAS = {"maru": os.path.join(base.HOME, "maru", "runs"), "full": os.path.join(base.HOME, "maru-full", "runs")}
one.BUILD, one.RUNS = BUILD, os.path.join(BUILD, "runs")
two.STARTS = bu.RUNS095 = os.path.join(BUILD, "starts")
os.makedirs(one.RUNS, exist_ok=True)


def path(name: str) -> str:
    """Where a solve is, without its .npz: whole, so that Task 135's own tools read it as a name."""
    where, _, rest = name.partition("/")
    return os.path.join(WAS[where], rest) if where in WAS else name if os.path.isabs(name) else os.path.join(one.RUNS, name)


def load(name: str):
    return fr.load(path(name) + ".npz")
