"""Task 096: 十六平源氏組 2.5 D with more silks, beside Task 095's N = 10 and photo p.23.

    .build/task075/venv/bin/python Scripts/task096/hira.py [--pictures] [--runs 095,hira2.5_n37]

Task 095's table and picture (`report_hira`), with D in each run's own d_f. N is the 縦 yarns' silks; the 横 yarns keep the tables' 7 to 10.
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
import bundles as bu  # noqa: E402

fa, fr = bu.fa, bu.fr
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task095"))
import report_hira as rh  # noqa: E402

ds, rs, sp, dn = rh.ds, rh.rs, rh.sp, rh.dn
PEEK = os.path.join(fa.BUILD, "peek")


def cases(names: list[str]) -> list[tuple[str, dict, fr.Shape]]:
    s0 = dict(ds.load(sp.so.load("hira2.5").path))
    out = []
    for nm in names:
        path = os.path.join(bu.RUNS095, "hira2.5.npz") if nm == "095" else os.path.join(fa.BUILD, "runs", nm + ".npz")
        if not os.path.exists(path):
            continue
        sh, g = fr.load(path)
        first = fr.Shape(g["first_p"], g["first_off"], sh.src, float(g["first_psi"]), sh.L)
        prob = fa.Fast(sh, threads=4)
        out.append((f"N = {g.get('n', 10)}" + ("（095）" if nm == "095" else "") + ("・ねじらず" if "least" in nm else "") + f"、{g['lam']:g} D",
                    dict(s0, lam=float(g["lam"]), nodes=sp.on_planes(sh, rh.PER), t=np.linspace(0.0, sh.L, rh.PER + 1), psi=sh.psi, src=sh.src, yarn_of=np.asarray(g["yarn_of"]),
                         overlap=prob.overlap(prob.start()), passed=fr.twist(sh, first)[1], seconds=float(g.get("seconds", math.nan)), done=g["done"], shape=sh,
                         unit=float(g["unit"])), sh))
    return out


def picture(cs: list) -> str:
    """Task 095's, each solve's stretch long enough for its own d_f."""
    import p23_photo as pp
    width, widths = 200.0, 4.5
    items = [("レシピ本 p.23 の写真", pp.photo_strip(width, widths))]
    for label, s, _ in cs:
        ds.UNIT = s["unit"]
        img, _ = rs.shaded(ds, s, widths * 1.2 * 30.0 * s["unit"] / bu.outer(10), -1)
        items.append((f"{label}（南の面、光は上から斜め）", img.crop((0, 0, int(widths * img.height), img.height))
                      .resize((int(widths * width), int(width)), Image.Resampling.LANCZOS)))
    return pp.compare(items, os.path.join(PEEK, "compare-photo-hira.png"))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--runs", default="095,hira2.5_n19,hira2.5_n37")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    cs = cases(a.runs.split(","))
    for c in cs:                                        # one at a time: the older measures take D from the module
        ds.UNIT = c[1]["unit"]
        rh.table([c])
    if a.pictures:
        os.makedirs(PEEK, exist_ok=True)
        print(picture(cs))


if __name__ == "__main__":
    main(sys.argv[1:])
