"""Task 110: 十六金剛ねじり組 Z and S as the app has them, from the solve the author chose of Task 105's three: the crossing threads pulled half as hard as the others (w = 0.5,
1.65 D). Into Scripts/task110/export/ (committed), which `Scripts/task098/copy_sections.sh` copies. **Nothing is solved and no point is changed**: Z is Task 105's
`jyuroku-kongo-nejiri-16-w050` under the id the app looks for, S its mirror by Task 104's own `mirror.py`.

    .build/task075/venv/bin/python Scripts/task110/section.py            # export/jyuroku-kongo-nejiri-16.json, .f32 and -s-16.json, .f32
    .build/task075/venv/bin/python Scripts/task110/section.py check      # against Task 105's file, the old one, the textbook's two pages, and Task 097's steps

**w = 0.5 was chosen to match the photographs; it is no evidence of how hard the threads of a real braid are pulled.** The header says so (`tension.chosen`).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task104"))
import mirror as mi  # noqa: E402

CHOSEN, EXPORT = os.path.join(_HERE, "..", "task105", "export"), os.path.join(_HERE, "export")
OLD = mi.FROM                                                                          # Task 103's, which the app had from Task 104
W050 = "jyuroku-kongo-nejiri-16-w050"
mi.FROM = mi.EXPORT = EXPORT                                                           # its S is made from, and lies beside, the Z written here


def header(was: dict) -> dict:
    return dict(
        was, id=mi.Z_ID, points=dict(was["points"], file=mi.Z_ID + ".f32"), making=dict(was["making"], writtenFrom=f"Scripts/task105/export/{W050}（点は同じ）"),
        tension=dict(was["tension"], chosen="横の糸 w = 0.5 は、レシピ本 p.20 の写真と並べた絵を見て作者が選んだ（2026-12-16、Task 110）。実際の張力の証拠ではない。ほかの組みは絹糸の張力をすべて同じ（w = 1）にして解いてある"),
    )


def write() -> None:
    was, _ = mi.files(CHOSEN, W050)
    if was["tension"]["across"] != 0.5 or was["making"]["solve"]["task"] != 105:
        raise RuntimeError("not the solve that was chosen")
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, mi.Z_ID + ".json"), "w", encoding="utf-8") as f:
        f.write(mi.ex.written(header(was)) + "\n")
    with open(os.path.join(CHOSEN, was["points"]["file"]), "rb") as f, open(os.path.join(EXPORT, mi.Z_ID + ".f32"), "wb") as g:
        g.write(f.read())
    mi.write()


def check() -> None:
    (was, wp), (z, zp), (s, _), (old, _) = mi.files(CHOSEN, W050), mi.files(EXPORT, mi.Z_ID), mi.files(EXPORT, mi.S_ID), mi.files(OLD, mi.Z_ID)
    print(f"Z の点は 105 の {W050} と同じ: {np.array_equal(wp, zp)}（sha256 {was['points']['sha256'] == z['points']['sha256']}）、見出しは id・点のファイル名・出どころ・選んだ理由だけ違う: {header(was) == z}")
    for head in (z, s):
        pulled = {int(n) for n, w in head["tension"]["yarns"].items() if w != 1}
        yellow = {int(n) for n, c in head["checkColouring"]["yarns"].items() if c == "黄"}
        print(f"{head['id']}: 横の糸 {sorted(pulled)} だけ w = {head['tension']['across']:g}（黄の糸と同じ: {pulled == yellow}）、Task {head['making']['solve']['task']} の {head['making']['solve']['file']}、"
              f"区間 {head['section']['length']:.2f} D、ねじ {np.degrees(head['section']['turn']):+.3f}°、点 {head['points']['count']}")
    same = ("numbering", "axes", "silkDiameter", "yarns")
    print("前の Z（103）と同じ欄: " + "、".join(f"{k} {json.dumps(old[k], sort_keys=True) == json.dumps(z[k], sort_keys=True)}" if k != "numbering" else f"番号の場所 {old[k]['places'] == z[k]['places']}" for k in same)
          + f"。外形 {old['outline']['widest']} × {old['outline']['narrowest']} → {z['outline']['widest']} × {z['outline']['narrowest']} D")
    mi.check()


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
