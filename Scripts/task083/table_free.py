"""Task 083: the table, the checks and the colour band of the solves with the braid free to turn.

    .build/task075/venv/bin/python Scripts/task083/table_free.py                # every solve kept (nothing is solved)
    .build/task075/venv/bin/python Scripts/task083/table_free.py --no-band      # without drawing (faster)

**psi** (the instructions, 2.): stage one (tubes) at lambda = 4 D for every frame psi kept, with its phi, its sum of
lengths (the least is chosen), and the checks that need stage one only.

**The band is read as Task 082 reads it** (`measure.read_band`, the photo's colours and width), on the middle two
cycles repeated along the braid by **the braid's own screw**: Task 082 turned each copy by the procedure's
2 x 157.5 deg; with the braid free to turn, the screw is what the solve itself turns over the middle two cycles
(`screw`: the turn that best takes the silks in the first plane of the middle two cycles to those in the last,
F x 2 points, mod 360 deg). The seam beside it says how good a screw that is.

**One cycle over the outline from the side** uses lambda itself (the procedure's period along x, which the node
planes fix). Task 082 took one cycle from the yarns' turning against the procedure's 157.5 deg a cycle
(`braid.measure`'s `cycle`); the yarns' turning is now phi's, not the procedure's, so that number would say
how far the braid turned, not how long a cycle is.

**The checks** (Task 082's, the ends and the windings changed for the turn): the left end did not move and the
right end is the left end turned by phi (its shape held); the largest overlap; the crossings (Task 078's reading
and Task 082's orders, stage one's tubes and stage two's yarns); stage one's yarns wind about each other as the
first shape does once the right end's turn is taken off (every pair's winding changes by exactly
(phi - phi_first) / 360 deg when nothing passes through anything); no silk passed through another (the same
with stage two's own turn); every yarn turns the same way over the middle two cycles.

**丸四つ組** (the instructions, 5.): Task 081's maru-yotsu (the text's way) at N = 10, lambda = 3 D, with phi free,
against Task 078's solve with the right end held (`solve081.load`, read from Task 078's cache).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import freeturn as ft  # noqa: E402

ms2 = ft._load("measure", os.path.join(ft._SCRIPTS, "task082", "measure.py"))
ck2 = ft._load("check", os.path.join(ft._SCRIPTS, "task082", "check.py"))
kg, br, st, sk, sv1, sv2 = ft.kg, ft.br, ft.st, ft.sk, ft.sv1, ft.sv2
lm = ms2.lm
TOLERANCE = 1e-3
PSI_LAMBDA = 4.0


# ------------------------------------------------------------------ the braid's screw

def screw(s: br.Solved) -> float:
    """The turn (radians, mod 2 pi in (-pi, pi]) that best takes every silk in the first plane of the middle
    two cycles to itself in the last."""
    mid = np.nonzero(br.middle(s))[0]
    a, _ = ft.end_turn(s.nodes[:, mid[0], 1:], s.nodes[:, mid[-1], 1:])
    return a


@dataclass(frozen=True)
class Tiled:
    nodes: np.ndarray
    seam_max: float
    seam_median: float


def tiled(s: br.Solved, copies: int, turn: float) -> Tiled:
    """Task 082's `measure.tiled` with the turn given (the middle two cycles' own)."""
    mid = np.nonzero(br.middle(s))[0]
    unit = s.nodes[:, mid[0]:mid[-1] + 1].copy()
    span = float(s.stations[mid[-1]] - s.stations[mid[0]])
    gap = np.linalg.norm(ms2._rotate(unit[:, :1], turn) + np.array([span, 0, 0]) - unit[:, -1:], axis=-1)
    parts = []
    for m in range(copies):
        part = ms2._rotate(unit, turn * m)
        part[..., 0] += span * m - span * copies / 2.0
        parts.append(part if m == 0 else part[:, 1:])
    return Tiled(nodes=np.concatenate(parts, axis=1), seam_max=float(gap.max()), seam_median=float(np.median(gap)))


def picture(s: br.Solved, width_px: float, length_in_widths: float = ms2.PHOTO_LENGTH_IN_WIDTHS,
            colours=None) -> tuple[Image.Image, Tiled]:
    """Task 082's `measure.picture` with the solve's own screw (above)."""
    import pyvista as pv
    sh = lm.sheets079()
    w = ms2.side_width(s)
    px_per_df = width_px / w
    length = length_in_widths * w
    copies = int(math.ceil(length / (2.0 * s.braid.cycle))) + 2
    t = tiled(s, copies, screw(s))
    sh.v.paint(colours or ms2.palette())
    image_w = int(round(length * px_per_df))
    image_h = int(round(2.5 * width_px)) // 2 * 2
    pl = pv.Plotter(off_screen=True, window_size=(image_w, image_h))
    pl.set_background((1.0, 1.0, 1.0))
    sh.v078.add_braid(pl, SimpleNamespace(nodes=t.nodes, yarn_of=s.yarn_of, ply_of=s.ply_of))
    sh.v075.light_the_silk(pl)
    view, up = sh.v075.view_direction("side")
    pl.camera.focal_point = (0.0, 0.0, 0.0)
    pl.camera.position = tuple(view * length * 3.0)
    pl.camera.up = up
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = image_h / 2.0 / px_per_df
    out = Image.fromarray(pl.screenshot(None, return_img=True)).convert("RGB")
    pl.close()
    return out, t


def band_of(s: br.Solved, width_px: float | None = None) -> tuple[ms2.Band, Tiled]:
    w = width_px or ms2.photo().width
    lying, t = picture(s, w)
    reading, _ = ms2.read_band(lying.transpose(Image.Transpose.ROTATE_270), w)
    return reading, t


# ----------------------------------------------------- the band on stage one's yarns

def yarns_drawn(ys: br.YarnStage, braid: st.Braid) -> SimpleNamespace:
    """Stage one's yarns as a solve of eight filaments, in units of the yarn's diameter D: Task 078's drawing
    draws a filament one unit thick, so each yarn is drawn as a tube of D along stage one's path (thicker than
    the tube solved below lambda = 5.75 D, which is lambda / 5.75). For the band when stage two is not solved."""
    unit = braid.unit
    nodes = br._positions(ys.stations / unit, ys.solved / unit)
    k = len(ys.solved)
    return SimpleNamespace(nodes=nodes, stations=ys.stations / unit, yarn_of=np.arange(k), ply_of=np.zeros(k, dtype=int),
                           braid=SimpleNamespace(cycle=braid.cycle / unit, length=braid.length / unit, cycles=braid.cycles))


def tube_band(ys: br.YarnStage, braid: st.Braid) -> tuple[ms2.Band, Tiled, float]:
    """The band read as the photo's on stage one's yarns drawn D thick (yarns_drawn): (band, tiled, screw deg)."""
    s = yarns_drawn(ys, braid)
    b, t = band_of(s)
    return b, t, math.degrees(screw(s))


# ------------------------------------------------------------------------ windings

def yarn_winding_change(ys: br.YarnStage, turn: float) -> float:
    """Stage one: the largest change of a pair's winding against the first shape, less turn / 2 pi (what the
    right end's turn alone changes every pair by)."""
    d = br.windings(ys.solved) - br.windings(ys.first)
    off = ~np.eye(len(d), dtype=bool)
    return float(np.abs(d[off] - turn / (2.0 * math.pi)).max())


def passed_through(s: br.Solved, turn: float) -> int:
    """Task 078's `passed_through` with stage two's own turn of the right end taken off."""
    d = br.windings(s.nodes[:, :, 1:]) - br.windings(s.first[:, :, 1:])
    d = d - turn / (2.0 * math.pi)
    np.fill_diagonal(d, 0.0)
    return int(np.count_nonzero(np.triu(np.abs(d) > 0.5, 1)))


def crossing_orders(s: br.Solved) -> tuple[tuple[int, int], tuple[int, int]]:
    """Task 082's `check.yarn_crossings` (stage one's tubes and stage two's yarns): kongo only."""
    return ck2.yarn_crossings(s)


# ---------------------------------------------------------------------------- a row

@dataclass(frozen=True)
class Row:
    method: str
    n: int
    lam: float
    psi: float                          # deg
    phi_first: float                    # deg
    phi_one: float                      # deg
    phi: float                          # deg
    screw: float                        # deg over the middle two cycles, mod 360
    outer: float                        # D
    side: float                         # d_f
    ratio: float                        # lambda / side
    band: ms2.Band
    seam_max: float
    seam_median: float
    wt: float
    total_over_fl: float
    total: float                        # d_f
    pen: float
    seconds: float
    seconds_one: float
    turns: tuple[float, ...]            # each yarn over the middle two cycles
    crossings: tuple[int, int]
    orders: tuple[tuple[int, int], tuple[int, int]] | None
    yarn_windings: float
    passed: int
    ends_left: float
    ends_shape: float
    inner: tuple[float, float, float]


def row(n: int, lam: float, method: str = "8S", psi: float = 0.0, band: bool = True,
        ladder_from: float | None = 16.0, hold_two: bool = False) -> Row:
    fr = ft.load(n, lam, method, psi, ladder_from=ladder_from, hold_two=hold_two)
    s = fr.solved
    m = br.measure(s)
    unit = s.braid.unit
    checks = br.crossing_checks(s)
    mid = br.middle(s)
    inner_r = np.linalg.norm(br.centroids(s)[:, mid], axis=-1).min(axis=0) / unit
    side = ms2.side_width(s)
    if band:
        b, t = band_of(s)
        seam_max, seam_median = t.seam_max, t.seam_median
    else:
        b, seam_max, seam_median = ms2.Band(width=math.nan, readings=((0, math.nan, math.nan),) * 4), math.nan, math.nan
    return Row(method=method, n=n, lam=lam, psi=psi, phi_first=math.degrees(fr.phi_first),
               phi_one=math.degrees(fr.phi_one), phi=math.degrees(fr.phi), screw=math.degrees(screw(s)),
               outer=m.outer / unit, side=side, ratio=s.braid.cycle / side, band=b, seam_max=seam_max,
               seam_median=seam_median, wt=m.ratio, total_over_fl=m.total_over_fl, total=s.report.total_length,
               pen=s.report.max_penetration, seconds=s.seconds, seconds_one=s.yarns.report.seconds,
               turns=tuple(float(v) for v in m.turns), crossings=(sum(c.ok for c in checks), len(checks)),
               orders=crossing_orders(s) if ft.is_kongo(s.braid) else None,
               yarn_windings=yarn_winding_change(s.yarns, fr.phi_one - fr.phi_first),
               passed=passed_through(s, fr.phi - fr.phi_one), ends_left=fr.ends_left, ends_shape=fr.ends_shape,
               inner=(float(inner_r.min()), float(np.median(inner_r)), float(inner_r.max())))


def checks(r: Row) -> list[tuple[str, bool, str]]:
    turns = np.array(r.turns)
    out = [
        ("左端が動いていない", r.ends_left <= 1e-12, f"{r.ends_left:.1e} d_f"),
        ("右端は左端を φ 回したもの（形はそのまま）", r.ends_shape <= 1e-9, f"{r.ends_shape:.1e} d_f"),
        ("最大めり込み ≤ 1e-3 d_f", r.pen <= TOLERANCE, f"{r.pen:.1e} d_f"),
        ("交差が手順どおり（078 の読み: 予定の場所に最も近い交差で、上の糸が外）", r.crossings[0] == r.crossings[1],
         f"{r.crossings[0]} / {r.crossings[1]}"),
    ]
    if r.orders is not None:
        one, two = r.orders
        out.append(("交差の上下の順が、どの組でも手順どおり（一段目の管・二段目の糸）",
                    one[0] == one[1] and two[0] == two[1],
                    f"一段目 {one[0]} / {one[1]} 組、二段目 {two[0]} / {two[1]} 組"))
    out += [
        ("一段目の糸の絡みが初めの形と同じ（右端の回りのぶんを引いて）", r.yarn_windings < 0.5,
         f"最大の差 {r.yarn_windings:.1e} 回"),
        ("絹糸の通り抜け 0（二段目の右端の回りのぶんを引いて）", r.passed == 0, f"{r.passed} 組"),
    ]
    if r.method != "maru":
        out.append(("8本とも同じ向きに回る（中央の2サイクル）", bool(np.all(np.sign(turns) == np.sign(turns[0]))),
                    " ".join(f"{v:+.3f}" for v in turns) + f"（8本の平均 {turns.mean():+.3f}、"
                    f"φ / c × 2 = {2 * r.phi / 4 / 360:+.3f}）"))
    return out


# ------------------------------------------------------------------- psi (stage one)

@dataclass(frozen=True)
class PsiRow:
    psi: float                          # deg
    phi_first: float                    # deg
    phi: float                          # deg
    total_tubes: float                  # the sum of lengths, in tubes
    total_d: float                      # in D
    pen: float                          # of the tube
    seconds: float
    rounds: int
    orders: tuple[int, int]
    windings: float
    turns: np.ndarray                   # each yarn over the middle two cycles
    rho_mid: float                      # D: the yarns' median distance from the axis over the middle two cycles


def psi_row(psi: float, lam: float = PSI_LAMBDA, method: str = "8S", ladder_from: float | None = 16.0) -> PsiRow:
    b = ft.make(10, lam, method)
    ys, phi = ft.stage_one(b, math.radians(psi), solve_missing=False, ladder_from=ladder_from)
    t = ys.stations
    c = ys.solved
    pl = ft.plan_of(b, math.radians(psi), t)
    ang = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(c, axis=-1)
    ok, pairs = ck2.crossing_orders(t, ang, rho, kg.plan(b, t))
    mid = np.abs(t) <= b.cycle + 1e-9
    turns = (ang[:, mid][:, -1] - ang[:, mid][:, 0]) / (2.0 * math.pi)
    phi_first = b.cycles * math.radians(psi)
    return PsiRow(psi=psi, phi_first=math.degrees(phi_first), phi=math.degrees(phi),
                  total_tubes=ys.report.total_length / ys.tube, total_d=ys.report.total_length / b.unit,
                  pen=ys.report.max_penetration / ys.tube, seconds=ys.report.seconds, rounds=ys.report.rounds,
                  orders=(ok, pairs), windings=yarn_winding_change(ys, phi - phi_first), turns=turns,
                  rho_mid=float(np.median(rho[:, mid]) / b.unit))


def psi_table(lam: float = PSI_LAMBDA, method: str = "8S") -> list[PsiRow]:
    out = []
    for p in ft.PSIS_DEG:
        try:
            out.append(psi_row(p, lam, method))
        except FileNotFoundError:
            continue
    return out


def chosen_psi(rows: list[PsiRow]) -> float:
    return min(rows, key=lambda r: r.total_tubes).psi


# --------------------------------------------------------------------- maru-yotsu

def maru_rows(n: int = 10, lam: float = 3.0) -> list[str]:
    """The maru-yotsu check: phi, and the free solve against Task 078's held one."""
    fr = ft.load(n, lam, "maru")
    s = fr.solved
    held = sv1.load(n, lam)                      # Task 078's (N = 10, s = d_f), read from its cache
    m, mh = br.measure(s), br.measure(held)
    unit = s.braid.unit
    gap = np.linalg.norm(br.centroids(s) - br.centroids(held), axis=-1) / unit
    ys_held = sv1.stage_one(s.braid)
    return [
        f"丸四つ組 N = {n}、λ = {lam:g} D（081 の作り、本文どおり）: 一段目 φ = {math.degrees(fr.phi_one):+.3f}°、"
        f"二段目 φ = {math.degrees(fr.phi):+.3f}°（初めの形 0°）",
        f"  一段目の管の長さの和: 自由 {s.yarns.report.total_length / unit:.4f} D、078（固定）"
        f"{ys_held.report.total_length / unit:.4f} D（差 {100 * (s.yarns.report.total_length / ys_held.report.total_length - 1):+.4f}%）",
        f"  Σℓ: 自由 {s.report.total_length:.3f} d_f、078（固定）{held.report.total_length:.3f} d_f"
        f"（差 {100 * (s.report.total_length / held.report.total_length - 1):+.4f}%）",
        f"  糸の重心の、078 の解との隔たり: 中央の2サイクルで最大 {gap[:, br.middle(s)].max():.3f} D、全長で {gap.max():.3f} D",
        f"  組みの外径 自由 {m.outer / unit:.3f} D・固定 {mh.outer / unit:.3f} D、糸の W/T 自由 {m.ratio:.3f}・固定 {mh.ratio:.3f}、"
        f"中央の2サイクルで回る量（4本）自由 " + " ".join(f"{v:+.3f}" for v in m.turns)
        + " ・固定 " + " ".join(f"{v:+.3f}" for v in mh.turns),
        f"  最大めり込み {s.report.max_penetration:.1e} d_f、時間 一段目 {s.yarns.report.seconds:.0f} 秒・二段目 {s.report.seconds:.0f} 秒",
    ]


# ------------------------------------------------------------------------------- main

TABLE_HEADER = ("| 組み | N | λ / D | 選んだ ψ（°/サイクル） | 解けた φ（°、c サイクルで） | 色の帯の傾き（°） "
                "| 1サイクル ÷ 横から見た輪郭の幅 | Σℓ / (8NL) | 最大めり込み / d_f | 時間 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def table_row(r: Row) -> str:
    return (f"| 8S | {r.n} | {r.lam:g} | {r.psi:g} | {r.phi:+.1f}（一段目 {r.phi_one:+.1f}、初め {r.phi_first:g}） "
            f"| {r.band.angle:+.1f}（{r.band.said()}） | {r.ratio:.3f} | {r.total_over_fl:.4f} | {r.pen:.1e} "
            f"| {r.seconds / 60:.0f} 分（一段目 {r.seconds_one / 60:.0f} 分） |")


def describe(r: Row) -> str:
    return (f"{r.method} N = {r.n} lambda = {r.lam:g} D psi = {r.psi:g}: phi {r.phi_first:g} -> {r.phi_one:+.2f} -> "
            f"{r.phi:+.2f} deg ({r.phi / 4:+.2f} a cycle); screw over the middle two cycles {r.screw:+.2f} deg (mod 360); "
            f"turns over the middle two cycles " + " ".join(f"{v:+.3f}" for v in r.turns)
            + f"; outer {r.outer:.3f} D, side {r.side:.2f} d_f, W/T {r.wt:.3f}, sum {r.total:.1f} d_f; "
              f"innermost yarn {r.inner[0]:.2f} / {r.inner[1]:.2f} / {r.inner[2]:.2f} D from the axis; "
              f"seam {r.seam_median:.2f} (max {r.seam_max:.2f}) d_f")


def solved_rows() -> list[tuple[int, float, str, float, bool]]:
    """Every row tried (solved, jammed or out of time): (N, lambda, method, psi, phi held in stage two)."""
    out = []
    for n in (3, 10, 19):
        for lam in LAMS:
            for p in ft.PSIS_DEG:
                for held in (False, True):
                    b = ft.make(n, lam, "8S")
                    path = ft.cache_path(b, math.radians(p), 16.0, held)
                    if any(os.path.exists(q) for q in (path, path.replace(".npz", ".jammed.txt"),
                                                       path.replace(".npz", ".timeout.npz"))):
                        out.append((n, lam, "8S", p, held))
    return out


def tube_bands(psis=None, lams=(4.0, 5.75)) -> list[str]:
    """The band on stage one's yarns drawn D thick: Task 082's (right end held at 630 deg; its silks read
    +2.5 deg at 4 D and +4.5 deg at 5.75 D, N = 3) beside this task's for the frames kept."""
    out = []
    for lam in lams:
        b = kg.make_braid(3, lam, kg.YATSU_KONGO_S)
        try:
            ys = sv2.stage_one(b, solve_missing=False)
        except FileNotFoundError:
            continue
        band, t, sc = tube_band(ys, b)
        out.append(f"| 082（固定 φ = 630°） | {lam:g} | {band.angle:+.1f}（{band.said()}） | {sc:+.1f} | {t.seam_median:.2f} / {t.seam_max:.2f} |")
    for p in (psis if psis is not None else ft.PSIS_DEG):
        for lam in lams:
            b = ft.make(3, lam, "8S")
            try:
                ys, phi = ft.stage_one(b, math.radians(p), solve_missing=False)
            except FileNotFoundError:
                continue
            band, t, sc = tube_band(ys, b)
            out.append(f"| ψ = {p:g}°（φ = {math.degrees(phi):+.1f}°） | {lam:g} | {band.angle:+.1f}（{band.said()}） | {sc:+.1f} "
                       f"| {t.seam_median:.2f} / {t.seam_max:.2f} |")
    return out


LAMS = (2.0, 3.0, 4.0, 5.75)


def main(argv: list[str]) -> None:
    np.seterr(all="ignore")
    band = "--no-band" not in argv
    bad = 0
    rows = psi_table()
    if rows:
        print(f"ψ ごとの一段目（管、8S、λ = {PSI_LAMBDA:g} D、λ = 16 D からの梯子、φ 自由）")
        print("| ψ（°/サイクル） | 初めの φ（°） | 解けた φ（°） | φ / c（°/サイクル） | 管の長さの和（管 / D） "
              "| 中央の2サイクルで回る量（8本、回） | 糸の軸からの距離（中央値、D） | めり込み / 管 | 交差の順 | 絡みの差 | 時間 |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in rows:
            print(f"| {r.psi:g} | {r.phi_first:g} | {r.phi:+.2f} | {r.phi / 4:+.2f} | {r.total_tubes:.3f} / {r.total_d:.3f} "
                  f"| {' '.join(f'{v:+.3f}' for v in r.turns)} | {r.rho_mid:.3f} | {r.pen:.1e} | {r.orders[0]} / {r.orders[1]} "
                  f"| {r.windings:.1e} | {r.seconds / 60:.1f} 分（{r.rounds} 回） |")
            bad += (r.pen > TOLERANCE) + (r.orders[0] != r.orders[1]) + (r.windings >= 0.5)
        print(f"選んだ ψ = {chosen_psi(rows):g}°（管の長さの和が最も短い）")
    p = ms2.photo()
    print(f"写真 p.37: 紐幅 {p.width:.0f} px、帯 {p.angle:+.1f}°（{p.said()}）")
    if band and rows:
        print("一段目の糸の道（管を D の太さで描いた絵）で読んだ帯（N = 3 の D で描く。読み方は写真と同じ）")
        print("| 一段目 | λ / D | 帯の傾き（°） | 中央の2サイクルのねじれ（°、360° を法として） | 継ぎ目のずれ 中央値 / 最大（D） |")
        print("| --- | --- | --- | --- | --- |")
        for line in tube_bands((chosen_psi(rows), 0.0)):
            print(line, flush=True)
    print(TABLE_HEADER)
    done = []
    for n, lam, method, psi, held in solved_rows():
        what = "（二段目は φ 固定）" if held else ""
        try:
            r = row(n, lam, method, psi, band=band, hold_two=held)
        except (br.Jammed, sv1.OutOfTime) as e:
            print(f"| 8S{what} | {n} | {lam:g} | {psi:g} | — | — | — | — | — | {type(e).__name__}: {e} |")
            continue
        done.append(r)
        print(table_row(r).replace("| 8S |", f"| 8S{what} |", 1), flush=True)
    for r in done:
        print(describe(r))
        for name, ok, said in checks(r):
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    try:
        for line in maru_rows():
            print(line)
        mr = row(10, 3.0, "maru", 0.0, band=False)
        for name, ok, said in checks(mr):
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    except FileNotFoundError as e:
        print(f"丸四つ組: まだ解いていない（{e}）")
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    main(sys.argv[1:])
