"""Task 111: every shape the other beginnings came to, beside the one in the app.

    .build/task075/venv/bin/python Scripts/task111/against.py table [yotsu ...]      # the tables of the brief, a braid each
    .build/task075/venv/bin/python Scripts/task111/against.py shapes yotsu kaku      # how many shapes the solves are (every two laid on each other: the braids of more points take over ten minutes each)
    .build/task075/venv/bin/python Scripts/task111/against.py known                  # the measures on shapes whose answer is known
    .build/task075/venv/bin/python Scripts/task111/against.py times                  # how long the solves took

- **E**: the sum of w x length (w = 1 but for 十六金剛ねじり). **Came to**: the app's shape again (`SAME`), another one, or one whose bundles are wound otherwise within. By `LINE` or more shorter than the app's it is a 短い形 (in bold).
- **apart** (Task 099's `laid_on`): the two cords laid on each other as near as they go (turned, moved along; a braid whose turn is 0 may stand anywhere beside the axis, so both
  are centred first), then every place of a yarn's middle to the same yarn's middle of the other: mean and largest, D. Silks the same way where the bundles are laid alike.
- **flat**: the widest of the cord's widths seen from all round over the narrowest, its slow turn taken off (`FORMAT.md`'s `outline`). **lambda / width**: one cycle over the widest.
- **lean**: the 目 near the middle of the outline, seen from 24 sides (Task 096's `eyes_of`): the angle of their long axis from the cord's, without its sign, the median (a quarter
  and three quarters). One way of reading for all six braids, not the photos' readings: those are each braid's own (`photo.py`).
- **checks** (Task 105's, put right): the overlap; the nearest two silks, up to four sections on; pairs of yarns' silks wound otherwise than in the app's.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import again as ag  # noqa: E402

fa, fr, pu, so, rv = ag.fa, ag.fr, ag.pu, ag.so, ag.rv
sys.path.insert(0, os.path.join(fa._SCRIPTS, "task096"))
ag.rv_zero()
sys.modules.setdefault("zero", sys.modules["zero099"])
c99 = rv.ss.by_path("compare099", "task099", "compare.py")
ey = rv.ss.by_path("eyes096", "task096", "eyes.py")

LINE = -1e-3
SAME = 0.02                             # D: silks no farther apart than this on the mean, the app's shape come back to (the control, the pushes and the turned beginnings lie at 0.019 at most)
ONE = 0.05                              # D: silks no farther apart than this everywhere are one shape (the solves have a gap there)
BEGAN = {"app": "アプリの形", "same": "今の解（対照）", "other": "敷き方が逆の解", "more": "束を 1 回多く回して敷く", "less": "束を 1 回少なく回して敷く", "tight": "0.9 λ に詰めて戻す", "tight2": "0.8 λ に詰めて戻す",
         "loose": "1.25 λ に広げて戻す", "loose2": "1.5 λ に広げて戻す", "noise1": "ばらばらに 0.3 ずらす", "noise2": "ばらばらに 0.4 ずらす", "noise3": "ばらばらに 0.49 ずらす",
         "pull": "一部の糸を半分の力にして戻す", "push": "横の糸を 2 倍の力（w = 1）にして戻す", "turn+5": "ねじの角 +5°", "turn-5": "ねじの角 −5°"}
for _k in range(1, 6):
    BEGAN |= {f"lap{_k}_{t}": f"{_k + 1} 周目: {BEGAN[t]}" for t in ("tight", "tight2", "loose", "loose2")}


def untwisted(p: np.ndarray, psi: float, L: float) -> np.ndarray:
    a = -psi * p[:, 0] / L
    c, s = np.cos(a), np.sin(a)
    return np.column_stack([p[:, 0], c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]])


def widths(sh: fr.Shape, unit: float) -> tuple[float, float]:
    """(the widest, the narrowest) of the widths seen from all round, D."""
    p = np.concatenate([untwisted(sh.chain(f), sh.psi, sh.L) for f in range(sh.silks)])
    t = np.radians(np.arange(0.0, 180.0, 1.0))
    ext = np.ptp(p[:, 1:] @ np.stack([np.cos(t), np.sin(t)]), axis=0) + 1.0
    return float(ext.max()) / unit, float(ext.min()) / unit


def lean(sh: fr.Shape, yarn_of: np.ndarray) -> np.ndarray:
    found = ey.eyes_of(sh, np.asarray(yarn_of), max(3, int(math.ceil(4.0 * 4.0 * 4.5 / sh.L))))
    return np.abs([f.nar.lean for f in found])


def centred(sh: fr.Shape) -> fr.Shape:
    if sh.psi != 0.0:
        return sh
    return fr.Shape(sh.p - np.array([0.0, *sh.p[:, 1:].mean(axis=0)]), sh.off, sh.src, sh.psi, sh.L)


def yarns_wound(a: fr.Shape, ya: np.ndarray, b: fr.Shape, yb: np.ndarray) -> tuple[int, int, float]:
    """Pairs of silks of two yarns wound otherwise in a than the same two yarns' in b; pairs of one yarn (None where the numbers of silks differ); the farthest from whole."""
    (wa, ra), (wb, rb) = so.linked(a), so.linked(b)
    d = np.triu(np.abs(wa - wb) > 0.5, 1)
    one = ya[:, None] == ya[None, :]
    return int((d & ~one).sum()), int((d & one).sum()), max(ra, rb)


@dataclass
class Got:
    tag: str
    done: str
    energy: float
    off: float                          # of the app's
    core: tuple                         # mean, largest, D
    silk: tuple                         # the same of the silks, or None
    wide: float
    thin: float
    per: float
    psi: float
    lean: np.ndarray
    overlap: float
    near: float
    two: int
    one: int
    whole: float
    margin: float
    rounds: int
    seconds: float


def look(job: tuple[str, str]) -> Got:
    np.seterr(all="ignore")
    name, tag = job
    was, g0 = ag.now(name)
    y0, unit = np.asarray(g0["yarn_of"]), float(g0["unit"])
    sh, g = (was, g0) if tag == "app" else fr.load(ag.path_of(name, tag))
    y, w = np.asarray(g["yarn_of"]), ag.weights(name, y0)
    e, e0 = pu.energy(sh, w), pu.energy(was, w)
    two, one, whole = yarns_wound(sh, y, was, y0)
    if tag == "app":
        core, silk = (0.0, 0.0), (0.0, 0.0)
    else:
        r = c99.laid_on(centred(sh), centred(was), y, y0, False)
        core = (float(r["core"].mean()) / unit, float(r["core"].max()) / unit)
        silk = (float(r["silk"].mean()) / unit, float(r["silk"].max()) / unit) if one == 0 and "silk" in r else None
    wide, thin = widths(sh, unit)
    rounds = json.loads(g["rounds"])
    return Got(tag, str(g["done"]), e, e / e0 - 1.0, core, silk, wide, thin, float(g0["lam"]) / wide, math.degrees(sh.psi), lean(sh, y), rounds[-1]["overlap"], min(so.apart(sh)), two, one, whole,
               float(g.get("margin", math.nan)), len(rounds), float(g.get("seconds", math.nan)))


def tags(name: str) -> list[str]:
    """The app's shape and every solve of the braid's own problem that ended (one broken off while it ran is left out)."""
    return ["app"] + [t for t in BEGAN if t != "app" and os.path.exists(ag.path_of(name, t)) and fr.load(ag.path_of(name, t))[1]["done"] != "running"]


def came_to(r: Got) -> str:
    if r.tag == "app":
        return "—"
    if r.one:
        return "束の中の巻き方が違う形"
    return "今の形" if r.silk is not None and r.silk[0] <= SAME else "別の形"


def sound(r: Got) -> bool:
    return r.done == "settled" and r.two == 0 and r.near > 0.999 and r.overlap <= fr.TARGET / 2


def row(name: str, r: Got) -> str:
    free = not ag.BRAIDS[name].held
    q = np.percentile(r.lean, (25, 50, 75)) if len(r.lean) else (math.nan,) * 3
    silk = "—" if r.silk is None else f"{r.silk[0]:.3f} / {r.silk[1]:.3f}"
    bold = "**" if r.off <= LINE else ""
    return (f"| {BEGAN[r.tag]} | {came_to(r)} | {r.energy:.2f} | {bold}{100 * r.off:+.3f}%{bold} | {r.core[0]:.3f} / {r.core[1]:.3f} | {silk} | {r.wide / r.thin:.3f} | {r.per:.3f} | "
            + (f"{r.psi:+.2f}° | " if free else "") + f"{q[1]:.1f}°（{q[0]:.0f}〜{q[2]:.0f}） | {'通る' if sound(r) else '**通らない**（' + r.done + '）'} |")


def table(names: list[str]) -> None:
    """The tables, and under each the worst of its checks."""
    for name in names:
        free, e = not ag.BRAIDS[name].held, "Σwℓ" if name == "neji" else "Σℓ"
        print(f"\n**{ag.BRAIDS[name].title}**\n\n| 始めた所 | 着いた形 | {e}（d_f） | 今の解との差 | 糸の芯の離れ 平均 / 最大（D） | 絹糸の離れ 平均 / 最大（D） | 幅 ÷ 厚さ | λ ÷ 幅 | " + ("ねじの角 | " if free else "")
              + "目の傾き 中央値（25〜75%） | 検査 |\n|" + "---|" * (10 + free))
        with ProcessPoolExecutor(6) as pool:
            got = list(pool.map(look, [(name, t) for t in tags(name)]))
        for r in got:
            print(row(name, r))
        print(f"\n検査の一番悪い値: めり込み {max(r.overlap for r in got):.1e}、絹糸どうしの最短 {min(r.near for r in got):.4f}、糸どうしの巻き方の違う組 {max(r.two for r in got)}。解いた回 {min(r.rounds for r in got[1:])}〜{max(r.rounds for r in got[1:])}、"
              f"1 本 {min(r.seconds for r in got[1:]):.0f}〜{max(r.seconds for r in got[1:]):.0f} 秒", flush=True)


def between(job: tuple[str, str, str]) -> float:
    """The farthest two shapes' silks lie apart (D), one laid on the other; inf where their bundles are laid otherwise."""
    np.seterr(all="ignore")
    name, s, t = job
    (a, ga), (b, gb) = (ag.now(name) if v == "app" else fr.load(ag.path_of(name, v)) for v in (s, t))
    ya, yb = np.asarray(ga["yarn_of"]), np.asarray(gb["yarn_of"])
    if yarns_wound(a, ya, b, yb)[1]:
        return math.inf
    r = c99.laid_on(centred(a), centred(b), ya, yb, False)
    return float(r["silk"].max()) / float(ga["unit"]) if "silk" in r else math.inf


def shapes(names: list[str]) -> None:
    """How many shapes the beginnings came to: two are one where every silk of the one lies within `ONE` of its own in the other, and so are two that are each one with a third."""
    for name in names:
        own = tags(name)
        pairs = [(i, j) for i in range(len(own)) for j in range(i)]
        d = np.full((len(own),) * 2, 0.0)
        with ProcessPoolExecutor(3) as pool:
            for (i, j), v in zip(pairs, pool.map(between, [(name, own[i], own[j]) for i, j in pairs], chunksize=4)):
                d[i, j] = d[j, i] = v
        group = list(range(len(own)))
        for i, j in pairs:
            if d[i, j] <= ONE:
                a, b = group[i], group[j]
                group = [min(a, b) if v in (a, b) else v for v in group]
        kinds = [[t for t, g in zip(own, group) if g == k] for k in sorted(set(group))]
        near = sorted(d[i, j] for i, j in pairs)
        print(f"\n**{ag.BRAIDS[name].title}**: {len(own) - 1} 本の解が {len(kinds)} 通り（アプリの形を含む）。" + "。".join("、".join(BEGAN[t] for t in k) for k in kinds))
        print("  離れの並び（D）: " + " ".join(f"{v:.3f}" for v in near), flush=True)


def known() -> None:
    """Straight threads in a 4 x 2 block: 4 wide, 2 thick; laid on itself turned 20 degrees and moved; with every thread moved by 0.1."""
    x = np.linspace(0.0, 6.0, 61)
    pts = [(i - 1.5, j - 0.5) for i in range(4) for j in range(2)]
    make = lambda d: fr.from_chains([np.column_stack([x, np.full(61, u + d * math.cos(k)), np.full(61, v + d * math.sin(k))]) for k, (u, v) in enumerate(pts)], np.arange(8), 0.0, 6.0)  # noqa: E731
    a = make(0.0)
    print(f"幅・厚さ {widths(a, 1.0)[0]:.3f}（対角 {math.hypot(3, 1) + 1:.3f}）・{widths(a, 1.0)[1]:.3f}（答え 2）")
    r = c99.laid_on(centred(a), centred(make(0.1)), np.arange(8), np.arange(8), False)
    print(f"8 本をそれぞれ別の向きに 0.1 ずらした形との離れ: 平均 {r['core'].mean():.3f}、最大 {r['core'].max():.3f}（答え 0.1 より少し小さい）")
    print(f"巻き方: 自分どうし {yarns_wound(a, np.arange(8), a, np.arange(8))}")


def times() -> None:
    total = 0.0
    for name in ag.BRAIDS:
        own = [(nm[len(name) + 1:-4], fr.load(os.path.join(ag.RUNS, nm))[1]) for nm in sorted(os.listdir(ag.RUNS)) if nm.startswith(name + "_") and nm != f"{name}_app.npz"]
        bad = [t for t, g in own if g["done"] == "running"]
        own = [(t, g) for t, g in own if g["done"] != "running"]
        s = [float(g.get("seconds", 0.0)) for _, g in own]
        total += sum(s)
        late = [f"{t}（{g['done']}）" for t, g in own if g["done"] != "settled"]
        print(f"{ag.BRAIDS[name].title}: {len(own)} 本、{sum(s) / 60:.0f} 分（1 本 {min(s):.0f}〜{max(s):.0f} 秒）" + (f"、落ち着かなかったもの: {'、'.join(late)}" if late else "")
              + (f"、途中で止めたもの: {'、'.join(bad)}" if bad else "") if own else f"{name}: —")
    print(f"合わせて {total / 3600:.1f} 時間（並べて走らせた本数ぶんを足したもの）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, more = sys.argv[1], sys.argv[2:]
    if what in ("table", "shapes"):
        dict(table=table, shapes=shapes)[what](more or list(ag.BRAIDS))
    else:
        dict(known=known, times=times)[what]()
