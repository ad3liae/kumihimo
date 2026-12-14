"""Task 084: the table, the loops, the checks and the pictures of the two readings' stage one (no solving).

    .build/task075/venv/bin/python Scripts/task084/table_overin.py [--no-band] [--no-pictures]

**Loops** (`loops`): a loop is a place where a yarn **turns back**: its centre line's direction changes by more than
90 deg within 2 D of its own length (TURN_BACK_DEG, TURN_BACK_LENGTH). A run of such places along the yarn is one.
Counted for each yarn over the whole length (c = 4 cycles), given per yarn (the mean of the eight). The small turns
of Task 083 (one-yarn.png) go out round the braid and come straight back, so each shows as two: the turn out and the
turn back. Beside the count, the sharpest turn of each yarn within 2 D (`sharpest`), which tells the readings apart
whatever the threshold: on Tasks 082 and 083's solves (lambda = 4 D) 118-153 deg, on this task's inside 69-80 deg.

**Two definitions tried first and not used** (both printed beside the loops, to show why):
- the self-crossings of the centre line seen along the axis between pieces at most a cycle apart (`self_crossings`,
  the instructions' second example): 4 a yarn on Task 082's solve, 3.6 on Task 083's, but 6.5 on the inside yarn at
  lambda = 10.5 D, which has no turn at all: a yarn that passes inside the others cuts across like a chord, and two
  chords a move apart cross when seen along the axis;
- the stretches steeper than 60 deg to the axis, at least D long (`steep_stretches`, the upright bars of the side
  view): 4 on Task 082's, 3 on Task 083's, 0 on the inside yarn at 10.5 D, but 4 on the inside yarn at 4 D, whose
  smooth diagonals are themselves that steep at so short a cycle.

The band is read as Task 083's `table_free.tube_band` reads it: stage one's yarns drawn as tubes of D, laid in
the photo's two colours, tiled by the solve's own screw, read as the photo (`.build/task071/source/`).
"1 cycle / the side outline's width" is lambda over the width of those D tubes seen from the side (Task 078's
`side_width`: the z extent of the centres plus D, median over the middle two cycles' planes).

Pictures go to `.build/task084/peek/`: one yarn (yarn 0) for each reading at one scale, as Task 083's
one-yarn.png, and stage one's tubes from the side as the band is read, for each reading.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overin as oi  # noqa: E402

ft, kg, br, sv1, st = oi.ft, oi.kg, oi.br, oi.sv1, oi.st
tf = oi._load("table_free", os.path.join(oi._SCRIPTS, "task083", "table_free.py"))
ms2, lm = tf.ms2, tf.lm
sh2 = ft._load("sheets", os.path.join(oi._SCRIPTS, "task082", "sheets.py"))   # its font only

PEEK = os.path.join(oi.BUILD, "peek")
TOLERANCE = 1e-3                     # of the tube: Task 082's and 083's
STEEP_DEG = 60.0


# ------------------------------------------------------------------- loops

def self_crossings(p: np.ndarray, x: np.ndarray, window: float) -> int:
    """Crossings of the polyline p (n, 2) with itself between pieces at most `window` apart in x
    (pieces' midpoints), adjacent pieces left out."""
    a, b = p[:-1], p[1:]
    i, j = np.triu_indices(len(a), 2)
    xm = (x[:-1] + x[1:]) / 2.0
    keep = np.abs(xm[j] - xm[i]) <= window
    i, j = i[keep], j[keep]

    def cross(u, v):
        return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]
    d1 = cross(b[i] - a[i], a[j] - a[i])
    d2 = cross(b[i] - a[i], b[j] - a[i])
    d3 = cross(b[j] - a[j], a[i] - a[j])
    d4 = cross(b[j] - a[j], b[i] - a[j])
    return int(np.count_nonzero((d1 * d2 < 0) & (d3 * d4 < 0)))


def steep_stretches(c: np.ndarray, x: np.ndarray, unit: float) -> int:
    """Stretches of a centre line steeper than STEEP_DEG to the axis and at least D long."""
    seg = np.diff(np.concatenate([x[:, None], c], axis=1), axis=0)
    ln = np.linalg.norm(seg, axis=1)
    steep = np.degrees(np.arccos(np.clip(np.abs(seg[:, 0]) / ln, 0.0, 1.0))) > STEEP_DEG
    runs, cur = [], 0.0
    for s, length in zip(steep, ln):
        if s:
            cur += length
        elif cur:
            runs.append(cur)
            cur = 0.0
    if cur:
        runs.append(cur)
    return sum(r >= unit for r in runs)


TURN_BACK_DEG = 90.0
TURN_BACK_LENGTH = 2.0               # D


def turning(c: np.ndarray, x: np.ndarray, unit: float, length: float = TURN_BACK_LENGTH) -> np.ndarray:
    """For each piece of a centre line, the largest angle (deg) its direction makes with a piece at most `length` D
    further along the line."""
    p = np.concatenate([x[:, None], c], axis=1) / unit
    seg = np.diff(p, axis=0)
    ln = np.linalg.norm(seg, axis=1)
    t = seg / ln[:, None]
    s = np.concatenate([[0.0], np.cumsum(ln)])[:-1]
    out = np.zeros(len(t))
    for k in range(len(t)):
        ahead = (s > s[k]) & (s - s[k] <= length)
        if ahead.any():
            out[k] = float(np.degrees(np.arccos(np.clip(t[ahead] @ t[k], -1.0, 1.0))).max())
    return out


def turn_backs(c: np.ndarray, x: np.ndarray, unit: float) -> tuple[int, float]:
    """(the runs of pieces that turn by more than TURN_BACK_DEG within TURN_BACK_LENGTH, the sharpest turn deg)."""
    a = turning(c, x, unit)
    hit = a > TURN_BACK_DEG
    return int(np.count_nonzero(hit[1:] & ~hit[:-1]) + hit[0]), float(a.max())


@dataclass(frozen=True)
class Loops:
    count: np.ndarray                # each yarn's loops (turn-backs)
    sharpest: np.ndarray             # deg
    crossed: np.ndarray              # self-crossings seen along the axis (not used)
    steep: np.ndarray                # steep stretches (not used)


def loops(ys: br.YarnStage, braid: st.Braid) -> Loops:
    x = ys.stations
    tb = [turn_backs(c, x, braid.unit) for c in ys.solved]
    return Loops(count=np.array([n for n, _ in tb]), sharpest=np.array([a for _, a in tb]),
                 crossed=np.array([self_crossings(c, x, braid.cycle) for c in ys.solved]),
                 steep=np.array([steep_stretches(c, x, braid.unit) for c in ys.solved]))


# ------------------------------------------------------------------- one solve

@dataclass(frozen=True)
class Row:
    reading: str
    method: str
    lam: float
    psi: float                       # deg
    phi_first: float                 # deg
    phi: float                       # deg
    total_tubes: float
    total_d: float
    over_8l: float                   # sum of lengths / (yarns x L)
    pen_tube: float                  # of the tube
    pen_d: float                     # in D
    seconds: float
    rounds: int
    loops: Loops
    turns: np.ndarray                # each yarn over the middle two cycles
    rho_mid: float                   # D
    orders: tuple[int, int]          # Task 082's reading, pairs (kongo; (0, 0) for maru)
    crossings: tuple[int, int]       # Task 078's reading, crossings
    meetings: tuple[int, int, int, int]   # every meeting in order (overin.meeting_orders)
    windings: float                  # largest change of a pair's winding less phi's, turns
    ends: tuple[float, float]        # d_f: the left end's move; the right end against the left end turned by phi
    band: object | None
    screw: float                     # deg
    side_d: float                    # D
    ratio: float                     # lambda / side width


def is_maru(method: str) -> bool:
    return method.startswith("maru")


def row(reading: str, method: str, psi: float, band: bool = True) -> Row:
    """method: 8S, maru (at lambda directly, as Task 083) or maru-ladder (down the ladder from 16 D)."""
    oi.use(reading)
    lam = oi.MARU_LAM if is_maru(method) else oi.LAM
    b = oi.make("maru" if is_maru(method) else method, lam)
    ys, phi = oi.load(reading, method, psi, lam)
    t, c = ys.stations, ys.solved
    pl = ft.plan_of(b, math.radians(psi), t)
    ang = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    ang += 2.0 * math.pi * np.round((pl.psi[:, :1] - ang[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(c, axis=-1)
    mid = np.abs(t) <= b.cycle + 1e-9
    turns = (ang[:, mid][:, -1] - ang[:, mid][:, 0]) / (2.0 * math.pi)
    orders = oi.crossing_orders(t, ang, rho, pl, reading) if ft.is_kongo(b) else (0, 0)
    checks_078 = oi.crossing_checks(t, ang, rho, pl, reading)
    met = oi.meeting_orders(t, ang, rho, pl)
    phi_first = b.cycles * math.radians(psi) if ft.is_kongo(b) else 0.0
    first = ys.first
    left = float(np.abs(c[:, 0] - first[:, 0]).max())
    right = float(np.abs(c[:, -1] - ft.turned(first[:, -1], phi - phi_first)).max())
    lp = loops(ys, b)
    drawn = tf.yarns_drawn(ys, b)
    side = ms2.side_width(drawn)
    rd, sc = None, math.nan
    if band:
        rd, _, sc = tf.tube_band(ys, b)
    return Row(reading=reading, method=method, lam=lam, psi=psi, phi_first=math.degrees(phi_first),
               phi=math.degrees(phi), total_tubes=ys.report.total_length / ys.tube,
               total_d=ys.report.total_length / b.unit, over_8l=ys.report.total_length / (len(c) * b.length),
               pen_tube=ys.report.max_penetration / ys.tube, pen_d=ys.report.max_penetration / b.unit,
               seconds=ys.report.seconds, rounds=ys.report.rounds, loops=lp, turns=turns,
               rho_mid=float(np.median(rho[:, mid]) / b.unit), orders=orders, crossings=checks_078, meetings=met,
               windings=tf.yarn_winding_change(ys, phi - phi_first), ends=(left, right), band=rd, screw=sc,
               side_d=side, ratio=lam / side)


def checks(r: Row) -> list[tuple[str, bool, str]]:
    kongo = not is_maru(r.method)
    out = [
        ("左端が動いていない", r.ends[0] <= 1e-12, f"{r.ends[0]:.1e} d_f"),
        ("右端は初めの右端を φ だけ回したもの", r.ends[1] <= 1e-9, f"{r.ends[1]:.1e} d_f"),
        ("最大めり込み ≤ 管の 1e-3", r.pen_tube <= TOLERANCE, f"管の {r.pen_tube:.1e}（{r.pen_d:.1e} D）"),
        (f"どの交差も、出会う所すべてが順に初めの形と同じ上下（上＝{'外' if r.reading == 'outside' else '内'}）",
         r.meetings[0] == r.meetings[1] and r.meetings[2] == r.meetings[3],
         f"{r.meetings[0]} / {r.meetings[1]} 交差、出会い {r.meetings[2]}（初めの形 {r.meetings[3]}）"),
        (f"交差が手順どおり（上を通った糸が{'外' if r.reading == 'outside' else '内'}。078 の読み）",
         None if kongo else r.crossings[0] == r.crossings[1],
         f"{r.crossings[0]} / {r.crossings[1]}" + ("（金剛では同じ2本が 0.4〜0.9 D 先で逆の順にまた出会い、"
                                                  "予定の場所に最も近い出会いが取り違えられる。数えない）" if kongo else "")),
        ("糸の絡みが初めの形と同じ（右端の回りのぶんを引いて）＝通り抜け 0", r.windings < 0.5, f"最大の差 {r.windings:.1e} 回"),
    ]
    if kongo:
        out.insert(4, (f"交差の上下の順が、どの組でも手順どおり（082 の読み、上＝{'外' if r.reading == 'outside' else '内'}）",
                       r.orders[0] == r.orders[1], f"{r.orders[0]} / {r.orders[1]} 組"))
        out.append(("8本とも同じ向きに回る（中央の2サイクル）", bool(np.all(np.sign(r.turns) == np.sign(r.turns[0]))),
                    " ".join(f"{v:+.3f}" for v in r.turns)))
    return out


def try_row(reading: str, method: str, psi: float, band: bool) -> Row | str:
    try:
        return row(reading, method, psi, band)
    except FileNotFoundError:
        lam = oi.MARU_LAM if is_maru(method) else oi.LAM
        b = oi.make("maru" if is_maru(method) else method, lam)
        name = os.path.basename(oi.maru_ladder_path(reading, lam, 16.0) if method == "maru-ladder" else
                                ft.yarns_path(b, math.radians(psi), lam, lam if method == "maru" else 16.0))
        logp = os.path.join(oi.BUILD, "logs", reading, name.replace(".yarns.npz", ".log"))
        if not os.path.exists(logp):
            return "解いていない"
        lines = [ln.strip() for ln in open(logp) if ln.strip()]
        rungs = [ln for ln in lines if ln.startswith("rung lambda")]
        last = rungs[-1].split(":")[0].replace("rung lambda = ", "") if rungs else "—"
        end = next((ln for ln in reversed(lines) if ln.startswith(("OutOfTime", "Jammed"))), "途中")
        return f"解けていない（{end}。解けた段は {last} まで）"


# ------------------------------------------------------------------- pictures

def pictures(rows: dict[str, Row]) -> list[str]:
    """One yarn (yarn 0) for each reading at one scale, and stage one's tubes from the side as the band is read."""
    os.makedirs(PEEK, exist_ok=True)
    sh = lm.sheets079()
    font = sh2._font(26)
    out = []
    width = 1800
    for reading, r in rows.items():
        oi.use(reading)
        b = oi.make("maru" if is_maru(r.method) else r.method, r.lam)
        ys, _ = oi.load(reading, r.method, r.psi, r.lam)
        drawn = tf.yarns_drawn(ys, b)
        one = SimpleNamespace(nodes=drawn.nodes[[0]], stations=drawn.stations, yarn_of=drawn.yarn_of[[0]],
                                 ply_of=drawn.ply_of[[0]], braid=drawn.braid)
        px_per = width * 0.9 / drawn.braid.length
        img = sh.model_image(one, ms2.palette(), width, px_per).convert("RGB")
        label = (f"over = {reading}・糸 0 だけ（一段目、λ = {r.lam:g} D、ψ = {r.psi:g}°、φ = {r.phi:+.1f}°、横から。"
                 f"輪っか {int(r.loops.count[0])}、最も鋭い折れ {r.loops.sharpest[0]:.0f}°）")
        out.append(_save(img, label, os.path.join(PEEK, f"one-yarn-{reading}.png"), font))
        lying, _ = tf.picture(drawn, ms2.photo().width * 3)
        label = (f"over = {reading}・一段目の管を D の太さで、写真の2色で（λ = {r.lam:g} D、ψ = {r.psi:g}°）。"
                 f"帯 {r.band.angle:+.1f}°（写真 +46.5°）" if r.band is not None else f"over = {reading}")
        out.append(_save(lying, label, os.path.join(PEEK, f"side-{reading}.png"), font))
    return out


def _save(img: Image.Image, label: str, path: str, font) -> str:
    head = 44
    page = Image.new("RGB", (img.width, img.height + head), (255, 255, 255))
    ImageDraw.Draw(page).text((14, 8), label, fill=(30, 30, 30), font=font)
    page.paste(img, (0, head))
    page.save(path)
    return path


# ------------------------------------------------------------------- the table

HEADER = ("| 組み | 読み | λ / D | 選んだ ψ（°/サイクル） | 解けた φ（°） | 輪っか（本あたり） | 色の帯の傾き（°） "
          "| 1サイクル ÷ 輪郭の幅 | Σℓ / (8L) | 最大めり込み / D | 時間 |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def table_line(r: Row) -> str:
    name = "8S" if not is_maru(r.method) else ("丸四つ（梯子）" if r.method == "maru-ladder" else "丸四つ")
    band = f"{r.band.angle:+.1f}（{r.band.said()}）" if r.band is not None else "—"
    psi = f"{r.psi:g}" if not is_maru(r.method) else "—"
    over = f"{r.over_8l:.4f}" + ("" if not is_maru(r.method) else "（4本: Σℓ / (4L)）")
    return (f"| {name} | {r.reading} | {r.lam:g} | {psi} | {r.phi:+.2f}（初め {r.phi_first:g}） "
            f"| {r.loops.count.mean():.3f}（{' '.join(str(int(v)) for v in r.loops.count)}） | {band} | {r.ratio:.3f} | {over} "
            f"| {r.pen_d:.1e} | {r.seconds / 60:.1f} 分（{r.rounds} 回） |")


def psi_line(r: Row) -> str:
    return (f"| {r.reading} | {r.psi:g} | {r.phi_first:g} | {r.phi:+.2f} | {r.total_tubes:.3f} / {r.total_d:.3f} "
            f"| {r.loops.count.mean():.3f} / {r.loops.sharpest.min():.0f}–{r.loops.sharpest.max():.0f} / {r.loops.crossed.mean():.3f} / {r.loops.steep.mean():.3f} | {' '.join(f'{v:+.3f}' for v in r.turns)} "
            f"| {r.rho_mid:.3f} | {r.pen_tube:.1e} | {r.orders[0]} / {r.orders[1]} | {r.windings:.1e} "
            f"| {r.seconds / 60:.1f} 分（{r.rounds} 回） |")


def top_rung(reading: str, psi: float) -> tuple[float, float, float] | None:
    """(sum in tubes, phi deg, seconds) of the ladder's top rung, lambda = 16 D: this task's for inside, Task 083's
    for outside (the same code: see the control)."""
    b = oi.make("8S", 16.0)
    if reading == "inside":
        oi.use("inside")
        path = ft.yarns_path(b, math.radians(psi), 16.0, 16.0)
    else:
        oi.use("outside")
        path = os.path.join(oi._CACHE_083, os.path.basename(ft.yarns_path(b, math.radians(psi), 16.0, 16.0)))
    if not os.path.exists(path):
        return None
    with np.load(path) as f:
        return float(f["a_history"][-1]), math.degrees(float(f["phi"])), float(f["a_seconds"])


def main(argv: list[str]) -> None:
    np.seterr(all="ignore")
    band = "--no-band" not in argv
    bad = 0
    print("梯子の出発 λ = 16 D の段（管、8S、φ 自由）。outside は 083 の段（対照で同じことを確かめた）")
    print("| ψ（°/サイクル） | outside: 管の長さの和 / φ（°） | inside: 管の長さの和 / φ（°） |")
    print("| --- | --- | --- |")
    for p in oi.PSIS_DEG:
        cells = []
        for reading in oi.READINGS:
            t = top_rung(reading, p)
            cells.append("—" if t is None else f"{t[0]:.3f} / {t[1]:+.2f}")
        print(f"| {p:g} | {cells[0]} | {cells[1]} |")
    print()
    print("λ = 4 D まで下りた一段目（管、8S、λ = 16 D からの梯子、φ 自由）")
    print("| 読み | ψ（°/サイクル） | 初めの φ（°） | 解けた φ（°） | 管の長さの和（管 / D） | 輪っか（本あたり）/ 最も鋭い折れ（°）/ 使わなかった2つ（軸の向きの自己交差・急な所） "
          "| 中央の2サイクルで回る量（8本、回） | 軸からの距離（中央値、D） | めり込み / 管 | 交差の順 | 絡みの差 | 時間 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    best: dict[str, Row] = {}
    for reading in oi.READINGS:
        rows = []
        for p in oi.PSIS_DEG:
            if reading == "outside" and p != 45.0:
                continue        # the control only: the other frames are Task 083's table
            r = try_row(reading, "8S", p, band=False)
            if isinstance(r, str):
                print(f"| {reading} | {p:g} | | | {r} | | | | | | | |")
                continue
            rows.append(r)
            print(psi_line(r), flush=True)
        if rows:
            pick = min(rows, key=lambda q: q.total_tubes)
            best[reading] = row(reading, "8S", pick.psi, band=band)
            print(f"  {reading}: 選んだ ψ = {pick.psi:g}°（4 D まで解けたもののうち、管の長さの和が最も短い）")
    print()
    print(HEADER)
    maru = {}
    for reading in oi.READINGS:
        if reading in best:
            print(table_line(best[reading]), flush=True)
    for method in ("maru-ladder", "maru"):
        for reading in oi.READINGS:
            r = try_row(reading, method, 0.0, band=False)
            if isinstance(r, str):
                print(f"| 丸四つ{'（梯子）' if method == 'maru-ladder' else '（λ = 3 D から直接）'} | {reading} | {oi.MARU_LAM:g} "
                      f"| — | {r} | | | | | | |")
                continue
            maru[(method, reading)] = r
            print(table_line(r), flush=True)
    print()
    if "outside" in best:
        # the control: Task 083's own stage one at psi = 45 deg against this task's outside
        print("対照: 083 の一段目（ψ = 45°、.build/task083/cache）と、この読み直しの outside（ψ = 45°）")
        oi.use("outside")
        ft.CACHE, ft.plan_of = oi._CACHE_083, oi._PLAN_OF_083
        b = oi.make("8S", oi.LAM)
        ys83, phi83 = ft.stage_one(b, math.radians(45.0), solve_missing=False)
        l83 = loops(ys83, b)
        rd83 = tf.tube_band(ys83, b)[0] if band else None
        oi.use("outside")
        me = best["outside"]
        ys84, _ = oi.load("outside", "8S", 45.0)
        diff = float(np.abs(ys84.solved - ys83.solved).max() / b.unit)

        def said(name, phi, total, lp, rd):
            return (f"  {name}: φ {phi:+.4f}°、Σ {total:.4f} 管、輪っか {lp.count.mean():.3f}（{' '.join(str(int(v)) for v in lp.count)}）、"
                    f"最も鋭い折れ {lp.sharpest.min():.0f}–{lp.sharpest.max():.0f}°、帯 " + (f"{rd.angle:+.1f}（{rd.said()}）" if rd else "—"))
        print(said("083", math.degrees(phi83), ys83.report.total_length / ys83.tube, l83, rd83))
        print(said("084 outside", me.phi, me.total_tubes, me.loops, me.band) + f"。節点の差 最大 {diff:.1e} D")
        same = abs(me.phi - math.degrees(phi83)) < 1e-9 and np.array_equal(me.loops.count, l83.count) and diff == 0.0
        bad += not same
        print(f"  {'OK ' if same else 'NG '} 対照が 083 を出し直す（φ・Σ・輪っか・節点）")
    for r in list(best.values()) + list(maru.values()):
        print(f"{'丸四つ ' + r.method if is_maru(r.method) else '8S'} {r.reading}（λ = {r.lam:g} D、ψ = {r.psi:g}°）: "
              f"φ {r.phi:+.3f}°、中央の2サイクルで回る量 {' '.join(f'{v:+.3f}' for v in r.turns)}、輪郭の幅 {r.side_d:.3f} D、"
              f"最も鋭い折れ {' '.join(f'{v:.0f}' for v in r.loops.sharpest)}°、"
              f"使わなかった数え方: 軸の向きの自己交差 {r.loops.crossed.mean():.3f}・急な所 {r.loops.steep.mean():.3f}"
              + (f"、帯のねじれ {r.screw:+.1f}°" if not math.isnan(r.screw) else ""))
        for name, ok, said in checks(r):
            if not ok and name.startswith("8本とも") and r.reading == "outside":
                print(f"  --  {name}: {said}（outside の φ 自由では 083 でも成り立たない。数えない）")
                continue
            if ok is None:
                print(f"  --  {name}: {said}")
                continue
            bad += not ok
            print(f"  {'OK ' if ok else 'NG '} {name}: {said}")
    if "--no-pictures" not in argv and best:
        for p in pictures(best):
            print("絵:", p)
    print("all checks passed" if bad == 0 else f"{bad} checks failed")


if __name__ == "__main__":
    main(sys.argv[1:])
