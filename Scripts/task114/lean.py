"""Task 114: the solved triangle is lopsided - one corner stands farther out than the other two, the same corner at every lambda - and what that does to the cord seen
from the side: it comes back to the same look once a turn, not once a third of a turn.

    .build/task075/venv/bin/python Scripts/task114/lean.py hands             # the over and under of a dan, the book's numbers moved on by five (a third of a turn)
    .build/task075/venv/bin/python Scripts/task114/lean.py shape [NAME ...]  # the outlines: their one-, two-, three-fold waves, the three corners, how far off the axis, the pairs' depth
    .build/task075/venv/bin/python Scripts/task114/lean.py sides [NAME ...]  # the photo p.106 and the solves lying: how the middle line and the width swing, 1, 2, 3 and 6 times a turn
    .build/task075/venv/bin/python Scripts/task114/lean.py picture           # .build/task114/peek/repeat.png: the adopted solve and 十六金剛ねじり, a tick every dan (section) and every turn

NAME as `picture.py` takes it (`silks@1.3`, `tubes@1.9`, a solve's name). With none, `shape` reads every lambda's shortest settled silk solve (`cut.py silks`), the other
solves of 1.3 D and the 1.9 D tube; `sides` the adopted solve and the shortest of 2, 1.8, 1.6, 1.5 and 1.4 D.

- **Over and under is not the same a third of a turn round.** The labels' shift (`src`) and the windings of every two threads over the 18 dan the labels take to come home
  are (`out.py check` cannot tell the numbers moved on by five), but which thread passes over which in a dan is not: `hands` lists the pairs (mover, passed) that are
  not there once the numbers are moved on by five.
- **The corners** (`shape`): the mean outline's three in the cord's own frame (`cut.py`); each one's radius is the outline's farthest within 30 deg of it, cut by cut, its
  mean over the section. The one-fold wave |c1| / r0 and the mean outline's area centre's distance from the axis say how far the triangle is off the axis. **Who holds a
  corner**: at the section's start (the cuts before x = L / 8, where the groups are still as they began), the group of three whose middle (the mean of its threads') is
  nearest it. **The pairs' depth**: each pair's (by number at the section's start) threads' middles, their mean distance from the axis over the section.
- **Seen from the side** (`sides`): the cord's two edges as it lies (the photo's mask, or the render's: `picture.lying`, as `picture.py beside` draws it, from 270 deg),
  their slow bend taken off (a parabola), and the waves 1, 2, 3 and 6 times a turn fitted to the middle line (top + bottom) / 2 and to the width, over the mean width.
  The turn is read off the stripes as `photo.read` reads them (three periods). **An even triangle swings its middle line three times a turn and its width six times; a
  lopsided one swings its middle line once a turn too, and its width twice** (the width takes the outline's even waves, the middle line its odd ones). These are the
  outline over its width: for the photo they are not settled (its fuzz widens it).
"""
from __future__ import annotations

import importlib.util
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import hands as hd  # noqa: E402
import cut as ct  # noqa: E402
import photo as ph  # noqa: E402

_spec = importlib.util.spec_from_file_location("picture114", os.path.join(_HERE, "picture.py"))      # Task 103 has a `picture` too, sooner on the path
pc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pc)
one, fr = ph.one, hd.fr
ADOPTED = "silks_loose1.25_own_c5_lam1.3"
PX, LONG = 147.0, 2440
THREES3 = ((2, 3, 4), (7, 8, 9), (12, 13, 14))        # number - 1, as they begin
PAIRS2 = ((0, 1), (5, 6), (10, 11))


def name_of(group: tuple[int, ...]) -> str:
    return "・".join(hd.name(y) for y in group)


def hands() -> None:
    moves, _ = hd.work()
    over = {(m.yarn, q) for m in moves for q in m.passed}
    five = lambda y: (y + 5) % hd.YARNS  # noqa: E731
    print(f"1 段で上を通る組（動く糸, 越える糸）: {len(over)}。番号を 5 つ送っても在るもの: {sum((five(a), five(b)) in over for a, b in over)}")
    for a, b in sorted(over):
        if (five(a), five(b)) not in over:
            print(f"  {hd.name(a)} が {hd.name(b)} の上を通る。5 つ送った {hd.name(five(a))} は {hd.name(five(b))} の上を通らない")
    src = hd.permutation()
    print(f"名札のずらしは 5 つ送っても同じ: {all(five(int(src[y])) == int(src[five(y)]) for y in range(hd.YARNS))}")
    for m in moves:
        print(f"  [{m.hand}] 糸 {hd.name(m.yarn)}: 越える糸 {len(m.passed)}（" + "・".join(hd.name(q) for q in m.passed) + "）")


def defaults_shape() -> list[str]:
    import two
    best: dict[float, tuple[str, float]] = {}
    for nm, sh, g in two.settled(even=False):
        lam, r = float(g["lam"]), one.ratio(sh)
        if lam not in best or r < best[lam][1]:
            best[lam] = (nm, r)
    names = [best[lam][0] for lam in sorted(best, reverse=True)]
    names += [nm for nm, _, g in two.settled(even=False) if abs(float(g["lam"]) - 1.3) < 1e-9 and nm not in names]
    return names + ["tubes@1.9"]


def load(text: str) -> tuple[str, fr.Shape, dict]:
    nm = pc.named(text)
    sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
    return nm, sh, g


def shape(names: list[str]) -> None:
    print("| 解 | λ / D | Σℓ | 平均半径 | 1倍・2倍・3倍の波 | 3 つの角の半径（大きい順、D） | 一番外の角の向き・そこに居る 3 本の組 | 一番内の角に居る 3 本の組 | "
          "外形の中心と軸の離れ | 2 本の組の軸からの離れ（1・2、6・7、11・12） |\n|---|---|---|---|---|---|---|---|---|---|")
    for text in names:
        nm, sh, g = load(text)
        c = ct.of(sh, g)
        u = float(g["unit"])
        r = c.mean / u
        w = [float(abs(ct.wave(c.mean, k))) for k in (1, 2, 3)]
        corners = c.corners()
        third = 2.0 * math.pi / 3.0
        radius = np.zeros(3)
        for k in range(len(c.x)):
            for j in range(3):
                near = np.abs(np.angle(np.exp(1j * (ct.THETA - corners[k] - third * j)))) < math.radians(30.0)
                radius[j] += c.r[k][near].max() / u / len(c.x)
        big = int(radius.argmax())
        mid, got = c.middles()
        start = c.x < sh.L / 8.0
        where = []
        for grp in THREES3:
            z = []
            for k in np.nonzero(start)[0]:
                p = mid[k, list(grp)][got[k, list(grp)]]
                if len(p):
                    z.append(complex(*p.mean(axis=0)))
            where.append(float(np.angle(np.mean(z))))

        def holder(j: int) -> str:
            cos = [float(np.mean([math.cos(t - corners[k] - third * j) for k in np.nonzero(start)[0]])) for t in where]
            return f"{name_of(THREES3[int(np.argmax(cos))])}（cos {max(cos):+.2f}）"
        th = ct.THETA
        x, y = r * np.cos(th), r * np.sin(th)
        cross = x * np.roll(y, -1) - np.roll(x, -1) * y
        area = 0.5 * cross.sum()
        off = math.hypot(((x + np.roll(x, -1)) * cross).sum() / (6 * area), ((y + np.roll(y, -1)) * cross).sum() / (6 * area))
        deep = []
        for grp in PAIRS2:
            p = mid[:, list(grp)][got[:, list(grp)]]
            deep.append(float(np.hypot(p[:, 0], p[:, 1]).mean()))
        order = np.argsort(-radius)
        print(f"| {nm} | {sh.L / u:g} | {one.ratio(sh):.5f} | {r.mean():.2f} D | " + "・".join(f"{v:.3f}" for v in w) + " | "
              + "・".join(f"{radius[j]:.2f}" for j in order) + f"（一番外は残り 2 つの平均より {100 * (radius[big] / np.delete(radius, big).mean() - 1):.0f}% 外） | "
              f"{math.degrees(corners.mean() + third * big) % 360:.0f}°・{holder(big)} | {holder(int(radius.argmin()))} | {off:.2f} D | "
              + "・".join(f"{v:.2f}" for v in deep) + " D |", flush=True)


def edges(on: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs = np.arange(on.shape[1])
    have = on.any(axis=0)
    top = np.where(have, on.argmax(axis=0), np.nan).astype(float)
    bottom = np.where(have, on.shape[0] - on[::-1].argmax(axis=0), np.nan).astype(float)
    ok = np.isfinite(top)
    return xs[ok], top[ok], bottom[ok]


def swings(on: np.ndarray, turn_px: float, wide: float) -> dict[str, list[float]]:
    x, top, bottom = edges(on)
    out = {}
    for what, s in (("middle", (top + bottom) / 2.0), ("width", bottom - top)):
        s = s - np.polyval(np.polyfit(x, s, 2), x)
        amps = []
        for k in (1, 2, 3, 6):
            p = turn_px / k
            m = np.column_stack([np.cos(2 * math.pi * x / p), np.sin(2 * math.pi * x / p)])
            a, *_ = np.linalg.lstsq(m, s, rcond=None)
            amps.append(math.hypot(*a) / wide)
        out[what] = amps
    return out


def sides(names: list[str]) -> None:
    print("| 紐 | 1 回転 | 中心線のゆれ（1・2・3・6 回 / 1 回転） | 幅のゆれ（1・2・3・6 回 / 1 回転） |\n|---|---|---|---|")

    def row(title: str, turn_px: float, wide: float, s: dict) -> None:
        print(f"| {title} | {turn_px / wide:.2f} 幅 | " + "・".join(f"{v:.3f}" for v in s["middle"]) + " | " + "・".join(f"{v:.3f}" for v in s["width"]) + " |", flush=True)

    rgb = np.asarray(ph.cutout("p106")).astype(float)
    on = ph.mask(rgb)
    ly = ph.outline(rgb, on)
    r = ph.read(ly, "pale", 3)
    row("写真 p.106", r.turns * r.period, ly.wide, swings(on, r.turns * r.period, ly.wide))
    for text in names:
        nm, sh, g = load(text)
        m = ct.of(sh, g, cuts=32).measures()
        img, on = pc.lying(sh, g["yarn_of"], pc.colours_p106(), m.width[1] * float(g["unit"]), PX, LONG, 270.0)
        ly = ph.outline(img, on)
        rr = ph.read(ly, "pale", 3, 0.6 * m.lead / m.width[1] / 3, 1.6 * m.lead / m.width[1] / 3)
        row(f"{nm}（λ {sh.L / float(g['unit']):g} D）", rr.turns * rr.period, ly.wide, swings(on, rr.turns * rr.period, ly.wide))


def picture() -> str:
    sys.path.insert(1, os.path.join(one.fa._SCRIPTS, "task097"))
    import read as rd
    font = ImageFont.truetype(pc.FONT, 22)
    long = 1600

    def tile(title: str, sh: fr.Shape, yarn_of: np.ndarray, colours: np.ndarray, unit: float, dan: str, fold: int) -> Image.Image:
        m = ct.Cord(sh, unit, yarn_of).measures()
        wide = m.width[1]
        img, _ = pc.lying(sh, yarn_of, colours, wide * unit, PX, long, 270.0)
        im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
        out = Image.new("RGB", (im.width, im.height + 80), (255, 255, 255))
        out.paste(im, (0, 34))
        d = ImageDraw.Draw(out)
        per, lam, deg = PX / wide, sh.L / unit, math.degrees(sh.psi)
        pad, y0 = (im.width - long) / 2, 34 + im.height
        k = 0
        while pad + k * lam * per < im.width:
            x = pad + k * lam * per
            d.line([(x, y0 + 2), (x, y0 + 14)], fill=(60, 60, 60), width=1)
            k += 1
        turn = 360.0 / abs(deg) * lam
        k = 0
        while pad + k * turn / fold * per < im.width:
            x = pad + k * turn / fold * per
            whole = k % fold == 0
            d.line([(x, y0 + 2), (x, y0 + (30 if whole else 22))], fill=(200, 30, 30) if whole else (40, 90, 200), width=3 if whole else 2)
            k += 1
        part = {3: "1/3 回転（青）", 2: "半回転（青）"}[fold]
        d.text((8, 4), f"{title}: 1 {dan} {lam:.2f} D（細い目盛り）、{dan}ごとに {deg:+.1f}° 回る → 1 回転 {360 / abs(deg):.1f} {dan}（赤）、{part}", fill=(0, 0, 0), font=font)
        return out

    sh, g = fr.load(os.path.join(one.RUNS, ADOPTED + ".npz"))
    a = tile("ねじり三角組 λ 1.3 D", sh, np.asarray(g["yarn_of"]), pc.colours_p106(), float(g["unit"]), "段", 3)
    sec = rd.load("jyuroku-kongo-nejiri-16", os.path.join(one.fa._SCRIPTS, "task110", "export"))
    thick = float(sec.head["silkDiameter"])
    sh2 = fr.from_chains([p / thick for p in sec.lines], sec.next, sec.turn, sec.length / thick)
    names, cols = sec.head["checkColouring"]["yarns"], sec.head["checkColouring"]["colours"]
    colours = np.array([cols[names[str(n)]] for n in range(1, 17)])
    b = tile("十六金剛ねじり組（アプリの Z）", sh2, sec.yarn - 1, colours, 1.0 / thick, "区間", 2)
    out = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 10), (255, 255, 255))
    out.paste(a, (0, 0))
    out.paste(b, (0, a.height + 10))
    os.makedirs(one.PEEK, exist_ok=True)
    path = os.path.join(one.PEEK, "repeat.png")
    out.save(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else "hands"), sys.argv[2:]
    if what == "hands":
        hands()
    elif what == "shape":
        shape(rest or defaults_shape())
    elif what == "sides":
        sides(rest or [ADOPTED, "silks@2", "silks@1.8", "silks@1.6", "silks@1.5", "silks@1.4"])
    elif what == "picture":
        print(picture())
    else:
        raise SystemExit(__doc__)
