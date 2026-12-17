"""Task 114: pictures of the solves in the photos' colours and light, read by the photos' own steps (`photo.py`), and laid beside the photos; the cross-sections.

    .build/task075/venv/bin/python Scripts/task114/picture.py solves [tubes|silks] [LO HI]   # every settled solve (LO .. HI D) read as p.106 is, from 4 sides; the lambdas that agree
    .build/task075/venv/bin/python Scripts/task114/picture.py read NAME [...]         # the solves named, read so
    .build/task075/venv/bin/python Scripts/task114/picture.py beside NAME [...]       # beside.png: the photos and the solves named, equally wide
    .build/task075/venv/bin/python Scripts/task114/picture.py cuts NAME [...]         # cuts.png: six cuts of a dan each, the threads' kinds coloured, the outline and its corners

All in .build/task114/peek/ (outside git: the photos are the book's). Task 094's slanting light (Task 103's `upright`); every braid lies with its start (地) at the left.
"""
from __future__ import annotations

import importlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo as ph  # noqa: E402
import cut as ct  # noqa: E402

one = ph.one
hd, fr, fa = one.hd, one.fr, one.fa
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
GROUND = np.array([0.98, 0.98, 0.97])
FINE = 3
# read off p.106's photo (`photo.py`: the palest 15% and the darkest 40% of the middle band, their medians), lit
P106 = {"薄桃": np.array([212.0, 168.0, 158.0]) / 255, "臙脂": np.array([174.0, 67.0, 85.0]) / 255}
SIDES = (0.0, 90.0, 180.0, 270.0)


# p.107's two, by the book's colourings (the left: every group of three 薄桃・藤・臙脂 clockwise, the pairs salmon; the right: the threes 山吹, of every pair the first
# 黄緑 and the second 青); the colours the photos' own (`photo.py`'s stretches, their pixels in five and four clusters)
P107L = {"薄桃": (221, 173, 170), "藤": (190, 120, 135), "臙脂": (130, 55, 65), "サーモン": (237, 207, 200)}
P107R = {"山吹": (240, 175, 55), "黄緑": (170, 190, 90), "青": (40, 130, 170)}


def colours_p106() -> np.ndarray:
    return np.array([P106[c] for c in hd.COLOURS])


def colours_p107(side: str) -> np.ndarray:
    """(yarns, 3) 0..1 by the yarn's number (0 is 糸1)."""
    out = []
    for y in range(hd.YARNS):
        if hd.kind(y) == "3":
            k = [t for t in range(hd.YARNS) if hd.kind(t) == "3"].index(y) % 3
            name = ("薄桃", "藤", "臙脂")[k] if side == "L" else "山吹"
        else:
            k = [t for t in range(hd.YARNS) if hd.kind(t) == "2"].index(y) % 2
            name = "サーモン" if side == "L" else ("黄緑", "青")[k]
        out.append(np.array((P107L if side == "L" else P107R)[name]) / 255.0)
    return np.array(out)


def shade():
    """Task 094's light. Its modules look for earlier tasks' `tubes` and `photo` by those names (and refuse to load after Task 092's `tubes`, which Task 103's is taken
    for), so every module of the repository's scripts steps aside while they load (Task 101 and 103 moved only their own)."""
    if "maru_report" not in sys.modules:
        scripts = os.path.abspath(fa._SCRIPTS)
        mine = {nm: m for nm, m in sys.modules.items() if nm != "__main__" and os.path.abspath(getattr(m, "__file__", None) or "/").startswith(scripts + os.sep)}
        for nm in mine:
            del sys.modules[nm]
        path = list(sys.path)
        here = os.path.dirname(os.path.abspath(__file__))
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


def lying(sh: fr.Shape, yarn_of: np.ndarray, colours: np.ndarray, wide: float, px: float, long: int, deg: float = 270.0) -> tuple[np.ndarray, np.ndarray]:
    """((rows, long, 3) 0-255, where the braid is): the braid lying, its start (地) at the left, seen from `deg` (270: the south) where it begins; `px` pixels are `wide`
    (silk thicknesses). Task 103's `upright`, laid down."""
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
    h, g = (np.pad(v[:, ::-1], ((0, 0), (pad, pad)), constant_values=c) for v, c in ((h, -np.inf), (g, -1)))
    none = g < 0
    rgb = np.where(none[..., None], GROUND, colours[np.asarray(yarn_of)[np.maximum(g, 0)]] * shade()(h, none, cell)[..., None])
    im = Image.fromarray((255.0 * np.clip(rgb, 0.0, 1.0)).astype(np.uint8)[::-1])                           # (as Task 103) standing, the start below
    size = (im.width // FINE, im.height // FINE)
    on = Image.fromarray((255 * ~none[::-1]).astype(np.uint8)).resize(size, Image.Resampling.BOX)
    im = im.resize(size, Image.Resampling.BOX).rotate(-90, expand=True)                                    # lying: the start at the left
    on = on.rotate(-90, expand=True)
    return np.asarray(im).astype(float), np.asarray(on) > 127


def read_solve(sh: fr.Shape, g: dict, deg: float, m: ct.Measures, px: float = 147.0, widths: float = 16.0) -> ph.Read:
    """Read as p.106 is; the stripes looked for near the solve's own (a third of its triangle's whole turn, 0.6 to 1.6 times), as Task 103 looked for its half turn."""
    unit = float(g["unit"])
    w = m.width[1] * unit
    img, on = lying(sh, g["yarn_of"], colours_p106(), w, px, int(widths * px), deg)
    own = m.lead / m.width[1] / 3.0
    return ph.read(ph.outline(img, on), "pale", 3, 0.6 * own, 1.6 * own)


def _one(nm: str) -> tuple:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    m = ct.of(sh, g, cuts=32).measures()
    return nm, float(g["lam"]), one.ratio(sh), m, [read_solve(sh, g, d, m) for d in SIDES]


def solves(kind: str = "silks", lo: float = 0.0, hi: float = math.inf) -> None:
    """Every lambda's shortest settled solve within lo .. hi D."""
    want = ph.read(ph.shot("p106"), "pale", 3)
    if kind == "tubes":
        names = [one.best(float(g["lam"]))[0] for g in {float(g["lam"]): g for _, _, g in one.solves() if str(g["done"]) == "settled" and str(g["turn"]) == "free"}.values()]
    else:
        import two
        best = {}
        for nm, sh, g in two.settled(even=False):
            lam = float(g["lam"])
            if lam not in best or one.ratio(sh) < best[lam][1]:
                best[lam] = (nm, one.ratio(sh))
        names = [v[0] for lam, v in best.items() if lo <= lam <= hi]
    if kind == "tubes":
        names = [nm for nm in names if lo <= float(fr.load(os.path.join(one.RUNS, nm + ".npz"))[1]["lam"]) <= hi]
    rows = table(names, want)
    lam = np.array([r[0] for r in rows])
    for k, (what, goal) in enumerate((("1 回転 ÷ 幅", want.turn), ("溝の傾き", want.lean), ("見かけの幅 最大 ÷ 最小", want.flat)), start=1):
        seen = np.array([r[k] for r in rows])
        at = [a + (goal - u) / (v - u) * (b - a) for a, b, u, v in zip(lam[:-1], lam[1:], seen[:-1], seen[1:]) if (u - goal) * (v - goal) <= 0 and u != v]
        print(f"{what}: 写真 {goal:.3f}、解 {seen.min():.3f}〜{seen.max():.3f} → λ = " + ("、".join(f"{v:.2f} D" for v in at) if at else
              f"解けた範囲に無い（一番近いのは λ {lam[np.abs(seen - goal).argmin()]:g} D の {seen[np.abs(seen - goal).argmin()]:.3f}）"))


def table(names: list[str], want: ph.Read) -> list[tuple]:
    """Every solve named read as the photo is: a row each; (lambda, turn / width, lean, flat) by lambda."""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        got = sorted(pool.map(_one, names), key=lambda t: (-t[1], t[2]))
    print("| λ / D | 解 | 解そのもの: 1 回転 ÷ 幅・溝の傾き・最大 ÷ 最小 | 写真と同じ読み（4 方向の平均、範囲）: 1 回転 ÷ 幅 | 溝の傾き | 見かけの幅 最大 ÷ 最小 |\n|---|---|---|---|---|---|")
    print(f"| 写真 p.106 | | | {want.turn:.2f} | {want.lean:+.1f}° | {want.flat:.3f} |")
    rows = []
    for nm, lam, ratio, m, rs in got:
        t, le, fl = (np.array([f(r) for r in rs]) for f in (lambda r: r.turn, lambda r: r.lean, lambda r: r.flat))
        rows.append((lam, t.mean(), le.mean(), fl.mean()))
        print(f"| {lam:g} | {nm}（Σℓ {ratio:.5f}、ψ {m.psi:+.2f}°） | {m.lead / m.width[1]:.2f}・{m.groove:+.1f}°・{m.width[2] / m.width[0]:.3f} | {t.mean():.2f}（{t.min():.2f}〜{t.max():.2f}） | "
              f"{le.mean():+.1f}°（{le.min():+.1f}〜{le.max():+.1f}） | {fl.mean():.3f}（{fl.min():.3f}〜{fl.max():.3f}） |", flush=True)
    rows.sort()
    return rows


def beside(names: list[str], px: int = 147, deg: float = 270.0) -> str:
    """beside.png: each photo's stretch (p.106's whole, p.107's left and right, each its first stretch) and below it each solve named, lying (地 at the left) at the
    photo's width (`px` the cord's mean width seen from the side, the photos scaled to it), in the photo's colours, Task 094's slanting light, seen from `deg`."""
    font = ImageFont.truetype(FONT, 22)
    rows = []
    for which, colours, note in (("p106", colours_p106(), "p.106 見出し（臙脂: 3 本の組、薄桃: 2 本の組）"),
                                 ("p107L1", colours_p107("L"), "p.107 左（3 本の組: 薄桃・藤・臙脂、2 本の組: サーモン）"),
                                 ("p107R1", colours_p107("R"), "p.107 右（3 本の組: 山吹、2 本の組: 黄緑と青）")):
        ly = ph.shot(which)
        im = ph.cutout(which)
        k = px / ly.wide
        im = im.resize((int(round(im.width * k)), int(round(im.height * k))), Image.Resampling.LANCZOS)
        tiles = [(f"写真 {note}", im)]
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            m = ct.of(sh, g, cuts=32).measures()
            img, _ = lying(sh, g["yarn_of"], colours, m.width[1] * float(g["unit"]), px, im.width, deg)
            tiles.append((f"解 {nm}（λ {float(g['lam']):g} D）", Image.fromarray(img.clip(0, 255).astype(np.uint8))))
        for text, t in tiles:
            row = Image.new("RGB", (t.width + 16, t.height + 34), (255, 255, 255))
            ImageDraw.Draw(row).text((8, 4), text, fill=(0, 0, 0), font=font)
            row.paste(t, (8, 32))
            rows.append(row)
        rows.append(Image.new("RGB", (10, 18), (255, 255, 255)))
    out = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), (255, 255, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    os.makedirs(one.PEEK, exist_ok=True)
    path = os.path.join(one.PEEK, "beside.png")
    out.save(path)
    return path


KINDS = {"3": np.array([150.0, 40.0, 70.0]), "2": np.array([235.0, 185.0, 180.0])}       # 3 本の組 臙脂、2 本の組 薄桃 (p.106's)


def section_cut(cord: ct.Cord, x0: float, half: float, cell: float) -> tuple[np.ndarray, np.ndarray]:
    """((n, n) the silk at every point of the cut at x0 (-1: none), its yarn): in the cord's own frame, north up, east right, seen from 天 down the axis; the
    capsules' union (every silk the balls of its thickness along its line, as `cut.Cord.cut`)."""
    from scipy.spatial import cKDTree
    on = np.abs(cord.p[:, 0] - x0) < 0.5
    q, f = cord.p[on], cord.silk[on]
    n = int(round(2 * half / cell))
    v = (np.arange(n) + 0.5) * cell - half
    yy, zz = np.meshgrid(v, v[::-1])                                    # columns east (y), rows north (z) going down the picture
    d, k = cKDTree(q).query(np.stack([np.full(yy.size, x0), yy.ravel(), zz.ravel()], axis=1))
    got = np.where(d < 0.5, f[k], -1).reshape(n, n)
    return got, cord.yarn_of[np.maximum(got, 0)]


def cuts(names: list[str], per: int = 6, px: int = 260) -> str:
    """cuts.png: for each solve named, `per` cuts through a dan (the cord's own frame: the even turn psi x / L taken back), the yarns coloured by kind, their
    borders dark; the mean outline (grey) and the corners (lines from the axis) of each cut."""
    font = ImageFont.truetype(FONT, 20)
    rows = []
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        cord = ct.of(sh, g, cuts=ct.CUTS)
        unit = float(g["unit"])
        m = cord.measures()
        half = 1.08 * float(cord.r.max())
        cell = 2 * half / px
        corners = cord.corners()
        tiles = []
        for j in range(per):
            x0 = (j + 0.5) / per * sh.L
            silk, yarn = section_cut(cord, x0, half, cell)
            kind = np.array([GROUPS_[y] for y in yarn.ravel()]).reshape(yarn.shape)
            rgb = np.where((silk < 0)[..., None], 255.0, np.where((kind == "3")[..., None], KINDS["3"], KINDS["2"]))
            edge = (yarn != np.roll(yarn, 1, 0)) | (yarn != np.roll(yarn, 1, 1))
            rgb[edge & (silk >= 0)] *= 0.45
            im = Image.fromarray(rgb.astype(np.uint8))
            dr = ImageDraw.Draw(im)
            c = px / 2
            to = lambda r, t: (c + r / cell * math.cos(t), c - r / cell * math.sin(t))   # noqa: E731
            dr.line([to(r, t) for r, t in zip(np.append(cord.mean, cord.mean[0]), np.append(ct.THETA, 2 * math.pi))], fill=(120, 120, 120), width=1)
            k = int(np.argmin(np.abs(cord.x - x0)))
            for i in range(3):
                t = corners[k] + 2 * math.pi / 3 * i
                dr.line([to(0.0, t), to(half * 0.98, t)], fill=(40, 40, 160), width=2)
            dr.text((6, 4), f"{(j + 0.5) / per:.2f} 段", fill=(0, 0, 0), font=font)
            tiles.append(im)
        row = Image.new("RGB", (per * (px + 8) + 8, px + 40), (255, 255, 255))
        ImageDraw.Draw(row).text((8, 4), f"{nm}  λ {float(g['lam']):g} D・3倍の波 {m.w3:.3f}・1 回転 ÷ 幅 {m.lead / m.width[1]:.2f}", fill=(0, 0, 0), font=font)
        for j, t in enumerate(tiles):
            row.paste(t, (8 + j * (px + 8), 36))
        rows.append(row)
    out = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows) + 60), (255, 255, 255))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    ImageDraw.Draw(out).text((8, y + 8), "臙脂: 3 本の組、薄桃: 2 本の組。灰の線: 1 段の平均の外形。青の線: その切り口の三角の角の向き。紐の自前の向き（ψ x / L を戻した）、天から見下ろす。",
                             fill=(0, 0, 0), font=ImageFont.truetype(FONT, 18))
    os.makedirs(one.PEEK, exist_ok=True)
    path = os.path.join(one.PEEK, "cuts.png")
    out.save(path)
    return path


GROUPS_ = ct.GROUPS


def named(text: str) -> str:
    """A solve's name, or `tubes@LAM` / `silks@LAM`: the shortest settled one of that lambda."""
    if "@" not in text:
        return text
    what, lam = text.split("@")
    if what == "tubes":
        return one.best(float(lam))[0]
    import two
    got = two.settled(float(lam)) or two.settled(float(lam), even=False)          # the nodes 0.5 d_f apart if there is one
    return min(got, key=lambda t: one.ratio(t[1]))[0]


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, more = sys.argv[1], sys.argv[2:]
    if what == "solves":
        solves(more[0] if more else "silks", *(float(v) for v in more[1:3]))
    elif what == "read":
        table([named(t) for t in more], ph.read(ph.shot("p106"), "pale", 3))
    elif what == "cuts":
        print(cuts([named(t) for t in more]))
    elif what == "beside":
        print(beside([named(t) for t in more]))
