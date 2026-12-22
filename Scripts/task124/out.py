"""Task 124: the taken solve of 八つ瀬組 in Task 097's form, into Scripts/task124/export/ (which is committed), and Task 097's checks: Task 123's `out.py` with this braid's names.

    .build/task075/venv/bin/python Scripts/task124/out.py            # export/yatsuse-8.json, .f32 (silks_least_zero_lam3)
    .build/task075/venv/bin/python Scripts/task124/out.py check

Yarn numbers are the app's places: 1-8 at the slits 4, 5, 12, 13, 20, 21, 28, 29, the threads `hands.py` names. `checkColouring` is the recipe book's 6 b, whose 図 and photo agree
(6 a's photo has 131 and 129 the other way about than its 図: `read_photos.py colours`).

**The check of the windings does not tell the stand turned by 90 deg** (the numbers sent on by two): how often two threads go round each other until all are home comes to the same. What
tells it is where the threads stand as the section begins: 4 deg off the hands' places as a whole, not 94.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base
import look

_HERE = os.path.dirname(os.path.abspath(__file__))
write_out = base.hd._by_path("out123", os.path.join(_HERE, "..", "task123", "out.py"))
ex, hd = write_out.ex, base.hd

EXPORT = os.path.join(_HERE, "export")
ID, TITLE, LAM, WAY = "yatsuse-8", "八つ瀬組", 3.0, "least"
PHOTO = {"サーモン": look.SALMON, "淡い桃": look.PALE}
TASK = ex.Task("yatsuse", ID, TITLE, [ex._book(ex.TEXTBOOK, 66), ex._book(ex.RECIPES, 52)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.RECIPES, 5), "写真の 6 b の配色（p.52 の配色の図 b: 131 が北と南の組、129 が東と西の組。色の値は Task 123 が p.4 の写真から読んだもの）", PHOTO,
                             {n: "サーモン" if n in (1, 2, 5, 6) else "淡い桃" for n in range(1, 9)}))
for _name, _value in dict(
        EXPORT=EXPORT, ID=ID, TITLE=TITLE, LAM=LAM, WAY=WAY, NAME=f"silks_{WAY}_zero_lam{LAM:g}", TASK=TASK, SOLVED=124,
        RULE="。区間は 1 段（10 手）、ねじの角は 0 に固定（Task 099・124）",
        NUMBERING={"rule": "区間の始まりで糸が居るスリット。教科書 p.66「組みはじめ」の図の番号。上から見て時計回り。アプリの場所 1〜8 と同じ順",
                   "slits": {str(n): s for n, s in enumerate(hd.BEGIN, 1)},
                   "helices": "奇数（1・3・5・7）は 1 段に 2 場所ずつ時計回り（【2】〜【5】）、偶数は反時計回り（【7】〜【10】）"},
        SPOILT=(("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}),
                ("4 つずつ送る（台を 180° 回す。同じ手順になるはず）", {n: (n + 3) % 8 + 1 for n in range(1, 9)})),
        BESIDE=(("edo-yatsu-8", write_out.EXPORT), *write_out.BESIDE)).items():
    if not hasattr(write_out, _name):
        raise AttributeError(_name)
    setattr(write_out, _name, _value)


if __name__ == "__main__":
    np.seterr(all="ignore")
    write_out.check() if sys.argv[1:] == ["check"] else write_out.write()
