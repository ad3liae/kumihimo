"""Task 129: the taken solve of 十六金剛組 S in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), and Z, its mirror, into Scripts/task129/export/ (which is committed), and Task 097's
checks.

    .build/task075/venv/bin/python Scripts/task129/out.py            # export/juroku-kongo-s-16.json, .f32 and juroku-kongo-z-16
    .build/task075/venv/bin/python Scripts/task129/out.py check      # its parts at once (`check cords` one of them): ten sections from the files alone, the numbers against the hands, Z against S, files spoilt on purpose, which braid it is, the weight

**The ids** are those the app had until Task 098 (`juroku-`, where ねじり組's are spelt `jyuroku-`), and so are the places: a project saved then finds its braid and its colours.

**The numbers** are the app's places 1-16, the threads `hands.py` names: slits 1, 2, 5, 6, ... of the book's 組みはじめ. `cyclesPerSection` counts the book's dan (`pitch` is a dan's length), of
which every thread is carried once in two. `checkColouring` is the recipe book's p.62 and p.63, in the colours of its photo.

**Z is S in a mirror** (`wound.py`: the same braid as p.44's hands). The mirror is the one that takes slit n to 3 - n, so that Z's threads stand where p.44 has them: y -> -y, and the whole turned
by 67.5 deg.
"""
from __future__ import annotations

import hashlib
import json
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
S_ID, Z_ID = "juroku-kongo-s-16", "juroku-kongo-z-16"
TAKEN = "silks_tight_least_lam2.6"                                      # .build/task129/runs/: the shortest of the three at the photos' lambda (down the ladder, opened and back, pressed and back)
LADDER = {"least": "silks_least_free_lam2.6", "own": "silks_own_free_lam2.6"}              # the two ways of laying at the same lambda, one after the other down the ladder
TASK = ex.Task("juroku", S_ID, "十六金剛組S", [ex._book(ex.TEXTBOOK, 45), ex._book(ex.RECIPES, 62)], 1, list(range(1, 17)),
               ex._colouring(ex._book(ex.RECIPES, 62), "「糸の配色と配置」（隣り合う2本と向かいの2本が1色。色の値は p.20 の写真から読んだもの）",
                             {n: pk.AS[n] for n in ("132 桃", "120 黄緑", "158 水色", "172 金")}, {y + 1: hd.RECIPE_COLOURS[y] for y in range(16)}))
RULE = "Σ ℓᵢ（ℓᵢ は絹糸の長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。区間は本の 1 段（4 手、8 本）、ねじの角は自由（Task 083・090）。糸は 16 本とも絹糸 10 本、引く力は全部同じ"
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 16 + 1 for n in range(1, 17)}), ("2 つずつ送る（台を 45° 回す）", {n: (n + 1) % 16 + 1 for n in range(1, 17)}))
BESIDE = (("hira-genji-16", "task097"), ("maru-genji-16", "task097"), ("yatsu-kongo-s-8", "task097"), ("jyuroku-kongo-nejiri-16", "task110"))
TURN = math.radians(247.5 - 180.0)                                      # `hands.slit_angle`: slit n at a, 3 - n at 247.5 deg - a; y -> -y takes a to 180 deg - a


def in_mirror(p: np.ndarray) -> np.ndarray:
    c, s = math.cos(TURN), math.sin(TURN)
    return np.stack([p[:, 0], -c * p[:, 1] - s * p[:, 2], -s * p[:, 1] + c * p[:, 2]], axis=1)


def numbering(braid: str) -> dict:
    loops = "、".join("→".join(str(v + 1) for v in c) + f"→{c[0] + 1}" for c in hd.loops(braid))
    return {"rule": f"区間の始まりで糸が居る場所。教科書 p.{45 if braid == 'S' else 44}「組みはじめ」のスリット 1・2・5・6・9・10・13・14・17・18・21・22・25・26・29・30 を、1 から時計回りに数えたもの。"
                    "アプリの場所 1〜16 と同じ" + ("" if braid == "S" else "。S の n の糸は、鏡ではスリットが 3 − n の場所に居る（1 と 2、3 と 16、4 と 15、…、9 と 10）"),
            "helices": f"1段ごとに {loops}。4 段で戻る。スリットの番号は1段ごとに{'時計回り' if braid == 'S' else '反時計回り'}に1つずれる"}


def _write(head: dict, raw: bytes) -> None:
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, head["id"] + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{head['id']}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; numbers go "
          + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}")


def write() -> None:
    ways = {}
    for way, nm in LADDER.items():
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        if str(g["done"]) != "settled" or str(g["way"]) != way:
            raise RuntimeError(f"{nm}: not a settled solve laid so")
        ways[way] = one.ratio(sh)
    path = os.path.join(one.RUNS, TAKEN + ".npz")
    sh, g = fr.load(path)
    if str(g["done"]) != "settled":
        raise RuntimeError(f"{TAKEN} is not settled")
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), float(g["lam"]), two.N)          # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), ways, TASK.number, False)
    head["making"]["rule"] = RULE
    head["making"]["solve"] |= {"task": 129}
    head["numbering"] = numbering("S")
    _write(head, raw)
    mirror(head, raw)


def mirror(s: dict, points: bytes) -> None:
    """Z from S's file: every point in the mirror, thread n at `hands.in_mirror`."""
    p = np.frombuffer(points, dtype="<f4").reshape(-1, 3).astype(float)
    yarn, nxt = np.array(s["silks"]["yarn"]), np.array(s["silks"]["next"])
    lines = [in_mirror(p[a:a + n]) for a, n in zip(s["silks"]["firstPoint"], s["silks"]["pointCount"])]
    over = {n: hd.in_mirror(n - 1) + 1 for n in range(1, 17)}
    num = np.array([over[int(n)] for n in yarn])
    order = np.lexsort((np.arange(len(num)), num))                     # silks of thread 1 first, then 2, ... as in every file
    back = np.empty(len(num), dtype=int)
    back[order] = np.arange(len(num))
    lines = [lines[f] for f in order]
    count = [len(q) for q in lines]
    raw = np.concatenate(lines).astype("<f4").tobytes()
    turn = -s["section"]["turn"]
    by = {over[y["number"]]: dict(y, number=over[y["number"]], next=over[y["next"]]) for y in s["yarns"]}
    seen = lambda angle: round((math.radians(247.5) - angle) % math.pi, 4)  # noqa: E731    # the same directions of the outline, in the mirror: a round cord measured afresh might show another side
    head = dict(
        s, id=Z_ID, name="十六金剛組Z", sources=[ex._book(ex.TEXTBOOK, 44), ex._book(ex.RECIPES, 63)], section=dict(s["section"], turn=turn), yarns=[by[n] for n in sorted(by)],
        silks={"yarn": num[order].tolist(), "next": back[nxt[order]].tolist(), "firstPoint": np.concatenate([[0], np.cumsum(count)[:-1]]).tolist(), "pointCount": count},
        points=dict(s["points"], file=Z_ID + ".f32", sha256=hashlib.sha256(raw).hexdigest()), outline=dict(s["outline"], widestAngle=seen(s["outline"]["widestAngle"]), narrowestAngle=seen(s["outline"]["narrowestAngle"])),
        making=dict(s["making"], mirrorOf=S_ID), numbering=numbering("Z"))
    head["checkColouring"] = dict(s["checkColouring"], source=dict(ex._book(ex.RECIPES, 63), colouring=s["checkColouring"]["source"]["colouring"]))     # the same colours on the same slits
    _write(head, raw)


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
    return fr.from_chains([np.asarray(p, float) / thick for p in s.lines], np.asarray(s.next), float(s.turn), s.length / thick), np.asarray(s.yarn) - 1


def of_file(name: str = S_ID):
    """Task 097's `check`, by its file (several tasks have one), its reader, and the section as the app reads it."""
    ck = ex.rv.ss.by_path("check097", "task097", "check.py")
    ck.solve_of = solve_of
    return ck, ck.rd, ck.rd.load(name, EXPORT)


def cords() -> None:
    """Ten sections from the files alone, against the same of the solve; Z against S's."""
    lines = {}
    for name in (S_ID, Z_ID):
        ck, rd, s = of_file(name)
        lines[name], _ = rd.cord(s, ck.SECTIONS)
        low, under, seam = ck.nearest(lines[name], float(s.head["silkDiameter"]), s.length)
        print(f"{name} を {ck.SECTIONS} 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、section.turn {math.degrees(s.turn):+.4f}°")
        if name == S_ID:
            off, n = ck.against(s, lines[name])
            print(f"  解から作った紐との差 {off:.1e} D（{n} 点）")
    begins = {tuple(np.round(p[0], 4)): p for p in lines[Z_ID]}
    apart = [begins.get(tuple(np.round(q[0], 4))) for q in map(in_mirror, lines[S_ID])]
    near = [min(lines[Z_ID], key=lambda p, q=q: float(np.linalg.norm(p[0] - q[0]))) if a is None else a for a, q in zip(apart, map(in_mirror, lines[S_ID]))]
    print(f"Z の紐と、S の紐を鏡に映したものとの差 {max(float(np.linalg.norm(a - in_mirror(q), axis=1).max()) for a, q in zip(near, lines[S_ID])):.1e} D")


def facing(ck, t, hand) -> tuple[float, np.ndarray, np.ndarray]:
    """How far round the threads stand from where the hands have them as the section begins, all of them together (radians); where each stands, and where the hands have it, as complex numbers.
    The hands are the same with the stand turned a pair on (each figure is the one before turned so), and of the numbers' checks only this tells one pair from the next."""
    c, _ = ck.cores(t)
    ours = np.array([c.p[a, 1:] for a in c.off[:-1]])                   # the cord turns about its axis: no middle to take off
    laid = np.array([hand.p[a, 1:] for a in hand.off[:-1]])
    z, w = ours[:, 0] + 1j * ours[:, 1], laid[:, 0] + 1j * laid[:, 1]
    return float(np.angle((z * w.conj()).sum())), z, w


def hands_for(s, braid: str, reading: str = "inside") -> fr.Shape:
    """The hands at the section's length, the cord turned as a whole to end as the section does."""
    drift = -360.0 / hd.SLITS * hd.DRIFT[braid]
    return hd.first_shape(float(s.head["pitch"]), turned=math.degrees(s.turn) - drift, reading=reading, order=braid)


def named(ck, t, braid: str) -> str:
    hand = hands_for(t, braid)
    if t.next_yarn != {p + 1: int(q) + 1 for p, q in enumerate(hand.src)}:
        return "次の番号が手順と違う"
    i, j = np.triu_indices(hd.YARNS, 1)
    c, _ = ck.cores(t)
    d = (ck.home(c) - ck.home(hand))[i, j]
    return f"次の番号は手順と同じ、手順と巻き方の違う糸の組: {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / {len(i)}、立ち位置の向きは手順から {math.degrees(facing(ck, t, hand)[0]):+.0f}°"


def places() -> None:
    """The numbers against the hands, and where each thread stands as the section begins."""
    i, j = np.triu_indices(hd.YARNS, 1)
    for name, braid in ((S_ID, "S"), (Z_ID, "Z")):
        ck, _, s = of_file(name)
        print(f"{name} の番号: " + named(ck, s, braid))
        c, _ = ck.cores(s)
        outside = (ck.home(c) - ck.home(hands_for(s, braid, "outside")))[i, j]
        whole, z, w = facing(ck, s, hands_for(s, braid))
        e = np.degrees(np.angle(z / w * np.exp(-1j * whole)))
        ring = np.argsort(-np.angle(z)) + 1
        ring = np.roll(ring, -int(np.nonzero(ring == 1)[0][0]))
        print(f"  台の上で上を通る糸を外にした読みとは {int((np.abs(outside - round(float(np.median(outside)))) > 0.5).sum())} / {len(i)} 違う（上下を見分けている）。区間の始めの立ち位置: 番号ごとの外れの最大 {np.abs(e).max():.0f}°、"
              "上から見て時計回りに " + "・".join(str(v) for v in ring) + "、軸から " + f"{np.abs(z).min():.2f}〜{np.abs(z).max():.2f} D")


def word() -> None:
    """Which braid each is."""
    for name in (S_ID, Z_ID):
        print(f"{name} はどの組みか（各束の k 本目どうしの 16 本を組みひもの語として読む）: " + wound.said(*shape_of(of_file(name)[2])))


def spoilt() -> None:
    """The file spoilt on purpose, its shape."""
    ck, rd, s = of_file()
    thick = float(s.head["silkDiameter"])
    print("\nわざと壊す（S）:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=sec["turn"] + 1e-4)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 3)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")


def misnumbered() -> None:
    """The file spoilt on purpose, its numbers; and S held against Z's hands."""
    ck, _, s = of_file()
    for what, swap in SPOILT:
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(ck, replace(s, yarn=np.array([f(int(q)) for q in s.yarn]),
                                                 head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]])), "S"))
    print("- S のファイルを Z の手順と比べる: " + named(ck, s, "Z"))


def weight() -> None:
    rd = of_file()[1]
    print("\n重さ（8 角の管）:\n\n| 組み | 絹糸 | 区間 | 点 | 点のファイル | 三角形 1 区間 | 1 D あたり | 幅の 10 倍の長さで |\n|---|---|---|---|---|---|---|---|")
    for nm, folder in ((S_ID, EXPORT), *((n, os.path.join(fa._SCRIPTS, t, "export")) for n, t in BESIDE)):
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
