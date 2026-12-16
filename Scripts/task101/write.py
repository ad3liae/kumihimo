"""Task 101: the taken solve of 角八つ組 written in Task 097's form (`Scripts/task097/FORMAT.md`, version 1) into Scripts/task101/export/ (which is committed), and
checked by Task 097's steps.

    .build/task075/venv/bin/python Scripts/task101/write.py            # export/kaku-yatsu-8.json, .f32
    .build/task075/venv/bin/python Scripts/task101/write.py check      # ten sections from the files alone, the numbers, files spoilt on purpose, the weight

The header is made by Task 097's `export.header`. One field more than the form has (a reader of version 1 passes over it): `numbering`, which place of the textbook's
first figure each number is. The app's own numbers are the next instructions' to decide.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import silks as sk  # noqa: E402
import export as ex  # noqa: E402

kk, fr = sk.kk, sk.fr
EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, LAM, WAY = "kaku-yatsu-8", 1.65, "least"
PHOTO = {"桃": (0.94, 0.80, 0.82), "サーモン": (0.91, 0.55, 0.47), "白": (0.90, 0.91, 0.88)}
TASK = ex.Task("kaku", ID, "角八つ組", [ex._book(ex.TEXTBOOK, 58), ex._book(ex.RECIPES, 49)], 1, list(range(1, 9)),
               ex._colouring(ex._book(ex.RECIPES, 5), "写真の配色（Task 101 が写真に合わせた色）。p.49 の配色の図とは桃とサーモンが入れかわっている", PHOTO,
                             {n: "桃" if n in (1, 4, 5, 8) else "サーモン" if n in (2, 3) else "白" for n in range(1, 9)}))


def write() -> None:
    ways = {}
    for way in sk.WAYS:
        sh, g = fr.load(sk.path_of(way, LAM))
        if g["done"] != "settled" or sh.psi != 0.0:
            raise RuntimeError(f"{way}: not a settled solve with no turn")
        ways[way] = ex.ratio(sh)
    if min(ways, key=ways.get) != WAY:
        raise RuntimeError("not the shorter way of laying")
    path = sk.path_of(WAY, LAM)
    sh, g = fr.load(path)
    ex.rv.BRAIDS["kaku"] = ex.rv.Braid("kaku5", LAM, sk.N)                 # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, WAY, ways, TASK.number, False)
    head["making"]["rule"] += "。区間のねじの角は 0 に固定（Task 099・101）"
    head["making"]["solve"].update(start="kaku5", task=101)
    head["numbering"] = {"rule": "区間の始まりで糸が居る場所。教科書 p.58「組みはじめ」の図の呼び方。上から見て時計回り、アプリの番号はまだ決めていない",
                         "places": {str(n): p.replace(" ", "") for n, p in enumerate(kk.PLACES, 1)},
                         "corners": "「特徴」の4本（1・4・5・8）が北西と南東の角、残りの4本が北東と南西の角。一番広い向き（outline.widestAngle）が角を通る対角線"}
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID}: λ {LAM} D, turn {head['section']['turn']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; numbers go "
          + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; home after {head['section']['yarnsHomeAfter']} (silks {head['section']['silksHomeAfter']}); outline {head['outline']}; laying {ways}")


def check() -> None:
    ck = sk.sv.rv.ss.by_path("check097", "task097", "check.py")             # by its file: several tasks have a `check`
    rd = ck.rd
    s = rd.load(ID, EXPORT)
    thick = float(s.head["silkDiameter"])
    lines, threads = rd.cord(s, ck.SECTIONS)
    low, under, seam = ck.nearest(lines, thick, s.length)
    off, n = ck.against(s, lines)
    print(f"{ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、"
          f"解から作った紐との差 {off:.1e} D（{n} 点）、section.turn {s.turn}")

    goes = {p + 1: int(q) + 1 for p, q in enumerate(kk.goes())}
    hand, kept = kk.first_shape(LAM, "inside"), kk.first_shape(LAM, "outside")

    def named(t: rd.Section) -> str:
        if t.next_yarn != goes:
            return "次の番号が手順と違う"
        a, b = ck.home(ck.cores(t)[0]), ck.home(hand)
        i, j = np.triu_indices(8, 1)
        d = (a - b)[i, j]
        o = (a - ck.home(kept))[i, j]
        return (f"次の番号は手順と同じ、手順と巻き方の違う糸の組 {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / 28"
                f"（運ぶ糸が外を通る読みとは {int((np.abs(o - round(float(np.median(o)))) > 0.5).sum())} / 28）")
    print("名札: " + named(s))
    c, _ = ck.cores(s)
    first = c.p[c.off[:-1], 1:] - c.p[:, 1:].mean(axis=0)
    print("区間の始まりで居る向き（東から反時計回り、軸からの離れ D）: " + " ".join(f"{k + 1} {kk.PLACES[k].replace(' ', '')} {math.degrees(math.atan2(v[1], v[0])):+.0f}°・{np.hypot(*v):.2f}" for k, v in enumerate(first)))

    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=1e-4)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")
    for what, swap in (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("半周ずらす", {n: (n + 3) % 8 + 1 for n in range(1, 9)}), ("1 つの輪の中で 1 つ送る", {1: 8, 8: 5, 5: 4, 4: 1})):
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))

    print("\n重さ:")
    pts = sum(len(p) for p in s.lines)
    segs = pts - len(s.lines)
    few = [sum(len(ck.thinned(p, t * thick)) for p in s.lines) for t in (0.02, 0.05, 0.10)]
    sizes = [os.path.getsize(os.path.join(EXPORT, ID + e)) for e in (".json", ".f32")]
    print(f"絹糸 {len(s.lines)}、点 {pts}、見出し {sizes[0] / 1000:.1f} kB・点のファイル {sizes[1] / 1000:.0f} kB、8 角の管で三角形 1 区間 {16 * segs:,} / 10 区間 {160 * segs:,}、頂点 {8 * pts:,} / {80 * pts:,}、"
          f"間引いた点（外れ 2%・5%・10% d_f）{few}、10 区間の長さ ÷ 幅 {10 * s.length / s.head['outline']['widest']:.1f}")
    for nm in ("yatsu-kongo-s-8", "hira-genji-16", "maru-genji-16", "maru-yotsu-4"):
        t = rd.load(nm)
        m = sum(len(p) - 1 for p in t.lines)
        print(f"- 比べる: {t.head['name']} 三角形 1 区間 {16 * m:,}、区間 {t.length:.2f} D、1 D あたり {16 * m / t.length:,.0f}")
    print(f"- 角八つ組 1 D あたり {16 * segs / s.length:,.0f}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
