"""Task 126, stage one's tubes of two sizes: Task 105's problem (`wide.Wide`: E = the sum of w l, no overlap) with each thread its own thickness.

    .build/task075/venv/bin/python Scripts/task126/mixed.py      # one size: the same as `Wide` to the last bits; the gradient; two tubes of two sizes wound round each other

Two lines are held (d_i + d_j) / 2 apart, d = `share` x the size of now (`dia`, 1 at the end). The solver's rules ask for one number a contact: the distance over what it has to be, times
`dia` (so `overlap` is each pair's against its own thickness); what bounds a step is made the true distance again, or less (`least`). The silks of stage two are all alike and are solved by `Wide` itself.
"""
from __future__ import annotations

import ctypes
import hashlib
import math
import os
import re
import subprocess
import sys

import numpy as np

import hands as hd

wd, so, fr, fa = hd.wd, hd.so, hd.fr, hd.fa
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(fa.REPO, ".build", "task126")


def _built() -> ctypes.CDLL:
    """Task 096's `contacts` with the one thickness made each pair's: its own text, four places changed, so that nothing else can differ."""
    with open(os.path.join(fa._SCRIPTS, "task096", "kernel.c"), encoding="utf-8") as f:
        text = f.read()
    text = text[:text.index("/* Pieces (monotone")]
    for was, now in (("double dia, double mu, double extra,", "const double *thick, double dia, double mu, double extra,"),
                     ("const double reach = dia + half[i]", "const double apart = 0.5 * (thick[i] + thick[j]);\n        const double reach = apart + half[i]"),
                     ("if (d < least) least = d;", "if (d * dia / apart < least) least = d * dia / apart;"), ("mu * (dia - d)", "mu * (apart - d)")):
        if text.count(was) != 1:
            raise RuntimeError(f"Task 096's kernel is not what this was written for: {was}")
        text = text.replace(was, now)
    if len(re.findall(r"\bdia\b", text)) != 3:
        raise RuntimeError("a thickness is left over in the kernel")
    name = os.path.join(BUILD, f"mixed-{hashlib.sha256(text.encode()).hexdigest()[:12]}")
    if not os.path.exists(name + ".dylib"):
        os.makedirs(BUILD, exist_ok=True)
        tmp = f"{name}.{os.getpid()}"
        with open(tmp + ".c", "w", encoding="utf-8") as f:
            f.write(text)
        subprocess.run(["/usr/bin/clang", "-O3", "-mcpu=apple-m1", "-fno-math-errno", "-fassociative-math", "-fno-signed-zeros", "-fno-trapping-math", "-shared", "-o", tmp + ".dylib", tmp + ".c", "-lm"],
                       check=True)
        os.replace(tmp + ".dylib", name + ".dylib")
        os.remove(tmp + ".c")
    return ctypes.CDLL(name + ".dylib")


_LIB = _built()
_D, _I32 = (np.ctypeslib.ndpointer(dtype=t, flags="C_CONTIGUOUS") for t in (np.float64, np.int32))
_LIB.contacts.restype = ctypes.c_double
_LIB.contacts.argtypes = [_D, _I32, _I32, _D, _D, _I32, _I32, _D, ctypes.c_int64, ctypes.c_int64, _D, ctypes.c_double, ctypes.c_double, ctypes.c_double, _D, _D, ctypes.POINTER(ctypes.c_double)]


class Mixed(wd.Wide):
    share: np.ndarray = np.ones(0)                                      # (F,): every thread's thickness, the thickest 1; set by `use`

    def contacts(self, q: np.ndarray):
        c = self.listed(q)
        m = len(c["i"])
        mid = 0.5 * (q[self.a2] + q[self.b2])
        half = np.tile(0.5 * np.linalg.norm(q[self.b] - q[self.a], axis=1), self.copies)
        thick = np.tile(self.dia * self.share[self.silk], self.copies)
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        cut = np.linspace(0, m, self.threads + 1).astype(int)

        def piece(ab):
            g, low = np.zeros_like(q), ctypes.c_double()
            val = _LIB.contacts(q, self.a32, self.b32, half, mid, c["i32"], c["j32"], c["lam"], ab[0], ab[1], thick, self.dia, self.mu, extra, g, c["force"], ctypes.byref(low))
            sl = slice(ab[0], ab[1])
            return val, g, low.value, (c["i"][sl], c["j"][sl], None, c["force"][sl])
        parts = list(zip(cut[:-1], cut[1:]))
        return list(fr._pool(self.threads).map(piece, parts)) if self.threads > 1 else [piece(parts[0])]

    def fun(self, v: np.ndarray) -> tuple[float, np.ndarray]:
        val, g = super().fun(v)
        self.near *= float(self.share.min())                            # never more than the true distance: d >= (d dia / apart) x the thinnest's share
        return val, g


def checks() -> None:
    rng = np.random.default_rng(126)
    first = fr.resampled(hd.first_shape(4.0), 0.2, cubic=False).shape
    wd.Wide.weight = rng.uniform(0.3, 1.5, 12)
    Mixed.share = np.ones(12)
    a, b = wd.Wide(first, 0.2), Mixed(first, 0.2)
    a.dia = b.dia = 0.8
    v = a.start()
    (va, ga), (vb, gb) = a.fun(v.copy()), b.fun(v.copy())
    print(f"太さを全部同じにすると Task 105 の式と: E の差 {vb - va:.1e}（E = {va:.1f}）、勾配の差の最大 {np.abs(gb - ga).max():.1e}、めり込みの差 {b.overlap(v) - a.overlap(v):.1e}")
    Mixed.share = rng.uniform(0.4, 1.0, 12)
    p = Mixed(first, 0.2)
    p.dia = 0.8
    v = p.start()
    v[:-1] += 0.003 * rng.standard_normal(len(v) - 1)
    _, gr = p.fun(v)
    worst = 0.0
    for k in range(4):
        d = rng.standard_normal(len(v)) if k else np.eye(1, len(v), len(v) - 1)[0]
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-6 * d)[0] - p.fun(v - 1e-6 * d)[0]) / 2e-6
        worst = max(worst, abs(num - gr @ d) / abs(num))
    print(f"太さがばらばらのとき、勾配と差分: ずれ {worst:.1e}（押し合う組 {int((p.near_list['force'] > 0).sum())}）")
    # two threads wound round each other once in 6, d1 = 1, d2 = 0.5, tensions w1, w2: their middles come to 0.75 apart, w1 r1 / l1 = w2 r2 / l2 (Task 103's balance)
    from scipy.optimize import brentq
    lam, t = 6.0, np.linspace(0.0, 2 * np.pi, 41)
    line = lambda r, a: np.column_stack([lam * t / (2 * np.pi), r * np.cos(t + a), r * np.sin(t + a)])  # noqa: E731
    two = fr.from_chains([line(0.5, 0.0), line(0.5, np.pi)], np.array([0, 1]), 0.0, lam)
    Mixed.share = np.array([1.0, 0.5])
    keep = fr.Free
    fr.Free = type("Held", (Mixed,), {"_back": lambda self, g, q, psi: np.append(Mixed._back(self, g, q, psi)[:-1], 0.0)})
    for w in (1.0, 4.5):
        wd.Wide.weight = np.array([w, 1.0])
        d = fr.solve(two, lambda s: None, 60.0, 1, 0.15, first=two)
        r = [float(np.hypot(*d.shape.chain(f)[:-1, 1:].T).mean()) for f in (0, 1)]
        ell = lambda q: math.hypot(lam, 2 * math.pi * q)  # noqa: E731
        want = brentq(lambda q: w * q / ell(q) - (0.75 - q) / ell(0.75 - q), 0.0, 0.5)
        print(f"太さ 1 と 0.5 の管が巻き合う（張力 {w:g} と 1）: {d.why}、軸からの離れ {r[0]:.3f} / {r[1]:.3f}、つり合いの式から {want:.3f} / {0.75 - want:.3f}")
    fr.Free = keep


if __name__ == "__main__":
    np.seterr(all="ignore")
    sys.path.insert(0, HERE)
    checks()
