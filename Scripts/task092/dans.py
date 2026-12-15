"""Task 092: stage one measured, a dan at a time, and drawn.

    .build/task075/venv/bin/python Scripts/task092/dans.py ladder              # every rung of window 0
    .build/task075/venv/bin/python Scripts/task092/dans.py table [--reading outside] [--dans 6]   # the rungs, a line each
    .build/task075/venv/bin/python Scripts/task092/dans.py windows --lam 4 [--pictures]

**The braid's two directions** (it is flat): the principal axes of the dan's centres seen along the axis (`axes`), the
long one the width and the short one the thickness; the angle of the long one from y (east) is reported, since the
right end is free to turn. **Width and thickness**: per plane the extent of the tubes (the centres +- each tube's
radius) along each axis, the mean over the dan's planes (the outline seen from the broad face and from the edge).

**Inside and outside** (the book's 特徴, p.97: the vertically braided yarns inside, the horizontally braided outside):
two readings, both reported. (a) depth: each kind's mean |coordinate| along the thickness, and its mean distance from
the dan's centre line; (b) the outline: per plane, which kind makes the outermost tube on the broad faces (the two
extremes along the thickness) and at the edges (the two extremes along the width).

**Loops**: Task 084's turn-backs (a piece whose direction turns by more than 90 deg within 2 D along the line).
**Settled**: a dan is settled when it is the dan before it, relabelled by the dan's permutation (the yarn at place p
after the dan against the yarn at place p before it) and turned about the axis by the best common turn, to within
SETTLE (D) at every node.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genji as gj  # noqa: E402
import tubes as tb  # noqa: E402

tbo = tb._load("table_overin", os.path.join(tb._SCRIPTS, "task084", "table_overin.py"))
oi = tb.oi
PEEK = os.path.join(tb.BUILD, "peek")
SETTLE = 0.05                    # D
NAVY = (0.11, 0.15, 0.42)        # the recipe photo's blue (青 155, it looks navy; the vertical yarns)
WHITE = (0.93, 0.93, 0.90)       # its 白 (horizontal yarns)
GROUND = (0.62, 0.62, 0.60)      # a grey like the photo's concrete, so that the white shows


def stations(r: tb.Run) -> np.ndarray:
    return np.arange(r.nodes.shape[1]) * r.h


def dan_slice(d: int) -> slice:
    return slice(tb.LEAD + tb.K1 * d, tb.LEAD + tb.K1 * (d + 1) + 1)


def axes(yz: np.ndarray) -> float:
    """The angle (rad) of the long principal axis of the points (..., 2) from y, in [-pi/2, pi/2)."""
    p = yz.reshape(-1, 2)
    p = p - p.mean(axis=0)
    w, v = np.linalg.eigh(p.T @ p)
    a = math.atan2(v[1, -1], v[0, -1])
    return (a + math.pi / 2.0) % math.pi - math.pi / 2.0


def in_axes(yz: np.ndarray, a: float, centre: np.ndarray) -> np.ndarray:
    """(..., 2) points as (along the width, along the thickness) about centre."""
    return tb.ft.turned(yz - centre, -a)


@dataclass
class Dan:
    dan: int
    frozen: bool
    angle: float                 # deg, the width's direction from east
    width: float                 # D
    thickness: float             # D
    length: float                # D: the sum of the 16 yarns' lengths over the dan
    loops: int
    v_depth: float               # mean |thickness coordinate| of the vertical yarns' centres, D
    h_depth: float
    v_radius: float              # mean distance from the dan's centre line, D
    h_radius: float
    v_faces: float               # share of the broad faces' outermost tubes that are vertical yarns
    v_edges: float               # share of the edges' outermost tubes that are vertical yarns
    settled: float | None        # D: the largest distance from the dan before, relabelled and turned


def dan_row(r: tb.Run, d: int, frozen: bool) -> Dan:
    sl = dan_slice(d)
    c = r.nodes[:, sl]
    x = stations(r)[sl]
    rad = tb.diameters(r.lam) / 2.0
    a = axes(c)
    centre = c.reshape(-1, 2).mean(axis=0)
    q = in_axes(c, a, centre)
    w = (q[..., 0] + rad[:, None]).max(axis=0) - (q[..., 0] - rad[:, None]).min(axis=0)
    t = (q[..., 1] + rad[:, None]).max(axis=0) - (q[..., 1] - rad[:, None]).min(axis=0)
    seg = np.diff(np.concatenate([np.broadcast_to(x[None, :, None], c.shape[:2] + (1,)), c], axis=2), axis=1)
    length = float(np.linalg.norm(seg, axis=2).sum())
    loops = sum(tbo.turn_backs(c[y], x, 1.0)[0] for y in range(gj.YARNS))
    v = np.array(gj.VERTICAL)
    h = np.array(gj.HORIZONTAL)
    depth = np.abs(q[..., 1])
    radius = np.linalg.norm(q, axis=-1)
    vert = np.isin(np.arange(gj.YARNS), v)
    faces = np.concatenate([np.argmax(q[..., 1] + rad[:, None], axis=0), np.argmin(q[..., 1] - rad[:, None], axis=0)])
    edges = np.concatenate([np.argmax(q[..., 0] + rad[:, None], axis=0), np.argmin(q[..., 0] - rad[:, None], axis=0)])
    settled = None
    if d >= 1:
        b = r.nodes[:, dan_slice(d - 1)]
        if not (np.isnan(b).any() or np.isnan(c).any()):
            now, before = tb.at_place_after(d), tb.at_place_after(d - 1)
            A, B = c[now], b[before]
            cross = float((B[..., 0] * A[..., 1] - B[..., 1] * A[..., 0]).sum())
            dot = float((B * A).sum())
            turn = math.atan2(cross, dot)
            settled = float(np.linalg.norm(tb.ft.turned(B, turn) - A, axis=-1).max())
    return Dan(dan=d, frozen=frozen, angle=math.degrees(a), width=float(w.mean()), thickness=float(t.mean()),
               length=length, loops=int(loops), v_depth=float(depth[v].mean()), h_depth=float(depth[h].mean()),
               v_radius=float(radius[v].mean()), h_radius=float(radius[h].mean()),
               v_faces=float(vert[faces].mean()), v_edges=float(vert[edges].mean()), settled=settled)


def running_windings(yz: np.ndarray) -> np.ndarray:
    """(F, F, K + 1): how many turns each centre line has made about each other one from the left end to each plane
    (Task 078's windings, summed plane by plane instead of end to end)."""
    rel = yz[None, :, :, :] - yz[:, None, :, :]
    a, c = rel[:, :, :-1], rel[:, :, 1:]
    cross = a[..., 0] * c[..., 1] - a[..., 1] * c[..., 0]
    dot = (a * c).sum(axis=-1)
    out = np.concatenate([np.zeros(rel.shape[:2] + (1,)), np.cumsum(np.arctan2(cross, dot), axis=-1)], axis=-1)
    return out / (2.0 * math.pi)


def pass_senses(solved: np.ndarray, first: np.ndarray, limit: float = 0.75) -> tuple[float, int]:
    """Every pass in the sense of the procedure's: each pair's running winding against the first shape's, at every
    plane (the yarns' relative direction at the left end the same in both). A pass made the other way round leaves a
    whole turn behind it from there on; one that only moved along the axis leaves at most half a turn about it.
    (the largest difference over pairs and planes, pairs that differ by more than `limit` somewhere)."""
    rel_s = solved[None, :, 0] - solved[:, None, 0]
    rel_f = first[None, :, 0] - first[:, None, 0]
    start = np.angle(np.exp(1j * (np.arctan2(rel_s[..., 1], rel_s[..., 0])
                                  - np.arctan2(rel_f[..., 1], rel_f[..., 0])))) / (2.0 * math.pi)
    d = running_windings(solved) - running_windings(first) + start[..., None]
    for i in range(len(d)):
        d[i, i] = 0.0
    big = np.abs(d).max(axis=-1)
    return float(big.max()), int(np.count_nonzero(np.triu(big > limit)))


def checks(r: tb.Run, reading: str = tb.READING) -> dict:
    """The whole run: overlap (of the vertical tube), pairs wound otherwise than the procedure, meeting orders."""
    t = stations(r)
    pl = tb.plan(r.lam, r.dans, reading=reading)
    c = r.nodes
    prob, s = tb.problem(r.lam, t, c)
    ij, dist = prob.overlaps(prob.positions(prob.initial()))
    overlap = float(max(0.0, (1.0 - dist).max())) if len(dist) else 0.0
    tw = tb.twist(c, pl.centres())
    psi = np.unwrap(np.arctan2(c[..., 1], c[..., 0]), axis=1)
    psi += 2.0 * math.pi * np.round((pl.psi[:, :1] - psi[:, :1]) / (2.0 * math.pi))
    rho = np.linalg.norm(c, axis=-1)
    same, crossings, met, planned = oi.meeting_orders(t, psi, rho, pl)
    # the procedure's passes: is the yarn that passed over nearer the axis there (the reading inside)?
    ok = 0
    for cr in pl.crossings:
        g = psi[cr.over] - psi[cr.under] - 2.0 * math.pi * cr.level
        j = np.nonzero(np.sign(g[:-1]) * np.sign(g[1:]) < 0)[0]
        if len(j):
            xs = t[j] + (t[j + 1] - t[j]) * g[j] / (g[j] - g[j + 1])
            xm = float(xs[np.argmin(np.abs(xs - cr.x))])
            ok += np.interp(xm, t, rho[cr.over]) < np.interp(xm, t, rho[cr.under])
    colour = np.repeat(np.arange(gj.YARNS)[:, None], c.shape[1], axis=1)
    senses = pass_senses(c, pl.centres())
    return dict(sense=senses[0], sense_pairs=senses[1], overlap=overlap / s, twisted=tw[1], twist=tw[0], same=same, crossings=crossings, met=met,
                planned=planned, inside=int(ok), one_colour=bool(np.all(colour == colour[:, :1])) and not np.isnan(c).any())


def rows(r: tb.Run) -> list[Dan]:
    frozen = (r.frozen - 1 - tb.LEAD) // tb.K1 if r.frozen else 0
    return [dan_row(r, d, d < frozen) for d in range(r.dans)]


# ---------------------------------------------------------------------- seen from a broad face

ACROSS = 200                      # samples across the width


def visible(c: np.ndarray, rad: np.ndarray, a: float, centre: np.ndarray, side: int,
            samples: int = ACROSS) -> tuple[np.ndarray, np.ndarray]:
    """Seen from a broad face (side +1: from +thickness, -1: from -thickness), plane by plane: ((P, samples) the yarn
    whose tube is nearest the eye at each place across the width (-1: none), (samples,) the places, D). The places
    run across the width as the eye sees them from that side with the braid lying, its start on the left: from the
    top of the picture down (from +thickness the width's + end is at the top, from -thickness its - end)."""
    q = in_axes(c, a, centre)
    lo = float((q[..., 0] - rad[:, None]).min())
    hi = float((q[..., 0] + rad[:, None]).max())
    u = np.linspace(lo, hi, samples)
    du = u[None, None, :] - q[..., 0][:, :, None]                     # (F, P, S)
    h2 = rad[:, None, None] ** 2 - du ** 2
    top = np.where(h2 > 0.0, side * q[..., 1][:, :, None] + np.sqrt(np.maximum(h2, 0.0)), -np.inf)
    who = np.argmax(top, axis=0)
    who = np.where(np.isfinite(top.max(axis=0)), who, -1)
    if side > 0:
        who, u = who[:, ::-1], u[::-1]
    return who, u


def colour_runs(who: np.ndarray, colour_of, least: float = 0.03) -> list[tuple[str, float]]:
    """Across the width, the colour seen most often over the planes at each place, as runs (colour, share of the
    width); runs under `least` of the width are merged into their neighbour."""
    names = sorted({colour_of(y) for y in range(gj.YARNS)})
    counts = np.zeros((len(names), who.shape[1]))
    for k, nm in enumerate(names):
        ys = [y for y in range(gj.YARNS) if colour_of(y) == nm]
        counts[k] = np.isin(who, ys).sum(axis=0)
    seen = counts.sum(axis=0) > 0
    best = [names[k] for k in counts.argmax(axis=0)]
    runs: list[list] = []
    for b, s in zip(best, seen):
        if not s:
            continue
        if runs and runs[-1][0] == b:
            runs[-1][1] += 1
        else:
            runs.append([b, 1])
    total = sum(n for _, n in runs)
    merged: list[list] = []
    for nm, n in runs:
        if merged and (n / total < least or merged[-1][0] == nm):
            merged[-1][1] += n
        else:
            merged.append([nm, n])
    return [(nm, n / total) for nm, n in merged]


def yarn_runs(who: np.ndarray) -> list[tuple[str, float]]:
    """Across the width, the yarn seen most often at each place, as runs (yarn's name, share of the width)."""
    seen = who >= 0
    out: list[list] = []
    for j in range(who.shape[1]):
        col = who[seen[:, j], j]
        if not len(col):
            continue
        y = int(np.bincount(col, minlength=gj.YARNS).argmax())
        if out and out[-1][0] == y:
            out[-1][1] += 1
        else:
            out.append([y, 1])
    total = sum(n for _, n in out)
    return [(gj.name(y), n / total) for y, n in out]


def faces(r: tb.Run, dans: range) -> dict:
    """The dans given seen from both broad faces: colour runs in the recipe's colours and the textbook's, the yarns."""
    sl = slice(tb.LEAD + tb.K1 * dans.start, tb.LEAD + tb.K1 * dans.stop + 1)
    c = r.nodes[:, sl]
    rad = tb.diameters(r.lam) / 2.0
    a = axes(c)
    centre = c.reshape(-1, 2).mean(axis=0)
    out = {}
    for side, nm in ((+1, "north"), (-1, "south")):
        who, u = visible(c, rad, a, centre, side)
        navy = float(np.isin(who[who >= 0], gj.VERTICAL).mean())
        out[nm] = dict(recipe=colour_runs(who, lambda y: "青" if y in gj.VERTICAL else "白"),
                       textbook=colour_runs(who, gj.textbook_colour), yarns=yarn_runs(who), navy=navy,
                       which=float(np.sign(np.cos(a))))
    return out


# ---------------------------------------------------------------------- pictures

def check_colours(yarn_of: np.ndarray, nodes: np.ndarray) -> None:
    """Before drawing: every node of a tube carries its tube's colour number (the instructions)."""
    colour = np.repeat(np.asarray(yarn_of)[:, None], nodes.shape[1], axis=1)
    if not np.all(colour == colour[:, :1]) or np.isnan(nodes).any():
        raise RuntimeError("a tube would change colour along its length")


def render(lines: np.ndarray, radii: np.ndarray, colours: list, view: str, px_per_d: float,
           pad: float = 0.6) -> Image.Image:
    """Tubes (lines (n, k, 3): x, width, thickness, D) drawn lying, x to the right, parallel, from the broad face
    (view 'top': looking along -thickness) or from the edge ('side': looking along +width)."""
    import pyvista as pv
    x0, x1 = float(lines[..., 0].min()), float(lines[..., 0].max())
    across = 1 if view == "top" else 2
    lo = float((lines[..., across] - radii[:, None]).min()) - pad
    hi = float((lines[..., across] + radii[:, None]).max()) + pad
    w = int(round((x1 - x0) * px_per_d)) // 2 * 2
    hgt = int(round((hi - lo) * px_per_d)) // 2 * 2
    pl = pv.Plotter(off_screen=True, window_size=(w, hgt))
    pl.set_background(GROUND)
    for line, rr, col in zip(lines, radii, colours):
        poly = pv.lines_from_points(line)
        pl.add_mesh(poly.tube(radius=float(rr), n_sides=24), color=col, smooth_shading=True,
                    specular=0.2, ambient=0.25, diffuse=0.8)
    mid = np.array([(x0 + x1) / 2.0, 0.0, 0.0])
    mid[across] = (lo + hi) / 2.0
    pl.camera.focal_point = tuple(mid)
    if view == "top":
        pl.camera.position = tuple(mid + np.array([0.0, 0.0, 100.0]))
        pl.camera.up = (0.0, 1.0, 0.0)
    else:
        pl.camera.position = tuple(mid + np.array([0.0, -100.0, 0.0]))
        pl.camera.up = (0.0, 0.0, 1.0)
    pl.enable_parallel_projection()
    pl.camera.parallel_scale = (hi - lo) / 2.0
    img = Image.fromarray(pl.screenshot(None, return_img=True)).convert("RGB")
    pl.close()
    return img


def braid_lines(nodes: np.ndarray, x: np.ndarray, a: float, centre: np.ndarray) -> np.ndarray:
    q = in_axes(nodes, a, centre)
    return np.concatenate([np.broadcast_to(x[None, :, None], q.shape[:2] + (1,)), q], axis=2)


def colours_of() -> list:
    return [NAVY if y in gj.VERTICAL else WHITE for y in range(gj.YARNS)]


def labelled(img: Image.Image, text: str) -> Image.Image:
    font = ImageFont.load_default()
    out = Image.new("RGB", (img.width, img.height + 18), (255, 255, 255))
    out.paste(img, (0, 18))
    ImageDraw.Draw(out).text((4, 3), text, fill=(0, 0, 0), font=font)
    return out


def top_period(lines: np.ndarray, radii: np.ndarray, colours: list, px_per_d: float = 40.0) -> dict:
    """The photo's reading of the pattern (photo.model_period) on the braid drawn from the broad face:
    {'width': D, 'period': D (median of the four bands), 'bands': [D], 'over_width': period / width}."""
    import p23_photo as photo
    img = render(lines, radii, colours, "top", px_per_d)
    lo = float((lines[..., 1] - radii[:, None]).min())
    hi = float((lines[..., 1] + radii[:, None]).max())
    width_px = (hi - lo) * px_per_d
    bands = photo.model_period(img, img.height / 2.0, width_px)
    per = [v / px_per_d for _, v in bands]
    w = hi - lo
    p = float(np.median(per))       # nan when the pattern's period is past the photo's lags (1.44 widths)
    return dict(width=w, period=p, bands=per, over_width=p / w)


def stage_one_pictures(r: tb.Run, tag: str, px_per_d: float = 40.0) -> list[str]:
    """Top and side of the whole run (lead-in, dans, lead-out), the left end at the left (地, where braiding starts)."""
    x = stations(r)
    frozen = max(1, (r.frozen - 1 - tb.LEAD) // tb.K1) if r.frozen else r.dans
    body = r.nodes[:, tb.LEAD:tb.LEAD + tb.K1 * frozen + 1]
    a = axes(body)
    centre = body.reshape(-1, 2).mean(axis=0)
    check_colours(np.arange(gj.YARNS), r.nodes)
    lines = braid_lines(r.nodes, x, a, centre)
    radii = tb.diameters(r.lam) / 2.0
    out = []
    os.makedirs(PEEK, exist_ok=True)
    for view in ("top", "side"):
        img = render(lines, radii, colours_of(), view, px_per_d)
        draw = ImageDraw.Draw(img)
        for d in range(r.dans + 1):
            xp = (x[tb.LEAD + tb.K1 * d] - x[0]) * px_per_d
            draw.line([(xp, img.height - 10), (xp, img.height - 1)], fill=(255, 255, 0), width=2)
        img = labelled(img, f"stage one {tag}, lambda {r.lam:g} D, {view}, left: the earlier dans, ticks: dans")
        path = os.path.join(PEEK, f"stage-one-{tag}-{view}.png")
        img.save(path)
        out.append(path)
    return out


# ---------------------------------------------------------------------- report

def line(d: Dan, lam: float) -> str:
    s = "—" if d.settled is None else f"{d.settled:.3f}"
    return (f"| {d.dan} | {'凍結' if d.frozen else '窓の中'} | {d.angle:+.1f} | {d.width:.2f} | {d.thickness:.2f} | "
            f"{d.width / d.thickness:.2f} | {lam / d.width:.3f} | {d.length:.1f} | {d.loops} | "
            f"{d.v_depth:.2f} / {d.h_depth:.2f} | {d.v_radius:.2f} / {d.h_radius:.2f} | {d.v_faces:.2f} | "
            f"{d.v_edges:.2f} | {s} |")


HEADER = ("| 段 | 状態 | 幅の向き（°） | 幅 / D | 厚さ / D | 幅 ÷ 厚さ | λ ÷ 幅 | Σℓ / D | 輪っか | "
          "厚さ方向の深さ 縦 / 横（D） | 中心からの距離 縦 / 横（D） | 広い面の一番外が縦糸の割合 | "
          "縁の一番外が縦糸の割合 | 前の段との差（D） |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def report_run(r: tb.Run, tag: str, pictures: bool, reading: str = tb.READING) -> None:
    print(f"## {tag}: lambda {r.lam:g} D, tube {tb.tube_scale(r.lam):.3f} D, phi {math.degrees(r.phi):+.2f} deg, "
          f"{r.dans} dan, frozen planes {r.frozen}")
    ch = checks(r, reading)
    print(f"  overlap {ch['overlap']:.1e} of the tube; pairs wound otherwise than the procedure {ch['twisted']} "
          f"({ch['twist']:.2f}); meetings: {ch['same']}/{ch['crossings']} crossings in the plan's order, "
          f"{ch['met']} met / {ch['planned']} planned; the yarn that passed over nearer the axis at "
          f"{ch['inside']}/{len(tb.plan(r.lam, r.dans).crossings)} passes; running windings against the first shape: "
          f"largest {ch['sense']:.2f} turn, pairs over 0.75: {ch['sense_pairs']}; one colour a yarn {ch['one_colour']}")
    print(HEADER)
    for d in rows(r):
        print(line(d, r.lam))
    for w in r.windows:
        print("  window:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in w.items()})
    if pictures:
        for p in stage_one_pictures(r, tag):
            print("  picture:", p)


LADDER_HEADER = ("| λ / D | 管（D） | 幅 / D | 厚さ / D | 幅 ÷ 厚さ | λ ÷ 幅 | Σℓ / 段（D） | 輪っか | 中心からの距離 縦 / 横（D） | "
                 "広い面の一番外が縦糸 | 縁の一番外が縦糸 | めり込み（管） | 巻き方の違う組 | 渡りの向き（最大の差、回） | 解きの時間（秒） |\n"
                 "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")


def ladder_line(r: tb.Run, reading: str = tb.READING) -> str:
    """Window 0's rung: the means over its dans (the two dans of a 2-dan window 0)."""
    ds = rows(r)
    ch = checks(r, reading)
    mean = lambda f: float(np.mean([f(d) for d in ds]))  # noqa: E731
    secs = sum(w.get("seconds", 0.0) for w in r.windows)
    return (f"| {r.lam:g} | {tb.tube_scale(r.lam):.3f} | {mean(lambda d: d.width):.2f} | {mean(lambda d: d.thickness):.2f} | "
            f"{mean(lambda d: d.width / d.thickness):.2f} | {r.lam / mean(lambda d: d.width):.3f} | "
            f"{mean(lambda d: d.length):.1f} | {sum(d.loops for d in ds)} | "
            f"{mean(lambda d: d.v_radius):.2f} / {mean(lambda d: d.h_radius):.2f} | {mean(lambda d: d.v_faces):.2f} | "
            f"{mean(lambda d: d.v_edges):.2f} | {ch['overlap']:.1e} | {ch['twisted']} | {ch['sense']:.2f} | {secs:.0f} |")


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("ladder", "windows", "table"))
    ap.add_argument("--dans", type=int, default=tb.WINDOW)
    ap.add_argument("--lam", type=float, default=4.0)
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--reading", choices=("inside", "outside"), default=tb.READING)
    a = ap.parse_args(argv)
    if a.what == "ladder":
        for q in tb.LADDER:
            if os.path.exists(tb.rung_path(q, a.reading)):
                report_run(tb.load_run(tb.rung_path(q, a.reading)), f"ladder-{q:g}-{a.reading}", a.pictures, a.reading)
    elif a.what == "table":
        print(LADDER_HEADER)
        for q in tb.LADDER:
            if os.path.exists(tb.rung_path(q, a.reading, a.dans)):
                print(ladder_line(tb.load_run(tb.rung_path(q, a.reading, a.dans)), a.reading))
    else:
        report_run(tb.load_run(tb.windows_path(a.lam, a.dans)), f"windows-{a.lam:g}-d{a.dans}", a.pictures)


if __name__ == "__main__":
    main(sys.argv[1:])
