"""Task 127: the taken solve of 十二平唐組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task127/export/ (which is committed), and Task 097's checks.

    .build/task075/venv/bin/python Scripts/task127/out.py            # export/juni-hirakara-12.json, .f32
    .build/task075/venv/bin/python Scripts/task127/out.py check      # six parts at once (`check cords` one of them): ten sections from the files alone, the numbers against the hands, files spoilt on purpose, which braid it is, the weight

Task 126's `out.py` for twelve threads alike. Yarn numbers are the app's places 1-12 (`BraidStands.round12`), the threads `hands.py` names. `checkColouring` is the textbook's 組みはじめ figure,
whose colours the photo of p.72 has (`read_photos.py colours`).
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
ID, TITLE, LAM, WAY = "juni-hirakara-12", "十二平唐組", 2.0, "least"
FRONT = None                                      # the direction the card is seen from, if not square to the broad face (`BraidSolidLayout`)
PHOTO = {"黄": pk.YELLOW, "青緑": pk.TEAL, "紫": pk.VIOLET}
TASK = ex.Task("hirakara", ID, TITLE, [ex._book(ex.TEXTBOOK, 72)], 1, list(range(1, 13)),
               ex._colouring(ex._book(ex.TEXTBOOK, 72), "組みはじめの図の配色（1面と2・4面が黄、3面の両端が青緑、その間の2本が紫。見出しの写真と同じ。色の値は Task 126 が p.74 の写真から読んだもの）", PHOTO,
                             {y + 1: hd.COLOURS[y] for y in range(12)}))
RULE = "Σ ℓᵢ（ℓᵢ は絹糸の長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。区間は 1 段（4 手）、ねじの角は 0 に固定（Task 099・127）。糸は 12 本とも絹糸 10 本、引く力は全部同じ"
NUMBERING = {"rule": "区間の始まりで糸が居る場所。教科書 p.72「組みはじめ」の図を 1 面の左端から時計回りに数えたもの。上から見て時計回り。アプリの場所 1〜12 と同じ順",
             "sides": {"1面": [1, 2, 3, 4], "4面": [5, 6], "3面": [7, 8, 9, 10], "2面": [11, 12]},
             "helices": "1→2→6→4→3→11 と 5→7→8→12→10→9 の 2 つの輪で 6 段で戻る。輪の中で 3 段ぶん離れた 2 本が入れかわるので、色は 3 段で戻る"}
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 12 + 1 for n in range(1, 13)}), ("6 つずつ送る（台を 180° 回す）", {n: (n + 5) % 12 + 1 for n in range(1, 13)}))
BESIDE = (("edo-genji-12", "task126"), ("hira-genji-16", "task097"), ("kara-yatsu-8", "task125"), ("jyuroku-kongo-nejiri-16", "task110"))


def write() -> None:
    ways = {}
    for way in (WAY,):                                                    # the yarns make no turn of their own here: the two ways of laying are one (`silks.py laid`)
        path = two.path_of(f"{way}_zero", LAM)
        if not os.path.exists(path):
            raise RuntimeError(f"{way}: no solve at {LAM:g} D")
        sh, g = fr.load(path)
        if str(g["done"]) != "settled" or sh.psi != 0.0:
            raise RuntimeError(f"{way}: not a settled solve with no turn")
        ways[way] = one.ratio(sh)
    path = two.path_of(f"{WAY}_zero", LAM)
    sh, g = fr.load(path)
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), LAM, two.N)            # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, WAY, ways, TASK.number, False)
    head["making"]["rule"] = RULE
    head["making"]["solve"] |= {"task": 127}
    head["numbering"] = NUMBERING
    if FRONT is not None:
        at = list(head).index("outline") + 1
        head = dict(list(head.items())[:at] + [("front", FRONT)] + list(head.items())[at:])
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {os.path.basename(path)}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, "
          f"{len(raw) / 1000:.0f} kB; numbers go " + " ".join(f"{y['number']}→{y['next']}（{y['silks']} 本、{y['diameter']:.3f} D）" for y in head["yarns"]) + f"; outline {head['outline']}; laying {ways}")


def solve_of(sec) -> tuple:
    """Task 097's, but from this folder's solves."""
    m = sec.head["making"]["solve"]
    path = os.path.join(one.RUNS, m["file"])
    if ex._sha(path) != m["sha256"]:
        raise RuntimeError(f"{m['file']} is not the solve the file was made from")
    return fr.load(path)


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


def facing(ck, t, hand) -> tuple[float, np.ndarray, np.ndarray]:
    """How far round the threads stand from where the hands have them as the section begins, all of them together (radians); where each stands, and where the hands have it, as complex numbers.
    Where the threads go and how they wind are the same with the stand turned half round (`misnumbered`), and of the numbers' checks only this tells 1面 from 3面."""
    c, _ = ck.cores(t)
    ours = np.array([c.p[a, 1:] for a in c.off[:-1]]) - c.p[:, 1:].mean(axis=0)
    laid = np.array([hand.p[a, 1:] for a in hand.off[:-1]])
    z, w = ours[:, 0] + 1j * ours[:, 1], laid[:, 0] + 1j * laid[:, 1]
    return float(np.angle((z * w.conj()).sum())), z, w


def numbers(ck):
    """(what a section's numbers say against the hands', the hands at its pitch)."""
    s = ck.rd.load(ID, EXPORT)
    lam = float(s.head["pitch"])
    hand = hd.first_shape(lam)
    goes = {p + 1: int(q) + 1 for p, q in enumerate(hand.src)}
    i, j = np.triu_indices(hd.YARNS, 1)

    def named(t) -> str:
        said = []
        if t.next_yarn != goes:
            said.append("次の番号が手順と違う")
            return "、".join(said)
        c, _ = ck.cores(t)
        d = (ck.home(c) - ck.home(hand))[i, j]
        said.append(f"次の番号は手順と同じ、手順と巻き方の違う糸の組: {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / {len(i)}")
        said.append(f"立ち位置の向きは手順から {math.degrees(facing(ck, t, hand)[0]):+.0f}°")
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
    whole, z, w = facing(ck, s, hand)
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
