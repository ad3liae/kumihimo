"""Task 103: the rule widened from the least sum of the silks' lengths to the least **E = sum of w_i l_i**, w_i the tension of silk i.

    .build/task075/venv/bin/python Scripts/task103/pulled.py      # all w = 1 is the rule until now, to the last bit; the gradient; threads whose answer is known

Where a thread is pulled by w_i and nothing but the other threads holds it, its forces balance exactly where E is least among the shapes with no overlap: the same
argument as for the one tension T until now (d(w l)/dx is w times the unit vector along it). No weight, no time, no bending, as before. Only the ratios of the w
count. The silks of one yarn all have the same w.

`Pulled` is Task 096's problem (Task 095's function, its overlaps in C) with w in the two places the lengths come in: the sum, and the spring that keeps a silk's
nodes evenly spaced (so it is as stiff against the silk's own tension as it was against 1). Everything else is inherited. `fr.solve` is used as it is: each round
is stopped by E having settled; the rounds end when the plain sum of lengths has settled and the overlap is under the target, as until now.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nejiri as nj  # noqa: E402

fa, fr = nj.fa, nj.fr
PLAIN = fa.Fast


class Pulled(PLAIN):
    weight: np.ndarray = np.ones(0)                                     # (F,): every silk's tension; set by `use` before a solve

    def fun(self, v: np.ndarray) -> tuple[float, np.ndarray]:
        """`free.Free.fun` line for line, and `fast.Fast.fun`'s one line after it, with w."""
        if time.perf_counter() > self.deadline:
            raise fr.OutOfTime()
        if len(self.weight) != self.f:
            raise RuntimeError("as many tensions as silks")
        self.evaluations += 1
        q = self.points(v)
        w = self.weight[self.silk]
        seg = q[self.b] - q[self.a]
        ell = np.linalg.norm(seg, axis=1)
        mean = np.add.reduceat(ell, self.first) / self.sh.count
        off = ell - mean[self.silk]
        val = float((w * ell).sum()) + 0.5 * self.spring * float((w * off ** 2).sum())
        unit = seg * (w * (1.0 + self.spring * off) / ell)[:, None]
        g = np.zeros_like(q)
        g[self.a] -= unit
        np.add.at(g, self.b, unit)
        self.near = 1.0
        for val_, g_, low, _ in self.contacts(q):
            val += val_
            self.near = min(self.near, low)
            if g_ is not None:
                g += g_
        self.near = min(self.near, self.dia)
        return val, self._back(g, q, self.psi_of(v))


def use(weight: np.ndarray | None) -> None:
    """The solver and the growing take these tensions from here on; None: the problem until now."""
    if weight is None:
        fr.Free = fa.Fast = PLAIN
        return
    Pulled.weight = np.asarray(weight, dtype=float)
    fr.Free = fa.Fast = Pulled


def energy(sh: fr.Shape, weight: np.ndarray) -> float:
    return float((np.asarray(weight) * sh.lengths()).sum())


# ----------------------------------------------------------------------------------------- the checks

def solved() -> list[tuple[str, str]]:
    """The six braids in the app: the solves their files were made from."""
    import glob
    import json
    out = []
    for t in ("task097", "task101"):
        for p in sorted(glob.glob(os.path.join(fa._SCRIPTS, t, "export", "*.json"))):
            with open(p, encoding="utf-8") as f:
                h = json.load(f)
            if h["making"]["mirrorOf"] is None:
                m = h["making"]["solve"]
                out.append((h["name"], os.path.join(fa.REPO, ".build", f"task{m['task']:03d}", "runs", m["file"])))
    return out


def same_rule() -> None:
    print("| 組み | 絹糸 | 点 | w = 1 の E と Σℓ の式の差 | 勾配の差 | 形を 0.01 d_f 乱したとき |\n|---|---|---|---|---|---|")
    rng = np.random.default_rng(103)
    for title, path in solved():
        sh, _ = fr.load(path)
        Pulled.weight = np.ones(sh.silks)
        a, b = PLAIN(sh, threads=3), Pulled(sh, threads=3)
        v = a.start()
        cells = []
        for u in (v, v + 0.01 * np.append(rng.standard_normal(len(v) - 1), 0.0)):
            (va, ga), (vb, gb) = a.fun(u.copy()), b.fun(u.copy())
            cells.append((vb - va, float(np.abs(gb - ga).max())))
        print(f"| {title} | {sh.silks} | {len(sh.p)} | {cells[0][0]:g} | {cells[0][1]:g} | {cells[1][0]:g}、{cells[1][1]:g} |", flush=True)


def same_solve() -> None:
    """角八つ組 once more from thin tubes to the end by both."""
    sys.path.insert(1, os.path.join(fa._SCRIPTS, "task101"))
    import kaku as kk
    first = fr.resampled(kk.first_shape(5.0, "inside"), 0.2, cubic=False).shape
    got = []
    for w in (None, np.ones(first.silks)):
        use(w)
        sh, _, _ = fa.grow(first, 0.35, lambda s: None, 600.0, 2, 0.2, first=first)
        d = fr.solve(sh, lambda s: None, 600.0, 2, 0.2, first=first)
        got.append((d.shape, d.why, len(d.rounds)))
    use(None)
    (a, why_a, n_a), (b, why_b, n_b) = got
    print(f"角八つ組の管 8 本を初めから解く（ねじは自由）: 前の式 {why_a} {n_a} 回、w = 1 {why_b} {n_b} 回、点の数 {len(a.p)} / {len(b.p)}、点の位置の差の最大 "
          f"{np.abs(a.p - b.p).max() if a.p.shape == b.p.shape else np.nan:g}、ねじの角の差 {a.psi - b.psi:g}")


def gradient() -> None:
    title, path = solved()[0]
    sh, _ = fr.load(path)
    rng = np.random.default_rng(7)
    Pulled.weight = rng.uniform(0.5, 3.0, sh.silks)
    p = Pulled(sh, threads=3)
    v = p.start()
    v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
    _, g = p.fun(v)
    worst = 0.0
    for k in range(4):
        d = rng.standard_normal(len(v)) if k else np.eye(1, len(v), len(v) - 1)[0]          # the first: psi alone
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - g @ d) / abs(num))
    print(f"勾配と差分（{title}、w は 0.5〜3 の乱数）: ずれ {worst:.1e}")


def twisted() -> None:
    """Two threads twisted round each other, pulled by w and 1, the twist held: they touch, so their radii come to 1 together, and w1 l1 + w2 l2 is least where
    w1 r1 / l1 = w2 r2 / l2, l the length of a turn of each helix. The thread pulled more goes nearer the axis. The solver against that."""
    from scipy.optimize import brentq
    lam, n = 6.0, 40
    t = np.linspace(0.0, 2 * np.pi, n + 1)
    line = lambda r, a: np.column_stack([lam * t / (2 * np.pi), r * np.cos(t + a), r * np.sin(t + a)])  # noqa: E731
    first = fr.from_chains([line(0.6, 0.0), line(0.6, np.pi)], np.array([0, 1]), 0.0, lam)
    for w in (1.0, 2.0, 3.0):
        use(np.array([w, 1.0]))
        Held = type("Held", (Pulled,), {"_back": lambda self, g, q, psi: np.append(Pulled._back(self, g, q, psi)[:-1], 0.0)})        # else the twist comes undone
        fr.Free = Held
        d = fr.solve(first, lambda s: None, 120.0, 1, 0.15, first=first)
        r = [float(np.hypot(*d.shape.chain(f)[:-1, 1:].T).mean()) for f in (0, 1)]
        ell = lambda q: np.hypot(lam, 2 * np.pi * q)  # noqa: E731
        want = brentq(lambda q: w * q / ell(q) - (1 - q) / ell(1 - q), 0.0, 0.5)
        print(f"巻き合う 2 本、w = {w:g} と 1: {d.why}、軸からの離れ {r[0]:.3f} / {r[1]:.3f}、つり合いの式から {want:.3f} / {1 - want:.3f}")
    use(None)


if __name__ == "__main__":
    np.seterr(all="ignore")
    same_rule()
    gradient()
    same_solve()
    twisted()
