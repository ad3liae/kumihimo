"""Task 136: pictures of the solves in the tube, .build/task136/peek/ (outside git).

    .build/task075/venv/bin/python Scripts/task136/look136.py cuts NAME ...          # cut square to the axis at four places of a dan (Task 135's)
    .build/task075/venv/bin/python Scripts/task136/look136.py round NAME [a|b|each]  # one solve seen from eight sides, 45 deg apart
    .build/task075/venv/bin/python Scripts/task136/look136.py beside NAME ...        # the book's two photos over these, each from the side nearest the photo's colours (NAME@deg: from there)
    .build/task075/venv/bin/python Scripts/task136/look136.py app                    # the two photos over the app's 3D and card (`shoot136.sh`'s shots)
    .build/task075/venv/bin/python Scripts/task136/look136.py pair                   # 丸唐組 over 平唐組, the app's 3D in one colouring, each with the cuts of its file beside it
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import base136 as b6
import peek as pk
import read_photos as pc
import shapes as ss

one, fr, lk = b6.one, b6.fr, pk.lk
lk.PEEK = pc.r124.PEEK = os.path.join(b6.BUILD, "peek")
os.makedirs(lk.PEEK, exist_ok=True)


def cuts(names: list[str]) -> str:
    return ss.cuts([b6.path(nm) for nm in names], name=os.path.basename(names[0]))


def _side(job: tuple) -> tuple[str, np.ndarray]:
    np.seterr(all="ignore")
    nm, c, deg = job
    sh, g = b6.load(nm)
    return f"{nm}、配色 {c}、{deg:.0f}° から（右が天）", pc.picture(sh, g, c, deg, 34.0).rgb


def round_(name: str, c: str = "a") -> str:
    with ProcessPoolExecutor(3) as pool:
        strips = list(pool.map(_side, [(name, c, float(d)) for d in range(0, 360, 45)]))
    return pc.r124.stacked(strips, f"round-{os.path.basename(name)}-{c}.png", 9.0)


def _over(job: tuple) -> tuple[float, float]:
    """(how alike the photo's colours and the solve's are from this side; the side)."""
    np.seterr(all="ignore")
    nm, w, deg = job
    s, st = pc.SHOTS[w], pc.photo(w)
    sh, g = b6.load(nm)
    m = pc.picture(sh, g, s.colouring, deg, 45.0)
    own, dan = pc.dan_of(m, s)[0], pc.dan_of(st, s)[0]
    q = st if pc.TASSEL_AT_TOP[w] else pc.turned(st)
    return pc.r124.laid_over(q, dan, m, own, pc.hd.colours_back("maru", s.colouring)), deg


def nearest(name: str, step: int = 45) -> dict[str, tuple[float, float]]:
    jobs = [(name, w, float(d)) for w in pc.SHOTS for d in range(0, 360, step)]
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(_over, jobs))
    out = {}
    for w in pc.SHOTS:
        mine = sorted((g for g, j in zip(got, jobs) if j[1] == w), reverse=True)
        out[w] = mine[0]
        print(f"{name} 写真 {w}: 色の重なり いちばん {mine[0][0]:+.3f}（{mine[0][1]:.0f}° から）、45° おきの8向きの半分は {np.median([m[0] for m in mine]):+.3f} 以上、いちばん低い {mine[-1][0]:+.3f}", flush=True)
    return out


def beside(names: list[str]) -> str:
    strips = []
    at = {nm: ({w: (np.nan, float(nm.partition("@")[2])) for w in pc.SHOTS} if "@" in nm else nearest(nm)) for nm in names}
    for w, s in pc.SHOTS.items():
        strips.append(pc.way_up(w))
        for nm in names:
            sh, g = b6.load(nm.partition("@")[0])
            deg = at[nm][w][1]
            strips.append((f"{nm.partition('@')[0]}（1段 {float(g['lam']):g} D）、{deg:.0f}° から、右が天", pc.picture(sh, g, s.colouring, deg).rgb))
    return pc.r124.stacked(strips, f"beside-{os.path.basename(names[0].partition('@')[0])}.png", 9.0)


def app() -> str:
    lk.APP = os.path.join(b6.BUILD, "shots")
    strips = []
    for w, s in pc.SHOTS.items():
        strips.append(pc.way_up(w))
        a = lk.app_strip(f"{w}.png", 0.94)
        strips.append((f"アプリの 3D（右が天）　1段 ÷ 幅 {pc.dan_of(a, s)[0]:.3f}", a.rgb))
    strips.append(("アプリのカード（見本配色）", lk.app_strip("card.png", 0.94).rgb))
    return pc.r124.stacked(strips, "app-beside.png", 7.0)


def _cut(rd, name: str, folder: str, px: int, at: float) -> Image.Image:
    """The file's section cut square to its axis `at` of its length along, the card's side up, in the file's own colours."""
    s = rd.load(name, folder)
    thick, turn = float(s.head["silkDiameter"]), np.pi / 2 - float(s.head["front"])
    of = {int(k): s.head["checkColouring"]["colours"][v] for k, v in s.head["checkColouring"]["yarns"].items()}
    im = Image.new("RGB", (px, px), (158, 158, 153))
    d, scale = ImageDraw.Draw(im), px / 7.4
    for p, yarn in zip(s.lines, s.yarn):
        q = np.asarray(p, float)
        k = np.linspace(0, len(q) - 1, 16 * len(q))
        q = np.stack([np.interp(k, np.arange(len(q)), q[:, c]) for c in range(3)], axis=1)
        for m in (-1, 0, 1, 2):
            x = q[:, 0] + (m - at) * s.length
            for (_, y, z), dx in zip(q[np.abs(x) < thick / 2], x[np.abs(x) < thick / 2]):
                across, up = -(y * np.cos(turn) - z * np.sin(turn)), y * np.sin(turn) + z * np.cos(turn)
                r = np.sqrt(max(thick ** 2 / 4 - dx ** 2, 0.0)) * scale
                cx, cy = px / 2 + across * scale, px / 2 - up * scale
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(int(255 * v) for v in of[int(yarn)]))
    return im


def pair() -> str:
    """The two of p.21, one over the other: as the app draws them, at one scale (D for D), and what they are inside. The cut is seen from the ground end, the side the 3D shows up."""
    lk.APP = os.path.join(b6.BUILD, "shots")
    rd = b6.base.by_path("read097", "task097", "read.py")
    font, rows = ImageFont.truetype(lk.d97.FONT, 26), []
    for shot, name, task, title in (("b.png", "marukara-16", "task136", "丸唐組（丸く押さえて解いた形）"), ("flat-b.png", "hirakara-16", "task135", "平唐組")):
        folder = os.path.join(b6.fa._SCRIPTS, task, "export")
        wide = lk.app_strip(shot, 0.94)
        s = rd.load(name, folder)
        lines = np.concatenate([np.asarray(p, float) for p in s.lines])
        front = float(s.head["front"])
        across = float(np.ptp(lines[:, 1] * np.sin(front) - lines[:, 2] * np.cos(front))) + float(s.head["silkDiameter"])
        px = 60.0                                                                      # a D
        k = across * px / wide.width
        im = Image.fromarray(np.clip(wide.rgb, 0, 255).astype(np.uint8))
        im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS)
        im = im.crop((0, 0, min(im.width, 1500), im.height))
        cuts = [_cut(rd, name, folder, 440, at) for at in (0.0, 0.5)]
        row = Image.new("RGB", (1500 + 2 * 450, 40 + 440), "white")
        ImageDraw.Draw(row).text((8, 4), f"{title}　幅 {across:.2f} D　切り口は 0 と 1/2 段（3D に見える側が上）", fill=(0, 0, 0), font=font)
        row.paste(im, (0, 40 + (440 - im.height) // 2))
        for j, c in enumerate(cuts):
            row.paste(c, (1510 + 450 * j, 40))
        rows.append(row)
    out = Image.new("RGB", (rows[0].width, sum(r.height for r in rows) + 10), "white")
    out.paste(rows[0], (0, 0))
    out.paste(rows[1], (0, rows[0].height + 10))
    path = os.path.join(lk.PEEK, "pair.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "cuts":
        print(cuts(rest))
    elif what == "round":
        print(round_(*rest))
    elif what in ("app", "pair"):
        print(dict(app=app, pair=pair)[what]())
    else:
        print(beside(rest))
