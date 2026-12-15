"""Task 095: the plane solves this task starts from, as plain arrays (no braid module is loaded here).

Each: t (the planes' x, d_f), yz (F, n + 1, 2), psi, src (the silk each silk goes on as), yarn_of, and what the solve said.
The section is two cycles for 八つ金剛 (src: itself), one dan for the two 源氏 (src: Task 092's relabelling).
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BUILD = os.path.join(REPO, ".build")


@dataclass(frozen=True)
class Planes:
    name: str
    path: str
    lam: float                          # D
    unit: float                         # d_f a D
    t: np.ndarray
    yz: np.ndarray
    psi: float
    src: np.ndarray
    yarn_of: np.ndarray
    seconds: float
    overlap: float

    @property
    def per(self) -> int:
        return self.yz.shape[1] - 1


FILES = {
    "yatsu4": "task089/runs/periodic_8S_lam4_n10.npz",
    "yatsu3": "task091/runs/finer_8S_lam3_k128.npz",
    "yatsu3k64": "task090/runs/tighten_8S_lam3.npz",
    "yatsu2.75": "task091/runs/finer_8S_lam2.75_k128.npz",
    "yatsu2.75k64": "task090/runs/tighten_8S_lam2.75.npz",
    "maru2.4": "task094/runs/silks_lam2.4_from5.75_p48.npz",
    "hira2.5": "task092/runs/silks_lam2.5_from5.75_p48.npz",
}


def load(name: str) -> Planes:
    path = os.path.join(BUILD, FILES[name])
    with np.load(path) as f:
        g = {k: f[k] for k in f.files}
    yz, t = g["nodes"], g["t"] - g["t"][0]
    lam = float(g["lam"])
    cycles = 2 if name.startswith("yatsu") else 1
    if "yarn_of" in g:
        yarn_of = g["yarn_of"]
    else:
        yarn_of = np.repeat(np.arange(8), 10)
    src = g["src"] if "src" in g else np.arange(len(yz))
    return Planes(name=name, path=path, lam=lam, unit=float(t[-1]) / (cycles * lam), t=t, yz=yz, psi=float(g["psi"]), src=src,
                  yarn_of=yarn_of, seconds=float(g["seconds"]), overlap=float(g["overlap"]))
