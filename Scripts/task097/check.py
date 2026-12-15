"""Task 097: the exported files checked.

    .build/task075/venv/bin/python Scripts/task097/check.py cords      # 10 sections from the files alone: the seams, overlaps, against the solve itself
    .build/task075/venv/bin/python Scripts/task097/check.py numbers    # the yarns' numbers against the app's own tables
    .build/task075/venv/bin/python Scripts/task097/check.py mirror     # 八つ金剛 Z, S's mirror, beside 8Z solved by itself; 源氏's own mirrors
    .build/task075/venv/bin/python Scripts/task097/check.py sees       # files spoilt on purpose: do the checks say so
    .build/task075/venv/bin/python Scripts/task097/check.py weight     # what drawing them costs
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np
from scipy.spatial import cKDTree

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import read as rd  # noqa: E402
import app  # noqa: E402
import export as ex  # noqa: E402

fr, fa, rv = ex.fr, ex.fa, ex.rv
SECTIONS = 10
SEAM = 1e-5                             # D
REACH = fr.SELF_GAP                     # silk thicknesses along one silk: nearer places of it are not a pair (Task 095)


def solve_of(sec: rd.Section) -> tuple[fr.Shape, dict]:
    """The solve the header names, the file being the one it names (its task's: 丸四つ組 and the 源氏 are Task 099's)."""
    m = sec.head["making"]["solve"]
    path = os.path.join(fa.REPO, ".build", f"task{m['task']:03d}", "runs", m["file"])
    if ex._sha(path) != m["sha256"]:
        raise RuntimeError(f"{m['file']} is not the solve the file was made from")
    return fr.load(path)


def nearest(lines: list[np.ndarray], thick: float, L: float) -> tuple[float, int, float]:
    """(the least distance between two silks' axes over the whole cord / thickness, how many pairs of segments came under 1 - 1e-3, the least one whose places are
    within one thickness of a seam): Task 095's capsules, every segment of the cord against every other."""
    a = np.concatenate([p[:-1] for p in lines]) / thick
    b = np.concatenate([p[1:] for p in lines]) / thick
    line = np.repeat(np.arange(len(lines)), [len(p) - 1 for p in lines])
    ell = np.linalg.norm(b - a, axis=1)
    along = np.concatenate([np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)) / thick for p in lines]) - 0.5 * ell
    mid = 0.5 * (a + b)
    ij = cKDTree(mid).query_pairs(1.05 + float(ell.max()), output_type="ndarray")
    i, j = ij[:, 0], ij[:, 1]
    on = (line[i] != line[j]) | (np.abs(along[i] - along[j]) > REACH)
    i, j = i[on], j[on]
    d = fr.cr.segment_distances(a[i], b[i], a[j], b[j])[0]
    x = 0.5 * (mid[i, 0] + mid[j, 0]) * thick
    seam = np.abs(x - L * np.round(x / L)) < thick
    return float(d.min()), int((d < 1.0 - 1e-3).sum()), float(d[seam].min())


def against(sec: rd.Section, lines: list[np.ndarray]) -> tuple[float, int]:
    """(the farthest a point of the cord is from the same point of the cord made from the solve, D; points): the solve's silks followed through the sections by Task
    095's own `followed`, each found by where it begins."""
    sh, g = solve_of(sec)
    flip = np.array([1.0, -1.0, 1.0]) if sec.head["making"]["mirrorOf"] else np.ones(3)
    own = [sh.followed(f, SECTIONS) * flip / float(g["unit"]) for f in range(sh.silks)]
    at = cKDTree(np.array([p[0] for p in own])).query(np.array([p[0] for p in lines]))[1]
    if len(set(at.tolist())) != len(lines) or len(own) != len(lines):
        raise RuntimeError("the silks are not the solve's, one for one")
    if any(len(own[k]) != len(p) for k, p in zip(at, lines)):
        raise RuntimeError("the silks have not as many points as the solve's")
    return max(float(np.linalg.norm(own[k] - p, axis=1).max()) for k, p in zip(at, lines)), sum(len(p) for p in lines)


def cords() -> None:
    print(f"| 組み | 継ぎ目の離れの最大（D、基準 {SEAM:g}） | {SECTIONS} 区間の絹糸どうしの最短（絹糸の太さ = 1） | 継ぎ目のそば | 0.999 より近い組 | 解いた形から作った紐との差の最大（D、点の数） |\n|" + "---|" * 6)
    for nm in app.NAMES:
        s = rd.load(nm)
        lines, _ = rd.cord(s, SECTIONS)
        gap = float(rd.seams(s).max())
        low, under, seam = nearest(lines, float(s.head["silkDiameter"]), s.length)
        off, n = against(s, lines)
        print(f"| {s.head['name']} | {gap:.1e}{'' if gap <= SEAM else ' ✗'} | {low:.5f} | {seam:.5f} | {under} | {off:.1e}（{n}） |", flush=True)


def cores(s: rd.Section) -> tuple[fr.Shape, list[int]]:
    """Every yarn's middle (the mean of its silks at equal shares of their lengths) as a repeat of Task 095's kind; the yarns in the order of their numbers."""
    nums = sorted(s.next_yarn)
    out = []
    for n in nums:
        mine = []
        for f in np.nonzero(s.yarn == n)[0]:
            p = s.lines[f]
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            mine.append(np.stack([np.interp(np.linspace(0.0, u[-1], 241), u, p[:, c]) for c in range(3)], axis=1))
        out.append(np.mean(mine, axis=0))
    src = np.array([nums.index(s.next_yarn[n]) for n in nums])
    return fr.from_chains(out, src, s.turn, s.length), nums


def worked(s: rd.Section, w: app.Worked, nums: list[int]) -> fr.Shape:
    """The app's table as a braid as long as the section: the threads where the table has them from above, one move after another, the whole slowly turned so that it
    ends turned as the section does: that is the cord's own twist, which no table says."""
    extra = s.turn - w.turned
    out = []
    for n in nums:
        p = w.paths[n]
        u = np.linspace(0.0, 1.0, len(p))
        c, k = np.cos(extra * u), np.sin(extra * u)
        out.append(np.column_stack([u * s.length, c * p[:, 0] - k * p[:, 1], k * p[:, 0] + c * p[:, 1]]))
    return fr.from_chains(out, np.array([nums.index(w.next[n]) for n in nums]), s.turn, s.length)


def home(a: fr.Shape) -> np.ndarray:
    """(yarns, yarns): how many times every two yarns go round each other until every yarn is back at its own place. Two braids that can be pulled into one another
    agree in every one of these (but for the whole cord's turns, the same for all)."""
    planes, left = fr.cut_planes([a])
    if left or not planes[0][1].all():
        raise RuntimeError("no plane that every yarn crosses once")
    w = fr.windings(a, planes[0][0])[0]
    now, out = np.arange(a.silks), np.zeros_like(w)
    while True:
        out += w[np.ix_(now, now)]
        now = a.src[now]
        if np.array_equal(now, np.arange(a.silks)):
            return out


def held(s: rd.Section, w: app.Worked) -> tuple[bool, int, float, float]:
    """(the numbers go on as the app's table says; pairs of yarns that go round each other otherwise than in the table; how the yarns stand when the section begins,
    turned from where the table has them: the mean over all pairs, and the farthest pair from it, deg)."""
    a, nums = cores(s)
    if s.next_yarn != w.next:
        return False, -1, math.nan, math.nan
    b = worked(s, w, nums)
    i, j = np.triu_indices(len(nums), 1)
    d = (home(a) - home(b))[i, j]
    other = int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())
    p, q = a.p[a.off[:-1], 1:], b.p[b.off[:-1], 1:]
    e = np.angle(np.array([complex(*(p[y] - p[x])) / complex(*(q[y] - q[x])) for x, y in zip(i, j)]))
    mean = float(np.angle(np.exp(1j * e).mean()))
    return True, other, math.degrees(mean), math.degrees(float(np.abs(np.angle(np.exp(1j * (e - mean)))).max()))


def numbers() -> None:
    print("| 組み | 次の番号がアプリの手順表と同じ | 手順表と巻き方の違う糸の組: 運ぶ糸が内を通る読み | 外を通る読み | 解いた読み | 区間の始めの立ち位置と台のずれ（全部の組の平均、最大の外れ） |\n|" + "---|" * 6)
    for nm in app.NAMES:
        s = rd.load(nm)
        n = len(s.next_yarn)
        cells = {}
        for reading in ("inside", "outside"):
            same, other, mean, far = held(s, app.work(nm, reading))
            cells[reading] = f"{other} / {n * (n - 1) // 2}" if same else "—"
        print(f"| {s.head['name']} | {'同じ' if same else '違う'} | {cells['inside']} | {cells['outside']} | {app.READING[nm]} | {mean:+.0f}°、{far:.0f}° |", flush=True)


def mirror() -> None:
    import agree
    z = rd.load("yatsu-kongo-z-8")
    sh, g = fr.load(os.path.join(rv.RUNS, rv.stem("yatsuZ", "least") + ".npz"))
    u = float(g["unit"])
    head = dict(z.head, section=dict(z.head["section"], turn=float(sh.psi)))
    own = rd.Section(head, [sh.chain(f) / u for f in range(sh.silks)], np.array([ex.MIRRORED[int(y) + 1] for y in g["yarn_of"]]), sh.src)          # 090 names 8Z's yarns as their mirrors in S
    print("| 八つ金剛組 Z | Σℓ / (絹糸 × 区間) | 区間のねじ | アプリの Z の手順表と巻き方の違う糸の組 | 立ち位置のずれ |\n|---|---|---|---|---|")
    for what, sec in (("S の鏡（書き出したもの）", z), (f"8Z を直接解いたもの（{g['done']}、めり込み {ex.overlap(sh):.1e} d_f）", own)):
        _, other, mean, far = held(sec, app.work("yatsu-kongo-z-8"))
        ell = sum(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) for p in sec.lines)
        print(f"| {what} | {ell / (len(sec.lines) * sec.length):.4f} | {math.degrees(sec.turn):+.2f}° | {other} / 28 | {mean:+.0f}°（外れ {far:.0f}°） |")
    turn, shift, e = agree.apart(cores(own)[0], cores(z)[0])
    print(f"\n糸の芯どうし（同じ番号）: 8Z を {math.degrees(turn):+.1f}° 回し {shift:+.3f} D ずらして、離れの中央値 {np.median(e):.3f} D、95% {np.percentile(e, 95):.3f} D、最大 {e.max():.3f} D")
    print("\n| 組み | 鏡に写した紐を、元の紐に一番よく重ねる置き方 | 糸の芯の離れ 中央値 / 最大（D） | どの糸も 1 本の糸に重なる |\n|---|---|---|---|")
    for nm in ("maru-yotsu-4", "hira-genji-16", "maru-genji-16"):
        s = rd.load(nm)
        turn, shift, e, one = onto_itself(s)
        print(f"| {s.head['name']} | {math.degrees(turn):+.0f}° 回し、{shift / s.length:+.2f} 区間ずらす | {np.median(e):.3f} / {e.max():.3f} | {'はい' if one else 'いいえ'} |", flush=True)
    print(f"\n十六平源氏組の鏡は、手1（東から西へ）と手2（西から東へ）の順を入れかえた手順の組みか: 巻き方の違う糸の組 {swapped_hands()} / 120")


def onto_itself(s: rd.Section) -> tuple[float, float, np.ndarray, bool]:
    """The cord's mirror (y -> -y) laid on the cord: (the turn, rad, and the shift, D, that bring the yarns' middles nearest to some yarn's middle; every point's
    distance left; each mirrored yarn lies along one and the same yarn). The cord's slow twist, which the mirror reverses, is taken off."""
    from scipy.optimize import minimize
    a, _ = cores(s)
    lines = [a.followed(f, 6) for f in range(a.silks)]
    tree, of = cKDTree(np.concatenate(lines)), np.repeat(np.arange(len(lines)), [len(p) for p in lines])
    rows = [a.followed(f, 1)[::6] * np.array([1.0, -1.0, 1.0]) for f in range(a.silks)]
    mine, own = np.concatenate(rows), np.repeat(np.arange(len(rows)), [len(p) for p in rows])

    def near(v):
        ang = v[0] + 2.0 * a.psi / a.L * mine[:, 0]
        c, k = np.cos(ang), np.sin(ang)
        return tree.query(np.stack([mine[:, 0] + 3.0 * a.L + v[1], c * mine[:, 1] - k * mine[:, 2], k * mine[:, 1] + c * mine[:, 2]], axis=1))

    cost = lambda v: float((near(v)[0] ** 2).mean())  # noqa: E731
    first = min(((t, x) for t in np.radians(np.arange(-180.0, 180.0, 7.5)) for x in np.linspace(-0.5, 0.5, 25) * a.L), key=cost)
    best = minimize(cost, first, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-8)).x
    e, k = near(best)
    return float(best[0]), float(best[1]), e, all(len(set(of[k][own == y].tolist())) == 1 for y in range(len(rows)))


def swapped_hands() -> int:
    """平源氏: pairs of yarns of the mirrored cord wound otherwise than in the app's table with its first two hands (two moves each) the other way about."""
    s = rd.load("hira-genji-16")
    tb = app.table("hira-genji-16")
    swapped = replace(tb, moves=tb.moves[2:4] + tb.moves[:2] + tb.moves[4:])
    place = {n: p for n, p in tb.resting.items()}
    over = {p: place[(7 - n - 1) % app.NOTCHES + 1] for n, p in tb.resting.items()}         # east for west: the notches' mirror about the north, 3.5
    turned = replace(s, lines=[p * np.array([1.0, -1.0, 1.0]) for p in s.lines], yarn=np.array([over[int(n)] for n in s.yarn]),
                     head=dict(s.head, section=dict(s.head["section"], turn=-s.turn), yarns=[dict(y, number=over[y["number"]], next=over[y["next"]]) for y in s.head["yarns"]]))
    had, app.table = app.table, lambda name: swapped
    try:
        w = app.work("hira-genji-16")
    finally:
        app.table = had
    return held(turned, w)[1]


def sees() -> None:
    s = rd.load("yatsu-kongo-s-8")
    thick = float(s.head["silkDiameter"])

    def spoilt(what: str, t: rd.Section) -> None:
        lines, _ = rd.cord(t, 3)
        low, under, _ = nearest(lines, thick, t.length)
        print(f"{what}: 継ぎ目の離れ {rd.seams(t).max():.2e} D、絹糸どうしの最短 {low:.4f}（0.999 より近い組 {under}）")

    sec = s.head["section"]
    spoilt("そのまま", s)
    spoilt("ねじを 1e-4 rad だけ違える", replace(s, head=dict(s.head, section=dict(sec, turn=sec["turn"] + 1e-4))))
    spoilt("ねじの向きを逆にする", replace(s, head=dict(s.head, section=dict(sec, turn=-sec["turn"]))))
    spoilt("区間の長さを 1% 詰める", replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"]))))
    nxt = s.next.copy()
    nxt[[0, 1]] = nxt[[1, 0]]
    spoilt("絹糸 2 本の行き先を入れかえる", replace(s, next=nxt))
    for nm, swap in (("yatsu-kongo-s-8", {1: 2, 2: 1}), ("hira-genji-16", {1: 16, 16: 1}), ("maru-genji-16", {n: (n + 7) % 16 + 1 for n in range(1, 17)})):
        t = rd.load(nm)
        f = lambda n: swap.get(n, n)  # noqa: E731
        u = replace(t, yarn=np.array([f(int(n)) for n in t.yarn]), head=dict(t.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in t.head["yarns"]]))
        same, other, mean, far = held(u, app.work(nm))
        print(f"{t.head['name']} の番号 {'を半周ずらす' if len(swap) > 2 else ' と '.join(map(str, swap)) + ' を入れかえる'}: 次の番号 {'同じ' if same else '違う'}"
              + (f"、巻き方の違う組 {other}、立ち位置のずれ {mean:+.0f}°（外れ {far:.0f}°）" if same else ""))


def thinned(p: np.ndarray, tol: float) -> np.ndarray:
    """The line with as few of its points as keep it within `tol` (Douglas and Peucker), its ends kept."""
    keep = np.zeros(len(p), dtype=bool)
    keep[[0, -1]] = True
    todo = [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        d = p[b] - p[a]
        v = p[a + 1:b] - p[a]
        off = np.linalg.norm(v - np.outer(v @ d / max(d @ d, 1e-30), d), axis=1)
        k = int(off.argmax())
        if off[k] > tol:
            keep[a + 1 + k] = True
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return p[keep]


def weight(sides: int = 8) -> None:
    print(f"| 組み | 絹糸 | 点 | 見出し / 点のファイル | 三角形（{sides} 角の管） 1 区間 / 10 区間 | 頂点 1 区間 / 10 区間 | 間引いた点（線からの外れ 2%・5%・10% d_f） | 10 区間の紐の長さ ÷ 幅 |\n|" + "---|" * 8)
    for nm in app.NAMES:
        s = rd.load(nm)
        pts = sum(len(p) for p in s.lines)
        segs = pts - len(s.lines)
        thick = float(s.head["silkDiameter"])
        tri, ver = 2 * sides * segs, sides * pts
        few = [sum(len(thinned(p, t * thick)) for p in s.lines) for t in (0.02, 0.05, 0.10)]
        sizes = [os.path.getsize(os.path.join(rd.EXPORT, nm + e)) for e in (".json", ".f32")]
        print(f"| {s.head['name']} | {len(s.lines)} | {pts} | {sizes[0] / 1000:.1f} / {sizes[1] / 1000:.0f} kB | {tri:,} / {10 * tri:,} | {ver:,} / {10 * ver:,} | "
              + "・".join(f"{n}" for n in few) + f" | {10 * s.length / s.head['outline']['widest']:.1f} |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    dict(cords=cords, numbers=numbers, mirror=mirror, sees=sees, weight=weight)[sys.argv[1]]()
