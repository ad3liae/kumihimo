"""Task 137: Task 123's solver (`one.py`, `two.py`) on 十六金剛返し組, half a round as the section (`glide.py`). Import this before anything of Task 123's.

As Task 129's `base.py`, with this folder's hands; everything goes to .build/task137/. A solve is named by its book and how many dan each way (`textbook6`, `recipe8`).
"""
from __future__ import annotations

import builtins
import importlib.util
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402
import glide as gl  # noqa: E402

sys.path.insert(1, os.path.join(_HERE, "..", "task123"))
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
HOME = one.BUILD = os.path.join(fa.REPO, ".build", "task137")
JYU129 = os.path.join(fa.REPO, ".build", "task129", "runs")
one.RUNS = os.path.join(HOME, "runs")
one.Held, one.use = gl.Held, gl.use
fr.twist = so.twist = gl.twist
import two  # noqa: E402


def by_path(name: str, *where: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *where))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


bu, N = two.bu, two.N
YARN_OF = np.repeat(np.arange(hd.YARNS), N)
D = bu.outer(N)                         # d_f
two.YARNS = YARN_OF
two.range = lambda *a: builtins.range(*((hd.YARNS,) if a == (8,) else a))
fr.twist = so.twist = gl.twist


def parted(tag: str) -> tuple[str, int]:
    """'textbook6' -> ('textbook', 6)."""
    book = next(b for b in hd.BOOKS if tag.startswith(b))
    return book, int(tag[len(book):])


def excess(sh: fr.Shape) -> float:
    """The sum of the lengths over the straight one."""
    return one.ratio(sh)
