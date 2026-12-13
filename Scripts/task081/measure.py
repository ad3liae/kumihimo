"""Task 081: the table, the photos it is held against, and the checks of every row.

    .build/task075/venv/bin/python Scripts/task081/measure.py           # every row that is solved (nothing is solved here)

**The readings are Task 080's, on a picture of the solve** (docs/measurement-procedures.md: a drawing is
measured the way the photograph is): `Scripts/task080/lambdas.py` draws the solve from the side (-y,
parallel, 地 left, 天 right, north up) in colouring b (the vertical pair 白, the horizontal pair 藤) with
its outline at photo b's 72 px, cuts out the middle two cycles, and reads which way the 藤's fibres run
(`photo.fibres`, the structure tensor) in the centre strip, FINE (the fibres) and COARSE (a bump's streaks).
Angles are from the braid's axis, up to the right positive. One cycle over the outline from the side is
Task 078's (the cycle from the yarns' turning; the outline = the silks' z extent + d_f, median over the
middle two cycles' planes).

**What they are held against.** The textbook p.52's headline photograph (the instructions' default
since this task; its print does not resolve the fibres, so only COARSE reads it, as in Task 080):
紫 (the horizontal pair) in the centre strip, 緑 (the vertical pair) at the lower edge, and one cycle
over the width read here the way Task 054 read photo b (`textbook_period`). Photo b (the recipe book p.10)
only beside the `photo` orientation: each row is mirrored (Task 079) and drawn and read again.
"""
from __future__ import annotations

import importlib.util
import math
import os
import re
import sys
from dataclasses import dataclass

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import silks as sk  # noqa: E402
import solve as sv  # noqa: E402

br, st, hd = sk.br, sk.st, sk.hd


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module          # its dataclasses look themselves up there
    spec.loader.exec_module(module)
    return module


lm = _load(os.path.join(_HERE, "..", "task080", "lambdas.py"), "task081_task080_lambdas")
ph = lm.ph
CENTRE, WHOLE = "藤・中心の帯", "藤・見えている全部"
PHOTO_B = {"fine": 17.6, "coarse": 18.3, "ratio": 0.801}      # Task 080's readings of photo b (PDF)


# ------------------------------------------------------------------ the textbook photo

@dataclass(frozen=True)
class TextbookPeriod:
    period: float                   # px at 600 dpi: the first peak of the centre strip's autocorrelation
    peak: float
    width: float                    # px: Task 080's outline (texture threshold 10)
    widths: tuple[float, ...]       # the outline at the thresholds TEXTURE_THRESHOLDS, then the colour extent
    ratios: tuple[float, ...]

    @property
    def ratio(self) -> float:
        return self.period / self.width


TEXTURE_THRESHOLDS = (8.0, 10.0)
COLOUR_THRESHOLDS = (15.0, 20.0)    # chroma: the paper is 2-3, the braid 30-50


def _textbook_px() -> np.ndarray:
    px = ph.crop(ph.rgb(ph.page_png("textbook", 52, 600, ph.TEXTBOOK_HEAD_CROP)), ph.TEXTBOOK_BODY)
    return ph._blurred(px, ph.TEXTBOOK_BLUR)


def textbook_period(fraction: float = ph.CENTRE_FRACTION) -> TextbookPeriod:
    """Task 054's reading (measurement 6, "色の周期が無い配色では、組み目の周期を読む") on the textbook's
    headline photograph, which lies along the page: the outline by Task 080's texture rule (threshold 10 on
    the plain paper, blocks of 73 px), the centre strip (the width's +-22 %) about the outline's middle in
    every column, each row of the strip taken off its own mean (054 takes off the across-profile), the mean
    over the strip as the signal along the braid, and its autocorrelation's first peak past 20 px x the
    width / 59 (054's shortest lag, scaled), to a fraction of a pixel. The width is also read at another
    texture threshold and by the colour's extent (the chroma above 15 or 20; the paper's is 2-3)."""
    work = _textbook_px()
    value = work.mean(2)
    o = ph.outline(work, 73, ph.TEXTBOOK_THRESHOLD)
    rows = np.arange(value.shape[0])[:, None]
    off = np.round(rows - o.middle[None, :]).astype(int)
    half = o.width * fraction
    band = np.abs(rows - o.middle[None, :]) <= half
    v = value.copy()
    for d in range(-int(half) - 1, int(half) + 2):
        m = (off == d) & band
        if m.any():
            v[m] -= v[m].mean()
    signal = np.array([v[band[:, c], c].mean() for c in range(value.shape[1])])
    period, peak = ph.first_peak(signal, int(round(ph.SHORTEST_054 * o.width / 59.0)))
    widths = [ph.outline(work, 73, t).width for t in TEXTURE_THRESHOLDS]
    chroma = work.max(2) - work.min(2)
    for c_thr in COLOUR_THRESHOLDS:
        ext = []
        for c in range(0, value.shape[1], 10):
            r = np.flatnonzero(chroma[:, c] > c_thr)
            if len(r) > 5:
                ext.append(r[-1] - r[0] + 1)
        widths.append(float(np.median(ext)))
    return TextbookPeriod(period=float(period), peak=float(peak), width=o.width, widths=tuple(widths),
                          ratios=tuple(float(period) / w for w in widths))


def textbook_reading() -> ph.Reading:
    """Task 080's reading of the same photograph (its fibres do not show: COARSE)."""
    return ph.read_textbook()


def textbook_colours() -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    """The median colour under Task 080's green and purple masks (for the sheet; not a measured yarn colour)."""
    px = _textbook_px()
    o = ph.outline(px, 73, ph.TEXTBOOK_THRESHOLD)
    inside = o.band(px.shape, -0.5, 0.5)
    green = np.median(px[ph.green_mask(px) & inside], axis=0) / 255.0
    purple = np.median(px[ph.hue_mask(px, rg=20.0, bg=20.0) & inside], axis=0) / 255.0
    return tuple(float(c) for c in green), tuple(float(c) for c in purple)


# ------------------------------------------------------------------------- a row

@dataclass(frozen=True)
class Row:
    n: int
    s: float
    lam: float
    status: str                     # "solved", "jammed", "timeout" or "missing"
    message: str = ""
    planes: int = 0                 # stage two's node planes K
    capsules: int = 0               # F K
    capsule: float = math.nan       # the mean capsule (node to node along a silk), d_f
    fuji_fine: float = math.nan     # the text's way: 藤, centre strip
    fuji_coarse: float = math.nan
    fuji_all_fine: float = math.nan
    fuji_all_coarse: float = math.nan
    white_lower_coarse: float = math.nan
    white_upper_coarse: float = math.nan
    photo_fine: float = math.nan    # the photo's way (mirrored): 藤, centre strip
    photo_coarse: float = math.nan
    cycle_d: float = math.nan       # one cycle, D
    side_d: float = math.nan        # the outline from the side, D
    ratio: float = math.nan         # one cycle / the outline from the side
    outer_d: float = math.nan
    wt: float = math.nan
    total_over_fl: float = math.nan
    pen: float = math.nan
    seconds: float = math.nan       # stage two (Task 078's rows: both stages, as Task 078 reported)
    ends_moved: float = math.nan
    turns: tuple = ()
    crossings: tuple = (0, 0)
    passed: int = -1
    from_078: bool = False

    @property
    def d_f(self) -> float:
        """d_f in D."""
        return 1.0 / sk.round_ratio(self.n)


def read(s: br.Solved) -> dict:
    """The 藤's fibres on pictures of the solve: the text's way and the photo's way."""
    out = {}
    text = lm.read_picture(lm.picture(s, 1), 1)
    out.update(fuji_fine=text.get(CENTRE, ph.FINE).mean, fuji_coarse=text.get(CENTRE, ph.COARSE).mean,
               fuji_all_fine=text.get(WHOLE, ph.FINE).mean, fuji_all_coarse=text.get(WHOLE, ph.COARSE).mean,
               white_lower_coarse=text.get("白・下の縁", ph.COARSE).mean,
               white_upper_coarse=text.get("白・上の縁", ph.COARSE).mean)
    photo = lm.read_picture(lm.picture(hd.mirror(s), 1), 1)
    out.update(photo_fine=photo.get(CENTRE, ph.FINE).mean, photo_coarse=photo.get(CENTRE, ph.COARSE).mean)
    return out


def _last_round(n: int, s_: float, lam: float) -> str:
    """The last finished round in the row's log (the partial kept at the limit knows only the rounds of
    the sizes it finished: a round stopped by the limit is not counted)."""
    try:
        with open(sv.log_path(sk.make_braid(n, lam, s_))) as f:
            lines = [ln.strip() for ln in f if re.match(r"\s*round \d+:", ln)]
    except OSError:
        return ""
    if not lines:
        return ""
    m = re.match(r"round (\d+): (?:silks ([\d.]+) d_f, )?mu \S+, \d+ iterations, sum \S+, overlap (\S+), (\d+) s", lines[-1])
    if not m:
        return ""
    size = f"絹糸 {m.group(2)} d_f の" if m.group(2) else ""
    return f"{size}{m.group(1)} 回目を {m.group(4)} 秒で終えたところで重なり {float(m.group(3)):.1e} d_f"


def row(n: int, s_: float, lam: float, pictures: bool = True) -> Row:
    try:
        s = sv.load(n, lam, s_)
    except br.Jammed as e:
        return Row(n, s_, lam, "jammed", str(e))
    except sv.OutOfTime as e:
        p = e.partial
        if p is None:
            return Row(n, s_, lam, "timeout", str(e))
        return Row(n, s_, lam, "timeout", f"45 分の上限で、二段目 {p.seconds:.0f} 秒で止まった。{_last_round(n, s_, lam)}")
    except FileNotFoundError as e:
        return Row(n, s_, lam, "missing", str(e))
    b = s.braid
    m = br.measure(s)
    w = lm.side_width(s)
    checks = br.crossing_checks(s)
    ends = max(float(np.abs(s.nodes[:, 0] - s.first[:, 0]).max()), float(np.abs(s.nodes[:, -1] - s.first[:, -1]).max()))
    k = len(s.stations) - 1
    from_078 = sv.is_078(b)
    return Row(n=n, s=s_, lam=lam, status="solved", planes=k, capsules=s.nodes.shape[0] * k,
               capsule=s.report.total_length / (s.nodes.shape[0] * k),
               **(read(s) if pictures else {}),
               cycle_d=m.cycle / b.unit, side_d=w / b.unit, ratio=m.cycle / w, outer_d=m.outer / b.unit,
               wt=m.ratio, total_over_fl=m.total_over_fl, pen=s.report.max_penetration,
               seconds=s.seconds if from_078 else s.report.seconds, ends_moved=ends,
               turns=tuple(float(t) for t in m.turns), crossings=(sum(c.ok for c in checks), len(checks)),
               passed=br.passed_through(s), from_078=from_078)


# ------------------------------------------------------------------------- tables

def _f(v: float, fmt: str) -> str:
    return "—" if v is None or (isinstance(v, float) and math.isnan(v)) else format(v, fmt)


def main_table(rows: list[Row]) -> str:
    lines = ["| N | s / d_f | λ / D | 藤（横の対）の傾き（°、080 の読み、中心の帯: 細かい / 粗い） | 1サイクル ÷ 横から見た輪郭の幅 "
             "| 糸の W/T | Σℓ / (4NL) | 最大めり込み / d_f | 時間 |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        head = f"| {r.n} | {r.s:g} | {r.lam:g} "
        if r.status != "solved":
            word = {"jammed": "詰まった", "timeout": "時間切れ", "missing": "解いていない"}[r.status]
            lines.append(head + f"| **{word}**（{r.message}） | — | — | — | — | — |")
            continue
        when = (f"{r.seconds:.0f} 秒（078 の解を写した。二段の和）" if r.from_078 else f"{r.seconds:.0f} 秒（二段目）")
        lines.append(head + f"| {r.fuji_fine:+.1f} / {r.fuji_coarse:+.1f} | {r.ratio:.3f} | {r.wt:.3f} "
                     f"| {r.total_over_fl:.6f} | {r.pen:.1e} | {when} |")
    return "\n".join(lines)


def detail_table(rows: list[Row]) -> str:
    lines = ["| N | s | λ | 面 K | カプセル数 | カプセルの長さ / d_f | 藤・全部（細 / 粗） | 白・下の縁（粗） | 白・上の縁（粗） "
             "| 写真の向き: 藤・中心（細 / 粗） | 1サイクル / D | 輪郭の幅 / D | 外径 / D | 回った回数（北・東・南・西） "
             "| 交差 | 通り抜け | 端の動き / d_f |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        if r.status != "solved":
            continue
        lines.append(f"| {r.n} | {r.s:g} | {r.lam:g} | {r.planes} | {r.capsules} | {r.capsule:.3f} "
                     f"| {r.fuji_all_fine:+.1f} / {r.fuji_all_coarse:+.1f} | {r.white_lower_coarse:+.1f} "
                     f"| {r.white_upper_coarse:+.1f} | {r.photo_fine:+.1f} / {r.photo_coarse:+.1f} "
                     f"| {r.cycle_d:.3f} | {r.side_d:.3f} | {r.outer_d:.3f} "
                     f"| {' '.join(f'{t:+.3f}' for t in r.turns)} | {r.crossings[0]} / {r.crossings[1]} "
                     f"| {r.passed} | {r.ends_moved:.1e} |")
    return "\n".join(lines)


def checks_ok(r: Row) -> list[str]:
    """The instructions' checks (Task 078's) that fail for a solved row."""
    bad = []
    if r.ends_moved > 1e-9:
        bad.append(f"端が {r.ends_moved:.1e} d_f 動いた")
    if r.pen > br.PENETRATION_TARGET:
        bad.append(f"めり込み {r.pen:.1e} d_f")
    if r.crossings[0] != r.crossings[1] or r.crossings[1] != 16:
        bad.append(f"交差 {r.crossings[0]} / {r.crossings[1]}")
    if r.passed != 0:
        bad.append(f"通り抜け {r.passed}")
    north, east, south, west = r.turns
    if not (north < -0.5 and south < -0.5 and east > 0.5 and west > 0.5):
        bad.append(f"回り {r.turns}")
    return bad


def unwrapped(angles: list[float]) -> list[float]:
    """Readings of an orientation are angles mod 180 deg (Task 080's structure tensor). Taken from the
    longest lambda (the last; its angle is the smallest) towards the shorter, each moved by 180 deg to lie
    within 90 deg of the one before: N = 19 at lambda = 2 D reads +85.6 deg (COARSE), which is -94.4 deg."""
    out = list(angles)
    for i in range(len(out) - 2, -1, -1):
        while out[i] - out[i + 1] > 90.0:
            out[i] -= 180.0
        while out[i] - out[i + 1] < -90.0:
            out[i] += 180.0
    return out


def _between(values: list[float], lams: list[float], target: float) -> str:
    """Task 080's `between`, said in Japanese: the lambda, or which end of the table the target lies beyond."""
    out = lm.between(values, lams, target)
    m = re.fullmatch(r"outside the table \(beyond lambda = (.+) D\)", out)
    if not m:
        return out
    side = "短い" if float(m.group(1)) == min(lams) else "長い"
    return f"表の外（{m.group(1)} D より{side}側）"


def comparison(rows: list[Row], tb_angle: float, tb_green: float, tb_ratio: float) -> str:
    """For each N and s: the lambda where the lines through the rows (straight between lambdas, Task 080's
    `between`) pass the photos' readings: the textbook (COARSE 紫 in the centre strip and COARSE 緑 on the
    lower edge, the text's way; one cycle / width) and photo b (FINE 藤, the photo's way; 0.801)."""
    lines = ["| N | s | 教科書: 紫・中心の帯（粗い）が合う λ | 教科書: 緑・下の縁（粗い）が合う λ "
             "| 教科書: 1サイクル ÷ 紐幅が合う λ | 写真 b: 藤（細かい、写真の向き）が合う λ "
             "| 写真 b: 1サイクル ÷ 紐幅が合う λ |", "| --- | --- | --- | --- | --- | --- | --- |"]
    keys = sorted({(r.n, r.s) for r in rows if r.status == "solved"})
    for n, s_ in keys:
        rs = sorted((r for r in rows if r.status == "solved" and (r.n, r.s) == (n, s_)), key=lambda r: r.lam)
        if len(rs) < 2:
            lines.append(f"| {n} | {s_:g} | （λ が {len(rs)} つだけ） | | | | |")
            continue
        lams = [r.lam for r in rs]
        lines.append(f"| {n} | {s_:g} | {_between(unwrapped([r.fuji_coarse for r in rs]), lams, tb_angle)} "
                     f"| {_between(unwrapped([r.white_lower_coarse for r in rs]), lams, tb_green)} "
                     f"| {_between([r.ratio for r in rs], lams, tb_ratio)} "
                     f"| {_between(unwrapped([r.photo_fine for r in rs]), lams, PHOTO_B['fine'])} "
                     f"| {_between([r.ratio for r in rs], lams, PHOTO_B['ratio'])} |")
    return "\n".join(lines)


def main() -> None:
    np.seterr(all="ignore")
    tb = textbook_reading()
    tp = textbook_period()
    print("textbook p.52 headline photo (COARSE):", f"紫・中心の帯 {tb.get('紫・中心の帯', ph.COARSE).mean:+.1f}°,",
          f"紫・全部 {tb.get('紫・見えている全部', ph.COARSE).mean:+.1f}°,",
          f"緑・下の縁 {tb.get('緑・下の縁', ph.COARSE).mean:+.1f}°, 緑・上の縁 {tb.get('緑・上の縁', ph.COARSE).mean:+.1f}°")
    print(f"  one cycle {tp.period:.2f} px (peak {tp.peak:.2f}) / width {tp.width:.1f} px = {tp.ratio:.3f}; "
          f"widths {', '.join(f'{w:.1f}' for w in tp.widths)} px (texture {TEXTURE_THRESHOLDS}, colour {COLOUR_THRESHOLDS}) "
          f"-> {', '.join(f'{q:.3f}' for q in tp.ratios)}")
    rows = [row(n, s_, lam) for n, s_, lam in sv.ROWS]
    print()
    print(main_table(rows))
    print()
    print(detail_table(rows))
    print()
    print(comparison(rows, tb.get("紫・中心の帯", ph.COARSE).mean, tb.get("緑・下の縁", ph.COARSE).mean, tp.ratio))
    for r in rows:
        if r.status == "solved":
            bad = checks_ok(r)
            print(f"N = {r.n} s = {r.s:g} λ = {r.lam:g}: {'checks ok' if not bad else 'FAILED: ' + '; '.join(bad)}")


if __name__ == "__main__":
    main()
