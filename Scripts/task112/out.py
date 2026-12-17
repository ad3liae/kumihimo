"""Task 112: the taken solve of 八つ金剛返し組 in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task112/export/ (which is committed), and Task 097's checks.

    .build/task075/venv/bin/python Scripts/task112/out.py [NAME]       # export/yatsu-kongo-gaeshi-8.json, .f32 (the shortest solve at 2.67 D, or .build/task112/runs/NAME.npz)
    .build/task075/venv/bin/python Scripts/task112/out.py check        # ten sections from the files alone, the numbers against the hands, files spoilt on purpose, the weight

The header is Task 097's `export.header`, and one field of its own: `front` (Task 113 追補1, `Scripts/task097/FORMAT.md`). Yarn numbers are the app's of 八つ金剛 S: 1-8 at the slits 1, 2, 9, 10, 17, 18, 25, 26 the round begins from.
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
ID, TITLE = "yatsu-kongo-gaeshi-8", "八つ金剛返し組"
COLOURS = {"からし": (0.90, 0.76, 0.47), "桃": (0.90, 0.60, 0.65)}
# The direction turned to the camera, from the widest (Task 113 追補1, the author's): there the card cannot be seen
# through where the braid turns back. Looking down the widest, a gap 0.01 D across shows through the turn-back.
FRONT_FROM_WIDEST = math.radians(20)
TASK = ex.Task("gaeshi", ID, TITLE, [ex._book(ex.TEXTBOOK, 38)], 6, list(range(1, 9)),
               ex._colouring(ex._book(ex.TEXTBOOK, 38), "見出しの写真の配色（色の値は Task 112 が写真に合わせたもの）", COLOURS, {n + 1: c for n, c in enumerate(hd.COLOURS)}))


def write(name: str) -> None:
    nm, sh, g = two.shortest() if not name else next(t for t in one.solves("silks_") if t[0] == name)
    if str(g["done"]) != "settled" or sh.psi != 0.0:
        raise RuntimeError(f"{nm}: not a settled solve with no turn")
    path = os.path.join(one.RUNS, nm + ".npz")
    ex.rv.BRAIDS[TASK.name] = ex.rv.Braid(str(g["began"]), float(g["lam"]), two.N)             # only its start's name is read
    head, raw = ex.header(TASK, sh, g, path, str(g["way"]), {str(g["way"]): ex.ratio(sh)}, TASK.number, False)
    head["making"]["rule"] += "。区間は 1 工程（S 6 段・持ち替え・Z 6 段・持ち替え）、ねじの角は 0 に固定（Task 112）"
    head["making"]["solve"]["task"] = 112
    at = list(head).index("outline") + 1
    head = dict(list(head.items())[:at] + [("front", round(head["outline"]["widestAngle"] + FRONT_FROM_WIDEST, 4))] + list(head.items())[at:])
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{ID} from {nm}: λ {head['pitch']} D, {head['cyclesPerSection']} cycles, section {head['section']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; "
          "numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}")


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
        return (f"次の番号は手順と同じ、手順と巻き方の違う糸の組: 1 工程 {int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / 28、"
                f"[4] を含む半分・[8] を含む半分 {'・'.join(str(v) for v in hd.halves(c, hand, hd.HALVES))}")
    print("番号: " + named(s))
    c, _ = ck.cores(s)
    print(f"持ち替えで外を通すほかは同じ手順とは、半分ごとに {'・'.join(str(v) for v in hd.halves(c, hd.first_shape(lam, handed='outside'), hd.HALVES))} / 28 違う（持ち替えの上下を見分けている）")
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
    for what, swap in (("1 と 2 を入れかえる", {1: 2, 2: 1}), ("1 つずつ送る", {n: n % 8 + 1 for n in range(1, 9)}), ("2 つずつ送る（台を 90° 回す）", {n: (n + 1) % 8 + 1 for n in range(1, 9)}),
                       ("4 つずつ送る（台を 180° 回す。同じ手順になるはず）", {n: (n + 3) % 8 + 1 for n in range(1, 9)})):
        f = lambda q: swap.get(q, q)  # noqa: E731,B023
        print(f"- 番号を{what}: " + named(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))

    print("\n重さ（8 角の管）:\n\n| 組み | 区間 | 点 | 点のファイル | 三角形 1 区間 | 1 D あたり | 幅の 10 倍の長さで |\n|---|---|---|---|---|---|---|")
    for nm, folder in ((ID, EXPORT), ("yatsu-kongo-s-8", rd.EXPORT), ("yatsu-kongo-z-8", rd.EXPORT)):
        t = rd.load(nm, folder)
        pts, tri = sum(len(p) for p in t.lines), 16 * sum(len(p) - 1 for p in t.lines)
        print(f"| {t.head['name']} | {t.length:.2f} D | {pts:,} | {os.path.getsize(os.path.join(folder, nm + '.f32')) / 1000:.0f} kB | {tri:,} | {tri / t.length:,.0f} | {10 * t.head['outline']['widest'] * tri / t.length:,.0f} |")
    few = [sum(len(ck.thinned(p, t * thick)) for p in s.lines) for t in (0.02, 0.05, 0.10)]
    print(f"\n間引いた点の数（外れ 2%・5%・10% d_f）: {few}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write(sys.argv[1] if len(sys.argv) > 1 else "")
