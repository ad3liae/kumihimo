"""Task 103: the taken solve of 十六金剛ねじり組 written in Task 097's form (`Scripts/task097/FORMAT.md`, version 1) into Scripts/task103/export/ (which is committed), and
checked by Task 097's steps.

    .build/task075/venv/bin/python Scripts/task103/write.py            # export/jyuroku-kongo-nejiri-16.json, .f32
    .build/task075/venv/bin/python Scripts/task103/write.py check      # ten sections from the files alone, the numbers, files spoilt on purpose, the weight

The header is made by Task 097's `export.header`. Two fields more than the form has (a reader of version 1 passes over them): `numbering`, which place of the book's
figure each number is (the app's own numbers are the next instructions' to decide), and `tension`, every yarn's w. **`section.turn` is not 0**: this braid goes round.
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

nj, fr, tu, rb = sk.nj, sk.fr, sk.tu, sk.rb
EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, W, WAY, LAM = "jyuroku-kongo-nejiri-16", 1.0, "least", 1.45
PHOTO = {"桃": (0.95, 0.69, 0.82), "黄": (0.74, 0.60, 0.31), "水色": (0.53, 0.78, 0.84)}
TASK = ex.Task("neji", ID, "十六金剛ねじり組", [ex._book(ex.RECIPES, 65), ex._book(ex.TEXTBOOK, 88)], 1, list(range(1, 17)),
               ex._colouring(ex._book(ex.RECIPES, 20), "写真の配色（Task 103 が写真に合わせた色）。p.65 の配色の図の 132 桃・172 黄（写真では金糸）・158 水色", PHOTO, {n: nj.COLOUR[n - 1] for n in range(1, 17)}))


def write() -> None:
    ways = {}
    for way in sk.WAYS:
        sh, g = fr.load(sk.path_of(W, way, LAM))
        if g["done"] != "settled":
            raise RuntimeError(f"{way}: not settled")
        weight = tu.tension(W, g["yarn_of"])
        ways[way] = sk.pu.energy(sh, weight) / (weight.sum() * sh.L)
    if min(ways, key=ways.get) != WAY:
        raise RuntimeError("not the shorter way of laying")
    path = sk.path_of(W, WAY, LAM)
    sh, g = fr.load(path)
    ex.rv.BRAIDS["neji"] = ex.rv.Braid(f"neji5_w{W:g}", LAM, sk.N)          # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, WAY, ways, TASK.number, False)
    head["making"]["rule"] = "Σ wᵢ ℓᵢ（wᵢ は糸の張力、ℓᵢ は長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。区間のねじの角は自由"
    head["making"]["solve"].update(start=f"neji5_w{W:g}", task=103)
    pull = {str(n): (W if nj.ACROSS[n - 1] else 1.0) for n in range(1, 17)}
    head["tension"] = {"rule": "糸ごとの張力 wᵢ。比だけに意味がある。横方向の糸（黄、5・6・13・14）とほかの糸", "across": W, "others": 1.0, "yarns": pull}
    head["numbering"] = {"rule": "区間の始まりで糸が居る場所。レシピ本 p.65「糸の配色と配置」の図を、北の左から上から見て時計回りに数えた。アプリの番号はまだ決めていない",
                         "places": {str(n): p.replace(" ", "") for n, p in enumerate(nj.PLACES, 1)}}
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID}: w {W:g}, λ {LAM} D, turn {math.degrees(head['section']['turn']):+.3f}°, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; numbers go "
          + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; home after {head['section']['yarnsHomeAfter']} (silks {head['section']['silksHomeAfter']}); outline {head['outline']}; laying {ways}")


def check() -> None:
    ck = nj.rv.ss.by_path("check097", "task097", "check.py")                # by its file: several tasks have a `check`
    rd = ck.rd
    s = rd.load(ID, EXPORT)
    thick = float(s.head["silkDiameter"])
    lines, _ = rd.cord(s, ck.SECTIONS)
    low, under, seam = ck.nearest(lines, thick, s.length)
    off, n = ck.against(s, lines)
    print(f"{ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、"
          f"解から作った紐との差 {off:.1e} D（{n} 点）、section.turn {math.degrees(s.turn):+.3f}°")

    goes = {p + 1: int(q) + 1 for p, q in enumerate(nj.goes())}
    hand = ck.home(nj.first_shape(LAM))
    z = kongo()
    i, j = np.triu_indices(16, 1)

    def other(a: np.ndarray, b: np.ndarray) -> int:
        d = (a - b)[i, j]
        return int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())

    def named(t: rd.Section) -> str:
        if t.next_yarn != goes:
            return "次の番号が手順と違う"
        return f"次の番号は手順と同じ、手順と巻き方の違う糸の組 {other(ck.home(ck.cores(t)[0]), hand)} / 120"
    print("名札: " + named(s) + f"。十六金剛組Z の手順とは {other(ck.home(ck.cores(s)[0]), ck.home(z))} / 120")
    c, _ = ck.cores(s)
    first = c.p[c.off[:-1], 1:]
    print("区間の始まりで居る向き（東から反時計回り、軸からの離れ D）: " + " ".join(f"{k + 1} {nj.PLACES[k].replace(' ', '')} {math.degrees(math.atan2(v[1], v[0])):+.0f}°・{np.hypot(*v):.2f}" for k, v in enumerate(first)))

    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=sec["turn"] + 1e-4)))), ("ねじを 0 にする", replace(s, head=dict(s.head, section=dict(sec, turn=0.0)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")
    for what, swap in (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("半周ずらす", {n: (n + 7) % 16 + 1 for n in range(1, 17)}), ("1 つの輪の中で 1 つ送る", {1: 2, 2: 9, 9: 10, 10: 1})):
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))

    print("\n重さ:")
    pts = sum(len(p) for p in s.lines)
    segs = pts - len(s.lines)
    few = [sum(len(ck.thinned(p, t * thick)) for p in s.lines) for t in (0.02, 0.05, 0.10)]
    sizes = [os.path.getsize(os.path.join(EXPORT, ID + e)) for e in (".json", ".f32")]
    wide = s.head["outline"]["widest"]
    turn = 2 * math.pi / abs(s.turn)
    print(f"絹糸 {len(s.lines)}、点 {pts}、見出し {sizes[0] / 1000:.1f} kB・点のファイル {sizes[1] / 1000:.0f} kB、8 角の管で三角形 1 区間 {16 * segs:,} / 10 区間 {160 * segs:,}、頂点 {8 * pts:,} / {80 * pts:,}、"
          f"間引いた点（外れ 2%・5%・10% d_f）{few}、10 区間の長さ ÷ 幅 {10 * s.length / wide:.1f}、らせん 1 回転は {turn:.1f} 区間・三角形 {16 * segs * turn:,.0f}")
    for folder, nm in (("task097", "yatsu-kongo-s-8"), ("task097", "hira-genji-16"), ("task097", "maru-genji-16"), ("task101", "kaku-yatsu-8")):
        t = rd.load(nm, os.path.join(sk.fa._SCRIPTS, folder, "export"))
        m = sum(len(p) - 1 for p in t.lines)
        print(f"- 比べる: {t.head['name']} 三角形 1 区間 {16 * m:,}、区間 {t.length:.2f} D、1 D あたり {16 * m / t.length:,.0f}、幅と同じ長さあたり {16 * m / t.length * t.head['outline']['widest']:,.0f}")
    print(f"- 十六金剛ねじり組 1 D あたり {16 * segs / s.length:,.0f}、幅と同じ長さあたり {16 * segs / s.length * wide:,.0f}")


def kongo() -> fr.Shape:
    """十六金剛組 Z's hands as `nejiri.first_shape` lays this braid's: for telling the two apart."""
    had = nj.NEJIRI
    work, nj_goes = nj.work, nj.goes
    nj.work = lambda hands=nj.KONGO_Z, cycles=1: work(nj.KONGO_Z if hands is had else hands, cycles)
    nj.goes = lambda hands=nj.KONGO_Z: nj_goes(nj.KONGO_Z)
    try:
        return nj.first_shape(LAM)
    finally:
        nj.work, nj.goes = work, nj_goes


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
