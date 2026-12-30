"""Task 140: the taken solve of 十二金剛返し組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task140/export/ (which is committed), and the checks Task 137 made of its.

    .build/task075/venv/bin/python Scripts/task140/out.py [NAME]     # export/juni-kongo-gaeshi-12.json, .f32 (`TAKEN`, or .build/task140/runs/NAME.npz)
    .build/task075/venv/bin/python Scripts/task140/out.py check      # its parts at once (`check cords` one of them)

As Task 137's file: **the section is one 工程** (S 6 段・持ち替え・Z 6 段・持ち替え) though the solve is half of it, its turn is 0 and every thread is home after it, `pitch` is a dan's length.

**The numbers** are the app's places 1-12, the slits 1, 2, 6, 7, ... of p.42's 組みはじめ: the ones 十二金剛組 S and Z have. `checkColouring` is that figure's, in the colours Task 130 read off a photo.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from dataclasses import replace

import numpy as np

import base

one, two, hd, fr, fa, gl = base.one, base.two, base.hd, base.fr, base.fa, base.gl
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task097"))
import export as ex  # noqa: E402

EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
ID, TITLE = "juni-kongo-gaeshi-12", "十二金剛返し組"
TAKEN = "silks_again_lam1.85"            # pressed to 0.9 and brought back, then solved once more from there: the shortest
LAM, DANS, PAIRS = base.LAM, base.DANS, hd.YARNS * (hd.YARNS - 1) // 2
PHOTO = {"朱": (0.93, 0.47, 0.33), "サーモン": (0.95, 0.62, 0.50), "灰みの藤": (0.85, 0.77, 0.68)}
TASK = ex.Task("juni-gaeshi", ID, TITLE, [ex._book(ex.TEXTBOOK, 42), ex._book(ex.TEXTBOOK, 43)], 2 * DANS, list(range(1, 13)),
               ex._colouring(ex._book(ex.TEXTBOOK, 42), "「組みはじめ」の図の色（隣り合う2本と向かいの2本が1色。色の値は十二金剛組 S の頭の写真、p.41 から読んだもの）", PHOTO, {y + 1: hd.FIGURE[y] for y in range(12)}))
RULE = ("Σ ℓᵢ（ℓᵢ は絹糸の長さ）が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095・103）。糸は 12 本とも絹糸 10 本、引く力は全部同じ。"
        "区間は 1 工程（S 6 段・持ち替え・Z 6 段・持ち替え）。解いたのは半工程（S 6 段と持ち替え）で、終わりが始まりの鏡になる条件つき。残りの半分はその鏡（Task 137・140）。一様な所の 1 段の角は自由")
SPOILT = (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 12 + 1 for n in range(1, 13)}), ("2 つずつ送る（台を 60° 回す）", {n: (n + 1) % 12 + 1 for n in range(1, 13)}),
          ("6 つずつ送る（台を 180° 回す。同じ手順になるはず）", {n: (n + 5) % 12 + 1 for n in range(1, 13)}))
BESIDE = (("yatsu-kongo-gaeshi-8", "task112"), ("juroku-kongo-gaeshi-16", "task139"), ("juni-kongo-s-12", "task139"))


def turned(sh: fr.Shape, a: float) -> fr.Shape:
    return fr.Shape(gl._turned(sh.p, a), sh.off, sh.src, sh.psi, sh.L)


def middle(sh: fr.Shape) -> fr.Shape:
    """The axis through the middle of the outline; the mirror has fixed it one way already."""
    p = sh.p.copy()
    p[:, 1:] -= 0.5 * (p[:, 1:].min(axis=0) + p[:, 1:].max(axis=0))
    return fr.Shape(p, sh.off, sh.src, sh.psi, sh.L)


def hands(book: str = "textbook", handed: str = "inside") -> fr.Shape:
    return hd.first_shape(LAM, hd.word(DANS), book, handed=handed)


def begins(sh: fr.Shape, yarn_of: np.ndarray) -> np.ndarray:
    """Where each thread stands as the section begins, as complex numbers: the mean of its silks' first nodes."""
    return np.array([(lambda q: q[:, 1] + 1j * q[:, 2])(sh.p[sh.off[:-1][yarn_of == y]]).mean() for y in range(hd.YARNS)])


def write(name: str) -> None:
    path = os.path.join(one.RUNS, name + ".npz")
    half, g = fr.load(path)
    if str(g["done"]) != "settled" or abs(half.psi) < 0.5 * gl.GLIDE:
        raise RuntimeError(f"{name}: not a settled solve of half a round")
    sh = middle(gl.whole(half))
    yn = np.asarray(g["yarn_of"]).astype(int)
    w = begins(hands(), np.arange(hd.YARNS))
    sh = turned(sh, float(np.angle((w * begins(sh, yn).conj()).sum())))
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), float(g["lam"]), two.N)             # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), {str(g["way"]): one.ratio(sh)}, TASK.number, False)
    m = head["making"]
    m["rule"], m["solve"]["task"] = RULE, 140
    goes = [yn[half.src[np.flatnonzero(yn == y)[0]]] for y in range(hd.YARNS)]
    head["numbering"] = {"rule": "区間の始まりで糸が居る場所。教科書 p.42「組みはじめ」のスリット 1・2・6・7・12・13・17・18・22・23・28・29 を、1 から時計回りに数えたもの。アプリの場所 1〜12 と同じ（十二金剛組 S・Z とも同じ）",
                         "helices": "1 工程で全部の糸が元の場所に戻る。半工程（S 6 段と持ち替え）では " + " ".join(f"{y + 1}→{int(q) + 1}" for y, q in enumerate(goes))}
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {name}: λ {head['pitch']} D, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; "
          f"numbers go home {all(y['number'] == y['next'] for y in head['yarns'])}; outline {head['outline']}; laying: {m.get('layingText')}")


# --------------------------------------------------------------------------------------- the checks

def of_file():
    ck = ex.rv.ss.by_path("check097", "task097", "check.py")               # by its file: several tasks have a `check`
    return ck, ck.rd, ck.rd.load(ID, EXPORT)


def shape_of(s) -> tuple[fr.Shape, np.ndarray]:
    """The file's section as a `free.Shape` again, d_f, and the yarn (number - 1) of each silk."""
    thick = float(s.head["silkDiameter"])
    return fr.from_chains([np.asarray(p, float) / thick for p in s.lines], np.asarray(s.next), float(s.turn), s.length / thick), np.asarray(s.yarn) - 1


def cords() -> None:
    ck, rd, s = of_file()
    thick = float(s.head["silkDiameter"])
    low, under, seam = ck.nearest(rd.cord(s, 5)[0], thick, s.length)
    path = os.path.join(one.RUNS, s.head["making"]["solve"]["file"])
    if ex._sha(path) != s.head["making"]["solve"]["sha256"]:
        raise RuntimeError("not the solve the file was made from")
    half, g = fr.load(path)
    solved, unit = middle(gl.whole(half)), float(g["unit"])
    a = [np.asarray(p, float) for p in s.lines]
    b = [solved.chain(f) / unit for f in range(solved.silks)]              # silks of thread 1 first in both: the solve lays them so
    z, w = (np.concatenate([p[:, 1] + 1j * p[:, 2] for p in q]) for q in (a, b))
    t = np.angle((z * w.conj()).sum())
    off = max(float(np.linalg.norm(p - gl._turned(q, t), axis=1).max()) for p, q in zip(a, b))
    print(f"5 区間: 継ぎ目の離れ {rd.seams(s).max():.1e} D（基準 {ck.SEAM:g}）、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}、解から作った紐との差 {off:.1e} D、"
          f"section.turn {s.turn}、糸も絹糸も {s.head['section']['silksHomeAfter']} 区間で元に戻る")


def h112():
    return sys.modules.get("hands112") or base.by_path("hands112", "task112", "hands.py")


def both(c: fr.Shape, hand: fr.Shape) -> str:
    """Half a round by half a round: over a whole one S and Z undo each other."""
    return "・".join(str(v) for v in h112().halves(c, hand, (0.25, 0.75, 1.25))) + f" / {PAIRS}"


def named(ck, t) -> str:
    c = ck.cores(t)[0]
    if not np.array_equal(c.src, np.arange(hd.YARNS)):
        return "1 工程で元に戻らない"
    z, w = begins(c, np.arange(hd.YARNS)), begins(hands(), np.arange(hd.YARNS))
    return (f"1 工程で全部が元の番号に戻る、手順と巻き方の違う糸の組: [5] を含む半分・[10] を含む半分 {both(c, hands())}、"
            f"立ち位置の向きは手順から {math.degrees(np.angle((z * w.conj()).sum())):+.0f}°")


def places() -> None:
    ck, _, s = of_file()
    print("番号: " + named(ck, s))
    c = ck.cores(s)[0]
    print(f"持ち替えで外を通すほかは同じ手順とは、半分ごとに {both(c, hands(handed='outside'))} 違う（持ち替えの上下を見分けている）")
    z, w = begins(c, np.arange(hd.YARNS)), begins(hands(), np.arange(hd.YARNS))
    ring = np.argsort(-np.angle(z)) + 1
    ring = np.roll(ring, -int(np.nonzero(ring == 1)[0][0]))
    print(f"区間の始めの立ち位置: 番号ごとの手順からの外れの最大 {np.abs(np.degrees(np.angle(z / w))).max():.0f}°、上から見て時計回りに " + "・".join(str(v) for v in ring))


def word() -> None:
    """Which braid it is: the k-th silks of the twelve bundles as a word of crossings over one round, against the hands' (Task 125's, by Burau's characteristic polynomial)."""
    w126 = base.by_path("wound129", "task129", "wound.py").w126

    def of(book: str = "textbook", handed: str = "inside", flip: tuple = (1.0, 1.0, 1.0)):
        sh = hands(book, handed)
        return w126.of_lines([sh.followed(y, 2) * np.array(flip) for y in range(sh.silks)], sh.L)
    kinds = {"教科書の順": of(), "Z を p.40 の始まりの対から始めたもの": of("p40"), "Z をもう1つの対から始めたもの": of("second"), "持ち替えだけ外を通したもの": of(handed="outside"), "鏡に映したもの": of(flip=(1.0, 1.0, -1.0))}
    got, bad = w126.of_solve(*shape_of(of_file()[2]))
    same = [(a, b) for i, a in enumerate(kinds) for b in list(kinds)[i + 1:] if kinds[a][0] == kinds[b][0]]
    print(f"どの組みか（各束の k 本目どうしの 12 本を組みひもの語として読む）: 読めた {len(got)} / {len(got) + bad} 組、"
          + "、".join(f"{t}と同じ {sum(v[0] == k[0] for v in got)}" for t, k in kinds.items())
          + "。この読み方で見分けの付かない組: " + ("、".join(f"{a} と {b}" for a, b in same) or "無し"))


def spoilt() -> None:
    ck, rd, s = of_file()
    thick = float(s.head["silkDiameter"])
    print("\nわざと壊す:")
    sec = s.head["section"]
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    for what, t in (("そのまま", s), ("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=1e-4)))),
                    ("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"])))), ("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))):
        ls, _ = rd.cord(t, 2)
        lo, un, _ = ck.nearest(ls, thick, t.length)
        print(f"- {what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {lo:.4f}（0.999 より近い組 {un}）")


def misnumbered() -> None:
    ck, _, s = of_file()
    for what, swap in SPOILT:
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(ck, replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))


def weight() -> None:
    rd = of_file()[1]
    print("\n重さ（8 角の管）:\n\n| 組み | 絹糸 | 区間 | 点 | 点のファイル | 三角形 1 区間 | 1 D あたり | 幅の 10 倍の長さで |\n|---|---|---|---|---|---|---|---|")
    for nm, folder in ((ID, EXPORT), *((n, os.path.join(fa._SCRIPTS, t, "export")) for n, t in BESIDE)):
        t = rd.load(nm, folder)
        pts, tri = sum(len(p) for p in t.lines), 16 * sum(len(p) - 1 for p in t.lines)
        print(f"| {t.head['name']} | {len(t.lines)} | {t.length:.2f} D | {pts:,} | {os.path.getsize(os.path.join(folder, nm + '.f32')) / 1000:.0f} kB | {tri:,} | {tri / t.length:,.0f} | {10 * t.head['outline']['widest'] * tri / t.length:,.0f} |")


PARTS = {f.__name__: f for f in (cords, places, word, spoilt, misnumbered, weight)}


def check() -> None:
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "check", nm], stdout=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS="1")) for nm in PARTS]
    for nm, run in zip(PARTS, runs):
        print(run.communicate()[0], end="")
        if run.returncode:
            raise RuntimeError(f"{nm}: did not finish")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] != ["check"]:
        write(sys.argv[1] if len(sys.argv) > 1 else TAKEN)
    elif sys.argv[2:]:
        PARTS[sys.argv[2]]()
    else:
        check()
