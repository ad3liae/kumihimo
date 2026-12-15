"""Task 096: 十六丸源氏組 with 10, 19 and 37 silks a yarn beside each other and beside photo a.

    .build/task075/venv/bin/python Scripts/task096/maru.py [--pictures] [--runs 095,maru2.4_n10,maru2.4_n19,maru2.4_n37]

Task 094's and 095's measures (`maru_report`, `report_maru`), with D in each run's own d_f; `095` is Task 095's N = 10 solve.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import bundles as bu  # noqa: E402

fa, fr = bu.fa, bu.fr
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task095"))
import report_maru as rm  # noqa: E402

mr, ds, mg, ph, sp = rm.mr, rm.ds, rm.mg, rm.ph, rm.sp
PEEK = os.path.join(fa.BUILD, "peek")
mr.PEEK = rm.PEEK = PEEK
mr.rs.relief = lambda lines, side, x0, x1: fa.relief(lines, side, x0, x1, mr.rs.CELL)
PER = rm.PER


def cases(names: list[str]) -> list[tuple[str, mr.Piece, dict, fr.Shape]]:
    s0 = ds.load(rm.sp.so.load("maru2.4").path)
    out = []
    for nm in names:
        path = os.path.join(bu.RUNS095, "maru2.4.npz") if nm == "095" else os.path.join(fa.BUILD, "runs", nm + ".npz")
        if not os.path.exists(path):
            continue
        sh, g = fr.load(path)
        ds.UNIT = unit = float(g["unit"])
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        prob = fa.Fast(sh, threads=4)
        s = dict(s0, lam=float(g["lam"]), nodes=sp.on_planes(sh, PER), t=np.linspace(0.0, sh.L, PER + 1), psi=sh.psi, src=sh.src, yarn_of=np.asarray(g["yarn_of"]),
                 overlap=prob.overlap(prob.start()), passed=fr.twist(sh, first)[1], seconds=float(g.get("seconds", math.nan)), done=g["done"], unit=unit,
                 n=int(g.get("n", 10)))
        p = rm.FreePiece(s, sh)
        out.append((f"N = {s['n']}" + ("（095）" if nm == "095" else "") + ("" if s["lam"] == 2.4 else f"、{s['lam']:g} D"), p, s, sh))
    return out


def table(cs: list) -> None:
    st = ph.straight("a")
    r = ph.read_a(st.rgb, st.width)
    print(f"写真 a: 4 段 ÷ 幅 {r['over_width']:.3f}、腕 {r['vee'].upper:.1f}° / {r['vee'].lower:.1f}°、青 {r['blue']:.2f}\n")
    print("| 形 | Σℓ / (N λ) | 幅 ÷ 厚さ | 輪っか | 束の W/T 1・3 面 / 2・4 面 | めり込み | 通り抜け | 渡りの向き | ψ（°/段） | 時間 | "
          "一番広い / 狭い向きの幅（D） | 広い ÷ 狭い | a: 4 段 ÷ 角からの幅（平均） | a: 山形の傾き（平均、°） 頂点（地が右） | b: 1 段 ÷ 面からの幅 | 真ん中に自分の面の糸 |")
    print("|" + "---|" * 16)
    for label, p, s, sh in cs:
        ds.UNIT = s["unit"]
        m = ds.measure(s)
        print(f"| {label} | {sh.lengths().sum() / (sh.silks * sh.L):.4f} | {m.width / m.thickness:.3f} | {m.loops} | {m.wt_v:.2f} / {m.wt_h:.2f} | "
              f"{m.overlap:.1e} | {m.passed} | {m.yarn_sense[0]:.2f}（{m.yarn_sense[1]} 組） | {m.psi:+.2f} | {s['done']}・{m.seconds:.0f} 秒 | {mr.common(p)} |", flush=True)


def compare_a(cs: list, name: str) -> str:
    """Task 095's `compare_a`, each solve with its own lambda written."""
    im, _ = mr.photo_strip("a", turned=True)
    st, r = rm.rows_of_photo("a")
    v = r["vee"]
    items = [(f"写真（レシピ本 p.23 の a、180° 回した: 左が地）　4 段 ÷ 幅 {r['over_width']:.2f}、腕の傾き {v.upper:.0f}° / {v.lower:.0f}°", im)]
    want = mr.wave(st.rgb, r["period"])
    for label, p, s, _ in cs:
        ds.UNIT = s["unit"]
        deg, like, m = mr.roll_for_a(p, want)
        q = ph.read_a(*mr.straightened(mr.strip(p, "a", deg, True, mr.READ_LONG).rotate(180)), hi=1.5 * m["over_width"])
        items.append((f"{label}、λ = {p.lam:g} D、台の {deg:.0f}° から　4 段 ÷ 幅 {q['over_width']:.2f}、腕の傾き {q['vee'].upper:.0f}° / {q['vee'].lower:.0f}°",
                      mr.fitted(mr.strip(p, "a", deg, light_below=True, long=1.15 * mr.LONG))))
        print(f"a {label}: 台の {deg:.0f}° から（波の重なり {like:.2f}）: 写真と同じ読み: 4 段 ÷ 幅 {q['over_width']:.3f}、腕 {q['vee'].upper:.1f} / {q['vee'].lower:.1f}、青 {q['blue']:.2f}", flush=True)
    return mr.stack(items, os.path.join(PEEK, name))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--no-table", action="store_true")
    ap.add_argument("--name", default="compare-photo-maru.png")
    ap.add_argument("--runs", default="095,maru2.4_n10,maru2.4_n19,maru2.4_n37")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    cs = cases(a.runs.split(","))
    if not a.no_table:
        table(cs)
        rm.same_way(cs)
    if a.pictures:
        print(compare_a(cs, a.name))


if __name__ == "__main__":
    main(sys.argv[1:])
