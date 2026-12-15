"""Task 096: Task 095's solver with its three slow parts in C (`kernel.c`), and the silks growing.

Nothing of what is solved changes: the same function, the same updates, the same rounds. Importing this module puts `Fast`
and `windings` in `free`'s place for this process (Task 094's `maru_kit` does the like); 095's files are not changed.

- `Fast._piece`: the overlaps; `Fast.descend`: 095's L-BFGS with the two loops in C and the points kept from one update to
  the next; `windings`: each pair of silks walked over its own nodes only (095 walks every pair over all silks' nodes).
- `grow`: Task 088's loop over the sizes (x 1.1 a step, a size left at 2% overlap or after 8 rounds, jammed at 25%) with
  the nodes free. 095's `fun` takes pairs farther than 1 as no limit to a step; thinner silks need their own size there.
"""
from __future__ import annotations

import ctypes
import hashlib
import math
import os
import subprocess
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
REPO = os.path.dirname(_SCRIPTS)
BUILD = os.path.join(REPO, ".build", "task096")
sys.path.insert(0, _HERE)
sys.path.insert(1, os.path.join(_SCRIPTS, "task095"))
import free as fr  # noqa: E402

GROW_STEP, GROW_ROUNDS, GROW_TARGET, JAMMED = 1.1, 8, 0.02, 0.25        # Task 078's (braid.py)
GROW_ITERATIONS = 1000


def _built() -> ctypes.CDLL:
    src = os.path.join(_HERE, "kernel.c")
    with open(src, "rb") as f:
        name = os.path.join(BUILD, f"kernel-{hashlib.sha256(f.read()).hexdigest()[:12]}.dylib")
    if not os.path.exists(name):
        os.makedirs(BUILD, exist_ok=True)
        tmp = f"{name}.{os.getpid()}"
        subprocess.run(["/usr/bin/clang", "-O3", "-mcpu=apple-m1", "-fno-math-errno", "-fassociative-math", "-fno-signed-zeros", "-fno-trapping-math",
                        "-shared", "-o", tmp, src, "-lm"], check=True)
        os.replace(tmp, name)
    return ctypes.CDLL(name)


_LIB = _built()
_D, _I32, _I64 = (np.ctypeslib.ndpointer(dtype=t, flags="C_CONTIGUOUS") for t in (np.float64, np.int32, np.int64))
_LIB.contacts.restype = ctypes.c_double
_LIB.contacts.argtypes = [_D, _I32, _I32, _D, _D, _I32, _I32, _D, ctypes.c_int64, ctypes.c_int64, ctypes.c_double, ctypes.c_double,
                          ctypes.c_double, _D, _D, ctypes.POINTER(ctypes.c_double)]
_LIB.windings.restype = None
_LIB.windings.argtypes = [_D, _I64, _I64, _D, ctypes.c_int64, ctypes.c_double, ctypes.c_double, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64, _D]
_LIB.two_loops.restype = None
_LIB.two_loops.argtypes = [_D, _D, _D, _D, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64, ctypes.c_int64]
_LIB.relief.restype = None
_LIB.relief.argtypes = [_D, _I64, ctypes.c_int64, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_int64, ctypes.c_int64, _D, _I64]
WIND_THREADS = 4
_windings095 = fr.windings
Free095 = fr.Free


def windings(sh: fr.Shape, x0: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x1 = x0 + sh.L
    owner, sign, data = [], [], []
    at0, at1 = np.zeros((sh.silks, 2)), np.zeros((sh.silks, 2))
    for f in range(sh.silks):
        line = sh.followed(f, 3)
        for a, b, s in fr._pieces(line):
            q = line[a:b + 1][::s]
            if q[-1, 0] <= x0 or q[0, 0] >= x1 or q[-1, 0] - q[0, 0] < 1e-12:
                continue
            owner.append(f)
            sign.append(float(s))
            data.append(q)
            for x, at in ((x0, at0), (x1, at1)):
                if q[0, 0] - 1e-12 <= x <= q[-1, 0] + 1e-12:
                    at[f] = [np.interp(x, q[:, 0], q[:, 1]), np.interp(x, q[:, 0], q[:, 2])]
    off = np.concatenate([[0], np.cumsum([len(q) for q in data])]).astype(np.int64)
    p = np.ascontiguousarray(np.concatenate(data), dtype=np.float64)
    own, sg, n = np.array(owner, dtype=np.int64), np.array(sign, dtype=np.float64), len(data)
    cut = [int(round(n * (1.0 - math.sqrt(1.0 - k / (4 * WIND_THREADS))))) for k in range(4 * WIND_THREADS + 1)]

    def part(ab):
        out = np.zeros((sh.silks, sh.silks))
        _LIB.windings(p, off, own, sg, n, x0, x1, sh.silks, ab[0], ab[1], out)
        return out
    out = sum(fr._pool(WIND_THREADS).map(part, list(zip(cut[:-1], cut[1:]))))
    np.fill_diagonal(out, 0.0)
    return out, at0, at1


class Fast(fr.Free):
    """Task 095's problem, its overlaps in C."""

    def take(self, sh: fr.Shape) -> None:
        super().take(sh)
        self.a32, self.b32 = self.a2.astype(np.int32), self.b2.astype(np.int32)

    def listed(self, q: np.ndarray) -> dict:
        c = super().listed(q)
        if "i32" not in c:
            # in the order of the first segment: the memory is walked through, not jumped about in
            at = np.argsort(c["i"], kind="stable")
            for k in ("i", "j", "lam"):
                c[k] = np.ascontiguousarray(c[k][at])
            c["i32"], c["j32"] = c["i"].astype(np.int32), c["j"].astype(np.int32)
            c["force"] = np.zeros(len(at))
        return c

    def contacts(self, q: np.ndarray):
        c = self.listed(q)
        n, m = self.n, len(c["i"])
        mid = 0.5 * (q[self.a2] + q[self.b2])
        half = 0.5 * np.linalg.norm(q[self.b2] - q[self.a2], axis=1)
        half[n:] = half[:n]
        extra = float(self.pair_lam.max()) / self.mu if len(self.pair_lam) else 0.0
        cut = np.linspace(0, m, self.threads + 1).astype(int)

        def piece(ab):
            g, low = np.zeros_like(q), ctypes.c_double()
            val = _LIB.contacts(q, self.a32, self.b32, half, mid, c["i32"], c["j32"], c["lam"], ab[0], ab[1], self.dia, self.mu, extra, g, c["force"],
                                ctypes.byref(low))
            sl = slice(ab[0], ab[1])
            return val, g, low.value, (c["i"][sl], c["j"][sl], None, c["force"][sl])
        parts = list(zip(cut[:-1], cut[1:]))
        return list(fr._pool(self.threads).map(piece, parts)) if self.threads > 1 else [piece(parts[0])]

    def points(self, v: np.ndarray) -> np.ndarray:
        kept = getattr(self, "_kept", None)
        if kept is not None and kept[0] is v:
            return kept[1]
        q = np.ascontiguousarray(super().points(v))
        self._kept = (v, q)
        return q

    def fun(self, v: np.ndarray) -> tuple[float, np.ndarray]:
        val, g = super().fun(v)
        self.near = min(self.near, self.dia)
        return val, g

    def descend(self, v: np.ndarray, iterations: int, ftol: float = 1e-11, window: int = 100):
        """095's `descend`, the same updates: the two loops in C."""
        self._kept = None
        val, g = self.fun(v)
        near, q0 = self.near, self.points(v)
        cap_m, n = fr.MEMORY, len(v)
        S, Y, rho = np.zeros((cap_m, n)), np.zeros((cap_m, n)), np.zeros(cap_m)
        last, m = -1, 0
        vals, margin, why, it = [val], math.inf, "回数", 0
        self.best = v
        for it in range(1, iterations + 1):
            d = -g
            if m:
                _LIB.two_loops(d, S, Y, rho, cap_m, last, m, n)
            else:
                d *= min(1.0, 1.0 / max(1e-12, float(np.abs(g).max()))) * 0.01
            slope = float(g @ d)
            if slope >= 0.0:
                last, m = -1, 0
                d = -g * 1e-4
                slope = float(g @ d)
            t = 1.0
            far = math.sqrt(float(((self.points(v + d) - q0) ** 2).sum(axis=1).max()))
            cap = min(fr.STEP, 0.45 * near)
            if far > cap:
                t = cap / far * 0.999
            ok = False
            for _ in range(25):
                w = v + t * d
                q = self.points(w)
                move = math.sqrt(float(((q - q0) ** 2).sum(axis=1).max()))
                if move > cap:
                    t *= 0.9 * cap / move
                    continue
                new, gn = self.fun(w)
                if new <= val + 1e-4 * t * slope:
                    ok = True
                    break
                b = -slope * t * t / (2.0 * max(1e-300, new - val - slope * t))
                t = min(0.5 * t, max(0.1 * t, b))
            if not ok:
                if m:
                    last, m = -1, 0
                    continue
                why = "下がらない"
                break
            margin = min(margin, near - 2.0 * move)
            s, y = w - v, gn - g
            sy = float(s @ y)
            if sy > 1e-10 * float(np.linalg.norm(s) * np.linalg.norm(y)):
                last, m = (last + 1) % cap_m, min(m + 1, cap_m)
                S[last], Y[last], rho[last] = s, y, 1.0 / sy
            v, val, g, near, q0 = w, new, gn, self.near, q
            self.best = v
            vals.append(val)
            if len(vals) > window and vals[-window - 1] - val < ftol * window * abs(val):
                why = "落ち着いた"
                break
        self._kept = None
        return v, val, it, margin, why

    def _keep(self, i, j, lam) -> None:
        super()._keep(i, j, lam)
        self._kept = None


fr.Free, fr.windings = Fast, windings


def relief(lines: np.ndarray, side: int, x0: float, x1: float, cell: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Task 093's `report_stiff.relief` (there the cell is the module's CELL): (x, y, height, silk) seen from `side`."""
    r = 0.5
    ys = np.arange(lines[..., 1].min() - r, lines[..., 1].max() + r, cell)
    xs = np.arange(x0, x1, cell)
    pts, who = [], []
    for g, line in enumerate(lines):
        d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.arange(0.0, d[-1], cell / 2.0)
        p = np.stack([np.interp(at, d, line[:, c]) for c in range(3)], axis=1)
        p = p[(p[:, 0] > x0 - r) & (p[:, 0] < x1 + r)]
        pts.append(p)
        who.append(np.full(len(p), g, dtype=np.int64))
    p = np.concatenate(pts)
    p[:, 2] *= side
    high, silk = np.full((len(xs), len(ys)), -np.inf), np.full((len(xs), len(ys)), -1, dtype=np.int64)
    _LIB.relief(np.ascontiguousarray(p), np.concatenate(who), len(p), r, cell, x0, float(ys[0]), len(xs), len(ys), high, silk)
    return xs, ys, high, silk


# --------------------------------------------------------------------------------- the silks growing

class Stopped(RuntimeError):
    def __init__(self, why: str, shape: fr.Shape, size: float) -> None:
        super().__init__(why)
        self.why, self.shape, self.size = why, shape, size


def sizes_from(shrink: float) -> list[float]:
    """Task 088's."""
    out, d = [], shrink
    while d < 1.0 - 1e-9:
        out.append(d)
        d *= GROW_STEP
    return out


def grow(sh: fr.Shape, shrink: float, log, limit: float, threads: int, s_max: float = fr.S_MAX, spring: float = fr.SPRING,
         first: fr.Shape | None = None, keep=None) -> tuple[fr.Shape, list, float]:
    """The silks from `shrink` to the last size under 1 (d_f): (the shape, a dict a size, seconds). Full size is 095's `solve`."""
    clock = time.perf_counter()
    prob = Fast(sh, s_max, spring, threads, clock + limit)
    first, v, rows = first or sh, prob.start(), []
    for dia in sizes_from(shrink):
        prob.dia, prob.mu = dia, fr.MU_START
        prev, margin, its = math.inf, math.inf, 0
        for r in range(1, GROW_ROUNDS + 1):
            try:
                v, _, k, m, _ = prob.descend(v, GROW_ITERATIONS)
            except fr.OutOfTime:
                raise Stopped("time", prob.shape_of(prob.best), dia) from None
            margin, its = min(margin, m), its + k
            pen = prob.overlap(v)
            prob.update(v)
            res = prob.respaced(v)
            margin = min(margin, dia - pen - 2.0 * res.moved)
            v = prob.start()
            if pen <= GROW_TARGET * dia:
                break
            if pen > 0.25 * prev and prob.mu < fr.MU_MAX:
                prob.mu = min(fr.MU_MAX, prob.mu * fr.MU_GROWTH)
            prev = pen
        shape = prob.shape_of(v)
        tw = fr.twist(shape, first)
        rows.append(dict(size=dia, rounds=r, iterations=its, overlap=pen, sum=float(shape.lengths().sum()), twist=tw[1], margin=margin,
                         nodes=len(shape.p), seconds=time.perf_counter() - clock))
        log(f"    silks {dia:.3f} d_f: {r} rounds, {its} iterations, overlap {pen:.1e}, sum {rows[-1]['sum']:.2f}, nodes {len(shape.p)}, wound otherwise "
            f"{tw[1]} ({tw[0]:.2f}), margin {margin:.2f}, {rows[-1]['seconds']:.0f} s so far")
        if keep is not None:
            keep(shape, rows)
        if pen > JAMMED * dia:
            raise Stopped("jammed", shape, dia)
        if tw[1] or margin <= 0.0:
            raise Stopped("passed", shape, dia)
    return prob.shape_of(v), rows, time.perf_counter() - clock
