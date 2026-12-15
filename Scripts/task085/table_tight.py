"""Task 085: the table, the checks and the comparison picture (nothing is solved here; `tight.py` solves).

    .build/task075/venv/bin/python Scripts/task085/table_tight.py [--no-band] [--no-pictures]

**Stage one, every rung down the ladder** (8S, inside, psi = 0; 8Z the same where solved): Task 084's row
(`table_overin.row`: phi, the loops by Task 084's definition, the band on the tubes drawn D thick, lambda / the
outline's width from the side, the sum of lengths, the overlap, Task 084's checks) for each lambda. The time is
the rung's own (the ladder's running total less the last rung's).

**Stage two** (the silks) where solved: Task 083's row (`table_free.row`: the band on the silks coloured by yarn,
tiled by the solve's own screw; lambda / the outline's width from the side; a yarn's W/T square to its path;
Sigma l / (F L) over the silks; the overlap in d_f), with the checks read `inside`: Task 083's checks of the ends,
the overlap, the silks passing through each other and the eight yarns' turning, and in place of its crossing
checks (read `outside`) Task 084's, on stage one's tubes and on stage two's yarn centroids: every meeting of every
crossing in order (`overin.meeting_orders`) and Task 082's pairs (`overin.crossing_orders`). The loops are counted
on the yarns' centroids by Task 084's definition.

**The photograph compared against** is Task 084's: the recipe book p.8, 7 八つ金剛組S, band +54.5 deg, one cycle /
width 0.403 (Task 031's zoom; Task 084's `recipe_photo.py`); its mirror 8Z a -51.0 deg.

**Which lambda is "nearest the photo"**: the rung whose lambda / width is nearest 0.403 (the instructions, 2.).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import tight as tt  # noqa: E402  (points Task 084's overin at this task's cache first)

sys.path.insert(0, os.path.join(tt._SCRIPTS, "task084"))
import table_overin as to  # noqa: E402  (imports `overin`: the one tight.py loaded, by the same path)

oi, ft, br, st = tt.oi, tt.ft, tt.br, tt.st
tf, ms2, lm, sh2 = to.tf, to.ms2, to.lm, to.sh2
sv1 = tt.sv1
assert to.oi is oi, "table_overin loaded another overin"

PEEK = os.path.join(tt.BUILD, "peek")
PHOTO_BAND, PHOTO_RATIO, MIRROR_BAND = 54.5, 0.403, -51.0          # Task 084, 1.
PHOTO_LYING = os.path.join(ft.REPO, ".build", "task084", "recipe", "p8-7S-lying.png")   # Task 084's recipe_photo.py
SHOWN = (4.0, 3.5, 3.0, 2.5, 2.0, 1.75, 1.5)                        # D: stage one's rungs in the table
SILK_TOLERANCE = 1e-3                                               # d_f: Task 083's


# ------------------------------------------------------------------- stage one

def one_row(method: str, lam: float, band: bool = True):
    """Task 084's row of stage one at lambda (FileNotFoundError when not solved)."""
    oi.LAM = lam
    return to.row(tt.READING, method, tt.PSI_DEG, band)


def rung_seconds(method: str, lam: float) -> float:
    """The rung's own time: the ladder's running total less the last rung's (both kept with the rungs)."""
    i = ft.LADDER.index(lam)
    with np.load(tt.rung_path(method, lam)) as f:
        here = float(f["a_seconds"])
    if i == 0:
        return here
    with np.load(tt.rung_path(method, ft.LADDER[i - 1])) as f:
        return here - float(f["a_seconds"])


def stage_one_rows(method: str, band: bool) -> list:
    out = []
    for lam in SHOWN:
        try:
            out.append(one_row(method, lam, band))
        except FileNotFoundError:
            break
    return out


# ------------------------------------------------------------------- stage two

@dataclass(frozen=True)
class Two:
    n: int
    lam: float
    r: object                                   # Task 083's table_free.Row
    loops: object                               # Task 084's Loops, on the yarns' centroids
    meet_one: tuple[int, int, int, int]
    meet_two: tuple[int, int, int, int]
    pairs_one: tuple[int, int]
    pairs_two: tuple[int, int]


def two_row(n: int, lam: float, method: str = "8S", band: bool = True) -> Two:
    r = tf.row(n, lam, method, tt.PSI_DEG, band=band, ladder_from=tt.TOP)
    s = ft.load(n, lam, method, tt.PSI_DEG, ladder_from=tt.TOP).solved
    psi = math.radians(tt.PSI_DEG)
    c = br.centroids(s)
    plan2 = ft.plan_of(s.braid, psi, s.stations)
    ang = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    ang += 2.0 * math.pi * np.round((plan2.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(c, axis=-1)
    ys = s.yarns
    plan1 = ft.plan_of(s.braid, psi, ys.stations)
    a1 = np.unwrap(np.arctan2(ys.solved[..., 1], ys.solved[..., 0]), axis=1)
    a1 += 2.0 * math.pi * np.round((plan1.psi[:, :1] - a1[:, :1]) / (2.0 * math.pi))
    r1 = np.linalg.norm(ys.solved, axis=-1)
    loops = to.loops(SimpleNamespace(stations=s.stations, solved=c), s.braid)
    return Two(n=n, lam=lam, r=r, loops=loops,
               meet_one=oi.meeting_orders(ys.stations, a1, r1, plan1),
               meet_two=oi.meeting_orders(s.stations, ang, rho, plan2),
               pairs_one=oi.crossing_orders(ys.stations, a1, r1, plan1, tt.READING),
               pairs_two=oi.crossing_orders(s.stations, ang, rho, plan2, tt.READING))


def two_checks(t: Two) -> list[tuple[str, bool, str]]:
    r = t.r
    turns = np.array(r.turns)
    return [
        ("左端が動いていない", r.ends_left <= 1e-12, f"{r.ends_left:.1e} d_f"),
        ("右端は左端を φ 回したもの（形はそのまま）", r.ends_shape <= 1e-9, f"{r.ends_shape:.1e} d_f"),
        ("最大めり込み ≤ 1e-3 d_f", r.pen <= SILK_TOLERANCE, f"{r.pen:.1e} d_f"),
        ("どの交差も、出会う所すべてが順に初めの形と同じ上下（上＝内。一段目の管・二段目の糸の重心）",
         t.meet_one[0] == t.meet_one[1] and t.meet_one[2] == t.meet_one[3]
         and t.meet_two[0] == t.meet_two[1] and t.meet_two[2] == t.meet_two[3],
         f"一段目 {t.meet_one[0]} / {t.meet_one[1]}（出会い {t.meet_one[2]} / {t.meet_one[3]}）、"
         f"二段目 {t.meet_two[0]} / {t.meet_two[1]}（出会い {t.meet_two[2]} / {t.meet_two[3]}）"),
        ("交差の上下の順が、どの組でも手順どおり（082 の読み、上＝内）",
         t.pairs_one[0] == t.pairs_one[1] and t.pairs_two[0] == t.pairs_two[1],
         f"一段目 {t.pairs_one[0]} / {t.pairs_one[1]} 組、二段目 {t.pairs_two[0]} / {t.pairs_two[1]} 組"),
        ("一段目の糸の絡みが初めの形と同じ（右端の回りのぶんを引いて）", r.yarn_windings < 0.5,
         f"最大の差 {r.yarn_windings:.1e} 回"),
        ("絹糸の通り抜け 0（二段目の右端の回りのぶんを引いて）", r.passed == 0, f"{r.passed} 組"),
        ("8本とも同じ向きに回る（中央の2サイクル）", bool(np.all(np.sign(turns) == np.sign(turns[0]))),
         " ".join(f"{v:+.3f}" for v in turns)),
    ]


def stage_two_rows(band: bool) -> tuple[list[Two], list[str]]:
    """Every stage two kept in this task's cache (8S), and what the logs say of those that did not finish."""
    out, failed = [], []
    for name in sorted(os.listdir(ft.CACHE)):
        if "_untwisted" not in name or not name.startswith("yatsu-kongo-8S"):
            continue
        n = int(name.split("_untwisted")[1].split("_")[0])
        lam = float(name.split("_lam")[1].split("_")[0])
        if name.endswith(".jammed.txt"):
            failed.append(f"N = {n}、λ = {lam:g} D: {open(os.path.join(ft.CACHE, name)).read().strip()}")
        elif name.endswith(".timeout.npz"):
            with np.load(os.path.join(ft.CACHE, name)) as f:
                pens = f["penetrations"]
                failed.append(f"N = {n}、λ = {lam:g} D: 時間切れ {float(f['seconds']):.0f} 秒（絹糸 {float(f['size']):.3f} d_f、"
                              f"{int(f['rounds'])} 回、最後の重なり {pens[-1] if len(pens) else math.nan:.3f} d_f）")
        elif name.endswith(".npz"):
            out.append(two_row(n, lam, band=band))
    return sorted(out, key=lambda t: (t.lam, t.n)), failed


# ------------------------------------------------------------------- the table

HEADER = ("| 段 | 組み | N | λ / D | φ（°） | 輪っか（本あたり） | 帯の傾き（°） | 1サイクル ÷ 幅 | W/T（束） | Σℓ | 最大めり込み | 時間 |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def band_said(b) -> str:
    return "—" if b is None or math.isnan(b.angle) else f"{b.angle:+.1f}（{b.said()}）"


def line_one(r, method: str) -> str:
    sec = rung_seconds(method, r.lam)
    return (f"| 一段目 | {method} | — | {r.lam:g} | {r.phi:+.2f} | {r.loops.count.mean():.3f}（最も鋭い折れ "
            f"{r.loops.sharpest.min():.0f}–{r.loops.sharpest.max():.0f}°） | {band_said(r.band)} | {r.ratio:.3f} | — "
            f"| Σℓ / (8L) {r.over_8l:.4f} | 管の {r.pen_tube:.1e}（{r.pen_d:.1e} D） | {sec / 60:.1f} 分（梯子の和 {r.seconds / 60:.1f} 分） |")


def line_two(t: Two) -> str:
    r = t.r
    return (f"| 二段目 | 8S | {t.n} | {t.lam:g} | {r.phi_one:+.2f} → {r.phi:+.2f} | {t.loops.count.mean():.3f}（最も鋭い折れ "
            f"{t.loops.sharpest.min():.0f}–{t.loops.sharpest.max():.0f}°） | {band_said(r.band)} | {r.ratio:.3f} "
            f"| {r.wt:.2f} | Σℓ / (FL) {r.total_over_fl:.4f} | {r.pen:.1e} d_f | {r.seconds / 60:.1f} 分 |")


def nearest(rows, ratio_of=lambda r: r.ratio):
    return min(rows, key=lambda r: abs(ratio_of(r) - PHOTO_RATIO)) if rows else None


# ------------------------------------------------------------------- the picture

def _band_rows(img: Image.Image, width_px: float) -> Image.Image:
    """A lying braid drawn by table_free.picture: its outline is width_px wide about the picture's middle row."""
    mid = img.height / 2.0
    return img.crop((0, int(round(mid - width_px / 2)), img.width, int(round(mid + width_px / 2))))


def compare_picture(two: Two | None, one_lams: list[tuple[float, str]], height: int = 140) -> str:
    """The photo, the best stage two (when one is solved) and stage one at the lambdas given (with why each was
    chosen), laid down, at one width (`height` px), one above another: Task 084's compare-photo.png."""
    os.makedirs(PEEK, exist_ok=True)
    items = []
    photo = Image.open(PHOTO_LYING).convert("RGB")
    sys.path.insert(0, os.path.join(tt._SCRIPTS, "task031"))
    import measure_photographs as mp  # noqa: E402  (the photo is on concrete: Task 031's braidness cuts it)
    score = mp.braidness(photo)
    rows = np.nonzero((score > 1.0).mean(1) > 0.8)[0]
    p = photo.crop((0, rows.min(), photo.width, rows.max() + 1))
    items.append((f"レシピ本 p.8「7 八つ金剛組S」（横にした）: 帯 +{PHOTO_BAND}°、比（1サイクル ÷ 幅）{PHOTO_RATIO}",
                  p.resize((int(p.width * height / p.height), height))))
    if two is not None:
        s = ft.load(two.n, two.lam, "8S", tt.PSI_DEG, ladder_from=tt.TOP).solved
        img, _ = tf.picture(s, height)
        items.append((f"二段目 N = {two.n}、λ = {two.lam:g} D（帯 {two.r.band.angle:+.1f}°、1サイクル ÷ 幅 {two.r.ratio:.3f}、"
                      f"W/T {two.r.wt:.2f}）", _band_rows(img, height)))
    for one_lam, why in one_lams:
        r = one_row("8S", one_lam, band=True)
        ys, _ = tt.load_one("8S", one_lam)
        drawn = tf.yarns_drawn(ys, tt.make("8S", one_lam))
        img, _ = tf.picture(drawn, height)
        items.append((f"一段目 λ = {one_lam:g} D・{why}（管を D の太さで）: 帯 {r.band.angle:+.1f}°、比 {r.ratio:.3f}",
                      _band_rows(img, height)))
    font = sh2._font(22)
    w = min(min(i.width for _, i in items), 1400)
    sheet = Image.new("RGB", (w + 20, len(items) * (height + 50) + 10), "white")
    d = ImageDraw.Draw(sheet)
    y = 10
    for label, im in items:
        d.text((10, y), label, fill=(0, 0, 0), font=font)
        y += 32
        sheet.paste(im.crop((0, 0, w, height)), (10, y))
        y += height + 18
    path = os.path.join(PEEK, "compare-photo.png")
    sheet.save(path)
    return path


# ------------------------------------------------------------------- main

def main(argv: list[str]) -> None:
    band = "--no-band" not in argv
    bad = 0
    print(f"比べる写真: レシピ本 p.8「7 八つ金剛組S」帯 +{PHOTO_BAND}°、1サイクル ÷ 幅 {PHOTO_RATIO}（Task 084）。鏡 8Z a {MIRROR_BAND:+.1f}°")
    print()
    print(HEADER)
    ones = stage_one_rows("8S", band)
    for r in ones:
        print(line_one(r, "8S"))
    twos, failed = stage_two_rows(band)
    for t in twos:
        print(line_two(t))
    for f in failed:
        print(f"| 二段目 | 8S | {f} |")
    zs = stage_one_rows("8Z", band)
    for r in zs:
        print(line_one(r, "8Z"))
    print()
    solved_ones = [r for r in ones if r.pen_tube <= to.TOLERANCE]
    if solved_ones:
        smallest = min(solved_ones, key=lambda r: r.lam)
        near = nearest(solved_ones)
        print(f"一段目で組めた最も小さい λ: {smallest.lam:g} D（めり込み 管の {smallest.pen_tube:.1e}）")
        print(f"一段目で写真の {PHOTO_RATIO} に最も近い λ: {near.lam:g} D（1サイクル ÷ 幅 {near.ratio:.3f}、帯 {band_said(near.band)}）")
    if twos:
        nt = nearest(twos, lambda t: t.r.ratio)
        print(f"二段目で写真の {PHOTO_RATIO} に最も近い: N = {nt.n}、λ = {nt.lam:g} D（1サイクル ÷ 幅 {nt.r.ratio:.3f}、"
              f"帯 {band_said(nt.r.band)}、W/T {nt.r.wt:.2f}）")
    print()
    for r in ones + zs:
        method = r.method
        print(f"一段目 {method}（λ = {r.lam:g} D）: 中央の2サイクルで回る量 {' '.join(f'{v:+.3f}' for v in r.turns)}、"
              f"輪郭の幅 {r.side_d:.3f} D、管の太さ {ft.tube_of(tt.make(method, r.lam)) / tt.make(method, r.lam).unit:.3f} D")
        for name, ok, said in to.checks(r):
            if ok is None:
                print(f"  --  {name}: {said}")
                continue
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    for t in twos:
        r = t.r
        print(f"二段目 N = {t.n}（λ = {t.lam:g} D）: φ {r.phi_one:+.2f} → {r.phi:+.2f}°、組みの外径 {r.outer:.3f} D、"
              f"輪郭の幅 {r.side:.2f} d_f、内側の空き（重心の最小の距離、最小・中央・最大）"
              f"{r.inner[0]:.3f} / {r.inner[1]:.3f} / {r.inner[2]:.3f} D、帯のつなぎ目 最大 {r.seam_max:.2f}・中央 {r.seam_median:.2f} d_f、"
              f"一段目 {r.seconds_one / 60:.1f} 分（梯子の和）")
        for name, ok, said in two_checks(t):
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    if "--no-pictures" not in argv and solved_ones:
        best_two = nearest([t for t in twos if t.r.pen <= SILK_TOLERANCE], lambda t: t.r.ratio)
        if best_two is not None:
            same_lam = [t for t in twos if t.lam == best_two.lam and t.r.pen <= SILK_TOLERANCE]
            best_two = max(same_lam, key=lambda t: t.n)
        by_band = min(solved_ones, key=lambda r: abs(r.band.angle - PHOTO_BAND)) if band else None
        lams = [(nearest(solved_ones).lam, "比が写真に最も近い")]
        if by_band is not None and by_band.lam != lams[0][0]:
            lams.append((by_band.lam, "帯が写真に最も近い"))
        if best_two is None:
            print("二段目は解けたものが無い（絵には入れない）")
        print("絵:", compare_picture(best_two, lams))
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1:])
