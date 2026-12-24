"""Task 126: the taken solve of 江戸源氏組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task126/export/ (which is committed), and Task 097's checks.

    GENJI_SILKS=6:27 GENJI_PULL=book .build/task075/venv/bin/python Scripts/task126/out.py            # export/edo-genji-12.json, .f32
    GENJI_SILKS=6:27 GENJI_PULL=book .build/task075/venv/bin/python Scripts/task126/out.py check      # six parts at once (`check cords` one of them): ten sections from the files alone, the numbers against the hands, files spoilt on purpose, which braid it is, the weight

As Task 123's `out.py`, whose checks are written for eight threads. Yarn numbers are the app's places 1-12 (`BraidStands.round12`), the threads `hands.py` names; the thick yarns are 1, 2, 7, 8.
`checkColouring` is the textbook's 組みはじめ figure, whose colours the photo of p.74 has (`read_photos.py colours`).
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from dataclasses import replace

import numpy as np

import base
import peek as pk
import wound

one, two, hd, fr, fa = base.one, base.two, base.hd, base.fr, base.fa
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task097"))
import export as ex  # noqa: E402

EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, TITLE, LAM, WAY = "edo-genji-12", "江戸源氏組", 1.85, "least"
PHOTO = {"黄": pk.YELLOW, "紫": pk.VIOLET, "青緑": pk.TEAL}
TASK = ex.Task("genji", ID, TITLE, [ex._book(ex.TEXTBOOK, 74), ex._book(ex.RECIPES, 59)], 1, list(range(1, 13)),
               ex._colouring(ex._book(ex.TEXTBOOK, 74), "組みはじめの図の配色（1面の太い糸が黄、3面の太い糸が紫、2・4面の細い糸が青緑。見出しの写真と同じ。色の値は Task 126 が写真から読んだもの）", PHOTO,
                             {y + 1: hd.COLOURS[y] for y in range(12)}))
RULE = ("Σ wᵢ ℓᵢ（wᵢ は糸の張力、ℓᵢ は長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。区間は 1 段（4 手）、ねじの角は 0 に固定（Task 099・126）。"
        "太い糸 4 本（1・2・7・8）は絹糸の本数が細い糸の 4.5 倍（レシピ本 p.59 の 135 本と 30 本）、絹糸 1 本を引く力は、細い糸を 1 として太い糸 {w:.3f}（同 p.59 の玉 240 g ÷ 135 本 と 100 g ÷ 30 本）")
NUMBERING = {"rule": "区間の始まりで糸が居る場所。教科書 p.74「組みはじめ」の図を 1 面の左端から時計回りに数えたもの。上から見て時計回り。アプリの場所 1〜12 と同じ順",
             "sides": {"1面": [1, 2], "4面": [3, 4, 5, 6], "3面": [7, 8], "2面": [9, 10, 11, 12]},
             "helices": "太い糸は 1⇄8 と 2⇄7 で 2 段で戻る。細い糸は 3→11→12→4 と 5→6→10→9 の 2 つの輪で 4 段で戻る"}
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 12 + 1 for n in range(1, 13)}), ("6 つずつ送る（台を 180° 回す。1・2 と 7・8 はどちらも太いので、次の番号だけでは分からないはず）", {n: (n + 5) % 12 + 1 for n in range(1, 13)}))
BESIDE = (("hira-genji-16", "task097"), ("kara-yatsu-8", "task125"), ("maru-genji-16", "task097"), ("jyuroku-kongo-nejiri-16", "task110"))


def length(sh, g) -> float:
    """What the solve made least: the silks' lengths by their pulls, over the axis' and the pulls' own."""
    w = base.pulls(np.asarray(g["yarn_of"]))
    return float((w * np.array([np.linalg.norm(np.diff(sh.chain(f), axis=0), axis=1).sum() for f in range(sh.silks)])).sum() / (w.sum() * sh.L))


# The broad face square to the camera, 1面's side (rad). The app would take the outline's narrowest, 4 degrees from there, where one looks
# through the slit between an edge's thin yarns and the hearts, 0.02 % of the card; there is none from 88.5 to 110 degrees at least.
FRONT = 1.5708


def solve_of(sec) -> tuple:
    """Task 097's, but from this folder's solves: those of the numbers and the tension the header names."""
    m = sec.head["making"]["solve"]
    path = os.path.join(base.folder(m["silks"], m["pull"]), "runs", m["file"])
    if ex._sha(path) != m["sha256"]:
        raise RuntimeError(f"{m['file']} is not the solve the file was made from")
    return fr.load(path)


def write() -> None:
    ways = {}
    for way in two.WAYS:
        path = two.path_of(f"{way}_zero", LAM)
        if not os.path.exists(path):
            raise RuntimeError(f"{way}: no solve at {LAM:g} D")
        sh, g = fr.load(path)
        if str(g["done"]) != "settled" or sh.psi != 0.0:
            raise RuntimeError(f"{way}: not a settled solve with no turn")
        ways[way] = length(sh, g)
    if min(ways, key=ways.get) != WAY:
        raise RuntimeError(f"not the shorter way of laying: {ways}")
    path = two.path_of(f"{WAY}_zero", LAM)
    sh, g = fr.load(path)
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), LAM, two.N)            # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, WAY, ways, TASK.number, False)
    head["making"]["rule"] = RULE.format(w=base.BOOK_PULL if base.PULL == "book" else 1.0)
    head["making"]["solve"] |= {"task": 126, "silks": base.SILKS, "pull": base.PULL, "pulledLength": {w: round(v, 5) for w, v in ways.items()}}
    if base.PULL == "book":
        head["tension"] = {"rule": "絹糸 1 本を引く力 wᵢ（糸ごと）。比だけに意味がある。1面と3面の太い糸と、2面と4面の細い糸", "yarns": {str(y + 1): round(base.BOOK_PULL, 5) if y in hd.THICK else 1.0 for y in range(12)},
                           "chosen": "レシピ本 p.59 の材料欄から: 太い糸 240 g ÷ 135 本、細い糸 100 g ÷ 30 本。写真に合わせて選んだ値ではない。全部同じ（w = 1）では、教科書 p.75 の写真より平たくなりすぎた（Task 126）"}
    head["numbering"] = NUMBERING
    at = list(head).index("outline") + 1
    head = dict(list(head.items())[:at] + [("front", FRONT)] + list(head.items())[at:])
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {os.path.basename(one.BUILD)}/{os.path.basename(path)}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, "
          f"{len(raw) / 1000:.0f} kB; numbers go " + " ".join(f"{y['number']}→{y['next']}（{y['silks']} 本、{y['diameter']:.3f} D）" for y in head["yarns"]) + f"; outline {head['outline']}; laying {ways}")


def shape_of(s) -> tuple[fr.Shape, np.ndarray]:
    """The file's section as a `free.Shape` again, d_f, its silks yarn by yarn, and the yarn (number - 1) of each."""
    thick = float(s.head["silkDiameter"])
    yarn = np.asarray(s.yarn) - 1
    return fr.from_chains([np.asarray(p, float) / thick for p in s.lines], np.asarray(s.next), float(s.turn), s.length / thick), yarn


def of_file():
    """Task 097's `check`, by its file (several tasks have one), its reader, and the section as the app reads it."""
    ck = ex.rv.ss.by_path("check097", "task097", "check.py")
    ck.solve_of = solve_of
    return ck, ck.rd, ck.rd.load(ID, EXPORT)


def cords() -> None:
    """Ten sections from the files alone, against the same of the solve."""
    ck, rd, s = of_file()
    thick = float(s.head["silkDiameter"])
    lines, _ = rd.cord(s, ck.SECTIONS)
    low, under, seam = ck.nearest(lines, thick, s.length)
    off, n = ck.against(s, lines)
    print(f"{ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、"
          f"解から作った紐との差 {off:.1e} D（{n} 点）、section.turn {s.turn}")


def numbers(ck):
    """(what a section's numbers say against the hands', the hands at its pitch)."""
    s = ck.rd.load(ID, EXPORT)
    lam = float(s.head["pitch"])
    hand = hd.first_shape(lam)
    goes = {p + 1: int(q) + 1 for p, q in enumerate(hand.src)}
    i, j = np.triu_indices(hd.YARNS, 1)
    many = {y["number"]: y["silks"] for y in s.head["yarns"]}

    def named(t) -> str:
        said = []
        if {n for n, k in ((y["number"], y["silks"]) for y in t.head["yarns"]) if k == max(many.values())} != {y + 1 for y in hd.THICK}:
            said.append("太い糸の番号が手順と違う")
        if t.next_yarn != goes:
            said.append("次の番号が手順と違う")
            return "、".join(said)
        c, _ = ck.cores(t)
        d = (ck.home(c) - ck.home(hand))[i, j]
        said.append(f"次の番号は手順と同じ、手順と巻き方の違う糸の組: {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / {len(i)}")
        return "、".join(said)
    return named, hand


def places() -> None:
    """The numbers against the hands, and where each thread stands as the section begins."""
    ck, rd, s = of_file()
    named, hand = numbers(ck)
    lam, (i, j) = float(s.head["pitch"]), np.triu_indices(hd.YARNS, 1)
    print("番号: " + named(s))
    c, _ = ck.cores(s)
    outside = (ck.home(c) - ck.home(hd.first_shape(lam, reading="outside")))[i, j]
    print(f"台の上で上を通る糸を外にした読みとは {int((np.abs(outside - round(float(np.median(outside)))) > 0.5).sum())} / {len(i)} 違う（上下を見分けている）")
    ours = np.array([c.p[a, 1:] for a in c.off[:-1]]) - c.p[:, 1:].mean(axis=0)
    laid = np.array([hand.p[a, 1:] for a in hand.off[:-1]])
    z, w = ours[:, 0] + 1j * ours[:, 1], laid[:, 0] + 1j * laid[:, 1]
    whole = np.angle((z * w.conj()).sum())
    e = np.degrees(np.angle(z / w * np.exp(-1j * whole)))
    ring = np.argsort(-np.angle(z)) + 1
    ring = np.roll(ring, -int(np.nonzero(ring == 1)[0][0]))
    print(f"区間の始めの立ち位置: 手順の立ち位置から全体で {math.degrees(whole):+.0f}° 回っている、番号ごとの外れの最大 {np.abs(e).max():.0f}°、上から見て時計回りに "
          + "・".join(str(v) for v in ring) + "、軸から " + "・".join(f"{abs(v):.2f}" for v in z) + " D")


def word() -> None:
    """Which braid it is."""
    sh, yarn = shape_of(of_file()[2])
    print("どの組みか（各束の k 本目どうしの 12 本を組みひもの語として読む）: " + wound.said(sh, yarn))


def spoilt() -> None:
    """The file spoilt on purpose, its shape."""
    ck, rd, s = of_file()
    thick = float(s.head["silkDiameter"])
    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=1e-4)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")


def misnumbered() -> None:
    """The file spoilt on purpose, its numbers."""
    ck, _, s = of_file()
    named, _ = numbers(ck)
    for what, swap in SPOILT:
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]),
                                             head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))


def weight() -> None:
    rd = of_file()[1]
    print("\n重さ（8 角の管）:\n\n| 組み | 絹糸 | 区間 | 点 | 点のファイル | 三角形 1 区間 | 1 D あたり | 幅の 10 倍の長さで |\n|---|---|---|---|---|---|---|---|")
    for nm, folder in ((ID, EXPORT), *((n, os.path.join(fa._SCRIPTS, t, "export")) for n, t in BESIDE)):
        t = rd.load(nm, folder)
        pts, tri = sum(len(p) for p in t.lines), 16 * sum(len(p) - 1 for p in t.lines)
        print(f"| {t.head['name']} | {len(t.lines)} | {t.length:.2f} D | {pts:,} | {os.path.getsize(os.path.join(folder, nm + '.f32')) / 1000:.0f} kB | {tri:,} | {tri / t.length:,.0f} | {10 * t.head['outline']['widest'] * tri / t.length:,.0f} |")


PARTS = (cords, places, word, spoilt, misnumbered, weight)


def check() -> None:
    """Every part at once, each a program of its own, and what they say in their order."""
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "check", part.__name__], stdout=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS="1")) for part in PARTS]
    for part, run in zip(PARTS, runs):
        print(run.communicate()[0], end="")
        if run.returncode:
            raise RuntimeError(f"{part.__name__}: did not finish")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] != ["check"]:
        write()
    elif sys.argv[2:]:
        next(part for part in PARTS if part.__name__ == sys.argv[2])()
    else:
        check()
