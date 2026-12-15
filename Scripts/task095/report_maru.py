"""Task 095: 十六丸源氏組 2.4 D, the plane solve (094) and the free ones beside each other, and beside photo a.

    .build/task075/venv/bin/python Scripts/task095/report_maru.py [--pictures] [--runs maru2.4,maru2.4_s35]

Task 094's own measures and pictures (`maru_report`), the silks drawn as their solved polylines (`shapes.lines`); what wants
planes (the outline's width, W/T, the turn-backs of the yarns) read on the silks cut at PER planes a dan.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import shapes as sp  # noqa: E402
import free as fr  # noqa: E402
import sources as so  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "task094"))
import maru_report as mr  # noqa: E402

mg, ds, ph = mr.mg, mr.ds, mr.ph
PEEK = os.path.join(so.BUILD, "task095", "peek")
mr.PEEK = PEEK
PER = 48                                # planes a dan the free silks are cut at, as 094's (the turn-backs of a yarn's centre line depend on it)


class FreePiece(mr.Piece):
    """Task 094's Piece with the silks' own polylines for the pictures."""

    def __init__(self, s: dict, sh: fr.Shape) -> None:
        super().__init__(s, "silks")
        self.sh = sh

    def copies(self, n: int) -> np.ndarray:
        return sp.lines(self.sh, n, 0.125)


def cases(names: list[str]) -> list[tuple[str, mr.Piece, dict, fr.Shape]]:
    poly, pl = sp.plane_shape("maru2.4")
    s0 = ds.load(pl.path)
    out = [(f"094（面 {pl.per}）", mr.Piece(s0, "silks"), s0, poly)]
    for nm in names:
        path = os.path.join(sp.RUNS, nm + ".npz")
        if not os.path.exists(path):
            continue
        sh, g = fr.load(path)
        prob = fr.Free(sh, threads=4)
        s = dict(s0, nodes=sp.on_planes(sh, PER), t=np.linspace(0.0, sh.L, PER + 1), psi=sh.psi, overlap=prob.overlap(prob.start()),
                 passed=fr.twist(sh, poly)[1], seconds=float(g.get("seconds", math.nan)), done=g["done"])
        tag = nm[len("maru2.4"):].strip("_")
        out.append((f"095（{g['s_max']:g} d_f{'・' + tag if tag and tag != 's35' else ''}）", FreePiece(s, sh), s, sh))
    return out


def table(cs: list) -> None:
    st = ph.straight("a")
    r = ph.read_a(st.rgb, st.width)
    print(f"写真 a: 4 段 ÷ 幅 {r['over_width']:.3f}、腕 {r['vee'].upper:.1f}° / {r['vee'].lower:.1f}°、青 {r['blue']:.2f}\n")
    print("| 形 | Σℓ / 段（絹糸 1 本・λ あたり） | 差 | 幅 ÷ 厚さ | 輪っか | 束の W/T 1・3 面 / 2・4 面 | めり込み | 通り抜け | 渡りの向き | ψ（°/段） | 時間 | "
          "一番広い / 狭い向きの幅（D） | 広い ÷ 狭い | a: 4 段 ÷ 角からの幅（平均） | a: 山形の傾き（平均、°） 頂点（地が右） | b: 1 段 ÷ 面からの幅 | 真ん中に自分の面の糸 |")
    print("|" + "---|" * 17)
    base = float(cs[0][3].lengths().sum())
    for label, p, s, sh in cs:
        m = ds.measure(s)
        tot = float(sh.lengths().sum())
        print(f"| {label} | {tot / (sh.silks * sh.L):.3f} | {100 * (tot / base - 1):+.2f}% | {m.width / m.thickness:.3f} | {m.loops} | {m.wt_v:.2f} / {m.wt_h:.2f} | "
              f"{m.overlap:.1e} | {m.passed} | {m.yarn_sense[0]:.2f}（{m.yarn_sense[1]} 組） | {m.psi:+.2f} | {s.get('done', 'settled')}・{m.seconds:.0f} 秒 | {mr.common(p)} |", flush=True)


def rows_of_photo(which: str):
    st = ph.straight(which)
    return st, (ph.read_a if which == "a" else ph.read_b)(st.rgb, st.width)


def compare_a(cs: list) -> str:
    """Task 094's compare_a for these shapes: the photo turned half round, each solve from the direction nearest the photo."""
    im, _ = mr.photo_strip("a", turned=True)
    st, r = rows_of_photo("a")
    v = r["vee"]
    items = [(f"写真（レシピ本 p.23 の a、180° 回した: 左が地）　4 段 ÷ 幅 {r['over_width']:.2f}、腕の傾き {v.upper:.0f}° / {v.lower:.0f}°", im)]
    want = mr.wave(st.rgb, r["period"])
    for label, p, _, _ in cs:
        deg, like, m = mr.roll_for_a(p, want)
        q = ph.read_a(*mr.straightened(mr.strip(p, "a", deg, True, mr.READ_LONG).rotate(180)), hi=1.5 * m["over_width"])
        items.append((f"{label}、2.4 D、台の {deg:.0f}° から　4 段 ÷ 幅 {q['over_width']:.2f}、腕の傾き {q['vee'].upper:.0f}° / {q['vee'].lower:.0f}°",
                      mr.fitted(mr.strip(p, "a", deg, light_below=True, long=1.15 * mr.LONG))))
        print(f"a {label}: 台の {deg:.0f}° から（波の重なり {like:.2f}）: 4 段 ÷ 幅 {m['over_width']:.3f}、腕 {m['vee'].upper:.1f} / {m['vee'].lower:.1f}、"
              f"頂点 {m['vee'].apex:.2f} {m['vee'].points}。写真と同じ読み: 4 段 ÷ 幅 {q['over_width']:.3f}、腕 {q['vee'].upper:.1f} / {q['vee'].lower:.1f}、"
              + "ずらして合わせた傾き " + " / ".join(f"{d:+.1f}（{w:.2f}）" for d, w in q["leans"]) + f"、青 {q['blue']:.2f}", flush=True)
    return mr.stack(items, os.path.join(PEEK, "compare-photo-a.png"))


def same_way(cs: list, degs=(220.0, 225.0, 230.0, 235.0)) -> None:
    """The photo's reading of a from the same directions for every shape: how much of the difference is the direction."""
    print("\n写真と同じ読み（a）を同じ向きどうしで: 4 段 ÷ 幅、腕の傾き（上 / 下）")
    print("| 形 | " + " | ".join(f"台の {d:.0f}°" for d in degs) + " |\n|" + "---|" * (len(degs) + 1))
    for label, p, _, _ in cs:
        cells = []
        for deg in degs:
            q = ph.read_a(*mr.straightened(mr.strip(p, "a", deg, True, mr.READ_LONG).rotate(180)), hi=2.6)
            cells.append(f"{q['over_width']:.3f}、{q['vee'].upper:.1f} / {q['vee'].lower:.1f}")
        print(f"| {label} | " + " | ".join(cells) + " |", flush=True)


def faces(cs: list) -> str:
    items = []
    for label, p, _, _ in cs:
        for nm, deg in (("3面（南）から", 270.0), ("2・3面の角（南西）から", 225.0)):
            img, px = mr.picture(p, mg.SCHEMES["a"], deg, 5 * p.L)
            items.append((f"{label}、2.4 D、{nm}、配色 a、左が地、5 段", img))
    return mr.stack(items, os.path.join(PEEK, "maru-faces.png"))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--no-table", action="store_true")
    ap.add_argument("--runs", default="maru2.4,maru2.4_s35")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    cs = cases(a.runs.split(","))
    if not a.no_table:
        table(cs)
        same_way(cs)
    if a.pictures:
        os.makedirs(PEEK, exist_ok=True)
        print(compare_a(cs[:2]))
        print(faces(cs[:2]))


if __name__ == "__main__":
    main(sys.argv[1:])
