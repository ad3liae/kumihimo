"""Task 130: the textbook's photos of 十二金剛組 S and Z read, and pictures of the solves read by the same code (Task 129's `read_photos.py`, whose rules these are).

    .build/task075/venv/bin/python Scripts/task130/read_photos.py photos             # the headings of p.41 (S) and p.40 (Z), and of p.37 and p.36 (八つ金剛組 S and Z) beside them
    .build/task075/venv/bin/python Scripts/task130/read_photos.py solves [NAME ...]  # every settled silk solve of the ladder (or those) by its own numbers, and the lambda the photos ask for
    .build/task075/venv/bin/python Scripts/task130/read_photos.py drawn NAME ...     # these drawn from eight sides and read as the photos are
    .build/task075/venv/bin/python Scripts/task130/read_photos.py beside NAME ...    # the photos over those solves, .build/task130/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task130/read_photos.py app                # the photos and the app's card and 3D (.build/task130/shots/)

**The photos** (outside git): 600 dpi, plied yarn, the tassel to the right. The recipe book has no 十二金剛組, so nothing here is of untwisted 組糸. Every place of the stand keeps its colour from
dan to dan and the colours fill half the circle (three of them; 八つ金剛's two), so the cord is the same after half a turn: **the colours' period / width** is (180 deg / the turn of a dan) x lambda / W.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import base
import peek as pk

r129 = base.by_path("photos129", "task129", "read_photos.py")           # reads this folder's `base` and `peek`
lk, one, two, fr, hd, fa = pk.lk, base.one, base.two, base.fr, base.hd, base.fa
Shot, WAY = r129.Shot, r129.WAY
SHOTS = {"tS": Shot("教科書 p.41 の頭（S）", "t-041.jpg", (0, 720, 2780, 935), False, "textbook", "S", "figure"),
         "tZ": Shot("教科書 p.40 の頭（Z）", "t-040.jpg", (980, 720, 2850, 950), False, "textbook", "Z", "figure")}         # right of the yellow disc
EIGHT = {"yS": Shot("教科書 p.37 の頭（八つ金剛 S）", "t-037.jpg", (0, 775, 2840, 970), False, "textbook", "S", "eight"),
         "yZ": Shot("教科書 p.36 の頭（八つ金剛 Z）", "t-036.jpg", (1000, 765, 2990, 935), False, "textbook", "Z", "eight")}
r129.SHOTS = SHOTS | EIGHT
r129.READ = os.path.join(base.HOME, "photo", "_read.json")
pk.AS |= {"黄": (0.93, 0.79, 0.55), "桃": (0.90, 0.63, 0.68)}
pk.NAMES["eight"] = ("黄", "黄", "桃", "桃") * 2


def solves(names: list[str]) -> None:
    ask = r129.want()
    rows = []
    print("| 解 | λ（1段） / D | 敷き方 | Σℓ ÷（120 L） | 1段のねじ | 幅（D、向き 15° ごと 平均・最小〜最大） | 色の周期 ÷ 幅 | 丸い面での帯の傾き |\n|---|---|---|---|---|---|---|---|")
    for nm in names or [n for n, _, _ in r129.ladders()]:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        p, w, lean = r129.own_period(sh, g)
        ws = r129.widths(sh, float(g["unit"]))
        rows.append((str(g["way"]), float(g["lam"]), one.ratio(sh), p, w))
        print(f"| {nm} | {float(g['lam']):g} | {WAY[str(g['way'])]} | {one.ratio(sh):.5f} | {math.degrees(sh.psi) * float(g['lam']) * float(g['unit']) / sh.L:+.2f}° | {w:.3f}・{ws.min():.3f}〜{ws.max():.3f} | {p:.3f} | {lean:.1f}° |", flush=True)
    if names or len(rows) < 2:
        return
    print()
    for way in two.WAYS:
        mine = sorted((r for r in rows if r[0] == way), key=lambda r: r[3])
        if len(mine) < 2:
            continue
        seen, lam = np.array([r[3] for r in mine]), np.array([r[1] for r in mine])
        for w, s in SHOTS.items():
            inside = seen.min() < ask[w] < seen.max()
            at = float(np.exp(np.interp(math.log(ask[w]), np.log(seen), np.log(lam))))
            print(f"{WAY[way]}、{s.title} の {ask[w]:.3f} になる λ = {at:.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


def lean_of(sh: fr.Shape, unit: float, yn: np.ndarray) -> str:
    """The bands' lean read as the photos' is, from four sides, a pair and the pair over against it alike: for any of the three 金剛組 (`shapes.py kongo`), 天 at the right."""
    n = int(yn.max()) + 1
    of = [(0.93, 0.47, 0.33), (0.96, 0.85, 0.45), (0.35, 0.65, 0.50), (0.35, 0.50, 0.85)]
    lk.COLOURINGS[f"pairs{n}"] = tuple(of[y // 2 % (n // 4)] for y in range(n))
    got = []
    for d in range(0, 180, 45):
        st = lk.straight(lk.drawn(sh, yn, f"pairs{n}", float(d), unit, sections=int(60.0 * unit / sh.L) + 1), "render")
        m = st.rgb.shape[1]
        got.append(r129.leans(lk.Straight(st.rgb[:, m // 16:m - m // 16], st.width, st.spread)))
    return "・".join(f"{v:+.1f}°" for v in np.array(got).mean(axis=0))


def drawn(names: list[str]) -> None:
    jobs = [(nm, "figure", d) for nm in names for d in range(0, 180, 45)]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(r129._drawn, jobs))
    print("絵を写真と同じに読んだ値（左が地、右が天）\n\n| 解 | 色の周期 ÷ 幅（4 方向） | 帯の傾き（ぼかし 3 つ、4 方向の平均） | 色の順（左から。周期の中の場所） |\n|---|---|---|---|")
    for k in range(0, len(jobs), 4):
        four = got[k:k + 4]
        ln = np.array([v[1] for v in four]).mean(axis=0)
        print(f"| {jobs[k][0]} | " + "・".join(f"{v[0]:.3f}" for v in four) + " | " + "・".join(f"{v:+.1f}°" for v in ln) + f" | {four[0][2]} |")


def beside(names: list[str]) -> str:
    """Each photo over the solves. S is the solve; Z its mirror, with the colours the book has on Z's threads (`peek.COLOURINGS`)."""
    strips = []
    for w, s in SHOTS.items():
        strips.append(r129.way_up(w))
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            st = r129.picture(sh, g, s.colouring + ("Z" if s.braid == "Z" else ""), 20.0, 60.0)
            strips.append((f"1段 {float(g['lam']):g} D の解{'を鏡に映したもの' if s.braid == 'Z' else ''}、右が天", (r129.mirrored(st) if s.braid == "Z" else st).rgb))
    return r129.r124.stacked(strips, f"beside-{names[0]}.png", 9.0)


def app() -> str:
    """Each photo over the app's 3D in its colours as near as the 30 have them, and the two cards in the sample colouring; read as the photos are (`shoot.sh`'s shots)."""
    strips = []
    for w, s in SHOTS.items():
        a = lk.app_strip(f"{w}.png", 0.94)
        got = r129.period(a)
        print(f"{s.title}: アプリの3D を同じに読んで 色の周期 ÷ 幅 {got:.3f}、帯の傾き " + "・".join(f"{v:+.1f}°" for v in r129.leans(a)))
        strips += [r129.way_up(w), (f"アプリの 3D（右が天）　色の周期 ÷ 幅 {got:.2f}", a.rgb)]
    for b in "sz":
        strips.append((f"アプリのカード 十二金剛{b.upper()}（見本配色）", lk.app_strip(f"card-{b}.png", 0.94).rgb))
    return r129.r124.stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(lk.PEEK, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        r129.photos()
    elif what == "solves":
        solves(sys.argv[2:])
    elif what == "drawn":
        drawn(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
