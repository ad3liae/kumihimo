"""Task 093: the solves of stiff.py measured and drawn.

    .build/task075/venv/bin/python Scripts/task093/report_stiff.py hira  [--tag harm] [--pictures] [--best 1]
    .build/task075/venv/bin/python Scripts/task093/report_stiff.py yatsu [--tag ...]  [--pictures] [--best 1]
    .build/task075/venv/bin/python Scripts/task093/report_stiff.py photo       # the shading of the recipe's photo

One braid a call: Tasks 091 and 092 load their own copies of the earlier tasks' modules.

**The flat braid**: Task 092's row (`dan_silks.measure`, `pattern`, `faces`), the turns at the nodes, and how the eyes
(目) of the broad faces stand apart:

- **the relief** (`relief`): the height of the braid's surface seen from a broad face, on a grid of CELL d_f: every silk a
  string of balls of 1/2 d_f, the highest at each place, with which silk it is. Three dans are laid, the middle one read.
  Only the middle BLUE of the width (the vertical yarns') is read.
- **the groove between two eyes**: along the braid at each place across, where the yarn seen changes from one vertical
  yarn to another: the lower of the two eyes' tops less the lowest point within 1/2 d_f of the change. **Between two silks
  of one eye** the same, where the silk seen changes and the yarn does not. The median of each, in d_f.
- **the swing along the period**: the height along the braid averaged over 1 d_f (a silk), its 95 % less its 5 %.
- **the shading**: the brightness along the braid in the photo's four bands (`p23_photo.BANDS`), the size of its wave at the
  pattern's period over its mean, in windows of 3 periods; and docs/measurement-procedures.md 1.'s (p95 - p5) / p95 of
  each row of the middle BLUE, not smoothed, the rows' median (the photo's navy is dark: 1. warns the ratio jumps there). The photo and the pictures of the solves are read alike, but
  they are not lit alike: the solves can be compared with each other, the photo only roughly with them. Task 092's
  pictures are lit from the eye with no shadows, which hides the grooves; `shaded` draws the relief itself with a light
  from the top of the picture and its shadows, as the photo looks to be lit. The table reads `shaded`.

**The round braid**: Task 091's row and its counts of the steps and runs across, its checks, and the turns.
"""
from __future__ import annotations

import argparse
import glob
import math
import os
import sys
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stiff as sf  # noqa: E402

CELL = 0.1                               # d_f: the relief's grid
BLUE = 0.5                               # of the width: the middle strip where only vertical yarns are seen
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"


def runs_of(b, tag: str) -> list[dict]:
    """ell_b = 0 (the solve before this task) and this ladder's solves, the smallest ell_b first."""
    out = [dict(b.base(), kind="solved", label="0")]
    for path in glob.glob(os.path.join(sf.RUNS, f"{b.name}_b*.npz")):
        rest = os.path.basename(path)[len(b.name) + 2:-4].split("_", 1)
        if (rest[1] if len(rest) > 1 else "") != tag:
            continue
        s = b.load(path)
        s["label"] = rest[0]
        out.append(s)
    return sorted(out, key=lambda s: (float(s["ell_b"]), s["label"] != "0"))


def turns_said(b, s: dict) -> tuple[float, float]:
    th = np.degrees(sf.section_angles(b, s))
    return float(th.max()), float(np.percentile(th, 99))


def energy(b, s: dict, form: str = "mean") -> tuple[float, float]:
    """(sum of lengths, sum theta^2 / ds) of the section, d_f."""
    prob = b.problem(s["t"], s["nodes"], float(s["psi"]), s["src"]).stiffen(1.0, form, False)
    y = prob.initial()
    return prob.length(prob.positions(y)), 2.0 * prob.bend(y)[0]


def font(size: int):
    return ImageFont.truetype(FONT, size) if os.path.exists(FONT) else ImageFont.load_default()


# ------------------------------------------------------------------------------------ the flat braid

def faced(ds, s: dict, sections: int) -> np.ndarray:
    """(F, P, 3): `sections` dans (x along, y across the broad face, z out of it), d_f."""
    nodes = s["nodes"]
    many = ds.copied(nodes, float(s["psi"]), s["src"], sections)
    x = np.arange(many.shape[1]) * float(s["t"][1] - s["t"][0])
    return ds.dn.braid_lines(many, x, ds.dn.axes(nodes), nodes.reshape(-1, 2).mean(axis=0))


def relief(lines: np.ndarray, side: int, x0: float, x1: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(x (A,), y (B,), height (A, B), silk (A, B)) seen from `side` of the broad faces, x in [x0, x1)."""
    r = 0.5
    ys = np.arange(lines[..., 1].min() - r, lines[..., 1].max() + r, CELL)
    xs = np.arange(x0, x1, CELL)
    pts, who = [], []
    for g, line in enumerate(lines):
        d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        at = np.arange(0.0, d[-1], CELL / 2.0)
        p = np.stack([np.interp(at, d, line[:, c]) for c in range(3)], axis=1)
        p = p[(p[:, 0] > x0 - r) & (p[:, 0] < x1 + r)]
        pts.append(p)
        who.append(np.full(len(p), g))
    p, who = np.concatenate(pts), np.concatenate(who)
    k = int(math.ceil(r / CELL))
    i0, j0 = np.rint((p[:, 0] - x0) / CELL).astype(int), np.rint((p[:, 1] - ys[0]) / CELL).astype(int)
    high = np.full((len(xs), len(ys)), -np.inf)
    silk = np.full((len(xs), len(ys)), -1)
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            i, j = i0 + di, j0 + dj
            ok = (i >= 0) & (i < len(xs)) & (j >= 0) & (j < len(ys))
            h2 = r * r - (x0 + i * CELL - p[:, 0]) ** 2 - (ys[0] + j * CELL - p[:, 1]) ** 2
            ok &= h2 > 0.0
            i, j, h, g = i[ok], j[ok], side * p[ok, 2] + np.sqrt(h2[ok]), who[ok]
            order = np.argsort(h)                                   # the highest written last
            i, j, h, g = i[order], j[order], h[order], g[order]
            top = np.full_like(high, -np.inf)
            tw = np.full_like(silk, -1)
            top[i, j], tw[i, j] = h, g
            better = top > high
            high[better], silk[better] = top[better], tw[better]
    return xs, ys, high, silk


def eyes(ds, s: dict) -> dict:
    """The two broad faces' relief read (see the module's doc)."""
    lines = faced(ds, s, 3)
    L = float(s["t"][-1])
    yarn_of = s["yarn_of"]
    vertical = np.isin(yarn_of, ds.gj.VERTICAL)
    between, within, swing, seen = [], [], [], []
    half = int(round(0.5 / CELL))
    for side in (1, -1):
        xs, ys, high, silk = relief(lines, side, 0.5 * L, 2.5 * L)
        mid = (xs >= L) & (xs < 2.0 * L)
        width = lines[..., 1].max() - lines[..., 1].min() + 1.0
        centre = 0.5 * (lines[..., 1].max() + lines[..., 1].min())
        for j in np.nonzero(np.abs(ys - centre) < BLUE * width / 2.0)[0]:
            h, g = high[:, j], silk[:, j]
            if (g < 0).any():
                continue
            y = yarn_of[g]
            seen.append(float(vertical[g[mid]].mean()))
            for label, out in ((y, between), (g, within)):
                cut = np.nonzero(label[1:] != label[:-1])[0] + 1
                edge = np.concatenate([[0], cut, [len(label)]])
                for n in range(1, len(edge) - 1):
                    a, c, e = edge[n - 1], edge[n], edge[n + 1]
                    if not (L <= xs[c] < 2.0 * L) or not (vertical[g[c - 1]] and vertical[g[c]]):
                        continue
                    if label is g and y[c - 1] != y[c]:
                        continue
                    out.append(min(h[a:c].max(), h[c:e].max()) - h[max(0, c - half):c + half + 1].min())
            win = int(round(1.0 / CELL))
            soft = np.convolve(h, np.ones(win) / win, "same")[mid]
            swing.append(float(np.percentile(soft, 95) - np.percentile(soft, 5)))
    return dict(between=float(np.median(between)), between_q=(float(np.percentile(between, 25)), float(np.percentile(between, 75))),
                n_between=len(between) * CELL, within=float(np.median(within)) if within else math.nan,
                swing=float(np.mean(swing)), seen=float(np.mean(seen)))


def wave(profile: np.ndarray, period: float, periods: int = 3) -> float:
    """The size of the profile's wave at the period over its mean, the mean over windows of `periods` periods."""
    n = int(round(periods * period))
    out = []
    for a in range(0, len(profile) - n + 1, max(1, n // 2)):
        q = profile[a:a + n]
        c = np.exp(-2j * math.pi * np.arange(n) / period)
        out.append(2.0 * abs(((q - q.mean()) * c).sum()) / n / q.mean())
    return float(np.mean(out)) if out else math.nan


def modulation(rows: np.ndarray) -> tuple[float, float, float]:
    """docs/measurement-procedures.md 1. (the brightness along the braid): each row's (p95 - p5) / p95, not smoothed;
    (the rows' median, least, largest)."""
    hi, lo = np.percentile(rows, 95, axis=1), np.percentile(rows, 5, axis=1)
    v = (hi - lo) / hi
    return float(np.median(v)), float(v.min()), float(v.max())


def photo_shading() -> dict:
    sys.path.insert(0, os.path.join(sf._SCRIPTS, "task092"))
    import p23_photo as ph
    im = ph.load()
    e = ph.edges(im)
    r = ph.read()
    lum = im.mean(axis=2)
    xs = np.arange(ph.COLUMNS.start, ph.COLUMNS.stop - 100)
    mid = np.interp(xs, [q[0] for q in e], [(q[1] + q[2]) / 2.0 for q in e])
    waves, spans = [], []
    for band in ph.BANDS:
        pr = np.array([lum[int(m) + band[0]:int(m) + band[1], x].mean() for x, m in zip(xs, mid)])
        waves.append(wave(pr, r["period"]))
    half = int(BLUE / 2.0 * r["width"])
    rows = np.array([[lum[int(m) + k, x] for x, m in zip(xs, mid)] for k in range(-half, half + 1)])
    return dict(waves=waves, spans=modulation(rows), p95=float(np.median(np.percentile(rows, 95, axis=1))), period=r["period"], over_width=r["period_over_width"], navy=r["navy_share"])


LIGHT = 40.0                             # deg above the braid's plane: the light in `shaded`, from the top of the picture
AMBIENT = 0.45                           # of the light: from all round, less what the neighbours hide


def shaded(ds, s: dict, length: float, side: int = 1) -> tuple[Image.Image, float]:
    """(picture, px a d_f): a broad face drawn from its relief, lit like the recipe's photo (its upper edge bright, its
    lower edge and the ground under it in shade): a light from the top of the picture, LIGHT deg above it, with the
    shadows it throws, and light from all round less what the neighbours hide (the horizon in 8 directions)."""
    n = int(math.ceil(length / float(s["t"][-1]))) + 2
    lines = faced(ds, s, n)
    ds.dn.check_colours(s["yarn_of"], lines[..., 1:])
    L = float(s["t"][-1])
    xs, ys, h, g = relief(lines, side, 0.5 * L, 0.5 * L + length)
    if side > 0:
        h, g = h[:, ::-1], g[:, ::-1]                             # rows from the top of the picture down
    none = g < 0
    floor = float(np.percentile(h[~none], 0.5)) - 1.0
    h = np.where(none, floor, h)
    gx, gy = np.gradient(h, CELL)
    up = np.sqrt(1.0 + gx ** 2 + gy ** 2)
    e = math.radians(LIGHT)
    direct = np.maximum(0.0, (gy * math.cos(e) + math.sin(e)) / up)          # the light comes from row 0
    lit = np.ones_like(h)
    reach = int(8.0 / CELL)
    for k in range(1, reach, 2):
        over = np.full_like(h, -np.inf)
        over[:, k:] = h[:, :-k]
        lit = np.minimum(lit, np.clip(1.0 - (over - h - k * CELL * math.tan(e)) / 0.3, 0.0, 1.0))
    open_ = np.zeros_like(h)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        steep = np.zeros_like(h)
        for k in range(1, int(4.0 / CELL), 2):
            q = np.full_like(h, -np.inf)
            a, c = di * k, dj * k
            q[max(0, -a):h.shape[0] - max(0, a), max(0, -c):h.shape[1] - max(0, c)] = \
                h[max(0, a):h.shape[0] + min(0, a), max(0, c):h.shape[1] + min(0, c)]
            steep = np.maximum(steep, (q - h) / (k * CELL * math.hypot(di, dj)))
        open_ += 1.0 - np.sin(np.arctan(steep))
    bright = AMBIENT * open_ / 8.0 + (1.0 - AMBIENT) * lit * direct / math.sin(e)
    blue = np.isin(s["yarn_of"][np.maximum(g, 0)], ds.gj.VERTICAL)
    colour = np.where(blue[..., None], (0.22, 0.30, 0.72), (0.93, 0.93, 0.90))
    colour = np.where(none[..., None], ds.dn.GROUND, colour)
    img = (255.0 * np.clip(colour * bright[..., None], 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2)
    return Image.fromarray(img), 1.0 / CELL


def model_shading(ds, s: dict) -> dict:
    """The photo's bands on the two broad faces drawn by `shaded` (10 px a d_f, about the photo's scale)."""
    import p23_photo as ph
    L = float(s["t"][-1])
    waves, rows = np.zeros(4), []
    for side in (1, -1):
        img, px = shaded(ds, s, 6.0 * L, side)
        lum = np.asarray(img).astype(float).mean(axis=2)
        k = img.height / 278.0
        for q, band in enumerate(ph.BANDS):
            pr = lum[int(round(img.height / 2 + band[0] * k)):int(round(img.height / 2 + band[1] * k))].mean(axis=0)
            waves[q] += 0.5 * wave(pr, L * px)
        half = int(BLUE / 2.0 * img.height)
        rows.append(lum[img.height // 2 - half:img.height // 2 + half + 1])
    return dict(waves=list(waves), spans=modulation(np.concatenate(rows)))


def hira_checks(b, s: dict, base: dict) -> dict:
    ds = b.ds
    prob, p3 = ds.problem_at(s["t"], s["nodes"], float(s["psi"]), s["src"])
    ij, dist = prob.overlaps(p3)
    end = ds.ft.turned(s["nodes"][s["src"], 0], float(s["psi"])) - s["nodes"][:, -1]
    return dict(overlap=float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0, seam=float(np.abs(end).max()),
                passed_base=ds.pd.twist(s["nodes"], base["nodes"]),
                yarns_base=ds.pd.twist(ds.centroids(s["nodes"], s["yarn_of"]), ds.centroids(base["nodes"], base["yarn_of"])),
                moved=np.linalg.norm(s["nodes"] - base["nodes"], axis=-1))


def strip(ds, s: dict, px: float, length: float) -> tuple[Image.Image, float]:
    n = int(math.ceil(length / float(s["t"][-1]))) + 1
    lines = faced(ds, s, n)
    ds.dn.check_colours(s["yarn_of"], lines[..., 1:])
    cols = [ds.dn.NAVY if y in ds.gj.VERTICAL else ds.dn.WHITE for y in s["yarn_of"]]
    img, wpx = ds.top_picture(lines, np.full(len(lines), 0.5), cols, px)
    return img, wpx


def name_of(s: dict) -> str:
    return f"ℓ_b = {float(s['ell_b']):g} d_f" + ("（落ち着ききらず）" if s.get("kind") == "time" else "") \
        + ("（止まった形）" if s["label"].endswith("stopped") else "")


def hira(tag: str, pictures: bool, best: float) -> None:
    b = sf.Hira()
    ds = b.ds
    solves = runs_of(b, tag)
    base = solves[0]
    ph = photo_shading()
    print("| ℓ_b（d_f） | Σℓ / 段（絹糸1本・λ あたり） | 曲げ Σθ²/ds | 幅 / D | 厚さ / D | 幅 ÷ 厚さ | 束の W/T 縦 / 横 | 柄の周期 ÷ 幅 | 広い面の青 北 / 南 | "
          "折れ角 最大 / 上位1%（°） | 広い面・縁の一番外が縦糸 | 輪っか | めり込み | 通り抜け（前の段・ℓ_b 0 と） | 渡りの向き | ψ | 回・秒 |")
    print("|" + "---|" * 17)
    notes = []
    for s in solves:
        s.setdefault("rounds", 0)
        r = ds.measure(s)
        pat = ds.pattern(s)
        fc = ds.faces(s)
        th = turns_said(b, s)
        ck = hira_checks(b, s, base)
        _, bend = energy(b, s)
        print(f"| {float(s['ell_b']):g}{'' if s['kind'] == 'solved' else '（' + s['kind'] + '）'} | {r.length:.3f} | {bend:.1f} | {r.width:.2f} | "
              f"{r.thickness:.2f} | {r.width / r.thickness:.2f} | {r.wt_v:.2f} / {r.wt_h:.2f} | {pat['period'] / r.width:.3f} | "
              f"{fc['north']['navy']:.2f} / {fc['south']['navy']:.2f} | {th[0]:.1f} / {th[1]:.1f} | {r.v_faces:.2f}・{r.v_edges:.2f} | "
              f"{r.loops} | {ck['overlap']:.1e} | {int(s['passed'])}・{ck['passed_base'][1]} | {r.yarn_sense[0]:.2f}（{r.yarn_sense[1]} 組） | "
              f"{r.psi:+.2f} | {int(s['rounds'])}・{r.seconds:.0f} |")
        notes.append(f"ℓ_b {float(s['ell_b']):g}: 継ぎ目 {ck['seam']:.1e} d_f、糸の巻き合い（ℓ_b 0 と）{ck['yarns_base'][1]} 組、ℓ_b 0 から動いた "
                     f"最大 {ck['moved'].max():.2f}・中央値 {np.median(ck['moved']):.2f} d_f"
                     + (f"、エネルギーの最後の 1 回の動き {100 * (s['history'][-1] / s['history'][-2] - 1):+.4f}%"
                        if "history" in s and len(s["history"]) > 1 and s is not base else ""))
    print("\n".join(notes))
    print("\n" + both_forms(b, solves) + "\n")
    print(f"写真: 柄の周期 ÷ 幅 {ph['over_width']:.3f}、青 {ph['navy']:.2f}")
    print("\n| ℓ_b（d_f） | 目の境の溝（d_f、中央値と 25〜75%） | 目の中の絹糸の溝 | 比 | 高さの振れ（1 d_f でならして） | 真ん中の帯で縦糸が見える割合 | "
          "明暗の波（周期の所、4 帯） | 明暗の変調（測り方の正本 §1、行の中央値と幅） |")
    print("|" + "---|" * 8)
    for s in solves:
        e = eyes(ds, s)
        m = model_shading(ds, s)
        print(f"| {float(s['ell_b']):g} | {e['between']:.2f}（{e['between_q'][0]:.2f}〜{e['between_q'][1]:.2f}） | {e['within']:.2f} | "
              f"{e['between'] / e['within']:.2f} | {e['swing']:.2f} | {e['seen']:.2f} | "
              + " ".join(f"{v:.3f}" for v in m["waves"]) + f"（平均 {np.mean(m['waves']):.3f}） | "
              + f"{m['spans'][0]:.2f}（{m['spans'][1]:.2f}〜{m['spans'][2]:.2f}） |")
    print("| 写真 | — | — | — | — | — | " + " ".join(f"{v:.3f}" for v in ph["waves"]) + f"（平均 {np.mean(ph['waves']):.3f}） | "
          + f"{ph['spans'][0]:.2f}（{ph['spans'][1]:.2f}〜{ph['spans'][2]:.2f}） |")
    print(f"写真の紺の帯の p95 は {ph['p95']:.0f} / 255（§1 の、暗い帯では値が跳ねるという注意が当たる）")
    if not pictures:
        return
    import p23_photo as pp
    os.makedirs(sf.PEEK, exist_ok=True)
    end = f"-{tag}" if tag else ""
    px, length = 9.0, 78.0
    items = []
    for s in solves:
        img, _ = strip(ds, s, px, length)
        items.append((f"平源氏 {float(s['lam']):g} D、{name_of(s)}（広い面から、同じ縮尺。左が先の段。092 と同じ正面の光）", img.crop((0, 0, int(length * px), img.height))))
    print("picture:", pp.compare(items, os.path.join(sf.PEEK, f"hira-sweep-092-light{end}.png")))
    items = []
    for s in solves:
        img, q = shaded(ds, s, length)
        items.append((f"平源氏 {float(s['lam']):g} D、{name_of(s)}（広い面から、同じ縮尺。光は上から斜め）", img))
    print("picture:", pp.compare(items, os.path.join(sf.PEEK, f"hira-sweep{end}.png")))
    near = min(solves, key=lambda s: abs(float(s["ell_b"]) - best))
    width, widths = 200.0, 4.5
    items = [("レシピ本 p.23 の写真", pp.photo_strip(width, widths))]
    for s in (base, near):
        img, q = shaded(ds, s, widths * 1.2 * 30.0, -1)          # the south face: its rows lean as the photo's do
        k = width / img.height
        items.append((f"二段目 {float(s['lam']):g} D、{name_of(s)}（南の面、光は上から斜め）", img.crop((0, 0, int(widths * img.height), img.height))
                      .resize((int(widths * width), int(img.height * k)), Image.Resampling.LANCZOS)))
    print("picture:", pp.compare(items, os.path.join(sf.PEEK, f"compare-photo-hira{end}.png")))


# ----------------------------------------------------------------------------------- the round braid

def as_solved(fn, s: dict):
    """The file as Task 089's Solved, the fields Task 091's measures read."""
    base, _ = fn.load(sf.YATSU_LAM)
    if float(s["ell_b"]) == 0.0:
        return base
    return replace(base, t=s["t"], nodes=s["nodes"], psi=float(s["psi"]), first=s["first"], seconds=float(s["seconds"]),
                   rounds=int(s["rounds"]), overlap=float(s["overlap"]), passed=int(s["passed"]), twist_first=0)


def both_forms(b, solves: list[dict]) -> str:
    """Each solve's bending sum theta^2 / ds and its energy at its own ell_b, counted by both forms of ds (stiff.py): how
    much the planes' coarseness can be hiding."""
    out = ["| ℓ_b（d_f） | 曲げ（平均の式） | 曲げ（調和平均の式） | 比 | E（平均の式） | E（調和平均の式） |", "|" + "---|" * 6]
    for s in solves:
        q = float(s["ell_b"])
        (L, m), (_, h) = energy(b, s, "mean"), energy(b, s, "harm")
        out.append(f"| {q:g} | {m:.1f} | {h:.1f} | {h / m:.2f} | {L + 0.5 * q * q * m:.2f} | {L + 0.5 * q * q * h:.2f} |")
    return "\n".join(out)


def bend_by_place(b, fn, s: dict, q) -> str:
    """Where the turning is, against Task 091's runs across (steps leaning more than RUN_LEAN): the share of the nodes, of
    the turning (sum of theta) and of the bending (sum of theta^2 / ds) at the nodes inside a run (both pieces of it), at
    a run's two ends (one piece of it), and elsewhere; the curve's radius ds / theta (d_f), median, inside and at the
    ends; and the radius that 1 % of the silks' length is tighter than."""
    prob = b.problem(s["t"], s["nodes"], float(s["psi"]), s["src"]).stiffen(0.0, precondition=False)
    p = prob.positions(prob.initial())[:, :prob.home + 2]
    th, d = sf.angles(p)
    step = np.linalg.norm(np.diff(p[..., 1:], axis=1), axis=2)
    steep = step > q.h * math.tan(math.radians(fn.RUN_LEAN))
    inside, ends = steep[:, :-1] & steep[:, 1:], steep[:, :-1] ^ steep[:, 1:]
    bend = th ** 2 / d
    out = []
    for nm, at in (("中", inside), ("両端", ends), ("ほか", ~inside & ~ends)):
        out.append(f"{nm} 長さ {100 * d[at].sum() / d.sum():.0f}%・折れ {100 * th[at].sum() / th.sum():.0f}%・曲げ "
                   f"{100 * bend[at].sum() / bend.sum():.0f}%（半径の中央値 {np.median(d[at] / th[at]):.1f} d_f）")
    r = (d / np.maximum(th, 1e-12)).ravel()
    order = np.argsort(r)
    tight = r[order][np.searchsorted(np.cumsum(d.ravel()[order]), 0.01 * d.sum())]
    return "、".join(out) + f"。長さの 1% が、これより小さい半径: {tight:.2f} d_f"


def yatsu_panels(fn, solves: list, pairs: list, path: str) -> str:
    """Task 091's zoom (its place, turn, stretch and scale: yarn and gap of 090's largest bundle step), one panel a solve."""
    s64 = fn.tg.load(sf.YATSU_LAM)
    y, g, _ = fn.bundle_step(s64)
    turn = fn.facing(s64, y, g)
    xc = 0.5 * float(s64.t[g] + s64.t[g + 1]) + float(s64.t[-1])
    panels = [(name_of(s), fn.zoom_image(fn.window(q, xc, turn, 2.0), fn.ZOOM_PX, xc)) for s, q in zip(solves, pairs)]
    print(f"  拡大図の所（091 と同じ）: 糸 {y}、090 の面 {g}〜{g + 1}")
    return beside(panels, path)


def beside(panels: list[tuple[str, Image.Image]], path: str, gap: int = 24, head: int = 34) -> str:
    f = font(17)
    widths = [max(im.width, int(ImageDraw.Draw(im).textlength(t, font=f)) + 8) for t, im in panels]
    out = Image.new("RGB", (sum(widths) + gap * (len(panels) - 1), max(im.height for _, im in panels) + head), "white")
    d = ImageDraw.Draw(out)
    x = 0
    for (t, im), w_ in zip(panels, widths):
        d.text((x + 4, 6), t, fill="black", font=f)
        out.paste(im, (x, head))
        x += w_ + gap
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


def yatsu(tag: str, pictures: bool, best: float) -> None:
    b = sf.Yatsu()
    fn = b.fn
    tg, pd, w = fn.tg, fn.pd, fn.w
    solves = runs_of(b, tag)
    base = solves[0]
    pairs = [as_solved(fn, s) for s in solves]
    r1 = w.load(fn.METHOD, tg.START)
    s64 = tg.load(sf.YATSU_LAM)
    photo = fn.pp.photographs()["S"][0]
    print("| ℓ_b（d_f） | Σℓ / (80λ) | 曲げ Σθ²/ds | 帯 | 色の縦周期 ÷ 幅 | 色の縦周期（サイクル） | 束の W/T 中央値（幅） | 輪郭の幅 / D | ねじ（2 サイクル） | "
          "1 サイクルに糸が回る角 | 折れ角 最大 / 上位1%（°） | めり込み | 通り抜け（前の段・ℓ_b 0 と） | 回・秒 |")
    print("|" + "---|" * 14)
    measured = []
    for s, q in zip(solves, pairs):
        m = tg.measure(sf.YATSU_LAM, q, True)
        measured.append(m)
        th = turns_said(b, s)
        _, bend = energy(b, s)
        tn = np.concatenate([c.turns for c in m.rows])
        tw = pd.twist(q.nodes, pairs[0].nodes)
        print(f"| {float(s['ell_b']):g}{'' if s['kind'] == 'solved' else '（' + s['kind'] + '）'} | {np.mean([c.sigma for c in m.rows]):.4f} | {bend:.1f} | "
              f"{m.read.reading.band:+.1f}° | {m.read.ratio:.3f}（{m.read.which}） | {m.read.cycles:.2f} | {np.median(m.wt):.2f}（{m.wt.min():.2f}〜"
              f"{m.wt.max():.2f}） | {m.read.outline_d:.3f} | {math.degrees(q.psi):+.2f}° | {tn.mean():+.1f}° | {th[0]:.1f} / {th[1]:.1f} | "
              f"{max(c.overlap for c in m.rows):.1e} | {q.passed}・{tw[1]} | {q.rounds}・{q.seconds:.0f} |")
    print(f"写真（p.8 の 7 S）: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}\n")
    print("\n".join(fn.STEP_HEAD))
    for s, q in zip(solves, pairs):
        print(fn.step_row(f"ℓ_b {float(s['ell_b']):g}", q))
    print("\n" + both_forms(b, solves))
    print("\n曲げの在りか（連なり＝80° より寝た所。平均の式）:")
    for s, q in zip(solves, pairs):
        print(f"- ℓ_b {float(s['ell_b']):g}: {bend_by_place(b, fn, s, q)}")
    for s, q in zip(solves, pairs):
        if s is base:
            continue
        move = np.linalg.norm(q.nodes - pairs[0].nodes, axis=-1)
        print(f"\nℓ_b {float(s['ell_b']):g}: ℓ_b 0 から動いた最大 {move.max():.2f}・中央値 {np.median(move):.2f} d_f"
              + (f"、エネルギーの最後の 1 回の動き {100 * (s['history'][-1] / s['history'][-2] - 1):+.4f}%" if len(s["history"]) > 1 else ""))
        for name, ok, said in fn.checks(q, s64, r1):
            print(f"  {'OK' if ok else 'NG'}  {name}: {said}")
    if not pictures:
        return
    os.makedirs(sf.PEEK, exist_ok=True)
    end = f"-{tag}" if tag else ""
    px = 9.0
    panels = []
    for s, q in zip(solves, pairs):
        x, nodes = pd.copied(q, 4)
        ns = pd.drawn(x, nodes, q)
        w.check_colours(ns)
        img, _ = w.render(ns, px * w.outline(ns.nodes), height_widths=1.25)
        panels.append((name_of(s), img.transpose(Image.Transpose.ROTATE_270).crop((0, 0, img.height, min(img.width, int(100 * px))))))
    print("picture:", beside(panels, os.path.join(sf.PEEK, f"yatsu-sweep{end}.png")))
    near = min(range(len(solves)), key=lambda i: abs(float(solves[i]["ell_b"]) - best))
    print("picture:", yatsu_panels(fn, solves, pairs, os.path.join(sf.PEEK, f"yatsu-steps-zoom-all{end}.png")))
    print("picture:", yatsu_panels(fn, [solves[0], solves[near]], [pairs[0], pairs[near]], os.path.join(sf.PEEK, f"yatsu-steps-zoom{end}.png")))
    pd.PEEK = sf.PEEK
    items = [(f"二段目 3 D、{name_of(solves[i])}", tg.standing_of(pairs[i])) for i in (0, near)]
    made = pd.compare_picture(items)
    path = os.path.join(sf.PEEK, f"compare-photo-yatsu{end}.png")
    os.replace(made, path)
    print("picture:", path)


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("hira", "yatsu", "photo"))
    ap.add_argument("--tag", type=str, default="")
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--best", type=float, default=1.0)
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    if a.what == "photo":
        print(photo_shading())
    else:
        (hira if a.what == "hira" else yatsu)(a.tag, a.pictures, a.best)


if __name__ == "__main__":
    main(sys.argv[1:])
