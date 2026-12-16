"""Task 105: the three solves that could take the place of Task 103's, written in Task 097's form (`Scripts/task097/FORMAT.md`, version 1) into Scripts/task105/export/ (which is
committed), and checked by Task 103's steps. **None of them is in the app**: which one, if any, is the author's to choose, by another brief.

    .build/task075/venv/bin/python Scripts/task105/write.py            # export/jyuroku-kongo-nejiri-16-w100, -w075, -w050 (.json, .f32)
    .build/task075/venv/bin/python Scripts/task105/write.py check      # ten sections from the files alone, the numbers, files spoilt on purpose, the weight

The header is Task 103's but for what the solve was (`making.solve`), the tension, and which beginnings were tried (`tried`: the lengths of all settled solves of this w and lambda).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weak as wk  # noqa: E402   (first: it says where the files are)

was = wk.nj.rv.ss.by_path("write103", "task103", "write.py")                # Task 103's, by its file: this one has the same name
ex, nj, fr, tu, pu = was.ex, wk.nj, wk.fr, wk.tu, wk.pu
EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
TAKEN = {"jyuroku-kongo-nejiri-16-w100": "lap_w1_least_lam1.5_e", "jyuroku-kongo-nejiri-16-w075": "lap_w0.75_least_lam1.6_c", "jyuroku-kongo-nejiri-16-w050": "lap_w0.5_least_lam1.65_h"}


def write() -> None:
    os.makedirs(EXPORT, exist_ok=True)
    tried = wk.shortest()
    for name, file in TAKEN.items():
        path = os.path.join(wk.RUNS, file + ".npz")
        sh, g = fr.load(path)
        w, way, lam = float(g["w"]), str(g["way"]), float(g["lam"])
        rows = tried[(w, way, round(lam, 4))]
        if rows[0][1] != path:
            raise RuntimeError(f"{file} is not the shortest of its w and lambda: {rows[0]}")
        ex.rv.BRAIDS["neji"] = ex.rv.Braid(f"neji5_w{w:g}", lam, wk.sk.N)    # only its start's name is read
        head, raw = ex.header(replace(was.TASK, id=name), sh, g, path, way, {way: rows[0][0]}, was.TASK.number, False)
        head["making"]["rule"] = "Σ wᵢ ℓᵢ（wᵢ は糸の張力、ℓᵢ は長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103・105）。区間のねじの角は自由"
        head["making"]["layingText"] = ex.WAY_TEXT[way] + "。もう一方（ねじる）は、この解では試していない"
        head["making"]["solve"].update(start=f"neji5_w{w:g}", task=105, tried={os.path.basename(p)[:-4]: round(e, 5) for e, p in rows})
        head["tension"] = {"rule": "糸ごとの張力 wᵢ。比だけに意味がある。横方向の糸（黄、5・6・13・14）とほかの糸", "across": w, "others": 1.0, "yarns": {str(n): (w if nj.ACROSS[n - 1] else 1.0) for n in range(1, 17)}}
        head["numbering"] = {"rule": "区間の始まりで糸が居る場所。レシピ本 p.65「糸の配色と配置」の図を、北の左から上から見て時計回りに数えた（Task 103 の書き出しと同じ番号）",
                             "places": {str(n): p.replace(" ", "") for n, p in enumerate(nj.PLACES, 1)}}
        with open(os.path.join(EXPORT, name + ".json"), "w", encoding="utf-8") as f:
            f.write(ex.written(head) + "\n")
        with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
            f.write(raw)
        print(f"{name}: {file}, w {w:g}, λ {lam:g} D, turn {math.degrees(head['section']['turn']):+.3f}°, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; outline {head['outline']}")


def check() -> None:
    was.EXPORT = EXPORT
    for name, file in TAKEN.items():
        print(f"\n## {name}")
        was.ID, was.LAM = name, float(fr.load(os.path.join(wk.RUNS, file + ".npz"))[1]["lam"])
        was.check()


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
