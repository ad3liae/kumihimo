"""Task 095: the least distance between silks found another way than the solver's (no segments, no pairs of sections).

    .build/task075/venv/bin/python Scripts/task095/brute.py

Three sections of every silk as points 0.05 d_f apart; every pair of points of different silks nearer than NEAR by one KD
tree. Points are never nearer than the capsules' axes, and at most about 3e-4 d_f farther. The plane solves put on new
nodes (known to overlap by 0.04-0.05) are the check that it sees an overlap.
"""
from __future__ import annotations

import glob
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import free as fr  # noqa: E402
import shapes as sp  # noqa: E402

NEAR, STEP = 1.002, 0.05


def least(sh: fr.Shape) -> tuple[float, int]:
    """(the least distance between two silks, how many pairs of points are nearer than NEAR)"""
    q = sp.lines(sh, 3, STEP)
    silk = np.repeat(np.arange(len(q)), q.shape[1])
    x = q.reshape(-1, 3)
    ij = cKDTree(x).query_pairs(NEAR, output_type="ndarray")
    ij = ij[silk[ij[:, 0]] != silk[ij[:, 1]]]
    d = np.linalg.norm(x[ij[:, 0]] - x[ij[:, 1]], axis=1)
    return (float(d.min()) if len(d) else NEAR), len(d)


def main() -> None:
    print("| 形 | 絹糸どうしの最短（d_f） | 1.002 d_f より近い点の組 |\n|---|---|---|")
    for name in ("yatsu4", "yatsu3", "yatsu2.75", "maru2.4", "hira2.5"):
        pl = sp.so.load(name)
        print("| {} 面の解を 0.5 で引き直し（解く前） | {:.4f} | {} |".format(name, *least(fr.from_planes(pl.t, pl.yz, pl.psi, pl.src, 0.5))), flush=True)
    for path in sorted(glob.glob(os.path.join(sp.RUNS, "*.npz"))):
        print("| {} | {:.4f} | {} |".format(os.path.basename(path)[:-4], *least(fr.load(path)[0])), flush=True)


if __name__ == "__main__":
    main()
