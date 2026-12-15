"""Task 094: the solves measured and drawn (stage one's tubes and stage two's silks), and set beside the two photos.

    .build/task075/venv/bin/python Scripts/task094/maru_report.py readings [--pictures]   # the two readings of over, stage one's window
    .build/task075/venv/bin/python Scripts/task094/maru_report.py tubes  [--pictures L]
    .build/task075/venv/bin/python Scripts/task094/maru_report.py silks  [--pictures]
    .build/task075/venv/bin/python Scripts/task094/maru_report.py compare [--a LAM,LAM] [--b LAM,LAM]   # beside the photos

**Seen from** (`seen`): the braid lying with its start at the left, looked at from the direction `deg` of the stand (0
east, 90 north, 180 west, 270 south): x along the braid to the right, up across it, out toward the eye, right-handed, so
that nothing is mirrored. **The picture** (`picture`): Task 093's relief (`report_stiff.relief`: every silk a string of
balls) with a light from the top of the picture 40 deg above it, its shadows, and light from all round less what the
neighbours hide (Task 093's `shaded`, for any direction and any colours).

**Round or flat** (`widths`): the outline's width (the silks' centres and their radius) seen from every direction, the
mean over the planes; the widest over the narrowest, and where the widest is. Task 092's width / thickness (the
principal axes) beside it.

**The V** (`vees`): the く shapes of one colour. On a face the V's two arms are the left hand's yarns and the right
hand's, its point toward the start. With the recipe's layout a the two arms on a face are two dan apart in colour, and
the V's of one colour stand on the **corners**: one arm from each of two neighbouring faces, the point toward the later
dans. The photo of a is such a corner with its start at the right (the results), so a is read on the four corners with
the start at the right, as the photo is (`maru_photo.read_a`); the period in the model is four dan exactly.
**What the faces show** (`middle_share`): the textbook's 特徴 (p.95): the yarns worked
up and down, and those worked across, each make one line of く shapes: from faces 1 and 3 the middle of the width should
be yarns of faces 1 and 3 only, from 2 and 4 the others.
"""
from __future__ import annotations

import argparse
import glob
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maru_kit as mk  # noqa: E402
import maru_photo as ph  # noqa: E402

mg, tb, dn, ds, tr = mk.mg, mk.tb, mk.dn, mk.ds, mk.tr
sys.path.insert(2, os.path.join(mk._SCRIPTS, "task093"))
import report_stiff as rs  # noqa: E402   (its `relief` only: it loads no braid until one is asked for)

PEEK = os.path.join(tb.BUILD, "peek")
COLOUR = {mg.BLUE: (0.20, 0.27, 0.66), mg.RED: (0.78, 0.22, 0.30), mg.WHITE: (0.95, 0.95, 0.93)}
GROUND = np.array([0.62, 0.62, 0.60])
COLOUR.update({"桃": (0.90, 0.60, 0.68), "橙": (0.95, 0.66, 0.50), "灰": (0.86, 0.85, 0.80), "朱": (0.93, 0.36, 0.22),
               "紺": (0.14, 0.14, 0.28)})                              # the textbook's p.94
LOOKS = {"1面（北）から": 90.0, "2面（西）から": 180.0, "3面（南）から": 270.0, "4面（東）から": 0.0}
CORNERS = {"1・4面の角（北東）から": 45.0, "1・2面の角（北西）から": 135.0, "2・3面の角（南西）から": 225.0, "3・4面の角（南東）から": 315.0}
LIGHT, AMBIENT = 40.0, 0.45              # Task 093's
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
SILK_CELL = 0.1                          # d_f
TUBE_CELL = 0.05                         # tube


# ------------------------------------------------------------------------------------ the pieces

class Piece:
    """A solved dan (tubes or silks) that can be copied: lengths in the filament's diameter."""

    def __init__(self, s: dict, kind: str):
        self.s, self.kind, self.lam = s, kind, float(s["lam"])
        if kind == "silks":
            self.unit = ds.UNIT                                       # filaments a D
            self.nodes, self.yarn_of, self.src = s["nodes"], s["yarn_of"], s["src"]
            self.at_start = tb.at_place_after(int(s["dan"]))         # the yarn at each place at the section's start
            self.cell = SILK_CELL
        else:
            self.unit = 1.0 / tb.tube_scale(self.lam)
            self.nodes, self.yarn_of, self.src = s["nodes"] * self.unit, np.arange(mg.YARNS), tr.yarn_source()
            self.at_start = tb.at_place_after(int(s["dan"]))
            self.cell = TUBE_CELL
        self.psi = float(s["psi"])
        self.L = self.lam * self.unit
        self.h = self.L / (self.nodes.shape[1] - 1)
        # the section's yarn y began it at place place_of[y]; dan 0's yarn there is the yarn of that number
        self.place_of = np.empty(mg.YARNS, dtype=int)
        self.place_of[self.at_start] = np.arange(mg.YARNS)

    def copies(self, n: int) -> np.ndarray:
        nodes = ds.copied(self.nodes, self.psi, self.src, n)
        x = np.arange(nodes.shape[1]) * self.h
        return np.concatenate([np.broadcast_to(x[None, :, None], nodes.shape[:2] + (1,)), nodes], axis=2)

    def colours(self, scheme: dict) -> list:
        """Each filament's colour: the yarn that begins the section at place p is taken as the yarn set at place p."""
        return [scheme[int(self.place_of[y])] for y in self.yarn_of]


def load(path: str) -> Piece:
    s = ds.load(path)
    return Piece(s, "silks" if "yarn_of" in s else "tubes")


def seen(lines: np.ndarray, deg: float, start_right: bool = False) -> np.ndarray:
    """(x, up, out) from the direction deg: out = the direction, up = out x x. `start_right`: the picture turned half
    round in its own plane, the start at the right."""
    a = math.radians(deg)
    y, z = lines[..., 1], lines[..., 2]
    x, up, out = lines[..., 0], math.sin(a) * y - math.cos(a) * z, math.cos(a) * y + math.sin(a) * z
    if start_right:
        x, up = lines[..., 0].max() - x, -up
    return np.stack([x, up, out], axis=-1)


def check_colours(piece: Piece, cols: list, lines: np.ndarray) -> None:
    """Before drawing: one filament, one colour, all along it: the colours stay with the filament through the copies, and
    every filament's line is unbroken (no step across longer than the section's own longest: no seam joins two
    filaments)."""
    if len(cols) != len(lines) or np.isnan(lines).any():
        raise RuntimeError("colours or nodes missing")
    own = np.linalg.norm(np.diff(piece.nodes, axis=1), axis=2).max()
    step = np.linalg.norm(np.diff(lines[..., 1:], axis=1), axis=2).max()
    if step > own * 1.001 + 1e-6:
        raise RuntimeError(f"a seam: a step of {step:.3f} across against {own:.3f} in the section")
    for y in range(mg.YARNS):
        if len({cols[g] for g in np.nonzero(piece.yarn_of == y)[0]}) != 1:
            raise RuntimeError("a yarn of two colours")


def picture(piece: Piece, scheme: dict, deg: float, length: float, lit: bool = True, cell: float | None = None,
            start_right: bool = False, light_below: bool = False) -> tuple[Image.Image, float]:
    """(picture, px a filament): `length` (filaments) of the braid from the direction deg, the start at the left (or the
    right). `light_below`: the light from the bottom of the picture (beside a photo turned half round)."""
    n = int(math.ceil(length / piece.L)) + 2
    lines = piece.copies(n)
    cols = piece.colours(scheme)
    check_colours(piece, cols, lines)
    old, rs.CELL = rs.CELL, cell or piece.cell
    try:
        c = rs.CELL
        # cut to a whole number of dans from the start of a dan: copy 1's first plane
        xs, ys, h, g = rs.relief(seen(lines, deg, start_right), 1, piece.L, piece.L + length)
    finally:
        rs.CELL = old
    h, g = h[:, ::-1], g[:, ::-1]
    none = g < 0
    rgb = np.array([COLOUR[q] for q in cols])[np.maximum(g, 0)]
    rgb = np.where(none[..., None], GROUND, rgb)
    if lit:
        bright = shade(h[:, ::-1], none[:, ::-1], c)[:, ::-1] if light_below else shade(h, none, c)
        rgb = np.where(none[..., None], rgb, rgb * bright[..., None])     # the ground keeps its colour: `straightened` knows it by that
    img = (255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2)
    return Image.fromarray(img), 1.0 / c


def shade(h: np.ndarray, none: np.ndarray, cell: float) -> np.ndarray:
    """Task 093's light on a relief whose second axis runs down the picture."""
    floor = float(np.percentile(h[~none], 0.5)) - 1.0
    h = np.where(none, floor, h)
    gx, gy = np.gradient(h, cell)
    up = np.sqrt(1.0 + gx ** 2 + gy ** 2)
    e = math.radians(LIGHT)
    direct = np.maximum(0.0, (gy * math.cos(e) + math.sin(e)) / up)
    lit = np.ones_like(h)
    step = max(1, int(round(0.2 / cell)))
    for k in range(1, int(8.0 / cell), step):
        over = np.full_like(h, -np.inf)
        over[:, k:] = h[:, :-k]
        lit = np.minimum(lit, np.clip(1.0 - (over - h - k * cell * math.tan(e)) / 0.3, 0.0, 1.0))
    open_ = np.zeros_like(h)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        steep = np.zeros_like(h)
        for k in range(1, int(4.0 / cell), step):
            q = np.full_like(h, -np.inf)
            a, c = di * k, dj * k
            q[max(0, -a):h.shape[0] - max(0, a), max(0, -c):h.shape[1] - max(0, c)] = \
                h[max(0, a):h.shape[0] + min(0, a), max(0, c):h.shape[1] + min(0, c)]
            steep = np.maximum(steep, (q - h) / (k * cell * math.hypot(di, dj)))
        open_ += 1.0 - np.sin(np.arctan(steep))
    return AMBIENT * open_ / 8.0 + (1.0 - AMBIENT) * lit * direct / math.sin(e)


def straightened(img: Image.Image) -> tuple[np.ndarray, float]:
    """(the picture's braid on maru_photo's ROWS, its width px): the outline's own rows (the ground is GROUND)."""
    im = np.asarray(img).astype(float)
    ground = np.abs(im / 255.0 - GROUND).max(axis=2) < 0.01
    rows = np.nonzero((~ground).mean(axis=1) > 0.5)[0]
    t, b = rows.min(), rows.max() + 1
    v = t + (np.arange(ph.ROWS) + 0.5) / ph.ROWS * (b - t) - 0.5
    lo = np.clip(np.floor(v).astype(int), 0, im.shape[0] - 2)
    w = np.clip(v - lo, 0.0, 1.0)[:, None, None]
    return im[lo] * (1 - w) + im[lo + 1] * w, float(b - t)


# ---------------------------------------------------------------------------------- measures

def widths(piece: Piece, step: float = 5.0) -> tuple[np.ndarray, np.ndarray]:
    """((36,) directions looked from, deg; the outline's width there, D, the mean over the dan's planes)."""
    deg = np.arange(0.0, 180.0, step)
    n = piece.nodes[:, :-1]
    out = []
    for d in deg:
        a = math.radians(d)
        u = math.sin(a) * n[..., 0] - math.cos(a) * n[..., 1]
        out.append((u.max(axis=0) - u.min(axis=0)).mean() + 1.0)
    return deg, np.array(out) / piece.unit


def vees(piece: Piece) -> dict:
    """Recipe a on the four corners, the start at the right: maru_photo.read_a's V on the colours without light, the
    wave at four dan."""
    out = {}
    for nm, deg in CORNERS.items():
        img, px = picture(piece, mg.SCHEMES["a"], deg, 4 * piece.L, lit=False, start_right=True)
        rgb, w = straightened(img)
        per = 4.0 * piece.L * px
        s = ph.signal(rgb, "blue")
        v = ph.vee(s, per, w)
        i = int(v.apex * ph.ROWS)
        k = int(ph.ARM * ph.ROWS)
        leans = [ph.lean(s[max(0, i - k):i - 2], w, per)[0], ph.lean(s[i + 3:i + k + 1], w, per)[0]]
        out[nm] = dict(vee=v, over_width=per / w, width=w / px / piece.unit, leans=leans, blue=ph.blue_share(rgb))
    return out


def middle_share(piece: Piece) -> dict:
    """From each face, the share of the middle half of the width where a yarn of that face's own kind is seen."""
    lines = piece.copies(3)
    out = {}
    old, rs.CELL = rs.CELL, piece.cell
    try:
        for nm, deg in LOOKS.items():
            q = seen(lines, deg)
            _, ys, _, g = rs.relief(q, 1, piece.L, 2 * piece.L)
            lo, hi = q[..., 1].min() - 0.5, q[..., 1].max() + 0.5
            mid = (ys > lo + 0.25 * (hi - lo)) & (ys < lo + 0.75 * (hi - lo))
            own = mg.VERTICAL if deg in (90.0, 270.0) else mg.HORIZONTAL
            y = piece.yarn_of[np.maximum(g[:, mid], 0)]
            out[nm] = float(np.isin(y, own)[g[:, mid] >= 0].mean())
    finally:
        rs.CELL = old
    return out


def bands(piece: Piece, deg: float, cell: float | None = None) -> list[tuple[str, float]]:
    """Recipe b's colours across the width, as maru_photo reads the photo's."""
    img, _ = picture(piece, mg.SCHEMES["b"], deg, 2 * piece.L, lit=False, cell=cell)
    return ph.bands_b(straightened(img)[0])


def said(bs: list) -> str:
    return "｜".join(f"{c} {w:.2f}" for c, w in bs)


def font(size: int):
    return ImageFont.truetype(FONT, size) if os.path.exists(FONT) else ImageFont.load_default()


def stack(items: list[tuple[str, Image.Image]], path: str, size: int = 18, gap: int = 12) -> str:
    f = font(size)
    w = max([im.width for _, im in items] + [int(f.getlength(t)) + 8 for t, _ in items])
    out = Image.new("RGB", (w, sum(im.height + size + 10 + gap for _, im in items)), (255, 255, 255))
    d = ImageDraw.Draw(out)
    y = 0
    for t, im in items:
        d.text((4, y + 2), t, fill=(0, 0, 0), font=f)
        out.paste(im, (0, y + size + 8))
        y += im.height + size + 10 + gap
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


def scaled(img: Image.Image, k: float) -> Image.Image:
    return img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS)


# ------------------------------------------------------------------------------------ reports

def tube_paths() -> list[str]:
    out = [p for p in glob.glob(os.path.join(tb.RUNS, "repeat_lam*.npz")) if "stopped" not in p]
    return sorted(out, key=lambda p: (-float(os.path.basename(p)[10:-4].split("_")[0]), p))


def silk_paths() -> list[str]:
    return ds.solved_runs()


def common(p: Piece) -> str:
    deg, w = widths(p)
    i, j = int(w.argmax()), int(w.argmin())
    vs = vees(p)
    ms = middle_share(p)
    per = [v["over_width"] for v in vs.values()]
    arms = [0.5 * (v["vee"].upper + v["vee"].lower) for v in vs.values()]
    pts = {v["vee"].points for v in vs.values()}
    return (f"{w[i]:.2f}（{deg[i]:.0f}°）/ {w[j]:.2f}（{deg[j]:.0f}°） | {w[i] / w[j]:.3f} | "
            + " ".join(f"{q:.2f}" for q in per) + f"（{np.mean(per):.3f}） | " + " ".join(f"{q:.0f}" for q in arms)
            + f"（{np.mean(arms):.1f}） {'・'.join(sorted(pts))} | "
            + f"{p.lam / np.mean([w[0], w[18]]):.3f} | " + " ".join(f"{q:.2f}" for q in ms.values()))


def tubes_table(pictures: float) -> None:
    print("| λ / D | 管（D） | Σℓ / 段（D） | 幅 ÷ 厚さ（主軸、092） | 輪っか | 糸の中心からの距離 1・3 面 / 2・4 面（D） | めり込み（管） | 3 段で巻き方の違う組 | "
          "渡りの向き（最大の差） | ψ（°/段） | 秒 | 一番広い / 狭い向きの幅（D） | 広い ÷ 狭い | a: 4 段 ÷ 角からの幅（平均） | a: 山形の傾き（平均、°） 頂点（地が右） | b: 1 段 ÷ 面からの幅 | 真ん中に自分の面の糸 |")
    print("|" + "---|" * 17)
    for path in tube_paths():
        s = tr.load_path(path)
        d, sn = tr.row(s), tr.senses(s)
        p = Piece(s, "tubes")
        print(f"| {p.lam:g}{os.path.basename(path)[10 + len(f'{p.lam:g}'):-4]} | {tb.tube_scale(p.lam):.3f} | {d.length:.1f} | {d.width / d.thickness:.3f} | {d.loops} | "
              f"{d.v_radius:.2f} / {d.h_radius:.2f} | {float(s['overlap']):.1e} | {sn[2]} | {sn[0]:.2f}（{sn[1]} 組） | "
              f"{math.degrees(p.psi):+.2f} | {float(s['seconds']):.0f} | {common(p)} |", flush=True)
    if pictures:
        p = Piece(tr.load(pictures), "tubes")
        print(four_looks(p, "stage-one"))


def four_looks(p: Piece, stem: str) -> list[str]:
    out = []
    for sch in ("a", "b"):
        items = []
        for nm, deg in LOOKS.items():
            img, px = picture(p, mg.SCHEMES[sch], deg, 8 * p.L)
            items.append((f"{nm}、配色 {sch}、λ = {p.lam:g} D、左が先の段（地）、8 段", scaled(img, 160.0 / (float(widths(p)[1].mean()) * p.unit * px))))
        out.append(stack(items, os.path.join(PEEK, f"{stem}-{p.lam:g}-{sch}.png")))
    return out


def silks_table(pictures: bool) -> None:
    print("| λ / D | 解き | Σℓ / 段（絹糸 1 本・λ あたり） | 幅 ÷ 厚さ（主軸、092） | 輪っか | 束の W/T 1・3 面 / 2・4 面 | めり込み（d_f） | 通り抜け | 渡りの向き（最大の差） | "
          "ψ（°/段） | 秒 | 一番広い / 狭い向きの幅（D） | 広い ÷ 狭い | a: 4 段 ÷ 角からの幅（平均） | a: 山形の傾き（平均、°） 頂点（地が右） | b: 1 段 ÷ 面からの幅 | 真ん中に自分の面の糸 |")
    print("|" + "---|" * 17)
    for path in silk_paths():
        s = ds.load(path)
        r = ds.measure(s)
        p = Piece(s, "silks")
        print(f"| {p.lam:g} | {os.path.basename(path)[6:-4]} | {r.length:.3f} | {r.width / r.thickness:.3f} | {r.loops} | {r.wt_v:.2f} / {r.wt_h:.2f} | "
              f"{r.overlap:.1e} | {r.passed} | {r.yarn_sense[0]:.2f}（{r.yarn_sense[1]} 組） | {r.psi:+.2f} | {r.seconds:.0f} | {common(p)} |", flush=True)
        if pictures:
            print("  ", four_looks(p, "stage-two"))


def readings() -> None:
    """The two readings of over (084's inside, and outside) on stage one's 2-dan window, what the faces show."""
    for reading in ("inside", "outside"):
        for lam in tb.LADDER:
            path = tb.rung_path(lam, reading)
            if not os.path.exists(path):
                continue
            r = tb.load_run(path)
            ch = dn.checks(r, reading)
            ds_ = dn.rows(r)
            own = []
            for d in range(r.dans):
                sl = dn.dan_slice(d)
                who = {}
                c = r.nodes[:, sl] / tb.tube_scale(lam)
                x = np.broadcast_to((np.arange(c.shape[1]) * r.h / tb.tube_scale(lam))[None, :, None], c.shape[:2] + (1,))
                old, rs.CELL = rs.CELL, TUBE_CELL
                try:
                    for nm, deg in LOOKS.items():
                        q = seen(np.concatenate([x, c], axis=2), deg)
                        _, ys, _, g = rs.relief(q, 1, 0.0, float(x.max()))
                        lo, hi = q[..., 1].min() - 0.5, q[..., 1].max() + 0.5
                        mid = (ys > lo + 0.25 * (hi - lo)) & (ys < lo + 0.75 * (hi - lo))
                        k = mg.VERTICAL if deg in (90.0, 270.0) else mg.HORIZONTAL
                        who[nm] = float(np.isin(g[:, mid], k)[g[:, mid] >= 0].mean())
                finally:
                    rs.CELL = old
                own.append(list(who.values()))
            own = np.mean(own, axis=0)
            mean = lambda f: float(np.mean([f(d) for d in ds_]))  # noqa: E731
            print(f"{reading} {lam:g} D: sum of lengths {mean(lambda d: d.length):.1f} D a dan, width / thickness {mean(lambda d: d.width / d.thickness):.3f}, "
                  f"from the centre {mean(lambda d: d.v_radius):.2f} / {mean(lambda d: d.h_radius):.2f} D, own yarns in the middle "
                  + " ".join(f"{q:.2f}" for q in own) + f" (N W S E), overlap {ch['overlap']:.1e}, pairs otherwise {ch['twisted']}, "
                  f"sense {ch['sense']:.2f} ({ch['sense_pairs']})", flush=True)


# --------------------------------------------------------------------------- beside the photos

WIDE, LONG, MARGIN = 200, 6.5, 30        # the braid's width in the picture, px; how many widths long; ground beside it, px
BANDS = {"青": 0, "赤": 1, "白": 2}


def photo_strip(which: str, turned: bool) -> tuple[Image.Image, float]:
    """(the photo's own pixels, its braid WIDE px wide and LONG widths long, its width px)."""
    path, x0, x1, y0, y1 = ph.BOX[which]
    st = ph.straight(which)
    im = Image.open(path).convert("RGB").crop((x0, y0, x1, y1))
    k = WIDE / st.width
    im = scaled(im, k)
    w = min(im.width, int(LONG * WIDE))
    im = im.crop(((im.width - w) // 2, 0, (im.width - w) // 2 + w, im.height))
    return (im.rotate(180) if turned else im), st.width


def across(bs: list[tuple[str, float]]) -> np.ndarray:
    """(ROWS,) the colour at each place across."""
    e = np.round(np.cumsum([0.0] + [w for _, w in bs]) * ph.ROWS).astype(int)
    out = np.full(ph.ROWS, 2)
    for (nm, _), a, b in zip(bs, e[:-1], e[1:]):
        out[a:b] = BANDS[nm]
    return out


def roll_for_b(p: Piece, want: list) -> tuple[float, float, list]:
    """(the direction from which b's bands are nearest the photo's: the share of the width of another colour is least;
    that share; the bands there), every 5 deg round: the photo's roll is not known."""
    w = across(want)
    best = None
    for deg in np.arange(0.0, 360.0, 5.0):
        bs = bands(p, deg, 0.25)
        off = float((across(bs) != w).mean())
        if best is None or off < best[1]:
            best = (deg, off, bs)
    bs = bands(p, best[0])
    return best[0], float((across(bs) != w).mean()), bs


def wave(rgb: np.ndarray, per: float) -> np.ndarray:
    """(ROWS,) the blueness's wave at the period, row by row across the width (its size and its phase)."""
    s = ph.signal(rgb, "blue")
    n = int(round(math.floor(s.shape[1] / per) * per))
    s = s[:, :n] - s[:, :n].mean(axis=1, keepdims=True)
    return (s * np.exp(-2j * math.pi * np.arange(n) / per)[None, :]).sum(axis=1) / n


def roll_for_a(p: Piece, want: np.ndarray) -> tuple[float, float, dict]:
    """(the direction from which a's colour wave lies across the width most as in the photo, wherever along the braid;
    how much of it lines up, 1 = all; the V read there), every 5 deg round, the start at the right as in the photo."""
    best = None
    u = want / np.abs(want).sum()
    for deg in np.arange(0.0, 360.0, 5.0):
        img, px = picture(p, mg.SCHEMES["a"], deg, 4 * p.L, lit=False, start_right=True, cell=0.25)
        rgb, w = straightened(img)
        m = wave(rgb, 4 * p.L * px)
        like = float(np.abs((u * np.exp(-1j * np.angle(m))).sum()))
        if best is None or like > best[1]:
            best = (deg, like)
    img, px = picture(p, mg.SCHEMES["a"], best[0], 4 * p.L, lit=False, start_right=True)
    rgb, w = straightened(img)
    per = 4 * p.L * px
    return best[0], best[1], dict(vee=ph.vee(ph.signal(rgb, "blue"), per, w), over_width=per / w)


def strip(p: Piece, scheme: str, deg: float, light_below: bool, long: float = LONG) -> Image.Image:
    w = float(widths(p)[1].mean()) * p.unit
    img, px = picture(p, mg.SCHEMES[scheme], deg, long * w, light_below=light_below)
    return img


READ_LONG = 12.0                         # widths read on a solve's picture: as long as the photo's (a 12.2, b 20.7)


def fitted(img: Image.Image) -> Image.Image:
    """The picture scaled so that its braid (the outline's rows) is WIDE px wide, LONG widths of it, on some ground."""
    img = scaled(img, WIDE / straightened(img)[1])
    w = min(img.width, int(LONG * WIDE))
    out = Image.new("RGB", (w, img.height + 2 * MARGIN), tuple((255 * GROUND).astype(int)))
    out.paste(img.crop((0, 0, w, img.height)), (0, MARGIN))
    return out


def silk_at(lam: float) -> Piece:
    got = [q for q in silk_paths() if abs(float(ds.load(q)["lam"]) - lam) < 1e-9]
    if not got:
        raise SystemExit(f"no silk solve at {lam:g} D")
    return load(got[-1])


def compare_a(lams: list[float]) -> str:
    """a, the photo turned half round (its tassel is the 天 side: the results), so the start is at the left in both; the
    light then comes from below in both."""
    im, w = photo_strip("a", turned=True)
    st = ph.straight("a")
    r = ph.read_a(st.rgb, st.width)
    v = r["vee"]
    items = [(f"写真（レシピ本 p.23 の a、180° 回した: 左が地）　4 段 ÷ 幅 {r['over_width']:.2f}、腕の傾き {v.upper:.0f}° / {v.lower:.0f}°", im)]
    want = wave(st.rgb, r["period"])
    for lam in lams:
        p = silk_at(lam)
        deg, like, m = roll_for_a(p, want)
        img = strip(p, "a", deg, light_below=True, long=1.15 * LONG)
        # read as the photo is: the same procedure on the lit picture, turned as the photo is printed
        q = ph.read_a(*straightened(strip(p, "a", deg, True, READ_LONG).rotate(180)), hi=1.5 * m["over_width"])     # under two periods
        items.append((f"解き λ = {lam:g} D、台の {deg:.0f}° から　4 段 ÷ 幅 {q['over_width']:.2f}、腕の傾き {q['vee'].upper:.0f}° / {q['vee'].lower:.0f}°", fitted(img)))
        print(f"a {lam:g} D: most as the photo from {deg:.0f} deg (the wave lines up {like:.2f}): 4 dan / width {m['over_width']:.3f}, arms "
              f"{m['vee'].upper:.1f} / {m['vee'].lower:.1f}, apex {m['vee'].apex:.2f}, points {m['vee'].points}; read as the photo: 4 dan / width "
              f"{q['over_width']:.3f}, V points {q['vee'].points} (start at the right), arms {q['vee'].upper:.1f} / {q['vee'].lower:.1f}, by lining up "
              + " / ".join(f"{d:+.1f} ({s:.2f})" for d, s in q["leans"]) + f", apex {q['vee'].apex:.2f}, blue {q['blue']:.2f}", flush=True)
    return stack(items, os.path.join(PEEK, "compare-photo-a.png"))


def compare_b(lams: list[float]) -> str:
    im, w = photo_strip("b", turned=False)
    st = ph.straight("b")
    r = ph.read_b(st.rgb, st.width)
    items = [(f"写真（レシピ本 p.23 の b、左が地）　1 段 ÷ 幅 {r['over_width']:.2f}、上から {said(r['bands'])}", im)]
    for lam in lams:
        p = silk_at(lam)
        deg, off, bs = roll_for_b(p, r["bands"])
        img = strip(p, "b", deg, light_below=False, long=1.15 * LONG)
        q = ph.read_b(*straightened(strip(p, "b", deg, False, READ_LONG)), hi=1.6)
        items.append((f"解き λ = {lam:g} D、台の {deg:.0f}° から　1 段 ÷ 幅 {lam * p.unit / (straightened(img)[1] * SILK_CELL):.2f}、上から {said(bs)}", fitted(img)))
        print(f"b {lam:g} D: nearest the photo from {deg:.0f} deg (another colour on {off:.2f} of the width): {said(bs)}; read as the photo: "
              f"{said(q['bands'])}, stitches' period / width {q['over_width']:.3f}; lambda / width {lam * p.unit / (straightened(img)[1] * SILK_CELL):.3f}", flush=True)
    return stack(items, os.path.join(PEEK, "compare-photo-b.png"))


def readings_picture(lam: float = 10.5) -> str:
    """The two readings' windows from face 3 in the textbook's colours (p.94): does one line of く shapes stand there?"""
    items = []
    old, rs.CELL = rs.CELL, TUBE_CELL
    try:
        for reading in ("inside", "outside"):
            r = tb.load_run(tb.rung_path(lam, reading))
            c = r.nodes / tb.tube_scale(lam)
            x = np.arange(c.shape[1]) * r.h / tb.tube_scale(lam)
            q = seen(np.concatenate([np.broadcast_to(x[None, :, None], c.shape[:2] + (1,)), c], axis=2), LOOKS["3面（南）から"])
            _, _, h, g = rs.relief(q, 1, 0.0, float(x.max()))
            h, g = h[:, ::-1], g[:, ::-1]
            none = g < 0
            rgb = np.array([COLOUR[mg.textbook_colour(y)] for y in range(mg.YARNS)])[np.maximum(g, 0)]
            rgb = np.where(none[..., None], GROUND, rgb * shade(h, none, TUBE_CELL)[..., None])
            im = Image.fromarray((255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8).transpose(1, 0, 2))
            items.append((f"{reading}、λ = {lam:g} D、3面（南）から、教科書の配色、左が地、2 段", im))
    finally:
        rs.CELL = old
    return stack(items, os.path.join(PEEK, f"readings-{lam:g}.png"))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("readings", "tubes", "silks", "compare"))
    ap.add_argument("--pictures", type=float, nargs="?", const=-1.0, default=0.0)
    ap.add_argument("--a", default="", help="compare: the rungs beside photo a, e.g. 2.5,2.25")
    ap.add_argument("--b", default="")
    a = ap.parse_args(argv)
    if a.what == "compare":
        for f, v in ((compare_a, a.a), (compare_b, a.b)):
            if v:
                print(f([float(q) for q in v.split(",")]))
    elif a.what == "readings":
        readings()
        if a.pictures:
            print(readings_picture())
    elif a.what == "tubes":
        tubes_table(a.pictures if a.pictures > 0 else 0.0)
    else:
        silks_table(bool(a.pictures))


if __name__ == "__main__":
    main(sys.argv[1:])
