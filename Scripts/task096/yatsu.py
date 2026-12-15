"""Task 096: 八つ金剛組 with 10, 19 and 37 silks a yarn beside each other.

    .build/task075/venv/bin/python Scripts/task096/yatsu.py [--runs yatsu2.75_n10_least,yatsu2.75_n19_least,yatsu2.75_n37_least]

Task 095's measures (`report_yatsu`), with D in each run's own d_f. `095:NAME` is a run of Task 095.
`_least`: the bundles laid with the least turn, the standard since 2026-12-15 (`bundles.LEAST`); without it they turn as Task 095's solve has them.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import replace

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import bundles as bu  # noqa: E402

fa, fr = bu.fa, bu.fr
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task095"))
import report_yatsu as ry  # noqa: E402

sp, pd, pp, w = ry.sp, ry.pd, ry.pp, ry.w
PEEK = os.path.join(fa.BUILD, "peek")
ry.PEEK = pd.PEEK = PEEK
PER = 128
FINE = 2                                # px of the relief a px of the read picture


def render(ns, width_px: float, height_widths: float = 2.0) -> tuple[Image.Image, float]:
    """Task 087's `render` (lying, from -y, on white, p.54's colours, the same size and scale) from the relief in C: the older one
    makes a mesh of every capsule, over 40 GB at N = 19 over the 40 D that are read. Lit from the eye."""
    p = np.asarray(ns.nodes, dtype=float)
    x0, x1 = float(p[..., 0].min()), float(p[..., 0].max())
    px = width_px / w.outline(p)
    wide, tall = int(round((x1 - x0) * px)), int(round(height_widths * width_px)) // 2 * 2
    cell = 1.0 / (px * FINE)
    q = np.stack([p[..., 0], p[..., 2], -p[..., 1]], axis=-1)          # x right, z up, toward the eye at -y
    _, ys, h, g = fa.relief(q, 1, x0, x1, cell)
    gx, gy = np.gradient(np.where(g < 0, np.nan, h), cell)
    facing = np.nan_to_num(1.0 / np.sqrt(1.0 + gx ** 2 + gy ** 2), nan=0.3)
    cols = np.asarray(pp.palette().colours, dtype=float)[np.asarray(ns.yarn_of)]
    lit = cols[np.maximum(g, 0)] * (0.35 + 0.65 * facing)[..., None]
    full = np.ones((wide * FINE, tall * FINE, 3))
    at = int(round(ys[0] / cell)) + tall * FINE // 2                     # the axis in the picture's middle
    a, b = max(0, at), min(tall * FINE, at + g.shape[1])
    n = min(len(full), len(g))
    full[:n, a:b] = np.where((g < 0)[:n, a - at:b - at, None], 1.0, lit[:n, a - at:b - at])
    img = Image.fromarray((255.0 * np.clip(full[:, ::-1], 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2))
    return img.resize((wide, tall), Image.Resampling.BOX), px


class Case(ry.Case):
    def __init__(self, label: str, sh: fr.Shape, g: dict) -> None:
        self.label, self.sh, self.lam, self.info = label, sh, float(g["lam"]), g
        self.unit = float(g["unit"])
        yarn_of = np.asarray(g["yarn_of"])
        n = ry.CYCLES * PER
        self.solved = replace(ry.old_solve(2.75), lam=self.lam, unit=self.unit, t=np.linspace(0.0, sh.L, n + 1), nodes=sp.on_planes(sh, n), psi=sh.psi, k1=PER,
                              yarn_of=yarn_of, ply_of=np.zeros(len(yarn_of), dtype=int))

    turn = 0.0                          # rad about the axis before it is read: 0 is Task 087's side

    def drawn(self, sections: int, step: float = 0.2):
        ns = super().drawn(sections, step)
        ns.nodes = fr.rotated(ns.nodes, self.turn)
        return ns

    def width_of(self, sections: int, turn: float = 0.0) -> float:
        return super().width_of(sections, turn + self.turn)

    def read(self):
        old, w.render = w.render, render
        try:
            return super().read()
        finally:
            w.render = old


def cases(names: list[str]) -> list[Case]:
    out = []
    for nm in names:
        old = nm.startswith("095:")
        path = os.path.join(bu.RUNS095, nm[4:] + ".npz") if old else os.path.join(fa.BUILD, "runs", nm + ".npz")
        if os.path.exists(path):
            sh, g = fr.load(path)
            out.append(Case(f"N = {g.get('n', 10)}{'（095）' if old else ''}{'・ねじらず' if 'least' in nm else ''}、{g['lam']:g} D", sh, g))
    return out


def rows(s: pd.Solved) -> tuple[np.ndarray, np.ndarray]:
    """(W/T at every plane of the section, each yarn's turn over each cycle in deg): Task 089's `cycle_rows` without its overlaps, whose
    list of near pairs on silks cut at planes takes tens of GB at N = 19 (the overlaps here are the free solve's own)."""
    x3, n3 = pd.copied(s, 3)
    three = pd.SimpleNamespace(stations=x3, nodes=pd.sw.p3_of(x3, n3), yarn_of=s.yarn_of, ply_of=s.ply_of, braid=pd.SimpleNamespace(yarns=range(pd.YARNS)))
    wt = np.array([pd.br.yarn_section(three, i, x).ratio for i in range(pd.YARNS) for x in x3[s.n:2 * s.n]])
    cent = pd.centroids(s.nodes, s.yarn_of)
    ang = np.degrees(np.unwrap(np.arctan2(cent[..., 1], cent[..., 0]), axis=1))
    return wt, np.diff(ang[:, ::s.k1], axis=1)


def readings(cs: list[Case]) -> None:
    """The band and the colour period only."""
    for c in cs:
        rd, _ = c.read()
        print(f"{c.label}: 帯 {rd.reading.band:+.1f}°、色の縦周期 {rd.cycles:.2f} サイクル、÷ 幅 {rd.ratio:.3f}（{rd.which}）", flush=True)


def table(cs: list[Case]) -> None:
    photo = pp.photographs()["S"][0]
    print(f"\n写真 p.8 の 7 S: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}\n")
    print("| 形 | Σℓ / (N λ) | ねじ（2 サイクル） | 糸の回る角（1 サイクル） | 束の W/T 中央値（1〜99%） | 輪郭の幅 / D | 帯 | 色の縦周期（サイクル） | 色の縦周期 ÷ 幅 | 読み | "
          "めり込み | 通り抜け | 交差の順（出会い） | 時間 |\n|" + "---|" * 14)
    r = w.load("8S", ry.tg.START)
    for c in cs:
        wt, turns = rows(c.solved)
        rd, _ = c.read()
        g = c.info
        first = fr.Shape(g["first_p"], g["first_off"], c.sh.src, float(g["first_psi"]), c.sh.L)
        prob = fa.Fast(c.sh, threads=4)
        same, n, m2, m1 = ry.meetings(c, r)
        print(f"| {c.label} | {c.sh.lengths().sum() / (c.sh.silks * c.sh.L):.4f} | {math.degrees(c.sh.psi):+.2f}° | {turns.mean():+.1f}° | {np.median(wt):.2f}（{np.percentile(wt, 1):.2f}〜"
              f"{np.percentile(wt, 99):.2f}） | {rd.outline_d:.3f} | {rd.reading.band:+.1f}° | {rd.cycles:.2f} | {rd.ratio:.3f} | {rd.which} | {prob.overlap(prob.start()):.1e} | "
              f"{fr.twist(c.sh, first)[1]} | {same} / {n}（{m2}） | {g['done']}・{float(g.get('seconds', math.nan)):.0f} 秒 |", flush=True)


VIEWS = 8                               # sides the solves are read from, evenly round


def matching(names: list[str]) -> None:
    """The lambda at which the photo's band and colour period / width are met, straight between the two solved lambdas (outside them it
    says so): on Task 087's side as every table, and on the mean of VIEWS sides; the spread is from dropping each side in turn (the
    jackknife's standard error, both lambdas read from the same sides)."""
    photo = pp.photographs()["S"][0]
    groups: dict[str, list[Case]] = {}
    for c, nm in zip(cases(names), [n for n in names if os.path.exists(os.path.join(fa.BUILD, "runs", n + ".npz"))]):
        groups.setdefault(f"N = {c.info.get('n', 10)}{'・ねじらず' if 'least' in nm else '・ねじれ'}", []).append(c)
    print(f"写真: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}\n")
    print("| 形 | 量 | " + " | ".join(("λ 1", "λ 2")) + " | 合う λ（表と同じ側） | 合う λ（8 方向の平均） |\n|---|---|---|---|---|---|")
    for label, cs in groups.items():
        cs = sorted(cs, key=lambda c: c.lam)
        if len(cs) != 2:
            continue
        got = []
        for c in cs:
            v = []
            for k in range(VIEWS):
                c.turn = 2.0 * math.pi * k / VIEWS
                rd, _ = c.read()
                v.append((rd.reading.band, rd.ratio))
            c.turn = 0.0
            got.append(np.array(v))
        lo, hi = cs[0].lam, cs[1].lam
        at = lambda a, b, want: lo + (want - a) / (b - a) * (hi - lo)  # noqa: E731
        where = lambda x: "内挿" if lo <= x <= hi else "外挿"  # noqa: E731
        ends = []
        for j, (nm, want) in enumerate((("帯", photo.band), ("色の縦周期 ÷ 幅", photo.ratio))):
            a, b = got[0][:, j], got[1][:, j]
            one, many = at(a[0], b[0], want), at(a.mean(), b.mean(), want)
            left = np.array([at(np.delete(a, k).mean(), np.delete(b, k).mean(), want) for k in range(VIEWS)])
            err = math.sqrt((VIEWS - 1) / VIEWS * ((left - left.mean()) ** 2).sum())
            f = "{:+.1f}" if j == 0 else "{:.3f}"
            cell = lambda lam, v: f"{lam:g} D: {f.format(v[0])}（平均 {f.format(v.mean())}、{f.format(v.min())}〜{f.format(v.max())}）"  # noqa: E731,B023
            print(f"| {label} | {nm} | {cell(lo, a)} | {cell(hi, b)} | {one:.2f} D（{where(one)}） | {many:.2f} ± {err:.2f} D（{where(many)}） |", flush=True)
            ends.append((one, many))
        print(f"| {label} | 開き（帯 − 周期） | | | {ends[0][0] - ends[1][0]:+.2f} D | {ends[0][1] - ends[1][1]:+.2f} D |", flush=True)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="yatsu2.75_n10_least,yatsu2.75_n19_least,yatsu2.75_n37_least")
    ap.add_argument("--readings", action="store_true")
    ap.add_argument("--match", action="store_true", help="the lambda that meets the photo, for every pair of runs alike but for lambda")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.match:
        matching(a.runs.split(","))
    else:
        (readings if a.readings else table)(cases(a.runs.split(",")))


if __name__ == "__main__":
    main(sys.argv[1:])
