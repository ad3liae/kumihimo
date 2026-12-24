"""Task 125: the taken solve of 唐八つ組 in Task 097's form, into Scripts/task125/export/ (which is committed), and Task 097's checks: Task 123's `out.py` with this braid's names, and
which braid the file holds (`wound.py`).

    .build/task075/venv/bin/python Scripts/task125/out.py            # export/kara-yatsu-8.json, .f32 (silks_least_zero_lam2.35)
    .build/task075/venv/bin/python Scripts/task125/out.py check

Yarn numbers are the app's places: 1-8 at the slits 4, 5, 12, 13, 20, 21, 28, 29, the threads `hands.py` names. `checkColouring` is the recipe book's p.5, 5, pair by pair as the
textbook's figure (`read_photos.py colours`; its own 図 on p.50 has 131 and 129 by turns).

**The check of the windings says little of this braid** (24 of the 28 pairs never go round each other): what tells figure 3 before 4 from 4 before 3, and over read as inside from over
read as outside, is the braid itself, silk by silk.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base
import look
import wound

_HERE = os.path.dirname(os.path.abspath(__file__))
_TASK124 = os.path.join(_HERE, "..", "task124", "export")
write_out = base.hd._by_path("out123", os.path.join(_HERE, "..", "task123", "out.py"))
ex, hd = write_out.ex, base.hd

EXPORT = os.path.join(_HERE, "export")
ID, TITLE, LAM, WAY = "kara-yatsu-8", "唐八つ組", 2.35, "least"
PHOTO = {"サーモン": look.SALMON, "淡い桃": look.PALE}
TASK = ex.Task("kara", ID, TITLE, [ex._book(ex.TEXTBOOK, 60), ex._book(ex.RECIPES, 50)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.RECIPES, 5), "写真の 5 の配色（131 が北と南の組、129 が東と西の組。教科書 p.60 の組みはじめの図と同じ分け方。色の値は Task 123 が p.4 の写真から読んだもの）", PHOTO,
                             {n: "サーモン" if n in (1, 2, 5, 6) else "淡い桃" for n in range(1, 9)}))
for _name, _value in dict(
        EXPORT=EXPORT, ID=ID, TITLE=TITLE, LAM=LAM, WAY=WAY, NAME=f"silks_{WAY}_zero_lam{LAM:g}", TASK=TASK, SOLVED=125,
        RULE="。区間は 1 段（7 手）、ねじの角は 0 に固定（Task 099・125）",
        NUMBERING={"rule": "区間の始まりで糸が居るスリット。教科書 p.60「組みはじめ」の図の番号。上から見て時計回り。アプリの場所 1〜8 と同じ順",
                   "slits": {str(n): s for n, s in enumerate(hd.BEGIN, 1)},
                   "helices": "1→4→2→7 と 3→5→8→6 の 2 つの輪で 4 段で戻る。右回りに運ばれるのは 1・3・5・7、左回りは 2・4・6・8"},
        SPOILT=(("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}),
                ("4 つずつ送る（台を 180° 回す）", {n: (n + 3) % 8 + 1 for n in range(1, 9)})),
        BESIDE=(("yatsuse-8", _TASK124), ("edo-yatsu-8", write_out.EXPORT), *write_out.BESIDE)).items():
    if not hasattr(write_out, _name):
        raise AttributeError(_name)
    setattr(write_out, _name, _value)


def braid() -> None:
    shapes = hd._by_path("shapes125", os.path.join(_HERE, "shapes.py"))   # by its path: Tasks 123 and 124 have one of the same name
    sh, _, yarn, _ = shapes.exported(ID, "task125")
    order = np.argsort(yarn, kind="stable")                              # yarn by yarn, its silks in turn, as the solves have them
    place = np.argsort(order)
    sh = base.fr.from_chains([sh.chain(f) for f in order], place[sh.src[order]], sh.psi, sh.L)
    got, bad = wound.of_solve(sh, sh.silks // 8)
    kinds = {"教科書の順": wound.of_hands("book"), "【4】を【3】より先に": wound.of_hands("swap"), "上を外側に通した読み": wound.of_hands("book", "outside")}
    print(f"\nどの組みか（各束の k 本目どうしの 8 本を組みひもの語として読む、{len(got)} / {sh.silks // 8} 組が読めた）: "
          + "、".join(f"{t} と同じ {sum(g[0] == k[0] for g in got)}" for t, k in kinds.items()))


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:] == ["check"]:
        write_out.check()
        braid()
    else:
        write_out.write()
