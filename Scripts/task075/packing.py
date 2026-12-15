"""Task 075: N circles of diameter 1 in the smallest circle, N = 1..30.

    python3 Scripts/task075/packing.py [maxN]     # fills packings.json beside this file

This is the **round end** of a thread's cross-section (see bundle.py). It needs scipy;
bundle.py itself reads only the JSON this writes.

**Construction, not a force solve.** The coordinates are found here numerically
(penalty descent at a fixed container, bisection on the container, from many random
starts, then SLSQP to shrink the container), and each result is compared with the
best known ratio printed by Packomania (below). Entries that already match are not
solved again; they are only re-checked and re-scaled so that no two circles overlap.

Known ratios (container radius / circle radius), copied verbatim for N = 1..30 from
E. Specht, Packomania, "The best known packings of equal circles in a circle",
https://www.packomania.com/cci/cci.html (read 2026-12-12; the mirror
http://hydra.nat.uni-magdeburg.de/packing/cci/ did not answer that day).
Packomania prints N = 1..13 and 19 in bold, i.e. proven optimal. Wikipedia
("Circle packing in a circle", read the same day) also lists N = 14 as proven
(Ekanayake and LaFountain 2024); the rest are the best known, not proven.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

KNOWN = {
    1: 1.0000000000, 2: 2.0000000000, 3: 2.1547005384, 4: 2.4142135624,
    5: 2.7013016167, 6: 3.0000000000, 7: 3.0000000000, 8: 3.3047648710,
    9: 3.6131259298, 10: 3.8130256314, 11: 3.9238044002, 12: 4.0296019301,
    13: 4.2360679775, 14: 4.3284285549, 15: 4.5213569647, 16: 4.6154255949,
    17: 4.7920337483, 18: 4.8637033051, 19: 4.8637033051, 20: 5.1223207370,
    21: 5.2523174750, 22: 5.4397189591, 23: 5.5452042226, 24: 5.6516610918,
    25: 5.7528243309, 26: 5.8281765369, 27: 5.9063978474, 28: 6.0149380974,
    29: 6.1385979040, 30: 6.1977410709,
}
PROVEN_PACKOMANIA = set(range(1, 14)) | {19}
SOURCE = "Packomania (E. Specht), https://www.packomania.com/cci/cci.html, read 2026-12-12"

# Relative difference from the known ratio that still counts as the known packing.
# The stored coordinates are rounded to 9 decimals and scaled apart by at most ~1e-6.
MATCH_TOLERANCE = 1e-5


def overlap(x, n, rho):
    p = x.reshape(n, 2)
    diff = p[:, None, :] - p[None, :, :]
    d = np.sqrt((diff ** 2).sum(-1) + np.eye(n))
    pen = np.triu(np.clip(1 - d, 0, None), 1)
    r = np.sqrt((p ** 2).sum(-1) + 1e-18)
    out = np.clip(r - rho, 0, None)
    e = (pen ** 2).sum() + (out ** 2).sum()
    g = np.zeros_like(p)
    coef = np.where(np.triu(np.ones((n, n)), 1) > 0, -2 * pen / d, 0)
    coef = coef + coef.T
    g += (coef[:, :, None] * diff).sum(1)
    g += (2 * out / r)[:, None] * p
    return e, g.ravel()


def feasible_at(n, rho, rng, starts):
    best = None
    for _ in range(starts):
        x0 = rng.uniform(-rho, rho, size=2 * n)
        res = minimize(overlap, x0, args=(n, rho), jac=True, method="L-BFGS-B",
                       options={"maxiter": 3000, "gtol": 1e-14, "ftol": 1e-16})
        if best is None or res.fun < best[0]:
            best = (res.fun, res.x)
        if res.fun < 1e-16:
            break
    return best


def polish(n, p):
    """Shrink the container exactly by SLSQP from a feasible start."""
    rho0 = float(np.linalg.norm(p, axis=1).max())
    x0 = np.append(p.ravel(), rho0)
    cons = [{"type": "ineq", "fun": lambda x: x[-1] ** 2 - (x[:-1].reshape(n, 2) ** 2).sum(1)}]
    iu = np.triu_indices(n, 1)

    def gaps(x):
        q = x[:-1].reshape(n, 2)
        diff = q[:, None] - q[None]
        return (diff ** 2).sum(-1)[iu] - 1.0
    cons.append({"type": "ineq", "fun": gaps})
    res = minimize(lambda x: x[-1], x0, method="SLSQP", constraints=cons,
                   options={"maxiter": 500, "ftol": 1e-14})
    q = res.x[:-1].reshape(n, 2)
    d = np.linalg.norm(q[:, None] - q[None], axis=-1) + np.eye(n) * 9
    if d.min() > 1 - 1e-7 and res.x[-1] < rho0:
        return q
    return p


def solve(n, seed=0):
    if n == 1:
        return np.zeros((1, 2))
    rng = np.random.default_rng(seed)
    target = KNOWN[n] / 2 - 0.5     # centres' radius at the known optimum
    lo, hi = target * 0.98, target * 1.10
    found = feasible_at(n, hi, rng, 40)
    best_p = found[1].reshape(n, 2) if found[0] < 1e-12 else None
    for _ in range(26):
        mid = (lo + hi) / 2
        e, x = feasible_at(n, mid, rng, 60)
        if e < 1e-14:
            hi, best_p = mid, x.reshape(n, 2)
        else:
            lo = mid
    return polish(n, best_p)


def separate(p):
    """Scale about the container's centre so that no two circles overlap (min distance >= 1)."""
    n = len(p)
    if n < 2:
        return p
    d = np.linalg.norm(p[:, None] - p[None], axis=-1) + np.eye(n) * 9
    return p / min(1.0, float(d.min())) * (1 + 1e-9)


def orient(p):
    """Turn so the arrangement's widest extent lies along x (repeatable)."""
    if len(p) < 2:
        return p
    best = None
    for a in np.linspace(0, math.pi, 721):
        c, s = math.cos(a), math.sin(a)
        q = p @ np.array([[c, -s], [s, c]]).T
        w = q[:, 0].max() - q[:, 0].min()
        if best is None or w > best[0] + 1e-9:
            best = (w, q)
    return best[1]


def ratio_of(p):
    rho = float(np.linalg.norm(p, axis=1).max()) if len(p) > 1 else 0.0
    return (rho + 0.5) / 0.5


def entry(n, p):
    p = separate(np.asarray(p, dtype=float))
    ratio = ratio_of(p)
    ok = abs(ratio - KNOWN[n]) <= MATCH_TOLERANCE * KNOWN[n]
    return {
        "n": n,
        "ratio": round(ratio, 9),
        "known_ratio": KNOWN[n],
        "matches_known": bool(ok),
        "proven_optimal_on_packomania": n in PROVEN_PACKOMANIA,
        "centres": [[round(float(x), 9), round(float(y), 9)] for x, y in p],
    }


SEEDS = 6


def main():
    max_n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "packings.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    table = {"source": SOURCE, "match_tolerance": MATCH_TOLERANCE, "packings": {}}
    old = old.get("packings", old)
    for n in range(1, max_n + 1):
        if str(n) in old:
            e = entry(n, old[str(n)]["centres"])
            if e["matches_known"]:
                table["packings"][str(n)] = e
                print(n, e["ratio"], KNOWN[n], "ok (kept)", flush=True)
                continue
        best = None
        for seed in range(SEEDS):
            e = entry(n, orient(solve(n, seed)))
            if best is None or e["ratio"] < best["ratio"]:
                best = e
            if e["matches_known"]:
                break
        table["packings"][str(n)] = best
        print(n, best["ratio"], KNOWN[n], "ok" if best["matches_known"] else "MISS", flush=True)
        json.dump(table, open(path, "w"), indent=1)
    json.dump(table, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
