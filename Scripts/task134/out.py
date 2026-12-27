"""Task 134: the taken solve of 変わり唐八つ組 in Task 097's form, into Scripts/task134/export/ (which is committed), and Task 097's checks: Task 123's `out.py` with this braid's names, and which
braid the file holds (`wound.py`).

    .build/task075/venv/bin/python Scripts/task134/out.py            # export/kawari-kara-yatsu-8.json, .f32 (`TAKEN`)
    .build/task075/venv/bin/python Scripts/task134/out.py check

Yarn numbers are the app's places: 1-8 at the slits 4, 5, 12, 13, 20, 21, 28, 29, the threads `hands.py` names. `checkColouring` is the textbook p.62's 組みはじめ figure, which its heading is
braided in.

**The check of the windings cannot tell this braid from 唐八つ組** (no pair of threads goes round the other otherwise): the braid itself does, silk by silk (`braid`).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

import base
import peek as pk
import wound

_HERE = os.path.dirname(os.path.abspath(__file__))
write_out = base.by_path("out123", "task123", "out.py")
ex, hd, one, fr, two = write_out.ex, base.hd, base.one, base.fr, base.two

EXPORT = os.path.join(_HERE, "export")
ID, TITLE = "kawari-kara-yatsu-8", "変わり唐八つ組"
# .build/task134/runs/: the shortest of the solves at 2.55 D with no turn: pressed down the ladder, let out and pressed back, left free to turn, unwound and solved again
TAKEN = "silks_unturned2_least_lam2.55"
LADDER = {"least": "silks_least_zero_lam2.55", "own": "silks_own_zero_lam2.55"}   # the two ways of laying at that lambda, each down its ladder
# The south broad face (3面) square to the camera, rad: the heading's photo is of it (three rows, two small pieces in the middle one, as p.63's ladder side); the app's own rule would turn the
# north one, p.63's 矢絣
FRONT = round(1.5 * math.pi, 4)
TASK = ex.Task("kawari", ID, TITLE, [ex._book(ex.TEXTBOOK, 62)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.TEXTBOOK, 62), "組みはじめの図の配色（北と南の組がサーモン、東と西の組が紫。頭の写真も同じ分け方。色の値は頭の写真から読んだもの）", {"サーモン": pk.ORANGE, "紫": pk.VIOLET},
                             {n: "サーモン" if n in (1, 2, 5, 6) else "紫" for n in range(1, 9)}))
RULE = "。区間は 1 段（7 手）、ねじの角は 0 に固定（Task 099・134）"
NUMBERING = {"rule": "区間の始まりで糸が居るスリット。教科書 p.62「組みはじめ」の図の番号。上から見て時計回り。アプリの場所 1〜8 と同じ順",
             "slits": {str(n): s for n, s in enumerate(hd.BEGIN, 1)},
             "helices": "1→4→2→7 と 3→5→8→6 の 2 つの輪で 4 段で戻る（唐八つ組と同じ）。右回りに運ばれるのは 1・3・5・7、左回りは 2・4・6・8"}
for _name, _value in dict(
        EXPORT=EXPORT, ID=ID,
        SPOILT=(("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}),
                ("4 つずつ送る（台を 180° 回す）", {n: (n + 3) % 8 + 1 for n in range(1, 9)})),
        BESIDE=(("kara-yatsu-8", os.path.join(_HERE, "..", "task125", "export")), ("hira-genji-16", os.path.join(_HERE, "..", "task097", "export")), *write_out.BESIDE)).items():
    if not hasattr(write_out, _name):
        raise AttributeError(_name)
    setattr(write_out, _name, _value)


def write() -> None:
    ways = {}
    for way, nm in LADDER.items():
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        if str(g["done"]) != "settled" or str(g["way"]) != way or sh.psi != 0.0:
            raise RuntimeError(f"{nm}: not a settled solve laid so with no turn")
        ways[way] = ex.ratio(sh)
    path = os.path.join(one.RUNS, TAKEN + ".npz")
    sh, g = fr.load(path)
    if str(g["done"]) != "settled" or sh.psi != 0.0:
        raise RuntimeError(f"{TAKEN}: not a settled solve with no turn")
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), float(g["lam"]), two.N)            # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), ways, TASK.number, False)
    head["making"]["rule"] += RULE
    head["making"]["solve"]["task"] = 134
    head["numbering"] = NUMBERING
    at = list(head).index("outline") + 1
    head = dict(list(head.items())[:at] + [("front", FRONT)] + list(head.items())[at:])
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {TAKEN}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; "
          "numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}; laying {ways}")


def braid() -> None:
    shapes = base.by_path("shapes134", "task134", "shapes.py")
    print()
    for name, folder in ((ID, "task134"), ("kara-yatsu-8", "task125")):
        sh, _, yarn, _ = shapes.exported(name, folder)
        order = np.argsort(yarn, kind="stable")                          # yarn by yarn, its silks in turn, as the solves have them
        place = np.argsort(order)
        sh = fr.from_chains([sh.chain(f) for f in order], place[sh.src[order]], sh.psi, sh.L)
        got, _ = wound.of_solve(sh, sh.silks // 8)
        print(f"{name} はどの組みか（各束の k 本目どうしの 8 本を組みひもの語として読む、{len(got)} / {sh.silks // 8} 組が読めた）: "
              + "、".join(f"{t} と同じ {n}" for t, n in ((t, sum(v[0] == k[0] for v in got)) for t, k in wound.kinds().items()) if n))


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:] == ["check"]:
        write_out.check()
        braid()
    else:
        write()
