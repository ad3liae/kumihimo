"""Task 081: the round end of a bundle of N = 37 and 61 silks, from Packomania.

    .build/task075/venv/bin/python Scripts/task081/packings.py cci37.txt cci61.txt   # writes packings.json

Task 075's table (Scripts/task075/packings.json) stops at N = 30. For N = 37 and 61 the best
known packings of equal circles in a circle are read from the same source as Task 075's ratios:

    E. Specht, Packomania, "The best known packings of equal circles in a circle",
    https://www.packomania.com/cci/cci.html (the table) and
    https://www.packomania.com/cci/txt/cci<N>.txt (the coordinates), read 2026-12-13.
    The mirror http://hydra.nat.uni-magdeburg.de/packing/cci/ did not answer that day (as for 075).

Neither is printed in bold there (not proven optimal; best known). The coordinates are for a
container of radius 1 and circles of radius r; here they are scaled to circles of diameter 1
(the centres / 2r), so the container's diameter over a circle's is 1 / r, which is the table's
"ratio". Task 075's `orient` then turns the widest extent along x, as Task 075's own packings.
The ratios below are copied from the table (the column "ratio = 1/radius").

This is not the hexagonal arrangement (1 + 6 + 12 + 18 for 37, D/d_f = 7): the best known 37 is
the curved hexagonal packing, D/d_f = 6.7588 (3.4 % narrower), and its rim is rounder.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(_HERE, "..", "task075"))
import packing as p075  # noqa: E402

PATH = os.path.join(_HERE, "packings.json")
SOURCE = ("Packomania (E. Specht), https://www.packomania.com/cci/cci.html and "
          "https://www.packomania.com/cci/txt/cci<N>.txt, read 2026-12-13")
KNOWN = {37: 6.7587704831, 61: 8.6612975756}     # Packomania's "ratio = 1/radius", 2026-12-13
PROVEN = set()                                   # neither is in bold on Packomania


def read_txt(path: str) -> tuple[np.ndarray, float]:
    """Packomania's cci<N>.txt: (N, 2) centres for circles of diameter 1, and 1 / r."""
    rows = []
    with open(path, encoding="latin-1") as f:
        for line in f:
            parts = line.split()
            if not parts or parts[0].startswith("#") or not parts[0].isdigit():
                continue
            rows.append([float(parts[1]), float(parts[2]), float(parts[3])])
    a = np.array(rows)
    r = float(a[:, 2].mean())
    return a[:, :2] / (2.0 * r), 1.0 / r


def entry(n: int, centres: np.ndarray) -> dict:
    p = p075.orient(p075.separate(np.asarray(centres, dtype=float)))
    ratio = p075.ratio_of(p)
    ok = abs(ratio - KNOWN[n]) <= p075.MATCH_TOLERANCE * KNOWN[n]
    return {"n": n, "ratio": round(ratio, 9), "known_ratio": KNOWN[n], "matches_known": bool(ok),
            "proven_optimal_on_packomania": n in PROVEN,
            "centres": [[round(float(x), 9), round(float(y), 9)] for x, y in p]}


def main(paths: list[str]) -> None:
    table = {"source": SOURCE, "match_tolerance": p075.MATCH_TOLERANCE, "packings": {}}
    for path in paths:
        centres, inv_r = read_txt(path)
        n = len(centres)
        if n not in KNOWN:
            raise ValueError(f"{path}: N = {n} is not one of {sorted(KNOWN)}")
        e = entry(n, centres)
        print(n, "1/r in the file", f"{inv_r:.10f}", "ratio of the scaled centres", e["ratio"], "known", KNOWN[n],
              "ok" if e["matches_known"] else "MISS")
        table["packings"][str(n)] = e
    with open(PATH, "w") as f:
        json.dump(table, f, indent=1)
    print("wrote", os.path.relpath(PATH, os.getcwd()))


if __name__ == "__main__":
    main(sys.argv[1:])
