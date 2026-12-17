"""Task 114: the taken solve of ねじり三角組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task114/export/ (which is committed), and Task 097's checks.

    .build/task075/venv/bin/python Scripts/task114/out.py NAME         # export/nejiri-sankaku-15.json, .f32 from .build/task114/runs/NAME.npz
    .build/task075/venv/bin/python Scripts/task114/out.py check        # ten sections from the files alone, the numbers against the hands, files spoilt on purpose, the weight

The header is Task 097's `export.header`, and two fields of its own (a reader of version 1 passes over them): `numbering`, which thread of the book each number is at the
first section's start, and `groups`, the book's 2 本の組 and 3 本の組 by number (a number keeps its group from section to section). **`section.turn` is not 0**: the
triangle turns as the cord goes. 15 yarns: not one of the app's counts (4, 8, 16).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import two  # noqa: E402

one, hd, fr, fa = two.one, two.hd, two.fr, two.fa
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task097"))
import export as ex  # noqa: E402

EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, TITLE = "nejiri-sankaku-15", "ねじり三角組"
COLOURS = {"臙脂": (0.682, 0.263, 0.333), "薄桃": (0.831, 0.659, 0.620)}         # picture.P106: p.106's photo
TASK = ex.Task("sankaku", ID, TITLE, [ex._book(ex.TEXTBOOK, 106)], 1, list(range(1, hd.YARNS + 1)),
               ex._colouring(ex._book(ex.TEXTBOOK, 106), "見出しの写真の配色（色の値は Task 114 が写真から読んだもの）", COLOURS,
                             {n + 1: c for n, c in enumerate(hd.COLOURS)}))


def write(name: str) -> None:
    nm, sh, g = next(t for t in one.solves("silks_") if t[0] == name)
    if str(g["done"]) != "settled":
        raise RuntimeError(f"{nm}: not settled")
    lam = float(g["lam"])
    ways = {}
    for _, s2, g2 in two.settled(lam):
        w = str(g2["way"])
        ways[w] = min(ways.get(w, math.inf), one.ratio(s2))
    if one.ratio(sh) > min(ways.values()) + 1e-12:
        raise RuntimeError(f"{nm}: not the shortest settled solve of {lam:g} D")
    path = os.path.join(one.RUNS, nm + ".npz")
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), lam, two.N)                      # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), ways, TASK.number, False)
    head["making"]["rule"] += "。区間は 1 段（6 手）、ねじの角は自由（Task 114）"
    head["making"]["solve"]["task"] = 114
    head["numbering"] = {"rule": "区間の始まりで糸が居る置き場所を、組みはじめの糸の番号で呼ぶ。区間 0 の始まりでは、番号 n は教科書 p.106 の糸 n（組みはじめの切り込み "
                                 "4・5、9・10・11、15・16、20・21・22、26・27、31・32・1 の順）。1 段で台の上の全体が切り込み 1 つぶん反時計回りに回るので、次の区間の番号はそれを戻した置き場所",
                         "slits": {str(n + 1): s for n, s in enumerate(hd.BEGIN)}}
    head["groups"] = {"rule": "本の「2 本の組」（溝に来る）と「3 本の組」（三角の角に来る）。番号の組は区間が変わっても変わらない",
                      "pairs": [y + 1 for y in range(hd.YARNS) if hd.kind(y) == "2"], "threes": [y + 1 for y in range(hd.YARNS) if hd.kind(y) == "3"]}
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {nm}: λ {head['pitch']} D, turn {math.degrees(head['section']['turn']):+.3f}°, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, "
          f"{len(raw) / 1000:.0f} kB; numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"])
          + f"; home after {head['section']['yarnsHomeAfter']} (silks {head['section']['silksHomeAfter']}); outline {head['outline']}; laying {ways}")


def check() -> None:
    ck = ex.rv.ss.by_path("check097", "task097", "check.py")               # by its file: several tasks have a `check`
    rd = ck.rd
    s = rd.load(ID, EXPORT)
    thick = float(s.head["silkDiameter"])
    lines, _ = rd.cord(s, ck.SECTIONS)
    low, under, seam = ck.nearest(lines, thick, s.length)
    off, n = ck.against(s, lines)
    print(f"{ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、"
          f"解から作った紐との差 {off:.1e} D（{n} 点）、section.turn {math.degrees(s.turn):+.3f}°")

    lam = float(s.head["pitch"])
    hand = hd.first_shape(lam)
    goes = {p + 1: int(q) + 1 for p, q in enumerate(hand.src)}
    i, j = np.triu_indices(hd.YARNS, 1)
    pairs = len(i)
    laid = ck.home(hand)

    def other(a: np.ndarray, b: np.ndarray) -> int:
        d = (a - b)[i, j]
        return int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())

    def named(t: rd.Section) -> str:
        if t.next_yarn != goes:
            return "次の番号が手順と違う"
        return f"次の番号は手順と同じ、手順と巻き方の違う糸の組 {other(ck.home(ck.cores(t)[0]), laid)} / {pairs}"
    print("番号: " + named(s) + f"（{ck.home(hand).shape[0]} 本が戻るまでの巻き方で比べる）")
    c, _ = ck.cores(s)
    first = c.p[c.off[:-1], 1:] - c.p[:, 1:].mean(axis=0)
    print("区間の始まりで居る向き（東から反時計回り、軸からの離れ D。括弧は組の本数）: "
          + " ".join(f"{k + 1}（{hd.kind(k)}）{math.degrees(math.atan2(v[1], v[0])):+.0f}°・{np.hypot(*v):.2f}" for k, v in enumerate(first)))

    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=sec["turn"] + 1e-4)))),
                    ("ねじを 0 にする", replace(s, head=dict(s.head, section=dict(sec, turn=0.0)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")
    for what, swap in (("1 と 2 を入れかえる（2 本の組の中）", {1: 2, 2: 1}), ("3 と 4 を入れかえる（3 本の組の中）", {3: 4, 4: 3}),
                       ("2 本の組と 3 本の組を 1 本ずつ入れかえる（2 と 3）", {2: 3, 3: 2}), ("1 つずつ送る", {k: k % hd.YARNS + 1 for k in range(1, hd.YARNS + 1)}),
                       ("5 つずつ送る（2・3 本の組の 1 組ぶん、台を 1/3 回す）", {k: (k + 4) % hd.YARNS + 1 for k in range(1, hd.YARNS + 1)})):
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))

    print("\n重さ:")
    pts = sum(len(p) for p in s.lines)
    segs = pts - len(s.lines)
    few = [sum(len(ck.thinned(p, t * thick)) for p in s.lines) for t in (0.02, 0.05, 0.10)]
    sizes = [os.path.getsize(os.path.join(EXPORT, ID + e)) for e in (".json", ".f32")]
    wide = s.head["outline"]["widest"]
    turn = 2 * math.pi / abs(s.turn)
    print(f"絹糸 {len(s.lines)}、点 {pts}、見出し {sizes[0] / 1000:.1f} kB・点のファイル {sizes[1] / 1000:.0f} kB、8 角の管で三角形 1 区間 {16 * segs:,}、1 D あたり {16 * segs / s.length:,.0f}、"
          f"幅と同じ長さあたり {16 * segs / s.length * wide:,.0f}、間引いた点（外れ 2%・5%・10% d_f）{few}、ねじ 1 回転は {turn:.1f} 区間（{turn * s.length:.1f} D）")
    for folder, nm in (("task097", "yatsu-kongo-s-8"), ("task101", "kaku-yatsu-8"), ("task110", "jyuroku-kongo-nejiri-16")):
        t = rd.load(nm, os.path.join(fa._SCRIPTS, folder, "export"))
        m = sum(len(p) - 1 for p in t.lines)
        print(f"- 比べる: {t.head['name']} 三角形 1 区間 {16 * m:,}、区間 {t.length:.2f} D、1 D あたり {16 * m / t.length:,.0f}、幅と同じ長さあたり {16 * m / t.length * t.head['outline']['widest']:,.0f}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write(sys.argv[1])
