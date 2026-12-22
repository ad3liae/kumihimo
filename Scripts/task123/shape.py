"""Task 123: the shape of the solves of 江戸八つ組 in numbers, beside 角八つ組 and 八つ金剛 S as exported, by the same code.

    .build/task075/venv/bin/python Scripts/task123/shape.py              # every settled silk solve (turn 0), then the two exported braids
    .build/task075/venv/bin/python Scripts/task123/shape.py NAME ...     # these solves only (.build/task123/runs/NAME.npz)

**The section** (Task 101's `square.Section`: the outline r(theta) of cuts square to the axis, the silks' balls of their thickness): its waves of 2, 4 and 8 over its mean
radius, of the mean outline and of single cuts (the median), and the width through the corners over the width through the sides (`角 ÷ 辺`, a circle 1). How round it is.

**The two helices** (`helices`): the threads that go clockwise (the odd numbers) and those that go anticlockwise (the even). For each, the yarns' middles (the mean of a
yarn's silks across it, `centres`) over a dan: their mean radius (D), how far they go in and out (the range of the radius, D), the turn a dan (must be +-90 deg: a thread
moves two places of eight), and the slope of the line from the axis, atan(r dtheta / dx) at the mean radius. **Whether the two are each other's mirror**: the two groups'
numbers side by side (the braid is its own mirror image half a dan along, `hands.py`, so they ought to be the same).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import one  # noqa: E402

sys.path.insert(0, os.path.join(_HERE, "..", "task101"))
import square as sq  # noqa: E402   (Task 101's section measures)

sys.path.insert(0, os.path.join(_HERE, "..", "task097"))
import read as rd  # noqa: E402

fr = one.fr
EXPORTS = {"kaku-yatsu-8": os.path.join(_HERE, "..", "task101", "export"), "yatsu-kongo-s-8": rd.EXPORT}
NAMES = {"kaku-yatsu-8": "角八つ組（101 の書き出し）", "yatsu-kongo-s-8": "八つ金剛 S（097 の書き出し）"}


def waves(s: sq.Section) -> dict:
    out = {}
    for k in (2, 4, 8):
        out[k] = (float(abs(sq.wave(s.mean, k))), float(np.median(np.abs(sq.wave(s.r, k)))))
    q0, q = s.ratios()
    degs, wide = s.widths()
    out["ratio"] = (q0, float(np.median(q)))
    out["wide"] = (float(wide.min()), float(wide.max()))
    return out


def centres(sh: fr.Shape, yarn_of: np.ndarray, steps: int = 200) -> dict[int, np.ndarray]:
    """yarn -> (steps, 3): the mean of its silks at the same share of their length along one section from where each begins (silk thickness units)."""
    out: dict[int, list] = {}
    for f in range(sh.silks):
        line = sh.followed(f, 1)
        u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.linspace(0.0, u[-1], steps)
        out.setdefault(int(yarn_of[f]), []).append(np.stack([np.interp(at, u, line[:, k]) for k in range(3)], axis=1))
    return {y: np.mean(v, axis=0) for y, v in out.items()}


def helices(sh: fr.Shape, yarn_of: np.ndarray, unit: float, lam: float) -> dict[str, tuple[float, float, float, float]]:
    """'odd' / 'even' -> (mean radius D, range of the radius D, turn a dan deg, slope from the axis deg)."""
    c = centres(sh, yarn_of)
    mid = np.concatenate(list(c.values())).mean(axis=0) * np.array([0.0, 1.0, 1.0])
    out = {}
    for name, ys in (("odd", [y for y in c if y % 2 == 0]), ("even", [y for y in c if y % 2 == 1])):          # thread number y + 1
        rs, ranges, turns = [], [], []
        for y in ys:
            p = c[y] - mid
            r = np.hypot(p[:, 1], p[:, 2])
            th = np.unwrap(np.arctan2(p[:, 2], p[:, 1]))
            rs.append(r.mean())
            ranges.append(np.ptp(r))
            turns.append(math.degrees(th[-1] - th[0]))
        r0 = float(np.mean(rs)) / unit
        turn = float(np.mean(turns))
        slope = math.degrees(math.atan(r0 * math.radians(abs(turn)) / lam))
        out[name] = (r0, float(np.mean(ranges)) / unit, turn, slope)
    return out


def row(title: str, s: sq.Section, h: dict | None) -> str:
    w = waves(s)
    cells = [title] + [f"{w[k][0]:.4f} / {w[k][1]:.4f}" for k in (2, 4, 8)] + [f"{w['ratio'][0]:.3f} / {w['ratio'][1]:.3f}", f"{w['wide'][0]:.2f}〜{w['wide'][1]:.2f}"]
    if h:
        cells += [f"{h[g][0]:.2f}・{h[g][1]:.2f}・{h[g][2]:+.1f}°・{h[g][3]:.1f}°" for g in ("odd", "even")]
    else:
        cells += ["", ""]
    return "| " + " | ".join(cells) + " |"


HEADER = ("| 解 | 2倍の波: 平均の外形 / 切り口ごと | 4倍の波 | 8倍の波 | 角 ÷ 辺 | 横から見た幅（D） | 右回りの4本（奇数）: 半径・出入り・1段の回り・軸からの傾き | 左回りの4本（偶数）: 同じ |\n"
          "|---|---|---|---|---|---|---|---|")


def ours(names: list[str]) -> None:
    print(HEADER)
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        lam = float(g["lam"])
        if nm.startswith("tubes_"):                                        # a yarn one tube of D: the unit is 1, the yarns the silks (two dans: 16)
            unit, yarn_of, title = 1.0, np.arange(sh.silks) % 8, f"{lam:g} D、管（{nm}）"
        else:
            unit, yarn_of = float(g["unit"]), np.asarray(g["yarn_of"])
            tag = nm[len("silks_"):nm.index("_lam")]
            title = f"{lam:g} D、{dict(own='ねじる', least='ねじらない')[str(g['way'])]}" + ("" if tag.endswith("_zero") else f"（{tag}）")
        s = sq.Section(sh, unit, yarn_of)
        print(row(title, s, helices(sh, yarn_of, unit, lam * (2 if "_d2_" in nm else 1))), flush=True)


def exported() -> None:
    for name, folder in EXPORTS.items():
        sec = rd.load(name, folder)
        thick = float(sec.head["silkDiameter"])
        sh = fr.from_chains([p / thick for p in sec.lines], sec.next, sec.turn, sec.length / thick)
        s = sq.Section(sh, 1.0 / thick, sec.yarn - 1, cuts=2 * sq.CUTS)
        print(row(f"{NAMES[name]}、{sec.length:.2f} D", s, None), flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    import look
    if sys.argv[1:]:
        ours(sys.argv[1:])
    else:
        ours([nm for nm, _, _ in look.silk_solves()])
        exported()


def cuts(names: list[str], out: str, cuts_a: int = 4) -> None:
    """The cuts square to the axis, `cuts_a` of them along a dan, of each solve side by side (rows the solves): every silk a disc where it crosses, the colour of
    its thread (the recipe book's: odd salmon, even pale), 60 px a D. .build/task123/peek/<out>.png"""
    from PIL import Image, ImageDraw
    import look
    px = 60
    rows = []
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        unit, yarn_of = float(g["unit"]), np.asarray(g["yarn_of"])
        col = (np.array(look.COLOURINGS["recipe"]) * 255).astype(int)
        mid = np.concatenate([sh.followed(f, 1)[:-1] for f in range(sh.silks)]).mean(axis=0) * np.array([0.0, 1.0, 1.0])
        lines = [sh.followed(f, 3) - mid for f in range(sh.silks)]
        size = int(6.0 * px)
        row = Image.new("RGB", (size * cuts_a, size), (158, 158, 153))
        d = ImageDraw.Draw(row)
        for k in range(cuts_a):
            x0 = sh.L * (1.0 + k / cuts_a)
            for f, p in enumerate(lines):
                near = np.abs(p[:, 0] - x0) < 0.5
                for q in p[near]:
                    rad = math.sqrt(max(0.25 - (q[0] - x0) ** 2, 0.0)) / unit * px
                    cx, cy = size * k + size / 2 + q[1] / unit * px, size / 2 - q[2] / unit * px
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(v) for v in col[yarn_of[f]]))
            d.text((size * k + 6, 4), f"{nm.replace('silks_', '')}  x = {k}/{cuts_a} dan", fill=(0, 0, 0))
        rows.append(row)
    im = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        im.paste(r, (0, y))
        y += r.height
    os.makedirs(look.PEEK, exist_ok=True)
    im.save(os.path.join(look.PEEK, out + ".png"))
