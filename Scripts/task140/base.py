"""Task 140: Task 137's solver (half a round as the section, its end in the mirror: `Scripts/task137/glide.py`) and Task 139's (`turned.py`, `silks.py`) on the twelve threads of 十二金剛返し組.
Import this before anything of theirs. Everything goes to .build/task140/.

    .build/task075/venv/bin/python Scripts/task140/base.py       # half a round against the hands' whole one, the gradient, the turn's reading on Task 138's uniform cord

What 16 threads had for themselves in those files and is put in its place here: the hands (`hands.py`), the mirror's own line (`axis_of`), and in `base139`'s stead this module: the uniform cord the
turn is compared with (Task 138's 12A, 十二金剛組 S at 1.85 D, which the app has), the dan's length and turn.
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402   (this braid's: what `glide`, `one` and the rest find under the name)

sys.path.insert(1, os.path.join(_SCRIPTS, "task137"))
_spec = importlib.util.spec_from_file_location("base137", os.path.join(_SCRIPTS, "task137", "base.py"))
b137 = importlib.util.module_from_spec(_spec)
sys.modules["base137"] = b137
_spec.loader.exec_module(b137)
sys.path[:] = [_HERE] + [p for p in sys.path if p != _HERE]             # Task 137's puts its own folder first
if b137.hd is not hd:
    raise ImportError("Task 137's solver has not taken this braid's hands")
one, two, fr, fa, so, wd, gl, bu = b137.one, b137.two, b137.fr, b137.fa, b137.so, b137.wd, b137.gl, b137.bu
N, D, YARN_OF, by_path, parted, JYU129 = b137.N, b137.D, b137.YARN_OF, b137.by_path, b137.parted, b137.JYU129
REPO = fa.REPO
HOME = b137.HOME = one.BUILD = os.path.join(REPO, ".build", "task140")
one.RUNS = os.path.join(HOME, "runs")
os.makedirs(one.RUNS, exist_ok=True)
LAM, DANS, TURN = 1.85, 6, -29.2                                        # D; dan each way; deg a dan of S (Task 138's uniform cord)
EVEN = os.path.join(REPO, ".build", "task138", "solves", "12A", "runs", "silks_loose_least_lam1.85.npz")
THEIRS, SOLVES138, ours = one.RUNS, os.path.join(REPO, ".build", "task138", "solves"), lambda: None
gl.axis_of = lambda dans, book: math.radians(hd.slit_angle(0.5 * (18 + dans)))       # the mirror n -> 18 + dans - n (24 - n for six): S's first figure is Z's
sys.modules["base"] = sys.modules["base139"] = sys.modules[__name__]
turned = by_path("turned", "task139", "turned.py")


def main() -> None:
    sh = gl.first_half(LAM, DANS, "textbook")
    gap = max(float(np.linalg.norm(sh.chain(y)[-1] - sh.ends()[y])) for y in range(sh.silks))
    w, hand = gl.whole(sh), hd.first_shape(LAM, hd.word(DANS))
    print("半工程の行き先 " + " ".join(f"{y + 1}→{g + 1}" for y, g in enumerate(sh.src)) + f"、継ぎ目 {gap:.0e}、1 工程で全部戻る {np.array_equal(w.src, np.arange(hd.YARNS))}、"
          f"手順の 1 工程と巻き方の違う組 {gl._twist(w, hand)[1]} / {hd.YARNS * (hd.YARNS - 1) // 2}")
    sh = fr.resampled(gl.first_half(3.0, 4, "textbook"), 0.2, cubic=False).shape
    one.use(sh.silks, "glide")
    p = gl.Glide(sh, 0.2, threads=2)
    p.dia = 0.6
    rng = np.random.default_rng(1)
    v = p.start()
    v[:-1] += 0.02 * rng.standard_normal(len(v) - 1)
    g = p.fun(v)[1]
    worst = 0.0
    for _ in range(4):
        d = np.append(rng.standard_normal(len(v) - 1), 0.0)
        d /= np.linalg.norm(d)
        num = (p.fun(v + 1e-5 * d)[0] - p.fun(v - 1e-5 * d)[0]) / 2e-5
        worst = max(worst, abs(num - g @ d) / abs(num))
    print(f"勾配と差分のずれ {worst:.1e}")
    sh, g = fr.load(EVEN)
    ys, back = np.asarray(g["yarn_of"]).astype(int), np.argsort(sh.src)
    own = []
    for k in range(-2, 4):                                              # a section on, the silk is another's
        t = ys.copy()
        for _ in range(abs(k)):
            t = t[back] if k > 0 else t[sh.src]
        own.append(np.repeat(t, sh.count))
    q = np.concatenate([sh.image(sh.p, k) if k else sh.p for k in range(-2, 4)])
    r = turned.turn_at(q, np.concatenate(own), sh.L, sh.L * (np.arange(12) + 0.5) / 12)
    print(f"一様な十二金剛 S（138 の A）: 解の角 {math.degrees(sh.psi):+.3f}°、返しの角の読み方では {math.degrees(r.mean()):+.3f}°（高さごとの幅 {math.degrees(np.ptp(r)):.3f}°）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
