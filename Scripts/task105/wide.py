"""Task 105: Task 103's problem (E = sum of w l, no overlap) with what `sound.py` found missing put in: **contacts with the sections after the next**, and the winding counted so that
a thread may run back as far as it likes.

    .build/task075/venv/bin/python Scripts/task105/wide.py      # the same to rounding where nothing meets the section after next; the gradient where something does

What is solved does not change: every pair of silks that could touch was meant to be held apart all along. Importing this puts `Wide` and `sound.twist` in the places of `pulled.Pulled` and
`free.twist` for this process; the earlier tasks' files are not changed. `copies` is how many sections the silks of one are held off from, itself among them: as many as its
silks reach over and one more, seen to whenever the nodes are put back at equal distances (a weakly pulled thread may run back two or three sections).
"""
from __future__ import annotations

import ctypes
import math
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound as so  # noqa: E402

wk, fa, fr, pu = so.wk, so.wk.fa, so.wk.fr, so.wk.pu


class Wide(pu.Pulled):
    copies = 3

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        x = sh.p[:, 0]
        self.copies = max(self.copies, int(math.ceil((float(np.ptp(x)) + 1.0) / sh.L)) + 2)         # never fewer: the pairs kept name their section
        self.a2 = np.concatenate([self.a + k * self.q_nodes for k in range(self.copies)])
        self.b2 = np.concatenate([self.b + k * self.q_nodes for k in range(self.copies)])
        self.a32, self.b32 = self.a2.astype(np.int32), self.b2.astype(np.int32)

    def points(self, v: np.ndarray) -> np.ndarray:
        kept = getattr(self, "_kept", None)
        if kept is not None and kept[0] is v:
            return kept[1]
        out = [fa.Free095.points(self, v)]
        psi, L = self.psi_of(v), self.sh.L
        last = out[0][self.q_nodes:]
        for _ in range(2, self.copies):
            last = fr.rotated(last, psi)
            last[:, 0] += L
            out.append(last)
        q = np.ascontiguousarray(np.concatenate(out))
        self._kept = (v, q)
        return q

    def _back(self, g: np.ndarray, q: np.ndarray, psi: float) -> np.ndarray:
        m, d_psi = self.q_nodes, 0.0
        g = g.copy()
        for k in range(self.copies - 1, 1, -1):                         # each section's silks are the one before's, turned and moved on
            part, at = g[k * m:(k + 1) * m], q[k * m:(k + 1) * m]
            d_psi += float((part[:, 2] * at[:, 1] - part[:, 1] * at[:, 2]).sum())
            g[(k - 1) * m:k * m] += fr.rotated(part, -psi)
        out = super()._back(g[:2 * m], q[:2 * m], psi)
        out[-1] += d_psi / self.scale
        return out

    def pairs(self, q: np.ndarray, reach: float) -> tuple[np.ndarray, np.ndarray]:
        mid = 0.5 * (q[self.a2] + q[self.b2])
        n = self.n
        far = mid[:n, 0].max() + reach
        use = np.concatenate([np.arange(n), n + np.nonzero(mid[n:, 0] < far)[0]])
        ij = cKDTree(mid[use]).query_pairs(reach, output_type="ndarray")
        i, j = use[ij[:, 0]], use[ij[:, 1]]
        i, j = np.minimum(i, j), np.maximum(i, j)
        on = i < n
        i, j = i[on], j[on]
        sec, jj = j // n, j % n
        si, sj = self.silk[i], self.silk[jj]
        apart = np.where((sec == 0) & (si == sj), np.abs(self.k[i] - self.k[jj]), 10 ** 9)
        to, way = np.arange(self.f), np.zeros(self.f, dtype=int)
        for k in range(1, self.copies):                                 # the silk goes on as `to`, `way` segments after its own beginning
            way = way + self.sh.count[to]
            to = self.sh.src[to]
            apart = np.where((sec == k) & (sj == to[si]), way[si] - self.k[i] + self.k[jj], apart)
        on = apart > self.gap
        return i[on], j[on]

    def _key(self, i: np.ndarray, j: np.ndarray) -> np.ndarray:
        return i * (self.copies * self.n) + j

    def listed(self, q: np.ndarray) -> dict:
        c = self.near_list
        ell = np.linalg.norm(q[self.b] - q[self.a], axis=1)
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        if (c is None or extra > c["extra"] + 1e-12 or float(((q - c["q"]) ** 2).sum(axis=1).max()) > (fr.MARGIN / 4.0) ** 2
                or float((ell - c["ell"]).max()) > fr.MARGIN / 4.0):
            i, j = self.pairs(q, self.dia + float(ell.max()) + extra + fr.MARGIN)
            at = np.argsort(i, kind="stable")
            i, j = np.ascontiguousarray(i[at]), np.ascontiguousarray(j[at])
            lam = np.zeros(len(i))
            if len(self.pair_i) and len(i):
                key, have = self._key(i, j), self._key(self.pair_i, self.pair_j)
                at = np.clip(np.searchsorted(have, key), 0, len(have) - 1)
                hit = have[at] == key
                lam[hit] = self.pair_lam[at[hit]]
            c = self.near_list = dict(q=q.copy(), ell=ell, extra=extra, i=i, j=j, lam=lam, i32=i.astype(np.int32), j32=j.astype(np.int32), force=np.zeros(len(i)))
        return c

    def contacts(self, q: np.ndarray):
        c = self.listed(q)
        n, m = self.n, len(c["i"])
        mid = 0.5 * (q[self.a2] + q[self.b2])
        half = np.tile(0.5 * np.linalg.norm(q[self.b] - q[self.a], axis=1), self.copies)
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        cut = np.linspace(0, m, self.threads + 1).astype(int)

        def piece(ab):
            g, low = np.zeros_like(q), ctypes.c_double()
            val = fa._LIB.contacts(q, self.a32, self.b32, half, mid, c["i32"], c["j32"], c["lam"], ab[0], ab[1], self.dia, self.mu, extra, g, c["force"], ctypes.byref(low))
            sl = slice(ab[0], ab[1])
            return val, g, low.value, (c["i"][sl], c["j"][sl], None, c["force"][sl])
        parts = list(zip(cut[:-1], cut[1:]))
        return list(fr._pool(self.threads).map(piece, parts)) if self.threads > 1 else [piece(parts[0])]

    def _keep(self, i: np.ndarray, j: np.ndarray, lam: np.ndarray) -> None:
        key, inv = np.unique(self._key(i, j), return_inverse=True)
        self.pair_lam = np.bincount(inv, weights=lam, minlength=len(key))
        self.pair_i, self.pair_j = key // (self.copies * self.n), key % (self.copies * self.n)
        self.near_list = None
        self._kept = None

    def respaced(self, v: np.ndarray, cubic: bool = True) -> fr.Resampled:
        old = self.shape_of(v)
        r = fr.resampled(old, self.s_max, cubic)
        i, j, lam = self.pair_i, self.pair_j, self.pair_lam
        n0, silk, k, m0 = self.n, self.silk, self.k, old.count
        self.take(r.shape)
        if len(i):
            m1 = r.shape.count
            to = r.shape.off[silk] + np.minimum(((k + 0.5) / m0[silk] * m1[silk]).astype(int), m1[silk] - 1)
            sec = j // n0
            i2, j2 = to[i], to[j % n0]
            i2, j2 = np.where(sec == 0, np.minimum(i2, j2), i2), np.where(sec == 0, np.maximum(i2, j2), j2)
            self._keep(i2, j2 + self.n * sec, lam)
        return r


def use(weight: np.ndarray | None) -> None:
    """`pulled.use`'s place: every solve and growing from here on is this one."""
    Wide.weight = pu.Pulled.weight = np.asarray(weight, dtype=float)
    fr.Free = fa.Fast = Wide


pu.use = use
fr.twist = so.twist


def checks() -> None:
    rng = np.random.default_rng(105)
    print("| 解 | 2 つ先に触れる所 | E の差（103 の式と） | 勾配の差の最大 | 形を 0.01 乱して: E・勾配 |\n|---|---|---|---|---|")
    for nm in ("tubes_w1_lam3", "tubes_w1.5_lam2.25", "silks_w1_least_lam5", "silks_w1_least_lam1.45", "silks_w1.5_least_lam1.5"):
        sh, g = fr.load(os.path.join(wk.OLD, nm + ".npz"))
        w = wk.tu.tension(0.5, g["yarn_of"])
        pu.Pulled.weight = Wide.weight = w
        a, b = (c(sh, wk.tu.S_MAX if nm.startswith("tubes") else fr.S_MAX, threads=2) for c in (pu.Pulled, Wide))
        v, cells = a.start(), []
        for u in (v, v + 0.01 * np.append(rng.standard_normal(len(v) - 1), 0.0)):
            (va, ga), (vb, gb) = a.fun(u.copy()), b.fun(u.copy())
            cells.append((vb - va, float(np.abs(gb - ga).max())))
        print(f"| {nm} | {int((b.near_list['j'] >= 2 * b.n).sum())} 組が近い | {cells[0][0]:.1e}（E = {va:.1f}） | {cells[0][1]:.1e} | {cells[1][0]:.1e}・{cells[1][1]:.1e} |")
    sh, g = fr.load(os.path.join(wk.OLD, "silks_w1_own_lam1.35.npz"))
    Wide.weight = rng.uniform(0.3, 1.5, sh.silks)
    p = Wide(sh, threads=2)
    v = p.start()
    v[:-1] += 0.01 * rng.standard_normal(len(v) - 1)
    _, gr = p.fun(v)
    on = p.near_list["j"] >= 2 * p.n
    worst = 0.0
    for k in range(4):
        d = rng.standard_normal(len(v)) if k else np.eye(1, len(v), len(v) - 1)[0]
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - gr @ d) / abs(num))
    print(f"勾配と差分（w = 1・ねじる・1.35 D。2 つ先と押し合う組 {int((p.near_list['force'][on] > 0).sum())}）: ずれ {worst:.1e}")
    w, off = so.linked(sh)
    print(f"巻き方の数え方: 自分どうし {so.twist(sh, sh)[:2]}、整数からの外れ {off:.0e}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    checks()
