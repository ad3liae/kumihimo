"""Task 123: the taken solve of 江戸八つ組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task123/export/ (which is committed), and Task 097's checks.

    .build/task075/venv/bin/python Scripts/task123/out.py            # export/edo-yatsu-8.json, .f32 (silks_least_zero_lam2.6)
    .build/task075/venv/bin/python Scripts/task123/out.py check      # ten sections from the files alone, the numbers against the hands, files spoilt on purpose, the weight

The header is Task 097's `export.header`, and one field of its own as Task 101's: `numbering`, the slit of the textbook's 組みはじめ each number begins at. Yarn numbers are the
app's places: 1-8 at the slits 4, 5, 12, 13, 20, 21, 28, 29 (`BraidMethodCatalog.edoYatsuStartingSlits`), the threads `hands.py` names.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import two  # noqa: E402
import look  # noqa: E402

one, hd, fr, fa = two.one, two.hd, two.fr, two.fa
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task097"))
import export as ex  # noqa: E402

EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, TITLE, LAM, WAY = "edo-yatsu-8", "江戸八つ組", 2.6, "least"
NAME = "silks_least_zero_lam2.6"
PHOTO = {"サーモン": look.SALMON, "淡い桃": look.PALE}
TASK = ex.Task("edo", ID, TITLE, [ex._book(ex.TEXTBOOK, 64), ex._book(ex.RECIPES, 48)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.RECIPES, 4), "写真の 3 の配色（p.48 の配色の図: 131 が各組の時計回りに先、129 が後。色の値は Task 123 が写真から読んだもの）", PHOTO,
                             {n: "サーモン" if n % 2 else "淡い桃" for n in range(1, 9)}))
RULE = "。区間は 1 段（10 手）、ねじの角は 0 に固定（Task 099・123）"
NUMBERING = {"rule": "区間の始まりで糸が居るスリット。教科書 p.64「組みはじめ」の図の番号。上から見て時計回り。アプリの場所 1〜8 と同じ順",
             "slits": {str(n): s for n, s in enumerate(hd.BEGIN, 1)},
             "helices": "奇数（1・3・5・7）は 1 段に 2 場所ずつ時計回り（【1】〜【4】）、偶数は反時計回り（【6】〜【9】）"}
SOLVED = 123
# the numbers spoilt on purpose, and the exports its weight is put beside (Task 124 puts its own for these, and for all above)
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す。同じ手順になるはず）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}))
BESIDE = (("yatsu-kongo-s-8", ex.rv.ss.by_path("check097", "task097", "check.py").rd.EXPORT), ("kaku-yatsu-8", os.path.join(fa._SCRIPTS, "task101", "export")))


def write() -> None:
    ways = {}
    for way in two.WAYS:
        sh, g = fr.load(two.path_of(f"{way}_zero", LAM))
        if str(g["done"]) != "settled" or sh.psi != 0.0:
            raise RuntimeError(f"{way}: not a settled solve with no turn")
        ways[way] = ex.ratio(sh)
    if min(ways, key=ways.get) != WAY:
        raise RuntimeError("not the shorter way of laying")
    path = two.path_of(f"{WAY}_zero", LAM)
    sh, g = fr.load(path)
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), LAM, two.N)            # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, WAY, ways, TASK.number, False)
    head["making"]["rule"] += RULE
    head["making"]["solve"]["task"] = SOLVED
    head["numbering"] = NUMBERING
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {NAME}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; "
          "numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}; laying {ways}")


def check() -> None:
    ck = ex.rv.ss.by_path("check097", "task097", "check.py")               # by its file: several tasks have a `check`
    rd = ck.rd
    s = rd.load(ID, EXPORT)
    thick = float(s.head["silkDiameter"])
    lines, _ = rd.cord(s, ck.SECTIONS)
    low, under, seam = ck.nearest(lines, thick, s.length)
    off, n = ck.against(s, lines)
    print(f"{ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、"
          f"解から作った紐との差 {off:.1e} D（{n} 点）、section.turn {s.turn}")

    lam = float(s.head["pitch"])
    hand = hd.first_shape(lam)
    goes = {p + 1: int(q) + 1 for p, q in enumerate(hand.src)}
    i, j = np.triu_indices(8, 1)

    def named(t: rd.Section) -> str:
        if t.next_yarn != goes:
            return "次の番号が手順と違う"
        c, _ = ck.cores(t)
        d = (ck.home(c) - ck.home(hand))[i, j]
        return f"次の番号は手順と同じ、手順と巻き方の違う糸の組: {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / 28"
    print("番号: " + named(s))
    c, _ = ck.cores(s)
    outside = (ck.home(c) - ck.home(hd.first_shape(lam, reading="outside")))[i, j]
    print(f"台の上で上を通る糸を外にした読みとは {int((np.abs(outside - round(float(np.median(outside)))) > 0.5).sum())} / 28 違う（上下を見分けている）")
    ours = np.array([c.p[a, 1:] for a in c.off[:-1]]) - c.p[:, 1:].mean(axis=0)
    laid = np.array([hand.p[a, 1:] for a in hand.off[:-1]])
    z, w = ours[:, 0] + 1j * ours[:, 1], laid[:, 0] + 1j * laid[:, 1]
    whole = np.angle((z * w.conj()).sum())
    e = np.degrees(np.angle(z / w * np.exp(-1j * whole)))
    print(f"区間の始めの立ち位置: 手順の立ち位置から全体で {math.degrees(whole):+.0f}° 回っている、番号ごとの外れの最大 {np.abs(e).max():.0f}°")

    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=1e-4)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")
    for what, swap in SPOILT:
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))

    print("\n重さ（8 角の管）:\n\n| 組み | 区間 | 点 | 点のファイル | 三角形 1 区間 | 1 D あたり | 幅の 10 倍の長さで |\n|---|---|---|---|---|---|---|")
    for nm, folder in ((ID, EXPORT), *BESIDE):
        t = rd.load(nm, folder)
        pts, tri = sum(len(p) for p in t.lines), 16 * sum(len(p) - 1 for p in t.lines)
        print(f"| {t.head['name']} | {t.length:.2f} D | {pts:,} | {os.path.getsize(os.path.join(folder, nm + '.f32')) / 1000:.0f} kB | {tri:,} | {tri / t.length:,.0f} | {10 * t.head['outline']['widest'] * tri / t.length:,.0f} |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
