"""Task 140: the solves of 十二金剛返し組 against the lines of the instructions, beside the uniform 十二金剛組 S (Task 138's 12A, the app's) and the photo of p.42.

    .build/task075/venv/bin/python Scripts/task140/judge.py along NAME ...       # by dan from the hand-over: thickness, section, hollow, the bands, the turn of a dan, how far from the uniform cord
    .build/task075/venv/bin/python Scripts/task140/judge.py apart NAME ...       # how far the threads' middles are from the first one's
    .build/task075/venv/bin/python Scripts/task140/judge.py beside NAME ...      # the photo over every one, each as the photo's colours have it
    .build/task075/venv/bin/python Scripts/task140/judge.py sides NAME           # one from six sides over half a turn
    .build/task075/venv/bin/python Scripts/task140/judge.py others               # the thickness, section and hollow of 八つ金剛返し and 十六金剛返し from their exports, by the same rule
    .build/task075/venv/bin/python Scripts/task140/judge.py back                 # how far from a hand-over each of the three 返し is a uniform S or Z again, from the exports by one rule
    .build/task075/venv/bin/python Scripts/task140/judge.py file                 # the turn of a dan read from the written file alone, S and Z

The measuring is Tasks 112's, 137's and 139's; what is this braid's own: three colours, k x 60 deg clockwise of the first and again over against it. NAME: silks_step_lam1.85, ... in .build/task140/runs/
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import base

hd, fr, one, gl, tn = base.hd, base.fr, base.one, base.gl, base.turned
AS = {"朱": (0.93, 0.47, 0.33), "サーモン": (0.95, 0.62, 0.50), "灰みの藤": (0.85, 0.77, 0.68)}             # as p.42's photo shows them (Task 130's)
_own = hd.FIGURE
hd.FIGURE = hd.RECIPE_COLOURS = {y: "132 桃" for y in range(hd.YARNS)}                                      # Task 137's `peek` wants its own colours' names as it is read
pk = base.by_path("peek", "task137", "peek.py")
hd.FIGURE = _own
lk = pk.lk
lk.COLOURINGS["recipe"] = tuple(AS[hd.FIGURE[y]] for y in range(hd.YARNS))
pk.PHOTOS["recipe"] = ("_photo42.png", "教科書 p.42 の頭（頁のまま、右が房）")
al = base.by_path("along", "task137", "along.py")
a112, sh129 = al.al, al.sh129
al.EVEN, al.LAM = base.EVEN, base.LAM


def slopes(c, colours: int = 3) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Task 137's, for `colours` colours round half the cord."""
    xs, _, yarn, wide = a112.surface(c)
    cells = c.dan / (xs[1] - xs[0])
    ray = 2.0 * np.pi * np.arange(a112.TURNS) / a112.TURNS
    k = np.where(yarn < 0, 0, yarn // 2 % colours)
    z = np.where(yarn < 0, 0.0, np.exp(1j * (2.0 * ray + 2.0 * np.pi / colours * k))).mean(axis=1) * np.exp(-2j * c.psi * xs / c.L)
    z = a112.running(z.real, cells) + 1j * a112.running(z.imag, cells)
    phase = np.unwrap(np.angle(z)) / 2.0
    gain = math.pi * round((phase[-1] - phase[0]) / math.pi)
    closed = np.concatenate([phase[-1:] - gain, phase, phase[:1] + gain])
    rate = (closed[2:] - closed[:-2]) / (2.0 * (xs[1] - xs[0])) + c.psi / c.L
    mean = a112.running(wide.mean(axis=1), cells)
    return xs, mean, np.degrees(np.arctan2(1.0, -mean / 2.0 * rate)), np.degrees(rate) * c.dan


al.slopes = slopes


def _one(nm: str) -> str:
    np.seterr(all="ignore")
    e_sh, e_g = fr.load(al.EVEN)
    evens = [al.as_cord("S", e_sh, e_g), al.as_cord("Z", e_sh, e_g, True)]
    e_ms = [a112.middles(c) for c in evens]
    ew = slopes(evens[0])[1].mean()
    half = pk.load(nm)[0]
    sh, g = al.load(nm)
    c, unit = al.as_cord(nm, sh, g), float(g["unit"])
    ys = np.asarray(g["yarn_of"]).astype(int)
    ms = a112.middles(c)
    x, w, s, t = slopes(c)
    turn = c.L / 2.0
    at = turn + al.AT * c.dan
    far = [al._unlike((c, ms, evens[int(a > turn)], e_ms[int(a > turn)], a)) for a in at]
    fine = np.arange(288) / 288 * sh.L
    q = al.cuts(sh, unit, fine)
    read = lambda v, a, over=fine / unit: float(np.interp(a, over, v))  # noqa: E731
    a_dan = lambda v, a: float(np.mean([read(v, (a + d) % c.L) for d in np.linspace(-0.5, 0.5, 13) * c.dan]))  # noqa: E731
    out = [f"\n**{nm}**（1 工程 ÷ 幅 {c.L / w.mean():.2f}）", "", "| 持ち替えから（段） | 幅 ÷ 一様 | 帯の傾き | 1 段で回る角 | 幅 ÷ 厚さ | 軸の比 | 軸のまわりの空き | 入る丸 | 一様な形とのずれ |", "|" + "---|" * 9]
    for d, a, f in zip(al.AT, at, far):
        out.append(f"| {d:+.1f} | {read(w, a, x) / ew:.3f} | {read(s, a, x):.0f}° | {read(t, a, x):+.1f}° | {a_dan(q['ratio'], a):.3f} | {a_dan(q['axes'], a):.3f} | {a_dan(q['hole'], a):.2f} | {a_dan(q['room'], a):.2f} | {f:.3f} D |")
    plain = np.abs(np.abs(x - turn) - 3.0 * c.dan) < c.dan              # the two dan in the middle of S and of Z
    out.append(f"一様な所（S・Z の中ほど 2 段）の幅 ÷ 一様な十二金剛 S: {w[plain].mean() / ew:.3f}（{w[plain].min() / ew:.3f}〜{w[plain].max() / ew:.3f}）、1 工程の全部で {w.min() / ew:.3f}〜{w.max() / ew:.3f}")
    r = math.degrees(tn.reading(half, ys))
    out.append(f"S の中ほど 2 段の 1 段の角 {r:+.2f}°。返し目（Z → S）からの高さごと: " + "、".join(f"{p:g} 段 {v:+.1f}°" for p, v, _ in tn.along(half, ys)))
    out.append(f"切り口ごと（1 工程を 288）: 幅 ÷ 厚さ 中央値 {np.median(q['ratio']):.3f}・最大 {q['ratio'].max():.3f}（持ち替えから {(fine[q['ratio'].argmax()] / unit - turn) / c.dan:+.1f} 段）、軸の比 中央値 {np.median(q['axes']):.3f}・最大 "
               f"{q['axes'].max():.3f}、軸のまわりの空き {q['hole'].min():.2f}〜{q['hole'].max():.2f} D、入る丸 {q['room'].min():.2f}〜{q['room'].max():.2f} D")
    w2, t2 = al.across(sh, 160)
    out.append(f"外形の主軸（1 工程まるごと）: 幅 {w2 / unit:.3f} D、厚さ {t2 / unit:.3f} D、比 **{w2 / t2:.3f}**")
    back = [float(x[i]) for i in np.flatnonzero(np.sign(t[:-1]) != np.sign(t[1:]))]
    out.append("帯が折り返す高さ（持ち替えから、段）: " + "、".join(f"{((b - turn) / c.dan + 6) % 12 - 6:+.2f}" for b in back))
    return "\n".join(out)


def along(names: list[str]) -> None:
    e_sh, e_g = fr.load(al.EVEN)
    _, ew, es, et = slopes(al.as_cord("S", e_sh, e_g))
    ec = al.cuts(e_sh, float(e_g["unit"]), np.arange(24) / 24 * e_sh.L)
    print(f"一様な十二金剛 S（138 の A、λ {base.LAM} D）: 幅 {ew.mean():.3f} D、帯の傾き {es.mean():.1f}°、1 段で回る角 {et.mean():+.2f}°、幅 ÷ 厚さ {np.median(ec['ratio']):.3f}（最大 {ec['ratio'].max():.3f}）、軸の比 "
          f"{np.median(ec['axes']):.3f}（最大 {ec['axes'].max():.3f}）、軸のまわりの空き {np.median(ec['hole']):.2f} D、入る丸の直径 {np.median(ec['room']):.2f} D")
    with ProcessPoolExecutor(3) as pool:
        for text in pool.map(_one, names):
            print(text)


def _file(nm: str, task: str):
    sys.path.insert(0, os.path.join(base._SCRIPTS, "task097"))
    import read as rd
    return rd.load(nm, os.path.join(base._SCRIPTS, f"task{task}", "export"))


def others() -> None:
    """From the exports: the mean over a dan at the hand-over (and the largest of all cuts) and in the plain part."""
    print("| 組み | 太さ: 返し目 ÷ 一様な所 | 軸の比: 一様な所 → 返し目（切り口の最大） | 軸のまわりの空き: 一様な所 → 返し目（いちばん狭い所） | 外形の主軸の比 |\n|" + "---|" * 5)
    here = os.path.join(base._SCRIPTS, "task140", "export", "juni-kongo-gaeshi-12.json")
    for nm, task, dans in (("yatsu-kongo-gaeshi-8", "112", 6), ("juroku-kongo-gaeshi-16", "139", 6)) + ((("juni-kongo-gaeshi-12", "140", 6),) if os.path.exists(here) else ()):
        s = _file(nm, task)
        unit = 1.0 / float(s.head["silkDiameter"])
        sh = fr.from_chains([np.asarray(p, float) * unit for p in s.lines], np.asarray(s.next), 0.0, s.length * unit)
        x = np.arange(288) / 288
        q = al.cuts(sh, unit, x * sh.L)
        dan = 1.0 / (2 * dans)
        off = np.minimum(np.abs(x - 0.5), np.minimum(x, 1.0 - x))       # the hand-overs are at the middle and the end
        turn, plain = off < 0.5 * dan, np.abs(off - 0.25) < dan
        w2, t2 = al.across(sh, 160)
        m = lambda k, w: float(q[k][w].mean())  # noqa: E731,B023
        print(f"| {s.head['name']}（{dans} 段ずつ） | {m('wide', turn) / m('wide', plain):.3f} | {m('axes', plain):.2f} → {m('axes', turn):.2f}（{q['axes'].max():.2f}） | {m('hole', plain):.2f} → {m('hole', turn):.2f} D（{q['hole'].min():.2f}） | {w2 / t2:.3f} |")


def _yarns(s, unit_dan: float, at: np.ndarray) -> np.ndarray:
    """The yarns' middles over the cut at each height, about their own middle, D: of a written section laid end to end."""
    rd = sys.modules["read"]
    laid = [(rd.placed(line, s, k), rd.thread_of(s, k)[int(n)] - 1) for k in range(-3, 4) for n, line in zip(s.yarn, s.lines)]
    m = tn.middles(np.concatenate([p for p, _ in laid]), np.concatenate([np.full(len(p), y) for p, y in laid]), at, 0.15 * unit_dan)
    return m - m.mean(axis=1, keepdims=True)


def back() -> None:
    """The smallest the yarns' middles can be off the uniform braid's, over every height and every turn of that: rms, D. Which yarn is which is left free."""
    from scipy.optimize import linear_sum_assignment
    away = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    print("| 組み | " + " | ".join(f"{a:g} 段" for a in away) + " |\n|" + "---|" * (len(away) + 1))
    for nm, task, even, e_task in (("yatsu-kongo-gaeshi-8", "112", "yatsu-kongo-s-8", None), ("juroku-kongo-gaeshi-16", "139", "juroku-kongo-s-16", "139"), ("juni-kongo-gaeshi-12", "140", "juni-kongo-s-12", "139")):
        s = _file(nm, task)
        e = _file(even, e_task) if e_task else sys.modules["read"].load(even, os.path.join(base._SCRIPTS, "..", "Kumihimo", "Resources", "BraidSections"))
        dan = s.length / 12
        plain = _yarns(e, dan, np.arange(24) / 24 * float(e.head["pitch"]))
        turns = np.exp(1j * np.arange(72) * math.pi / 36)

        def off(places: np.ndarray, like: np.ndarray) -> float:
            best = 9.0
            for u in like:
                rough = np.abs(places[None, :, None] - u[None, None, :] * turns[:, None, None]).min(axis=2).sum(axis=1)
                for k in np.argsort(rough)[:3]:
                    i, j = linear_sum_assignment(np.abs(places[:, None] - u[None] * turns[k]))
                    c = (places[i] * u[j].conj()).sum()
                    best = min(best, float(np.sqrt((np.abs(places[i] - u[j] * c / abs(c)) ** 2).mean())))
            return best

        said = []
        for a in away:                                                              # either side of the hand-over in the middle; S one side, Z the other, whichever is nearer
            both = _yarns(s, dan, 0.5 * s.length + np.array([-a, a]) * dan)
            each = [min(off(p, plain), off(p.conj(), plain)) for p in both]
            said.append(f"{each[0]:.2f}・{each[1]:.2f}")
        print(f"| {s.head['name']} | " + " | ".join(said) + " |")


def file() -> None:
    s = _file("juni-kongo-gaeshi-12", "140")
    q = np.concatenate([np.asarray(p, float) + [k * s.length, 0, 0] for k in (-1, 0, 1) for p in s.lines])
    y = np.concatenate([np.full(len(p), int(n) - 1) for _ in range(3) for n, p in zip(s.yarn, s.lines)])
    dan = float(s.head["pitch"])
    for what, at, guess in (("S", 2.0, base.TURN), ("Z", 8.0, -base.TURN)):
        v = np.degrees(tn.turn_at(q, y, dan, dan * (at + (np.arange(12) + 0.5) / 12), math.radians(guess)))
        print(f"{what} の中ほど 2 段: 1 段 {v.mean():+.2f}°（高さごとに {v.min():+.2f}〜{v.max():+.2f}°）")


def sides(name: str) -> str:
    degs = [30.0 * k for k in range(6)]
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(pk._strip, [(name, d) for d in degs]))
    return pk.stacked([(f"{name}, {d:g} deg", g) for d, g in zip(degs, got)], f"sides-{name}.png", 9.0)


def beside(names: list[str]) -> str:
    """The photo (its round is 6.6 widths, the solve's 4.6: they agree about a turn, not over a round, so nothing is laid on anything), the uniform S and every solve from two sides."""
    ph = pk.photo()[::-1, ::-1]                                      # 天 to the right, as in the drawn ones: the tassel is at 地 (`ends.py`)
    jobs = [(nm, d) for nm in names for d in (0.0, 90.0)]
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(pk._strip, jobs))
    strips = [("教科書 p.42 の頭（回して天を右に。房は左。撚り糸で、片道が約 10 段）", ph)] + [(f"{nm}、{d:g}° の側", im) for (nm, d), im in zip(jobs, got)]
    return pk.stacked(strips, "beside.png", 12.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, args = sys.argv[1], sys.argv[2:]
    if what == "along":
        along(args)
    elif what == "apart":
        al.apart(args)
    elif what == "sides":
        print(sides(args[0]))
    elif what == "beside":
        print(beside(args))
    else:
        dict(others=others, back=back, file=file)[what]()
