"""Task 097: the repeats that the solves of this task start from, where Task 095 has none.

    .build/task075/venv/bin/python Scripts/task097/starts.py [yotsu3in yotsu3 yatsuZ3]            # builds them, with their checks

- `yotsu3`: 丸四つ組 3 D from Task 081's N = 19 solve. That one is four cycles between two held ends, its nodes on planes. The section here is **one cycle
  with its yarns renamed** (the yarn that begins it at a place, 0 north, 1 east, 2 south, 3 west; after a cycle the pairs have changed places, so yarn
  y goes on as yarn y + 2). The shape is the mean of the two middle cycles, what its end is off from its start (renamed, turned by psi)
  shared out along it in a straight line. Only its bundles' cores and their turning are read (Task 096's `bundles`), so it need not be free of overlaps.
- `yotsu3in`: 丸四つ組 3 D **with the carried threads inside**, as the four others are (the author, 2026-12-16): what is exported. Task 084 solved that reading with
  a yarn as one tube, at 3 D; its cores are cut into the same one-cycle section. 19 silks are laid along them the way Task 081 laid its own (the section faces out
  from the braid's axis all the way, so it turns once while the yarn goes round once), so that `own` in `resolve.py` means for it what it means for `yotsu3`.
- `yatsuZ3`: 八つ金剛 Z 3 D, Task 090's own solve of 8Z, for the check that the mirror of S is enough.

Saved to .build/task097/starts/ as Task 095's runs are (`free.save`), with lam, unit, yarn_of, source.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task096"))
import fast as fa  # noqa: E402

fr = fa.fr
BUILD = os.path.join(fa.REPO, ".build", "task097")
STARTS = os.path.join(BUILD, "starts")
HALF = 2                                # yarn y goes on as yarn (y + HALF) % 4: north and south change places, east and west too


def by_path(name: str, *parts: str):
    """A module of an earlier task by its file: several tasks have a `solve` and a `check`."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(fa._SCRIPTS, *parts))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _plan_cycle(br, pl, braid, per: int) -> fr.Shape:
    """The procedure's own centres over one cycle (Task 078's `plan`), as a repeat."""
    c = br.plan_centres(pl)
    x = pl.stations[:per + 1] - pl.stations[0]
    return fr.from_chains([np.column_stack([x, c[y, :per + 1]]) for y in range(4)], (np.arange(4) + HALF) % 4, 0.0, float(braid.cycle))


def yotsu_in() -> str:
    """Nothing but the cores and the bundles' turning is read from this (096's `bundles`): the silks overlap."""
    n = 19
    s096 = by_path("bundles096", "task096", "bundles.py")
    source = os.path.join(fa.REPO, ".build", "task084", "cache", "inside", "maru-yotsu_text_from16_free_lam3_c4_ka192.yarns.npz")
    with np.load(source) as f:
        c4 = f["solved_D"]                                                 # (4 yarns, planes, (y, z)), D; four cycles, yarn 0 set out at the north, 1 the east, ...
    unit, lam = s096.outer(n), 3.0
    k = (c4.shape[1] - 1) // 4
    to = (np.arange(4) + HALF) % 4
    one = np.stack([np.stack([c4[(p + HALF * (m % 2)) % 4, m * k:(m + 1) * k + 1] for p in range(4)]) for m in (1, 2)])
    q = one.mean(axis=0)
    a, b = q[to, 0], q[:, -1]
    psi = math.atan2(float((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()), float((a * b).sum()))
    turned = np.array([[math.cos(psi), math.sin(psi)], [-math.sin(psi), math.cos(psi)]])
    off = q[to, 0] @ turned - q[:, -1]
    q = q + off[:, None] * np.linspace(0.0, 1.0, k + 1)[None, :, None]
    x, L = np.linspace(0.0, lam, k + 1), lam
    cores = fr.from_chains([np.column_stack([x, v]) for v in q], to, psi, L)
    print(f"yotsu3in: L {L:g} D, psi {math.degrees(psi):+.3f} deg; the two middle cycles of 084 apart {np.linalg.norm(one[0] - one[1], axis=-1).max():.3f} D at most; "
          f"shared out {np.linalg.norm(off, axis=1).max():.3f} D at most")
    sec = s096.packed(n) / unit                                            # (out from the axis, round it), D
    chains = []
    for y in range(4):
        three = np.concatenate([cores.image(cores.chain(int(np.argsort(to)[y])), -1)[:-1], cores.chain(y)[:-1], cores.image(cores.chain(int(to[y])), 1)])
        t = np.gradient(three, axis=0)[k:2 * k + 1]
        t /= np.linalg.norm(t, axis=1)[:, None]
        c = three[k:2 * k + 1]
        out = c * np.array([0.0, 1.0, 1.0])
        out = out - (out * t).sum(axis=1)[:, None] * t                     # Task 078's `_swept_frame`
        out /= np.linalg.norm(out, axis=1)[:, None]
        w = np.cross(t, out)
        chains += [c + a * out + b * w for a, b in sec]
    src = np.concatenate([np.arange(n) + n * int(g) for g in to])
    sh = fr.from_chains([v * unit for v in chains], src, psi, L * unit)
    gap = max(float(np.linalg.norm(v[-1] * unit - e)) for v, e in zip(chains, sh.ends()))
    print(f"  {sh.silks} silks laid the way 081 laid its own, their ends {gap:.1e} d_f from where the next section has them")
    path = os.path.join(STARTS, "yotsu3in.npz")
    fr.save(path, sh, name="yotsu3in", lam=lam, unit=unit, yarn_of=np.repeat(np.arange(4), n), source=os.path.basename(source))
    return path


def yotsu() -> str:
    s081 = by_path("solve081", "task081", "solve.py")
    s = s081.load(19, 3.0)
    nodes, yarn_of, n = s.nodes, s.yarn_of, 19
    k = (nodes.shape[1] - 1) // 4
    L = float(s.braid.cycle)
    of = [np.nonzero(yarn_of == y)[0] for y in range(4)]
    # in cycle m (0, 1, 2, 3) the yarn at place p is the one that set out from p (m even) or from p + 2 (m odd)
    one = np.stack([np.concatenate([nodes[of[(p + HALF * (m % 2)) % 4], m * k:(m + 1) * k + 1, 1:] for p in range(4)]) for m in (1, 2)])
    q = one.mean(axis=0)
    src = np.concatenate([np.arange(n) + n * ((p + HALF) % 4) for p in range(4)])
    core = lambda a: a.reshape(4, n, -1, 2).mean(axis=1)  # noqa: E731
    c = core(q)
    a, b = c[(np.arange(4) + HALF) % 4, 0], c[:, -1]
    psi = math.atan2(float((a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()), float((a * b).sum()))
    cs, sn = math.cos(psi), math.sin(psi)
    end = q[src, 0] @ np.array([[cs, sn], [-sn, cs]])
    off = end - q[:, -1]
    q = q + off[:, None] * np.linspace(0.0, 1.0, k + 1)[None, :, None]
    x = np.linspace(0.0, L, k + 1)
    sh = fr.from_chains([np.column_stack([x, v]) for v in q], src, psi, L)
    unit = float(s.braid.unit)
    print(f"yotsu3: {sh.silks} silks, L {L:.3f} d_f = {L / unit:.3f} D, psi {math.degrees(psi):+.3f} deg; the two middle cycles apart {np.linalg.norm(one[0] - one[1], axis=-1).max() / unit:.3f} D "
          f"at most (yarns' cores {np.linalg.norm(core(one[0]) - core(one[1]), axis=-1).max() / unit:.3f}); shared out {np.linalg.norm(off, axis=1).max() / unit:.3f} D at most")
    cores = fr.from_chains([np.column_stack([x, v]) for v in core(q)], (np.arange(4) + HALF) % 4, psi, L)
    per = (len(s.plan.stations) - 1) // 4
    t = fr.twist(cores, _plan_cycle(s081.br, s.plan, s.braid, per))
    print(f"  yarns wound otherwise than the procedure's own cycle: {t[1]} ({t[0]:.2f}; {t[2]})")
    for m in (0, 1):
        own = fr.from_chains([np.column_stack([x, v]) for v in core(one[m] + (one[m][src, 0] @ np.array([[cs, sn], [-sn, cs]]) - one[m][:, -1])[:, None]
                                                                    * np.linspace(0.0, 1.0, k + 1)[None, :, None])], (np.arange(4) + HALF) % 4, psi, L)
        print(f"  than cycle {m + 1} of 081: {fr.twist(cores, own)[1]}")
    path = os.path.join(STARTS, "yotsu3.npz")
    fr.save(path, sh, name="yotsu3", lam=L / unit, unit=unit, yarn_of=np.repeat(np.arange(4), n), source=s081.cache_name(s.braid))
    return path


def yatsu_z() -> str:
    source = os.path.join(fa.REPO, ".build", "task090", "runs", "tighten_8Z_lam3.npz")
    with np.load(source) as f:
        t, yz, psi, lam = f["t"], f["nodes"], float(f["psi"]), float(f["lam"])
    sh = fr.from_planes(t, yz, psi, np.arange(len(yz)))
    unit = sh.L / (2 * lam)
    print(f"yatsuZ3: {sh.silks} silks, L {sh.L:.3f} d_f, D {unit:.4f} d_f, psi {math.degrees(psi):+.2f} deg, sum / (silks x L) {sh.lengths().sum() / (sh.silks * sh.L):.4f}")
    path = os.path.join(STARTS, "yatsuZ3.npz")
    fr.save(path, sh, name="yatsuZ3", lam=lam, unit=unit, yarn_of=np.repeat(np.arange(8), 10), source=os.path.basename(source))
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(STARTS, exist_ok=True)
    made = {"yotsu3in": yotsu_in, "yotsu3": yotsu, "yatsuZ3": yatsu_z}
    for nm in sys.argv[1:] or made:
        print(made[nm]())
