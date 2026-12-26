"""Task 133: the taken solves of 鎖つなぎ組 and 八つ土筆組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task133/export/ (which is committed), and Task 097's checks.

    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/out.py            # export/kusari-tsunagi-8.json, .f32
    TASK133=tsukushi .build/task075/venv/bin/python Scripts/task133/out.py          # export/yatsu-tsukushi-8.json, .f32
    TASK133=kusari .build/task075/venv/bin/python Scripts/task133/out.py check      # its parts at once (`check cords` one of them): ten sections from the files alone, the numbers against the hands, files spoilt on purpose, which braid it is, the weight

Task 127's `out.py` for eight threads alike. Yarn numbers are the app's places 1-8 (`BraidStands.round8`), the threads `hands.py` names. `checkColouring` is the textbook's 組みはじめ figure.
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
ME = base.ORDER
IDS = {"kusari": "kusari-tsunagi-8", "tsukushi": "yatsu-tsukushi-8"}
# .build/task133/<braid>/runs/: the shortest of the three at the taken lambda, and the two ways of laying at the same lambda, one after the other down the ladder
TAKEN = {"kusari": "silks_unturned_least_lam3.3", "tsukushi": "silks_tight_least_lam4.95"}[ME]
LADDER = {"kusari": {"least": "silks_least_zero_lam3.3", "own": "silks_own_zero_lam3.3"},
          "tsukushi": {"least": "silks_least_zero_lam4.95", "own": "silks_own_zero_lam4.95"}}[ME]
# the direction the card is seen from, rad (`BraidSolidLayout`): square to the pink line, as the heads of p.54 and p.56 show it. 1面 is at a quarter turn, and the border of 4面 and 1面 an eighth clockwise of it.
# Left to the rule it would be the outline's widest direction, which hardly differs from the others in a round cord and falls between two lines
FRONT = {"kusari": round(math.pi / 2, 4), "tsukushi": round(math.pi / 4, 4)}[ME]
ID, TITLE, PAGE = IDS[ME], hd.TITLE[ME], hd.PAGES[ME][0]
OTHER = {"kusari": "tsukushi", "tsukushi": "kusari"}[ME]
FIGURE = hd.figures_colours(ME)
TASK = ex.Task(ME, ID, TITLE, [ex._book(ex.TEXTBOOK, PAGE)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.TEXTBOOK, PAGE), f"組みはじめの図の配色（{hd.PINK[ME]}の2本が桃、ほかの6本が青緑。色の値は頭の写真から読んだもの）", {n: pk.AS[n] for n in ("桃", "青緑")},
                             {y + 1: FIGURE[y] for y in range(8)}))
RULE = ("Σ ℓᵢ（ℓᵢ は絹糸の長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。"
        f"区間は本の 1 段（{len(hd.BOOK[ME])} 手）、ねじの角は 0 に固定（Task 099・133）。糸は 8 本とも絹糸 10 本、引く力は全部同じ")
NUMBERING = {"rule": f"区間の始まりで糸が居る場所。教科書 p.{PAGE}「組みはじめ」の図を 1 面の中央から時計回りに数えたもの。上から見て時計回り。アプリの場所 1〜8 と同じ",
             "sides": {"1面": [1], "1・4面の境": [2], "4面": [3], "3・4面の境": [4], "3面": [5], "2・3面の境": [6], "2面": [7], "1・2面の境": [8]},
             "helices": "1段ごとに " + ("向かい合う2本（1と5、2と6、3と7、4と8）が入れかわる" if ME == "kusari" else "斜めの向かい合う2本（2と6、4と8）が入れかわる。縦横の4本（1・3・5・7）は1段に2回運ばれて元の場所に戻る")
             + "。糸は 2 段で、色は 1 段で戻る"}
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る（台を 45° 回す）", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}),
          ("4 つずつ送る（台を 180° 回す）", {n: (n + 3) % 8 + 1 for n in range(1, 9)}))
BESIDE = (("hira-genji-16", "task097"), ("maru-yotsu-4", "task097"), ("yatsu-kongo-s-8", "task097"), ("edo-yatsu-8", "task123"))


def write() -> None:
    ways = {}
    for way, nm in LADDER.items():
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        if str(g["done"]) != "settled" or str(g["way"]) != way or sh.psi != 0.0:
            raise RuntimeError(f"{nm}: not a settled solve laid so with no turn")
        ways[way] = one.ratio(sh)
    path = os.path.join(one.RUNS, TAKEN + ".npz")
    sh, g = fr.load(path)
    if str(g["done"]) != "settled" or sh.psi != 0.0:
        raise RuntimeError(f"{TAKEN}: not a settled solve with no turn")
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), float(g["lam"]), two.N)          # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), ways, TASK.number, False)
    head["making"]["rule"] = RULE
    head["making"]["solve"] |= {"task": 133}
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
          f"{len(raw) / 1000:.0f} kB; numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}; laying {ways}")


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
    The hands swap over-against threads, so with the stand turned half round everything else is the same (`misnumbered`): of the numbers' checks only this tells 1面 from 3面."""
    c, _ = ck.cores(t)
    ours = np.array([c.p[a, 1:] for a in c.off[:-1]]) - c.p[:, 1:].mean(axis=0)
    laid = np.array([hand.p[a, 1:] for a in hand.off[:-1]])
    z, w = ours[:, 0] + 1j * ours[:, 1], laid[:, 0] + 1j * laid[:, 1]
    return float(np.angle((z * w.conj()).sum())), z, w


def numbers(ck, order: str = ME):
    """(what a section's numbers say against the hands', the hands at its pitch)."""
    s = ck.rd.load(ID, EXPORT)
    lam = float(s.head["pitch"])
    hand = hd.first_shape(lam, order=order)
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
    outside = (ck.home(c) - ck.home(hd.first_shape(lam, reading="outside", order=ME)))[i, j]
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
    print("どの組みか（各束の k 本目どうしの 8 本を組みひもの語として読む）: " + wound.said(sh, yarn))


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
    print(f"- {hd.TITLE[OTHER]}の手順と比べる: " + numbers(ck, OTHER)[0](s))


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
