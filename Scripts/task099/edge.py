"""Task 099: the small gaps along 平源氏組's upper edge: the solved shape's, or the drawing's?

    .build/task075/venv/bin/python Scripts/task099/edge.py [--pictures] [--cures] [--zoom=1.8] [--where]
    .build/task075/venv/bin/python Scripts/task099/edge.py card                     # the card's picture: no perspective (`BraidSilkPicture`)
    .build/task075/venv/bin/python Scripts/task099/edge.py shot PICTURE.png ...      # the same count in the app's own screenshots

The app's own drawing made again here (`BraidSilkMesh`: a tube of `sides` round every silk, its rings across the seam; `BraidSolidLayout`: how big and which way round;
`BraidSolidScene`: the camera), from the exported files alone, so that one thing at a time can be changed: the shape (Task 097's file, kept in .build/task099/before/,
and Task 099's) and the tube (the app's 8 sides, whose flats stand 0.924 of the silk's radius out, or 48, all but round). Counted is what is seen **through** the
braid: background that the background outside does not reach.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task097"))
import read as rd  # noqa: E402

BUILD = os.path.join(_HERE, "..", "..", ".build", "task099")
PEEK = os.path.join(BUILD, "peek")
VIEW = (788.0, 544.0)                   # points: the solid on an upright iPad (A16)
DISTANCE, FIELD = 4.4, math.pi / 3.0    # BraidSolidScene
RADIUS, FLAT_FROM = 0.48, 1.5           # BraidSolidLayout
FOLDERS = {"097": os.path.join(BUILD, "before"), "099": rd.EXPORT}


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def _across(d: np.ndarray, t: np.ndarray) -> np.ndarray:
    return _unit(d - (d @ t) * t)


def mesh(s: rd.Section, sides: int, out: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(vertices, triangles, each triangle's silk, each triangle is of a silk's first or last ring), section 0, D: `BraidSilkMesh.init`.
    `out`: how far out the corners stand, in the silk's radius (the app: 1)."""
    before = np.argsort(s.next)
    run = []
    for f, p in enumerate(s.lines):
        line = np.concatenate([rd.placed(s.lines[before[f]][-2:-1], s, -1), p, rd.placed(s.lines[s.next[f]][1:2], s, 1)])
        d = _unit(np.diff(line, axis=0))
        t = _unit(d[:-1] + d[1:])
        run.append((p, t, _across(np.array([0.0, p[0, 1], p[0, 2]]), t[0])))
    vs, ts, who, end, n = [], [], [], [], 0
    for f, (p, t, start) in enumerate(run):
        carried = [start]
        for q in t[1:]:
            carried.append(_across(carried[-1], q))
        c, k = math.cos(s.turn), math.sin(s.turn)
        g = run[s.next[f]][2]
        goal = np.array([g[0], c * g[1] - k * g[2], k * g[1] + c * g[2]])
        last = carried[-1]
        left = math.remainder(math.atan2(np.cross(t[-1], last) @ goal, last @ goal), 2 * math.pi / sides)
        u = np.array(carried)
        at = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        a = (left * at / at[-1])[:, None]
        v = np.cross(t, u)
        u, v = np.cos(a) * u + np.sin(a) * v, np.cos(a) * v - np.sin(a) * u
        w = 2 * math.pi * np.arange(sides) / sides
        ring = p[:, None] + out * 0.5 * float(s.head["silkDiameter"]) * (np.cos(w)[None, :, None] * u[:, None] + np.sin(w)[None, :, None] * v[:, None])
        vs.append(ring.reshape(-1, 3))
        r, j = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
        a0, b0 = n + r * sides + j, n + r * sides + (j + 1) % sides
        tri = np.stack([np.stack([a0, b0, a0 + sides], -1), np.stack([b0, b0 + sides, a0 + sides], -1)], axis=2).reshape(-1, 3)
        ts.append(tri)
        who.append(np.full(len(tri), f))
        end.append(np.repeat((r == 0) | (r == len(p) - 2), 2, axis=-1).reshape(-1))
        n += ring.shape[0] * sides
    return np.concatenate(vs), np.concatenate(ts), np.concatenate(who), np.concatenate(end)


def draw(s: rd.Section, sides: int, scale: int, out: float = 1.0, zoom: float = 1.0) -> dict:
    """What every pixel shows (-1: nothing; else section * silks + silk) as the app's camera has it, `scale` pixels a point; how near it is. `zoom`: pinched as much."""
    v, t, who, _ = mesh(s, sides, out)
    o = s.head["outline"]
    unit = zoom * RADIUS / (math.sqrt(o["widest"] * o["narrowest"]) / 2.0)
    front = math.pi / 2.0 - (o["narrowestAngle"] if o["widest"] >= FLAT_FROM * o["narrowest"] else o["widestAngle"])
    w, h = int(VIEW[0] * scale), int(VIEW[1] * scale)
    focal = 0.5 * h / math.tan(FIELD / 2.0)
    each = math.ceil(DISTANCE * math.tan(FIELD / 2.0) * VIEW[0] / VIEW[1] / unit / s.length) + 1
    owner, depth = np.full((h, w), -1, dtype=np.int64), np.full((h, w), -np.inf)
    for k in range(-each, each):
        p = rd.placed(v, s, k)
        c, n = math.cos(front), math.sin(front)
        q = unit * np.stack([p[:, 0], c * p[:, 1] - n * p[:, 2], n * p[:, 1] + c * p[:, 2]], axis=1)
        z = DISTANCE - q[:, 2]
        xy = np.stack([0.5 * w + focal * q[:, 0] / z, 0.5 * h - focal * q[:, 1] / z], axis=1)
        _fill(xy, 1.0 / z, t, (k + each) * len(s.lines) + who, owner, depth)
    return dict(owner=owner, unit=unit, focal=focal, each=each, front=front, w=w, h=h)


def _fill(xy: np.ndarray, near: np.ndarray, t: np.ndarray, name: np.ndarray, owner: np.ndarray, depth: np.ndarray) -> None:
    """Triangles into the picture, the nearest kept (1 / z is straight across the picture); both faces, so a tube is never seen into."""
    h, w = owner.shape
    a, b, c = xy[t[:, 0]], xy[t[:, 1]], xy[t[:, 2]]
    lo = np.maximum(np.ceil(np.minimum(np.minimum(a, b), c) - 0.5).astype(int), 0)
    hi = np.minimum(np.floor(np.maximum(np.maximum(a, b), c) - 0.5).astype(int), [w - 1, h - 1])
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    on = np.nonzero((lo <= hi).all(axis=1) & (np.abs(area) > 1e-12))[0]
    size = hi[on] - lo[on] + 1
    cells = size[:, 0] * size[:, 1]
    for part in np.array_split(np.arange(len(on)), max(1, int(cells.sum() // 4_000_000) + 1)):
        if not len(part):
            continue
        i = np.repeat(on[part], cells[part])
        j = np.arange(len(i)) - np.repeat(np.cumsum(cells[part]) - cells[part], cells[part])
        wide = np.repeat(size[part, 0], cells[part])
        x, y = lo[i, 0] + j % wide, lo[i, 1] + j // wide
        px, py = x + 0.5, y + 0.5
        u = ((b[i, 0] - px) * (c[i, 1] - py) - (b[i, 1] - py) * (c[i, 0] - px)) / area[i]
        v = ((c[i, 0] - px) * (a[i, 1] - py) - (c[i, 1] - py) * (a[i, 0] - px)) / area[i]
        r = 1.0 - u - v
        ok = (u >= 0) & (v >= 0) & (r >= 0)
        i, x, y, u, v, r = i[ok], x[ok], y[ok], u[ok], v[ok], r[ok]
        z = u * near[t[i, 0]] + v * near[t[i, 1]] + r * near[t[i, 2]]
        at = np.lexsort((z, y * w + x))
        cell = (y * w + x)[at]
        last = np.concatenate([cell[1:] != cell[:-1], [True]])
        at, cell = at[last], cell[last]
        better = z[at] > depth.reshape(-1)[cell]
        depth.reshape(-1)[cell[better]] = z[at][better]
        owner.reshape(-1)[cell[better]] = name[i[at][better]]


def holes(d: dict, scale: int) -> list[dict]:
    """Every patch of background that the background outside does not reach: its size (square points), where (points from the middle; upper is +)."""
    none = d["owner"] < 0
    lab, n = ndimage.label(none)
    outside = set(np.unique(np.concatenate([lab[0], lab[-1]])).tolist()) - {0}
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if k in outside or sl is None:
            continue
        on = lab[sl] == k
        yy, xx = np.nonzero(on)
        y, x = yy + sl[0].start, xx + sl[1].start
        if x.min() == 0 or x.max() == d["w"] - 1:
            continue                                                        # cut by the side of the view
        ring = ndimage.binary_dilation(np.pad(on, 1))
        yy, xx = np.nonzero(ring)
        yy, xx = np.clip(yy + sl[0].start - 1, 0, d["h"] - 1), np.clip(xx + sl[1].start - 1, 0, d["w"] - 1)
        by = d["owner"][yy, xx]
        out.append(dict(size=len(y) / scale ** 2, x=(x.mean() - d["w"] / 2) / scale, y=-(y.mean() - d["h"] / 2) / scale, wide=(np.ptp(x) + 1) / scale, high=(np.ptp(y) + 1) / scale, by=np.unique(by[by >= 0])))
    return out


def seam_away(s: rd.Section, d: dict, h: dict, scale: int) -> float:
    """How far (points) the gap is from the nearest place where two of the silks round it are joined to the next section's."""
    best = math.inf
    for o in h["by"]:
        k, f = divmod(int(o), len(s.lines))
        p = rd.placed(s.lines[f][[0, -1]], s, k - d["each"])
        c, n = math.cos(d["front"]), math.sin(d["front"])
        q = d["unit"] * np.stack([p[:, 0], c * p[:, 1] - n * p[:, 2], n * p[:, 1] + c * p[:, 2]], axis=1)
        z = DISTANCE - q[:, 2]
        best = min(best, float(np.hypot(d["focal"] * q[:, 0] / z / scale - h["x"], d["focal"] * q[:, 1] / z / scale - h["y"]).min()))
    return best


def main() -> None:
    zoom = next((float(v[7:]) for v in sys.argv if v.startswith("--zoom=")), 1.0)
    scale = 8 if zoom == 1.0 else 5
    print(f"見る向きはアプリの初めの向き、縦の iPad の枠（{VIEW[0]:g}×{VIEW[1]:g} pt）、{zoom:g} 倍、1 pt を {scale} 画素で。透けた所 = 紐の中にあって背景が見える所\n")
    print("| 形 | 管の断面 | 透けた所の数 | うち上の縁 | 面積の合計（pt²） | 一番大きい所（pt²、幅×高さ pt） | 上の縁の糸の番号 | 区間の継ぎ目からの距離 最小 / 中央値（pt） |\n|" + "---|" * 8)
    flats = 1.0 / math.cos(math.pi / 8.0)                                    # corners so far out that an 8-sided tube's flats stand at the silk's radius
    kinds = [(8, 1.0), (48, 1.0)] + ([(12, 1.0), (16, 1.0), (8, flats)] if "--cures" in sys.argv else [])
    for what, folder in FOLDERS.items():
        s = rd.load("hira-genji-16", folder)
        for sides, out in kinds:
            d = draw(s, sides, scale, out, zoom)
            hs = holes(d, scale)
            top = float(s.head["outline"]["widest"]) / 2 * d["unit"] * d["focal"] / scale / DISTANCE
            edge = [h for h in hs if h["y"] > 0.6 * top]
            big = max(hs, key=lambda h: h["size"], default=None)
            far = [seam_away(s, d, h, scale) for h in edge]
            yarns = sorted({int(s.yarn[int(o) % len(s.lines)]) for h in edge for o in h["by"]})
            print(f"| {what} | {sides} 角{'' if out == 1.0 else f'・角を {out:.3f} 倍外へ'} | {len(hs)} | {len(edge)} | {sum(h['size'] for h in hs):.2f} | " + (f"{big['size']:.2f}、{big['wide']:.1f}×{big['high']:.1f}" if big else "—")
                  + f" | {' '.join(map(str, yarns)) or '—'} | " + (f"{min(far):.1f} / {np.median(far):.1f}" if far else "—") + " |", flush=True)
            if "--where" in sys.argv:
                for h in sorted(hs, key=lambda h: -h["size"])[:12]:
                    print(f"    {h['size']:.2f} pt²、真ん中から右へ {h['x']:+.1f}・上へ {h['y']:+.1f} pt、糸 " + " ".join(str(v) for v in sorted({int(s.yarn[int(o) % len(s.lines)]) for o in h["by"]})))
            if "--pictures" in sys.argv and out == 1.0:
                os.makedirs(PEEK, exist_ok=True)
                own = d["owner"]
                tone = np.array([[0.86, 0.80, 0.74], [0.78, 0.71, 0.64], [0.70, 0.62, 0.55]])[(own % len(s.lines)) % 3]
                im = np.where((own < 0)[..., None], np.array([1.0, 0.0, 0.6]), tone)
                y0 = int(d["h"] / 2 - 1.1 * top * scale)
                Image.fromarray((255 * im).astype(np.uint8)).crop((0, y0, d["w"], int(d["h"] / 2 - 0.45 * top * scale))).save(os.path.join(PEEK, f"edge-{what}-{sides}.png"))


def card_holes(s: rd.Section, sides: int, out: float, width: int, height: int, roll: float = 0.0) -> tuple[int, float]:
    """(samples of the card's picture seen through, as `BraidSilkMeshTests` counts them: none of the braid between a column's top and bottom; how many samples a D)."""
    o = s.head["outline"]
    a = 0.84 * height / o["widest"]
    v, t, who, _ = mesh(s, sides, out)
    front = math.pi / 2.0 - (o["narrowestAngle"] if o["widest"] >= FLAT_FROM * o["narrowest"] else o["widestAngle"]) + roll
    c, n = math.cos(front), math.sin(front)
    owner, depth = np.full((height, width), -1, dtype=np.int64), np.full((height, width), -np.inf)
    each = math.ceil(width / 2 / a / s.length) + 1
    for k in range(-each, each):
        p = rd.placed(v, s, k)
        xy = np.stack([width / 2 + p[:, 0] * a, height / 2 - (c * p[:, 1] - n * p[:, 2]) * a], axis=1)
        _fill(xy, n * p[:, 1] + c * p[:, 2], t, who, owner, depth)
    on = owner >= 0
    first, last = on.argmax(axis=0), height - 1 - on[::-1].argmax(axis=0)
    return int((last - first + 1 - on.sum(axis=0)).sum()), a


def card() -> None:
    flats = 1.0 / math.cos(math.pi / 8.0)
    print("| 形 | 管の断面 | 試験と同じ絵（480×160 点）で透けた点 | 細かい絵で透けた面積、1 区間あたり（d_f²） | 向きを ±10° 回したときの同じ面積（−10, −5, −2, +2, +5, +10°） |\n|---|---|---|---|---|")
    for what, folder in FOLDERS.items():
        s = rd.load("hira-genji-16", folder)
        thick = float(s.head["silkDiameter"])
        for sides, out in ((8, 1.0), (16, 1.0), (48, 1.0), (8, flats)):
            coarse, _ = card_holes(s, sides, out, 480, 160)

            def area(roll: float) -> float:
                wide = round(2 * s.length * 0.84 * 1200 / s.head["outline"]["widest"])            # two sections
                n, a = card_holes(s, sides, out, wide, 1200, math.radians(roll))
                return n / a ** 2 / thick ** 2 / 2
            print(f"| {what} | {sides} 角{'' if out == 1.0 else f'・角を {out:.3f} 倍外へ'} | {coarse} | {area(0.0):.4f} | " + "、".join(f"{area(r):.3f}" for r in (-10, -5, -2, 2, 5, 10)) + " |", flush=True)


def shot(paths: list[str]) -> None:
    """The gaps in screenshots of the app's solid (the light look, two pixels a point): the card's own ground seen inside the braid."""
    print("| 絵 | 透けた所（背景と同じ色の画素の固まり）の数 | うち上の縁 | 面積の合計（pt²） |\n|---|---|---|---|")
    for path in paths:
        px = np.asarray(Image.open(path).convert("RGB")).astype(int)
        ground = px[300, px.shape[1] // 2]
        same = np.abs(px - ground).max(axis=2) <= 6
        card = np.nonzero(same[:, px.shape[1] // 2])[0]                                          # the page round the card is another white
        rows = np.nonzero((~same[:, 60:-60]).mean(axis=1) > 0.9)[0]
        rows = rows[(rows > card[0]) & (rows < card[card < px.shape[0] * 0.53][-1])]
        rows = max(np.split(rows, np.nonzero(np.diff(rows) > 1)[0] + 1), key=len)                # the braid: the longest stretch of rows all but full of it
        y0, y1 = rows[0] - 40, rows[-1] + 40
        part = same[y0:y1, 40:-40]
        lab, n = ndimage.label(part)
        outside = set(np.unique(np.concatenate([lab[0], lab[-1]])).tolist()) - {0}
        # the outline itself is a line of pixels brighter than the ground, with ground-like ones among them: not seen through the braid
        rim = ndimage.binary_dilation(np.isin(lab, list(outside)), iterations=4)
        at = [(np.nonzero(lab == k)) for k in range(1, n + 1) if k not in outside]
        at = [(y, x) for y, x in at if x.min() > 0 and x.max() < part.shape[1] - 1 and not rim[y, x].any()]
        upper = [y for y, _ in at if y.mean() + y0 < rows[0] + 0.2 * len(rows)]
        print(f"| {os.path.basename(path)} | {len(at)} | {len(upper)} | {sum(len(y) for y, _ in at) / 4:.2f} |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["shot"]:
        shot(sys.argv[2:])
    elif sys.argv[1:2] == ["card"]:
        card()
    else:
        main()
