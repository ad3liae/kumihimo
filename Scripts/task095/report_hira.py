"""Task 095: 十六平源氏組 2.5 D, the plane solve (092) and the free ones beside each other.

    .build/task075/venv/bin/python Scripts/task095/report_hira.py [--pictures] [--runs hira2.5]

Task 092's measures and Task 093's reading of the eyes and its slanting light, the silks as their solved polylines.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import shapes as sp  # noqa: E402
import free as fr  # noqa: E402
import sources as so  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "task093"))
import report_stiff as rs  # noqa: E402

B = rs.sf.Hira()
ds = B.ds
dn = ds.dn
PEEK = os.path.join(so.BUILD, "task095", "peek")
PER = 48                                # planes a dan, as 092's
_faced = rs.faced


def faced(ds_, s: dict, sections: int) -> np.ndarray:
    """Task 093's `faced` with a free solve's own polylines."""
    if "shape" not in s:
        return _faced(ds_, s, sections)
    q = sp.lines(s["shape"], sections, 0.125)
    yz = dn.in_axes(q[..., 1:], dn.axes(s["nodes"]), s["nodes"].reshape(-1, 2).mean(axis=0))
    return np.concatenate([q[..., :1], yz], axis=2)


rs.faced = faced


def cases(names: list[str]) -> list[tuple[str, dict, fr.Shape]]:
    poly, pl = sp.plane_shape("hira2.5")
    s0 = dict(ds.load(pl.path), done="settled")
    out = [(f"092（面 {pl.per}）", s0, poly)]
    for nm in names:
        path = os.path.join(sp.RUNS, nm + ".npz")
        if not os.path.exists(path):
            continue
        sh, g = fr.load(path)
        prob = fr.Free(sh, threads=4)
        s = dict(s0, nodes=sp.on_planes(sh, PER), t=np.linspace(0.0, sh.L, PER + 1), psi=sh.psi, overlap=prob.overlap(prob.start()),
                 passed=fr.twist(sh, poly)[1], seconds=float(g.get("seconds", math.nan)), done=g["done"], shape=sh)
        out.append((f"095（{g['s_max']:g} d_f）", s, sh))
    return out


def table(cs: list) -> None:
    ph = rs.photo_shading()
    print(f"写真（レシピ本 p.23）: 柄の周期 ÷ 幅 {ph['over_width']:.3f}、広い面の青 {ph['navy']:.2f}\n")
    print("| 形 | Σℓ / 段（絹糸 1 本・λ あたり） | 差 | 幅 / D | 幅 ÷ 厚さ | 束の W/T 縦 / 横 | 輪っか | 柄の周期 ÷ 幅 | 広い面の青 北 / 南 | 目の境の溝（中央値、25〜75%） | 高さの振れ | "
          "めり込み | 通り抜け | 渡りの向き | ψ（°/段） | 時間 |\n|" + "---|" * 16)
    base = float(cs[0][2].lengths().sum())
    for label, s, sh in cs:
        m = ds.measure(s)
        lines = rs.faced(ds, s, 12)
        cols = [dn.NAVY if y in ds.gj.VERTICAL else dn.WHITE for y in s["yarn_of"]]
        pat = dn.top_period(lines, np.full(len(lines), 0.5), cols, 6.0)
        fc, e = ds.faces(s), rs.eyes(ds, s)
        tot = float(sh.lengths().sum())
        print(f"| {label} | {tot / (sh.silks * sh.L):.3f} | {100 * (tot / base - 1):+.2f}% | {m.width:.2f} | {m.width / m.thickness:.2f} | {m.wt_v:.2f} / {m.wt_h:.2f} | {m.loops} | "
              f"{pat['period'] / ds.UNIT / m.width:.3f} | {fc['north']['navy']:.2f} / {fc['south']['navy']:.2f} | {e['between']:.2f}（{e['between_q'][0]:.2f}〜{e['between_q'][1]:.2f}） | "
              f"{e['swing']:.2f} | {m.overlap:.1e} | {m.passed} | {m.yarn_sense[0]:.2f}（{m.yarn_sense[1]} 組） | {m.psi:+.2f} | {s['done']}・{m.seconds:.0f} 秒 |", flush=True)


def picture(cs: list) -> str:
    import p23_photo as pp
    width, widths = 200.0, 4.5
    items = [("レシピ本 p.23 の写真", pp.photo_strip(width, widths))]
    for label, s, _ in cs:
        img, _ = rs.shaded(ds, s, widths * 1.2 * 30.0, -1)
        items.append((f"{label}、2.5 D（南の面、光は上から斜め）", img.crop((0, 0, int(widths * img.height), img.height))
                      .resize((int(widths * width), int(width)), Image.Resampling.LANCZOS)))
    return pp.compare(items, os.path.join(PEEK, "compare-photo-hira.png"))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--runs", default="hira2.5,hira2.5_s35")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    cs = cases(a.runs.split(","))
    table(cs)
    if a.pictures:
        print(picture(cs[:2]))


if __name__ == "__main__":
    main(sys.argv[1:])
