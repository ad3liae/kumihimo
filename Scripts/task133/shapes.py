"""Task 133: what the solves look like in numbers: how round, how bumpy, the lines each pair makes and how long their 目 are, how much thread each pair takes, how far two solves lie apart.

    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/shapes.py [NAME ...]         # width, roundness, bumps, hollow: every settled silk solve of the ladders (or those)
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/shapes.py stitches NAME ...  # the 目 of each pair: how many a dan, how long, how wide, how they lean, whether they make a line; the thread each pair takes
    .build/task075/venv/bin/python Scripts/task133/shapes.py three KUSARI TSUKUSHI             # 丸四つ組 as exported and those two solves in one table
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/shapes.py cuts NAME ...      # cut square to the axis, .build/task133/<braid>/peek/cuts-NAME.png
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/shapes.py apart NAME ...     # how far the bundles' middles are from the first one's, laid on it, and from the first one's own mirror (`hands.in_itself`)

- **width / thickness**: along the outline's own two axes, the whole section's (Task 125's `across`, which called 丸四つ組 1.02 and 綾杉組 1.03 round); and cut by cut (`measured`, Task 129's: a cut takes in
  whichever 目 stand out just there, so a bumpy cord is never round by it). **The hollow**: Task 129's.
- **bumps**: the outline's width along the cord, seen from twelve sides: the widest over the narrowest, their mean. A smooth rod has 1.
- **the 目** (`skin`): the cord's surface unrolled, in cells of `CELL` D: in each the thread whose silk stands farthest out. A 目 is the cells of one thread that hang together, `LEAST` D2 or more;
  a piece shorter than `BIT` D, where a thread shows once more beside its 目, is told apart (切れ端);
  its length is its extent along the cord, its width its area over its length, its lean the direction it spreads most in (／ +, 天 at the right, seen from outside).
- **a line**: each pair has two, over against each other. The columns (angles) whose cells are most often the pair's are its line; `own` is the share of those cells that are the pair's, in the half of the
  columns that have most.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.ndimage import label
from scipy.optimize import minimize
from scipy.spatial import cKDTree

import base
import peek as pk

one, two, fr, hd, fa, lk = base.one, base.two, base.fr, base.hd, base.fa, pk.lk
s130 = base.by_path("shapes130", "task130", "shapes.py")                # reads this folder's `base` and `peek`
s125 = base.by_path("shapes125", "task125", "shapes.py")                # ... and `read_photos`
s130.EXPORTS = {"八つ金剛組 S": ("maru-yotsu-4", "task097")}              # the export its tables and pictures set beside a solve: 丸四つ組 here (`cuts` says so)
CELL, LEAST, BIT = 0.03, 0.12, 1.5
WHO = [hd.WAY_OF[y] for y in range(hd.YARNS)]
QUARTER = {"縦": "横", "横": "縦", "左斜め": "右斜め", "右斜め": "左斜め"}      # what `hands.in_itself` lays on what


def centred(sh: fr.Shape) -> fr.Shape:
    """A section that does not turn may stand anywhere across: its middle on the axis."""
    if abs(sh.psi) > 1e-9:
        return sh
    return fr.Shape(sh.p - sh.p.mean(axis=0) * np.array([0.0, 1.0, 1.0]), sh.off, sh.src, sh.psi, sh.L)


def load(name: str, order: str | None = None) -> tuple[fr.Shape, float, np.ndarray, dict]:
    where = one.RUNS if order is None else os.path.join(base.HOME, order, "runs")
    sh, g = fr.load(os.path.join(where, name + ".npz"))
    return centred(sh), float(g["unit"]), pk.yarns(sh, g), g


s130.load = load


def bumps(sh: fr.Shape, unit: float) -> float:
    """The outline's width along the cord, widest over narrowest, the mean of twelve sides."""
    lines = np.concatenate(lk.lines_of(sh, 3))
    lines = lines[(lines[:, 0] > sh.L - 1.0) & (lines[:, 0] < 2 * sh.L + 1.0)]
    out = []
    near = [(np.abs(lines[:, 0] - x) < 0.5, x) for x in np.linspace(sh.L, 2 * sh.L, 97)[:-1]]
    for d in range(0, 180, 15):
        v = lines[:, 1] * math.cos(math.radians(d)) + lines[:, 2] * math.sin(math.radians(d))
        wide = []
        for on, x in near:                                              # the silks are balls of 1: how far out they reach at x
            r = np.sqrt(0.25 - (lines[on, 0] - x) ** 2)
            wide.append((v[on] + r).max() - (v[on] - r).min())
        out.append(max(wide) / min(wide))
    return float(np.mean(out))


HEAD = ("| 解 | 1段 / D（運ぶ糸） | 外形の幅 / D | 1段 ÷ 幅 | 主軸の 幅・厚さ / D、幅 ÷ 厚さ | 外形 1番広い向き ÷ 狭い向き | 切り口ごとの 幅 ÷ 厚さ 中央値・最大 | 表面の凹凸（長手に見て 1番広い ÷ 狭い） | 軸のまわりの空き / D | 芯のそばに入る円 / D |\n|" + "---|" * 10)


def row(title: str, lam: float, sh: fr.Shape, unit: float, yarn: np.ndarray, many: int) -> str:
    m = s130.measured(sh, unit)
    span = lambda v: f"{np.median(v):.2f}（{v.min():.2f}〜{v.max():.2f}）"  # noqa: E731
    w = float(m["ws"].mean())
    wide, thick, _ = s125.across(sh, unit, yarn)
    return (f"| {title} | {lam:g}（{many} 本、1本あたり {lam / many:.3f}） | {w:.3f} | {lam / w:.3f} | {wide:.2f}・{thick:.2f}、**{wide / thick:.3f}** | {m['ws'].max() / m['ws'].min():.3f} | {np.median(m['ratio']):.3f}・{m['ratio'].max():.3f} | "
            f"{bumps(sh, unit):.3f} | {span(m['hole'])} | {span(m['room'])} |")


def table(names: list[str]) -> None:
    import read_photos as rp
    print(HEAD)
    for nm in names or [n for n, _, _ in rp.ladders()]:
        sh, unit, yarn, g = load(nm)
        print(row(nm, float(g["lam"]), sh, unit, yarn, 2 * len(hd.BOOK[base.ORDER])), flush=True)


def three(kusari: str, tsukushi: str) -> None:
    print(HEAD)
    sh, unit, yarn, head = s130.exported("maru-yotsu-4", "task097")
    print(row("丸四つ組（書き出し）", float(head["pitch"]), centred(sh), unit, yarn, 4), flush=True)
    for order, nm in (("kusari", kusari), ("tsukushi", tsukushi)):
        sh, unit, yarn, g = load(nm, order)
        print(row(f"{hd.TITLE[order]}（{nm}）", float(g["lam"]), sh, unit, yarn, 2 * len(hd.BOOK[order])), flush=True)


# ------------------------------------------------------------------------------------------- the 目

def skin(sh: fr.Shape, unit: float, yarn: np.ndarray, sections: int = 3) -> tuple[np.ndarray, int]:
    """(who is outermost: (columns along the cord over `sections` sections, columns round), -1 where nothing is; columns a section)."""
    lines = lk.lines_of(sh, sections + 2)
    long, reach = sh.L / unit, 0.5 / unit
    r0 = float(np.mean([lk.width_of(sh, d) / unit for d in range(0, 180, 30)])) / 2.0
    nx, nt = int(round(long / CELL)), int(round(2 * math.pi * r0 / CELL))
    points, owner = [], []
    for f, p in enumerate(lines):
        q = p / unit
        t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        at = np.arange(0.0, t[-1], 0.7 * CELL)
        q = np.stack([np.interp(at, t, q[:, c]) for c in range(3)], axis=1)
        q = q[(q[:, 0] > long - reach) & (q[:, 0] < (sections + 1) * long + reach)]
        points.append(q)
        owner.append(np.full(len(q), yarn[f]))
    q, owner = np.concatenate(points), np.concatenate(owner)
    r, th = np.hypot(q[:, 1], q[:, 2]), np.arctan2(q[:, 2], q[:, 1])
    keep = r > 0.35 * r0
    q, r, th, owner = q[keep], r[keep], th[keep], owner[keep]
    deep, who = np.full(nx * sections * nt, -np.inf), np.full(nx * sections * nt, -1)
    k = int(reach / CELL) + 1
    ii, jj = np.floor((q[:, 0] - long) / CELL).astype(int), np.floor(th / (2 * math.pi) * nt).astype(int)
    for dx in range(-k, k + 1):
        for dt in range(-k, k + 1):
            off = (dx * dx + dt * dt) * CELL * CELL
            if off >= reach ** 2:
                continue
            i, h = ii + dx, r + math.sqrt(reach ** 2 - off)
            ok = (i >= 0) & (i < nx * sections)
            at, h, o = i[ok] * nt + (jj[ok] + dt) % nt, h[ok], owner[ok]
            order = np.argsort(h)                                       # of several on one cell the last written is the highest
            at, h, o = at[order], h[order], o[order]
            top = np.full(len(deep), -np.inf)
            top[at] = h
            whose = np.full(len(deep), -1)
            whose[at] = o
            better = top > deep
            deep[better], who[better] = top[better], whose[better]
    return who.reshape(nx * sections, nt), nx


def grains(who: np.ndarray, nx: int) -> list[dict]:
    """The 目 whose middle lies in the middle section."""
    out, nt = [], who.shape[1]
    twice = np.concatenate([who, who], axis=1)                          # round the back
    for y in range(hd.YARNS):
        lab, n = label(twice == y)
        for k in range(1, n + 1):
            i, j = np.nonzero(lab == k)
            if len(i) * CELL * CELL < LEAST or j.min() == 0 or j.max() == 2 * nt - 1 or not nt // 2 <= j.mean() < nt // 2 + nt or not nx <= i.mean() < 2 * nx:
                continue
            x, t = (i - i.mean()) * CELL, (j.mean() - j) * CELL         # the angle grows downward, seen from outside with 天 at the right (`draw.seen`)
            c = np.cov(np.stack([x, t]))
            out.append(dict(pair=WHO[y], long=(i.max() - i.min() + 1) * CELL, area=len(i) * CELL * CELL, lean=0.5 * math.degrees(math.atan2(2 * c[0, 1], c[0, 0] - c[1, 1]))))
    return out


def stitches(names: list[str]) -> None:
    for nm in names:
        sh, unit, yarn, g = load(nm)
        who, nx = skin(sh, unit, yarn)
        got, lam = grains(who, nx), float(g["lam"])
        length = np.array([np.linalg.norm(np.diff(sh.followed(f, 1), axis=0), axis=1).sum() for f in range(sh.silks)]) / unit
        pair_of = np.array([WHO[int(y)] for y in yarn])
        print(f"\n**{nm}**（λ {lam:g} D）\n\n| 組 | 1段の目の数（2本の線の合計） | 目の長さ（長手、D。1つずつ） | 切れ端（{BIT:g} D より短い） | 平均 | ÷ λ | 目の幅（面積 ÷ 長さ、D） | 目の傾き（／ が正） | 線の真ん中で自分の色の割合 | 1段に使う糸の長さ ÷ λ |\n|" + "---|" * 10)
        mask = np.array([[WHO[y] == p for y in range(hd.YARNS)] + [False] for p in hd.PAIRS])
        mine = mask[:, who[nx:2 * nx]].mean(axis=1)                     # (pair, column round): how often it is that pair's
        top, used = mine.argmax(axis=0), {}
        for k, p in enumerate(hd.PAIRS):
            q = sorted((v for v in got if v["pair"] == p and v["long"] >= BIT), key=lambda v: -v["long"])
            bits = [v["long"] for v in got if v["pair"] == p and v["long"] < BIT]
            longs, own = [v["long"] for v in q], np.sort(mine[k][top == k])[::-1]
            used[p] = float(length[pair_of == p].mean())
            print(f"| {p} | {len(q)} | " + "・".join(f"{v:.2f}" for v in longs) + " | " + ("・".join(f"{v:.2f}" for v in bits) or "—") + f" | {np.mean(longs):.2f} | {np.mean(longs) / lam:.3f} | {np.mean([v['area'] / v['long'] for v in q]):.2f} | "
                  + "・".join(f"{v['lean']:+.0f}°" for v in q) + f" | {own[:max(1, len(own) // 2)].mean():.2f}（{(top == k).mean() * 360:.0f}° ぶん） | {used[p] / lam:.3f} |")
        straight, slant = ([v["long"] for v in got if v["long"] >= BIT and (v["pair"] in ("縦", "横")) == up] for up in (True, False))
        print(f"\n目の長さ 斜め ÷ 縦横 = {np.mean(slant) / np.mean(straight):.2f}（一番短い斜め {min(slant):.2f} D、一番長い縦横 {max(straight):.2f} D）。"
              f"糸の長さ 縦横 ÷ 斜め = {(used['縦'] + used['横']) / (used['左斜め'] + used['右斜め']):.3f}。何も無い所 {float((who[nx:2 * nx] < 0).mean()):.4f}")
        ring = [list(hd.PAIRS)[k] for k in top]
        print("線の順（ひと回り）: " + "・".join(p for p, before in zip(ring, ring[-1:] + ring[:-1]) if p != before))


# ------------------------------------------------------------------------------------------- two solves

def middles(sh: fr.Shape, unit: float, yarn: np.ndarray, a: int = 120) -> np.ndarray:
    """Every bundle's middle over two sections (where its thread is home again), the cord's turn taken out, D: (8, n, 3)."""
    out = []
    for y in range(hd.YARNS):
        silks = []
        for f in np.flatnonzero(yarn == y):
            q = np.asarray(sh.followed(int(f), 2)) / unit
            t = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            silks.append(np.stack([np.interp(np.linspace(0.0, t[-1], 2 * a + 1), t, q[:, c]) for c in range(3)], axis=1))
        m = np.mean(silks, axis=0)
        turn = -sh.psi / (sh.L / unit) * m[:, 0]
        out.append(np.stack([m[:, 0], np.cos(turn) * m[:, 1] - np.sin(turn) * m[:, 2], np.sin(turn) * m[:, 1] + np.cos(turn) * m[:, 2]], axis=1))
    return np.array(out)


def onto(ref: np.ndarray, it: np.ndarray, lam: float) -> tuple[np.ndarray, float, float]:
    """(how far every point of `it`'s middles is from the nearest of the same pair's in `ref`, D; the turn, deg, and the slide, D, that lay them closest)."""
    trees = {}
    for p in hd.PAIRS:
        q = np.concatenate([np.stack([np.interp(np.linspace(0, len(c) - 1, 8 * len(c)), np.arange(len(c)), c[:, k]) for k in range(3)], axis=1) for y, c in enumerate(ref) if WHO[y] == p])
        trees[p] = cKDTree(np.concatenate([q + [k * lam, 0, 0] for k in range(-3, 4)]))

    def off(v: np.ndarray) -> np.ndarray:
        c, s = np.cos(v[1]), np.sin(v[1])
        rot = np.array([[1.0, 0, 0], [0, c, s], [0, -s, c]])
        return np.concatenate([trees[WHO[y]].query(it[y] @ rot + [v[0], v[2], v[3]])[0] for y in range(hd.YARNS)])
    best = min((minimize(lambda v: float(np.mean(off(v) ** 2)), np.array([x, 0.0, 0.0, 0.0]), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-7, maxiter=400)) for x in (0.0, 0.2, -0.2)), key=lambda r: r.fun)
    return off(best.x), math.degrees(best.x[1]), float(best.x[0])


def apart(names: list[str]) -> None:
    sh, unit, yarn, g = load(names[0])
    ref, lam = middles(sh, unit, yarn), float(g["lam"])
    said = lambda d: f"{math.sqrt(np.mean(d ** 2)):.3f} | {np.quantile(d, 0.95):.3f} | {d.max():.3f}"  # noqa: E731
    print(f"{names[0]} に重ねた束の芯のずれ（D。紐のねじは戻してから）\n\n| 解 | 1段のねじ | 二乗平均 | 95% | 最大 | 重ねるのに回した角・ずらした長さ |\n|---|---|---|---|---|---|")
    swap, free = np.empty_like(ref), list(range(hd.YARNS))
    for y in range(hd.YARNS):                                           # the mirrored thread stands for one of the pair it lies on
        z = next(z for z in free if WHO[z] == QUARTER[WHO[y]])
        free.remove(z)
        swap[z] = hd.in_itself(ref[y], 0.0) + [2 * lam + lam * hd.its_own_mirror(base.ORDER) / len(hd.BOOK[base.ORDER]), 0.0, 0.0]
    d, turn, slide = onto(ref, swap, lam)
    print(f"| 自身の鏡（軸に垂直な鏡に映し、90° 回す） | {-math.degrees(sh.psi):+.2f}° | {said(d)} | {turn:+.2f}°・{slide:+.3f} |", flush=True)
    for nm in names[1:]:
        s2, u2, y2, g2 = load(nm)
        d, turn, slide = onto(ref, middles(s2, u2, y2) * [lam / float(g2["lam"]), 1.0, 1.0], lam)
        many = max(1, round(s2.L / u2 / float(g2["lam"])))
        print(f"| {nm} | {math.degrees(s2.psi) / many:+.2f}° | {said(d)} | {turn:+.2f}°・{slide:+.3f} |", flush=True)


def cuts(names: list[str]) -> str:
    """Task 130's, whose last strip is an export: here 丸四つ組's, and its title said so."""
    path = s130.cuts(names)
    im = s130.Image.open(path)
    d, top = s130.ImageDraw.Draw(im), im.height - (6 * 60 + 28 + 6)
    d.rectangle((0, top, im.width, top + 27), fill=(158, 158, 153))
    d.text((6, top + 2), "丸四つ組（書き出し）の切り口（同じ見方）", fill=(0, 0, 0), font=s130.ImageFont.truetype(lk.d97.FONT, 20))
    im.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(lk.PEEK, exist_ok=True)
    WHAT = {"stitches": stitches, "apart": apart, "three": lambda names: three(*names), "cuts": lambda names: print(cuts(names))}
    if sys.argv[1:2] and sys.argv[1] in WHAT:
        WHAT[sys.argv[1]](sys.argv[2:])
    else:
        table(sys.argv[1:])
