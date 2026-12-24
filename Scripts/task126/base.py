"""Task 126: Task 123's solver (`Scripts/task123/one.py`, `two.py`) on the twelve threads of 江戸源氏組, four of them thick. Import this before anything of Task 123's.

As Tasks 124 and 125, `hands` is this folder's here and everything goes to .build/task126/. What is new is the two thicknesses and, for one more solve, two tensions:

- **The silks**: every one as thick as the other (d_f). A thin yarn has `THIN_N` of them, a thick one `THICK_N`: 4 and 18 (`GENJI_SILKS=4:18`, how the shape was looked for), 6 and 27 (`6:27`, what is
  kept): both 1 : 4.5, the recipe book's 30 and 135.
- **D, the unit of lambda, is the thick yarn's bundle** (the least circle round its silks, Packomania's: `bundles.outer`), as 平源氏組's is its thicker one's (Tasks 092, 096). The thin yarn's is less, by the
  packings' own diameters.
- **The tension**: `GENJI_PULL=1` every silk pulled with 1; `GENJI_PULL=book` the recipe book's 玉: 240 g on 135, 100 g on 30: the thin yarn's silks 1, the thick one's 0.533. A tube of stage one
  is pulled with its silks' together.
- **The textbook's cord**, to put its photo of the edge beside a solve of the same yarns (`flat.py`): `4:12`, three yarns to one, and `GENJI_PULL=100g`, the same 玉 on all twelve (p.74): the thick
  yarn's silks a third.

The solves of a pair of numbers and a tension lie in .build/task126/<numbers>-<pull>/runs/.
"""
from __future__ import annotations

import importlib.util
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EDO = os.path.join(_HERE, "..", "task123")
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402   (this braid's: `one` takes the module of this name that is there already)
import mixed as mx  # noqa: E402

sys.path.insert(1, _EDO)
import one  # noqa: E402

if one.hd is not hd:
    raise ImportError("Task 123's solver has not taken this braid's hands")
wd, so, fr, fa = one.wd, one.so, one.fr, one.fa
HOME = os.path.join(fa.REPO, ".build", "task126")
SILKS = os.environ.get("GENJI_SILKS", "4:18")
PULL = os.environ.get("GENJI_PULL", "1")
THIN_N, THICK_N = (int(v) for v in SILKS.split(":"))
BOOK_PULL = (240.0 / 135.0) / (100.0 / 30.0)                            # 0.533


def by_path(name: str, *where: str):
    """Another task's module by its file (many share a name)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *where))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hd._by_path = lambda name, path: by_path(name, os.path.abspath(path))   # Task 125's modules ask the hands for it
YATSUSE_RUNS = os.path.join(fa.REPO, ".build", "task124", "runs")        # and this folder's `base` for these two
EDO_RUNS = os.path.join(fa.REPO, ".build", "task123", "runs")


def folder(silks: str = SILKS, pull: str = PULL) -> str:
    return os.path.join(HOME, f"{silks.replace(':', '-')}-{pull}")


one.BUILD = folder()
one.RUNS = os.path.join(one.BUILD, "runs")
import two  # noqa: E402

bu = two.bu
MANY = np.array([THICK_N if y in hd.THICK else THIN_N for y in range(hd.YARNS)])       # (12,): silks in each yarn
YARN_OF = np.repeat(np.arange(hd.YARNS), MANY)
D = bu.outer(THICK_N)                                                   # d_f
THICKNESS = np.array([bu.outer(int(n)) for n in MANY]) / D              # (12,), D
two.BRAID, two.N, two.YARNS = "genji", THICK_N, YARN_OF
two.LIMIT, two.ALL = 3600.0, 4 * 3600.0
bu.counts = lambda co, n: MANY                                          # `bundles.lay`: as many as there are, not n in every yarn


def pulls(yarn_of: np.ndarray, pull: str = PULL) -> np.ndarray:
    """Every silk's tension."""
    w = {"1": 1.0, "book": BOOK_PULL, "100g": THIN_N / THICK_N}[pull]
    return np.where(np.isin(yarn_of, hd.THICK), w, 1.0)


class Held(mx.Mixed, one.Held):
    """Tubes of two sizes, the turn of the section no variable."""

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        one.Held.last = self


def use(silks: int, turn: str) -> None:
    """In `one.use`'s place: twelve lines are stage one's tubes, more are silks."""
    if silks == hd.YARNS:
        w = pulls(np.arange(hd.YARNS)) * MANY
        wd.use(w / w.max())
        mx.Mixed.share = THICKNESS
        fr.Free = fa.Fast = Held if turn == "zero" else mx.Mixed
    else:
        wd.use(pulls(YARN_OF))
        fr.Free = fa.Fast = one.Held if turn == "zero" else wd.Wide


def _used(silks: int, turn: str) -> None:
    use(hd.YARNS if silks == hd.YARNS else len(YARN_OF), turn)


one.use = _used


def energy(sh: fr.Shape) -> float:
    """The sum of w l over that of w L (all w 1: the sum of the lengths over the straight one)."""
    w = pulls(YARN_OF) if sh.silks == len(YARN_OF) else pulls(np.arange(hd.YARNS)) * MANY
    return float((w * sh.lengths()).sum() / (w.sum() * sh.L))


def start(turn: str = "zero") -> str:
    """In `two.start`'s place: stage one's cores (5 D, one dan) with each yarn's own number of silks round it, the section facing out from the braid's axis: only the cores and the bundles' turning are
    read from it."""
    name, sh, _ = one.best(two.TOP, turn)
    middle = np.concatenate([sh.chain(f)[:-1] for f in range(hd.YARNS)]).mean(axis=0) * np.array([0.0, 1.0, 1.0]) if sh.psi == 0.0 else np.zeros(3)
    share = np.linspace(0.0, 1.0, 601)
    back, chains = np.argsort(sh.src), []
    for y in range(hd.YARNS):
        three = np.concatenate([sh.image(sh.chain(int(back[y])), -1)[:-1], sh.chain(y)[:-1], sh.image(sh.chain(int(sh.src[y])), 1)]) - middle
        n0, n1 = sh.count[back[y]], sh.count[y]
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(three, axis=0), axis=1))])
        at = u[n0] + share * (u[n0 + n1] - u[n0])
        read = lambda v: np.stack([np.interp(v, u, three[:, k]) for k in range(3)], axis=1)  # noqa: E731,B023
        c, t = read(at), read(at + 0.1) - read(at - 0.1)
        t /= np.linalg.norm(t, axis=1)[:, None]
        out = c * np.array([0.0, 1.0, 1.0])
        out -= (out * t).sum(axis=1)[:, None] * t
        out /= np.linalg.norm(out, axis=1)[:, None]
        w = np.cross(t, out)
        chains += [(c + a * out + b * w) * D for a, b in bu.packed(int(MANY[y])) / D]
    begin = np.concatenate([[0], np.cumsum(MANY)])
    src = np.concatenate([begin[int(sh.src[y])] + np.arange(MANY[y]) for y in range(hd.YARNS)])
    s = fr.from_chains(chains, src, sh.psi, sh.L * D)
    gap = max(float(np.linalg.norm(c[-1] - e)) for c, e in zip(chains, s.ends()))
    os.makedirs(two.STARTS, exist_ok=True)
    nm = f"{two.BRAID}_{turn}_lam{two.TOP:g}"
    path = os.path.join(two.STARTS, nm + ".npz")
    fr.save(path + f".{os.getpid()}.npz", s, name=nm, lam=two.TOP, unit=D, yarn_of=YARN_OF, source=name)
    os.replace(path + f".{os.getpid()}.npz", path)                      # two ladders may begin together
    print(f"start: {s.silks} silks facing out round {name}, their ends {gap:.1e} d_f from where the next dan has them")
    return nm


two.start = start
two.STARTS = bu.RUNS095 = os.path.join(one.BUILD, "starts")
