"""Task 134: is 変わり唐八つ組 another braid than 唐八つ組? Task 125's `wound.py` (the eight threads as a word of crossings, its Burau matrices' characteristic polynomials) on both, in either order
of figures 3 and 4, and on what each becomes when it is turned, turned over or mirrored.

    .build/task075/venv/bin/python Scripts/task134/wound.py             # the hands' first shapes against each other
    .build/task075/venv/bin/python Scripts/task134/wound.py NAME ...    # solves: each silk of a bundle with its like in the other seven

**What counts as the same cord.** The signature is that of the closed braid, so it does not change when the cord is turned about its axis, begun at another figure, or turned end for end
(read from the other end every crossing keeps its hand, and the matrices are the transposes): `main` tries all three on the word itself rather than trust that. Seen in a mirror a cord is
another one, so the mirrored ones are put beside too. **Two that differ are two braids; two that agree would still have to be shown to be one.**
How often two threads go round each other tells nothing here: it is the same for every pair of 変わり唐八つ組 and 唐八つ組 (`hands.py`).
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base

one, fr, hd = base.one, base.fr, base.hd
w125 = base.by_path("wound125", "task125", "wound.py")                  # reads this folder's `base`
of_hands, of_solve, of_lines, signature, word = w125.of_hands, w125.of_solve, w125.of_lines, w125.signature, w125.word
TITLES = {"book": "変わり唐八つ組（本の順）", "swap": "変わり唐八つ組、【4】を先に", "kara": "唐八つ組（本の順）", "kara_swap": "唐八つ組、【4】を先に"}


def kinds() -> dict[str, tuple]:
    out = {}
    for o, t in TITLES.items():
        out[t] = of_hands(o)
        out[t + "、鏡に映したもの"] = of_hands(o, mirrored=True)
    out["変わり唐八つ組、上を外側に通した読み"] = of_hands("book", "outside")
    out["唐八つ組、上を外側に通した読み"] = of_hands("kara", "outside")
    return out


def lines_of(order: str, dans: int = 1) -> tuple[list[np.ndarray], float]:
    sh = hd.first_shape(2.0, dans, order)
    return [sh.followed(y, 3) for y in range(sh.silks)], sh.L


def about(line: np.ndarray, deg: float) -> np.ndarray:
    a = np.radians(deg)
    return np.column_stack([line[:, 0], line[:, 1] * np.cos(a) - line[:, 2] * np.sin(a), line[:, 1] * np.sin(a) + line[:, 2] * np.cos(a)])


def turned_ways(order: str) -> dict[str, tuple]:
    """The same cord held otherwise: every one should have the signature of the first."""
    lines, L = lines_of(order)
    over = lambda axis: [(l * (np.array([-1.0, 1.0, -1.0]) if axis == "y" else np.array([-1.0, -1.0, 1.0])))[::-1] + np.array([3 * L, 0.0, 0.0]) for l in lines]  # noqa: E731
    return {"そのまま": of_lines(lines, L), **{f"軸のまわりに {d}° 回す": of_lines([about(l, d) for l in lines], L) for d in (90, 180, 270)},
            "3手目から始める": of_lines([l - np.array([2 * L / 7, 0.0, 0.0]) for l in (m[m[:, 0] > 2 * L / 7] for m in lines)], L),
            "天地を返す（縁を軸に）": of_lines(over("y"), L), "天地を返す（広い面に垂直な軸で）": of_lines(over("z"), L)}


def of_run(name: str) -> str:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    n = sh.silks // hd.YARNS
    got, bad = of_solve(sh, n)
    said = {t: sum(v[0] == s[0] for v in got) for t, s in kinds().items()}
    return f"{name}: 読めた {len(got)} / {n} 組（残り {bad} は、後戻りする絹糸を真っすぐにできない）、" + "、".join(f"{t} と同じ {v}" for t, v in said.items() if v)


def main() -> None:
    ks = kinds()
    print("| | " + " | ".join(str(k + 1) for k in range(len(ks))) + " | 交わりの符号の和 |\n|" + "---|" * (len(ks) + 2))
    for i, (t, s) in enumerate(ks.items()):
        print(f"| {i + 1} {t} | " + " | ".join("同じ" if s[0] == q[0] else "違う" for q in ks.values()) + f" | {s[1]:+d} |")
    print()
    for o in ("book", "kara"):
        ways = turned_ways(o)
        print(f"{TITLES[o]}を持ちかえても符号が変わらないか: " + "、".join(f"{t} {'同じ' if v == ks[TITLES[o]] else '違う'}" for t, v in ways.items()))
    a, b = ks[TITLES["book"]][0], ks[TITLES["kara"]][0]
    print(f"2つの組みで違う係数の数（{len(w125.TS)} つの t、9 つずつ）: " + "・".join(str(sum(p != q for p, q in zip(x, y))) for x, y in zip(a, b)))


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) == 1:
        main()
    else:
        with ProcessPoolExecutor(3) as pool:
            for out in pool.map(of_run, sys.argv[1:]):
                print(out, flush=True)
