"""Task 103: pictures of the solves in the photo's colours and light, read by the photo's own steps, and laid beside the photo.

    .build/task075/venv/bin/python Scripts/task103/picture.py solves [3]                  # every settled solve of stage two up to this lambda beside the photo's numbers; the lambdas that agree
    .build/task075/venv/bin/python Scripts/task103/picture.py beside W:WAY:LAM [...]       # beside.png: the photo and the solves named, equally wide
    .build/task075/venv/bin/python Scripts/task103/picture.py pulls LAM                    # pulls.png: stage one at one lambda, the tensions side by side
    .build/task075/venv/bin/python Scripts/task103/picture.py cuts W:WAY:LAM [...]         # cuts.png: eight cuts of a cycle each

All in .build/task103/peek/ (outside git: the photo is the book's). Task 094's slanting light, from the side the photo's comes from (from the left of the braid standing, so from above when it lies
with its start at the left).
"""
from __future__ import annotations

import importlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import silks as sk  # noqa: E402
import photo as ph  # noqa: E402

tu, nj, fa, fr, rb = sk.tu, sk.nj, sk.fa, sk.fr, sk.rb
PEEK = os.path.join(tu.BUILD, "peek")
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
PHOTO = {"桃": (0.95, 0.69, 0.82), "黄": (0.74, 0.60, 0.31), "水色": (0.53, 0.78, 0.84)}            # read off p.20's lit stitches by eye
COLOURS = np.array([PHOTO[c] for c in nj.COLOUR])
GROUND = np.array([0.55, 0.55, 0.53])
FINE = 3


def shade():
    """Task 094's light. Its modules look for earlier tasks' `tubes` and `photo` by those names, so this task's step aside while they load (as in Task 101)."""
    if "maru_report" not in sys.modules:
        here = os.path.dirname(os.path.abspath(__file__))
        mine = {nm: m for nm, m in sys.modules.items() if nm != "__main__" and os.path.dirname(os.path.abspath(getattr(m, "__file__", None) or "/")) == here}
        for nm in mine:
            del sys.modules[nm]
        path = list(sys.path)
        sys.path[:] = [os.path.join(fa._SCRIPTS, "task094")] + [q for q in path if os.path.abspath(q) != here]
        importlib.import_module("maru_report")
        sys.path[:] = path
        sys.modules.update(mine)
    return sys.modules["maru_report"].shade


class _Uneven(list):
    """`fast.relief` asks an array of lines of one length for the extent across; these are uneven (as in Task 097)."""

    def __getitem__(self, k):
        if isinstance(k, tuple) and k == (Ellipsis, 1):
            return np.concatenate([p[:, 1] for p in self])
        return super().__getitem__(k)


def upright(sh: fr.Shape, yarn_of: np.ndarray, wide: float, px: float, long: int, deg: float = 270.0) -> tuple[np.ndarray, np.ndarray]:
    """((long, X, 3) 0-255, where the braid is): the braid standing, its start below, seen from the south (270 deg) when the cord begins; `px` pixels are `wide` (silk thicknesses)."""
    cell = wide / (px * FINE)
    length = long * FINE * cell
    n = int(math.ceil(length / sh.L)) + 4
    a = math.radians(deg)
    q = []
    for f in range(sh.silks):
        p = sh.followed(f, n)
        q.append(np.stack([p[:, 0], math.sin(a) * p[:, 1] - math.cos(a) * p[:, 2], math.cos(a) * p[:, 1] + math.sin(a) * p[:, 2]], axis=1))
    x0 = 2 * sh.L
    _, _, h, g = fa.relief(_Uneven(q), 1, x0, x0 + length - 0.5 * cell, cell)
    pad = int(0.3 * wide / cell)
    h, g = (np.pad(v[:, ::-1], ((0, 0), (pad, pad)), constant_values=c) for v, c in ((h, -np.inf), (g, -1)))         # the second axis runs down the lying picture
    none = g < 0
    rgb = np.where(none[..., None], GROUND, COLOURS[np.asarray(yarn_of)[np.maximum(g, 0)]] * shade()(h, none, cell)[..., None])
    im = Image.fromarray((255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8)[::-1])                           # lying (start left, up up) -> standing: the start below, what was up at the left
    size = (im.width // FINE, im.height // FINE)
    on = Image.fromarray((255 * ~none[::-1]).astype(np.uint8)).resize(size, Image.Resampling.BOX)
    return np.asarray(im.resize(size, Image.Resampling.BOX)).astype(float), np.asarray(on) > 127


def read_solve(sh: fr.Shape, unit: float, yarn_of: np.ndarray, px: float = 100.0) -> tuple[ph.Read, rb.Ribbon]:
    """A picture five and a half half turns long, the braid `px` wide at its widest, read as the photo is; what it looks for is given from the solve's own numbers. Its
    edges are where its silks end: by the colours the side away from the light, darker than the photo's, would be cut off."""
    r = rb.measured(sh, unit, yarn_of)
    half, stitch = 0.5 * r.helix, sh.L / unit / r.wide                  # in widths
    img, on = upright(sh, yarn_of, r.wide * unit, px, int(5.5 * half * px))
    return ph.read(ph.outline(img, on), (0.75 * half, 1.3 * half), 1.5 * stitch), r


def _one(nm: str) -> tuple:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(tu.RUNS, nm + ".npz"))
    got, r = read_solve(sh, float(g["unit"]), g["yarn_of"])
    e = sk.pu.energy(sh, tu.tension(g["w"], g["yarn_of"]))
    return g["w"], g["way"], g["lam"], got, r, e


def solves(most: float) -> None:
    from concurrent.futures import ProcessPoolExecutor
    want = ph.read(ph.photo())
    book = {f"教科書 p.{page}": g[0] / g[2] for page in (88, 89) for g in [ph.girth(ph.textbook(page))]}
    print("| w | 敷き方 | λ / D | " + ph.HEADER + " | 解そのものの 幅 ÷ 厚さ・1 回転 ÷ 幅・1 回の回り・1 回転の回数・λ ÷ 幅 | 光のずれ（幅） |\n|" + "---|" * (ph.HEADER.count("|") + 6))
    print(f"| 写真 | | | {ph.row(want)} | | |")
    names = [nm for nm, _, g in sk.solves() if g["done"] == "settled" and g["lam"] <= most]
    with ProcessPoolExecutor(4) as pool:
        got = sorted(pool.map(_one, names), key=lambda t: (t[0], t[1], -t[2]))
    for w, way, lam, p, r, _ in got:
        print(f"| {w:g} | {dict(own='ねじる', least='ねじらない')[way]} | {lam:g} | {ph.row(p)} | {r.flat:.2f}・{r.helix:.2f}・{360 / r.cycles:+.1f}°・{abs(r.cycles):.2f}・{lam / r.wide:.3f} | {(abs(r.cycles) / 2 - p.raw) / (p.mended - p.raw) * ph.VIEW:.3f} |")
    print()
    for w, way in sorted({(t[0], t[1]) for t in got}):
        rows = sorted((t for t in got if t[:2] == (w, way)), key=lambda t: t[2])
        lam = np.array([t[2] for t in rows])
        for what, f, goal in (("1 回転 ÷ 最大の幅", lambda p: p.helix, None), *((f"1 回転 ÷ 最大の幅（{nm}）", lambda p: p.helix, v) for nm, v in book.items()),
                              ("目の間隔 ÷ 最大の幅", lambda p: p.helix / p.turn, None), ("1 目で回る角", lambda p: 360 / p.turn, None), ("最大 ÷ 最小", lambda p: p.flat, None)):
            seen, goal = np.array([f(t[3]) for t in rows]), f(want) if goal is None else goal
            at = [a + (goal - u) / (v - u) * (b - a) for a, b, u, v in zip(lam[:-1], lam[1:], seen[:-1], seen[1:]) if (u - goal) * (v - goal) <= 0 and u != v]
            print(f"w {w:g}・{dict(own='ねじる', least='ねじらない')[way]}・{what}: 写真 {goal:.3f}、解 {seen.min():.3f}〜{seen.max():.3f} → λ = " + ("、".join(f"{v:.2f} D" for v in at) if at else f"解けた範囲に無い（一番近いのは λ {lam[np.abs(seen - goal).argmin()]:g} D の {seen[np.abs(seen - goal).argmin()]:.3f}）"))


def lying(standing: tuple[np.ndarray, np.ndarray]) -> Image.Image:
    return Image.fromarray(np.clip(standing[0], 0, 255).astype(np.uint8)).rotate(-90, expand=True)


def sheet(rows: list[tuple[str, Image.Image]], name: str) -> None:
    f, pad = ImageFont.truetype(FONT, 20), 8
    out = Image.new("RGB", (max(im.width for _, im in rows) + 2 * pad, sum(im.height + 30 + pad for _, im in rows) + pad), "white")
    d, y = ImageDraw.Draw(out), pad
    for text, im in rows:
        d.text((pad, y), text, fill=(20, 20, 20), font=f)
        out.paste(im, (pad, y + 28))
        y += im.height + 30 + pad
    os.makedirs(PEEK, exist_ok=True)
    out.save(os.path.join(PEEK, name))
    print(os.path.join(PEEK, name))


def named(text: str) -> tuple[float, str, float]:
    w, way, lam = text.split(":")
    return float(w), way, float(lam)


def phase(sh: fr.Shape, yarn_of: np.ndarray, unit: float) -> float:
    """The side (deg) from which the picture begins as the photo does at its tassel end: a face seen flat on at the first widest place."""
    return math.degrees(rb.measured(sh, unit, yarn_of).angle + 2 * sh.psi) + 270.0


def beside(which: list[str]) -> None:
    u = ph.photo()
    want = ph.read(u)
    px, long = 200.0, 2000
    k = px / want.wide
    mid, half = u.rgb.shape[1] // 2, int(0.62 * want.wide)
    im = Image.fromarray(u.rgb[::-1, mid - half:mid + half + 1].clip(0, 255).astype(np.uint8))
    im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS).rotate(-90, expand=True)
    rows = [(f"写真（レシピ本 p.20）: 1 回転 ÷ 幅 {want.helix:.2f}、幅の最大 ÷ 最小 {want.flat:.2f}、1 目 {360 / want.turn:.1f}°", im.crop((0, 0, long, im.height)))]
    for text in which:
        w, way, lam = named(text)
        sh, g = fr.load(sk.path_of(w, way, lam))
        got, r = read_solve(sh, float(g["unit"]), g["yarn_of"])
        img = lying(upright(sh, g["yarn_of"], r.wide * float(g["unit"]), px, long, phase(sh, g["yarn_of"], float(g["unit"]))))
        cut = (img.height - int(1.24 * px)) // 2
        rows.append((f"解 w = {w:g}、λ {lam:g} D（{dict(own='ねじる', least='ねじらない')[way]}敷き方）: 1 回転 ÷ 幅 {got.helix:.2f}、最大 ÷ 最小 {got.flat:.2f}、1 回の回り {abs(360 / r.cycles):.1f}°", img.crop((0, cut, long, img.height - cut))))
    sheet(rows, "beside.png")


def pulls(lam: float) -> None:
    rows = []
    for w in tu.PULLS:
        if not os.path.exists(tu.path_of(w, lam)):
            continue
        sh, g = fr.load(tu.path_of(w, lam))
        r = rb.measured(sh, 1.0, g["yarn_of"])
        rows.append((f"管 16 本、λ {lam:g} D、w = {w:g}: 幅 ÷ 厚さ {r.flat:.2f}、横 ÷ ほかの長さ {rb.others(r):.2f}、黄が縁 {r.edge['横（黄）']:.0%}（{g['done']}）", lying(upright(sh, g["yarn_of"], 8.6, 160.0, 1800))))
    sheet(rows, "pulls.png")


def cuts(which: list[str]) -> None:
    size, n, f = 260, 8, ImageFont.truetype(FONT, 18)
    out = Image.new("RGB", (size * n, (size + 30) * len(which)), "white")
    d = ImageDraw.Draw(out)
    for i, text in enumerate(which):
        w, way, lam = named(text)
        sh, g = fr.load(tu.path_of(w, lam) if way == "tubes" else sk.path_of(w, way, lam))
        unit, yarn_of = float(g["unit"]), np.asarray(g["yarn_of"])
        r = rb.measured(sh, unit, yarn_of)
        lines = [rb.untwisted(sh.followed(k, 3), sh.psi, sh.L) for k in range(sh.silks)]
        d.text((8, (size + 30) * i + 4), f"w = {w:g}、λ {lam:g} D（{way}）: 1 回を 8 つに切った断面。帯の回りは戻してある", fill=(20, 20, 20), font=f)
        k = size / (r.wide * 1.1 * unit)
        c, s = math.cos(r.angle), math.sin(r.angle)
        for j in range(n):
            x = sh.L * (1 + j / n)
            for y, p in zip(yarn_of, lines):
                a, b = p[:-1], p[1:]
                for m in np.nonzero(np.minimum(a[:, 0], b[:, 0]) < x + 0.5)[0]:
                    t = np.linspace(0, 1, 6)[:, None]
                    for q in a[m] * (1 - t) + b[m] * t:
                        h = 0.25 - (q[0] - x) ** 2
                        if h <= 0:
                            continue
                        rad, u, v = k * math.sqrt(h), k * (c * q[1] + s * q[2]), k * (-s * q[1] + c * q[2])
                        cx, cy = size * (j + 0.5) + u, (size + 30) * i + 30 + size / 2 - v
                        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=tuple(int(255 * e) for e in COLOURS[y]))
    out.save(os.path.join(PEEK, "cuts.png"))
    print(os.path.join(PEEK, "cuts.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, more = sys.argv[1], sys.argv[2:]
    if what == "solves":
        solves(float(more[0]) if more else 3.0)
    elif what == "pulls":
        pulls(float(more[0]))
    else:
        dict(beside=beside, cuts=cuts)[what](more)
