"""Task 127: the textbook's photos of 十二平唐組 read, and pictures of the solves read by the same code (Task 124's `period`, `tint`, `laid_over`, `stacked`).

    .build/task075/venv/bin/python Scripts/task127/read_photos.py photos        # the heading of p.72: width, a dan / width
    .build/task075/venv/bin/python Scripts/task127/read_photos.py solves [NAME ...]        # every settled silk solve of the ladder, drawn as the photo is, read the same way; the lambda asked for
    .build/task075/venv/bin/python Scripts/task127/read_photos.py colours NAME  # which thread has which colour, front or back, which end the tassel is at: every arrangement laid over the photo
    .build/task075/venv/bin/python Scripts/task127/read_photos.py vee NAME ...  # the shape of the 「く」 in the photo and in solves: which hand's thread is on top in figures 1 and 2
    .build/task075/venv/bin/python Scripts/task127/read_photos.py faces NAME    # each colour's share of the front and of the back, in the textbook's two colourings: do they swap
    .build/task075/venv/bin/python Scripts/task127/read_photos.py beside NAME ...      # the photo and those solves one above the other, .build/task127/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task127/read_photos.py app           # the photo and the app's card and 3D (.build/task127/shots/)

**The photo** (outside git; README): the textbook p.72's heading (600 dpi, about 135 px), plied yarn, all twelve alike, its tassel at the right.
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, gaussian_filter

import base
import peek as pk

sys.modules.setdefault("peek", pk)
r124 = base.by_path("photos124", "task124", "read_photos.py")
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
r124.ROWS, r124.PEEK = ROWS, PEEK
lk.APP = os.path.join(base.HOME, "shots")
Shot, period, stacked = r124.Shot, r124.period, r124.stacked
WAY = dict(own="ねじる", least="ねじらない")
SHOTS = {"textbook": Shot("教科書 p.72 の頭", "t-072.jpg", "textbook", (0, 742, 2470, 952), False, "figure", 3)}
GROUND = 255.0 * np.asarray(lk.d97.GROUND)


def photo(which: str = "textbook", colourful: float = 60.0) -> lk.Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)).astype(float)
    soft = gaussian_filter(im, (0.8, 2.0, 0.0))                          # white paper; the cord's own shadow on it is grey
    on = binary_fill_holes(binary_closing(soft.max(axis=-1) - soft.min(axis=-1) > colourful, iterations=6))
    return lk.straight(np.where(on[..., None], im, GROUND), "render")


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px） | 色が戻るまで | 1段 ÷ 幅 | 3 つに分けて |\n|---|---|---|---|---|")
    out = {}
    for w, s in SHOTS.items():
        st = photo(w)
        n = st.rgb.shape[1] // 3
        part = [period(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.dans) for k in range(3)]
        out[w] = period(st, s.dans)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | {s.dans} 段 | {out[w]:.3f} | " + "・".join(f"{p:.3f}" for p in part) + " |")
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    print("紙との境を変えると: " + "、".join(f"{v:.0f} で 幅 {photo(colourful=v).width:.1f} px・1段 ÷ 幅 {period(photo(colourful=v), 3):.3f}" for v in (40.0, 60.0, 80.0)))
    return out


def drawn(sh: fr.Shape, g: dict, colouring: str, off: float = 0.0) -> lk.Straight:
    """The broad face, drawn and straightened as the photo is, the two cut ends left out."""
    st = lk.straight(lk.drawn(sh, pk.yarns(sh, g), colouring, pk.broad(sh) + off, pk.unit_of(g), sections=max(12, int(24 / float(g["lam"]) + 1))), "render")
    n = st.rgb.shape[1]
    return lk.Straight(st.rgb[:, n // 12:n - n // 12], st.width, st.spread)


def ladders() -> list[tuple[str, float, str]]:
    out = []
    for nm, _, g in one.solves("silks_"):
        for way in two.WAYS:
            if nm.startswith(f"silks_{way}_zero_lam") and str(g["done"]) == "settled":
                out.append((nm, float(g["lam"]), way))
    return sorted(out, key=lambda v: (v[2], -v[1]))


def _one(name: str) -> dict:
    np.seterr(all="ignore")
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    unit, deg = pk.unit_of(g), pk.broad(sh)
    out = dict(name=name, lam=float(g["lam"]), way=str(g["way"]), wide=lk.width_of(sh, deg) / unit, thin=lk.width_of(sh, deg + 90.0) / unit, ratio=one.ratio(sh), deg=deg)
    for w, s in SHOTS.items():
        out[w] = [period(drawn(sh, g, s.colouring, off), s.dans) for off in (0.0, 180.0)]
    return out


def solves(names: list[str]) -> None:
    want = photos()
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_one, names or [nm for nm, _, _ in ladders()]))
    print("\n| 解 | λ / D | 敷き方 | Σℓ ÷（120 L） | 幅（D） | 厚さ（D） | 幅 ÷ 厚さ | 広い面の向き | λ ÷ 幅 | 1段 ÷ 幅の読み（図の配色、表・裏） |\n|---|---|---|---|---|---|---|---|---|---|")
    for v in got:
        print(f"| {v['name']} | {v['lam']:g} | {WAY[v['way']]} | {v['ratio']:.5f} | {v['wide']:.2f} | {v['thin']:.2f} | {v['wide'] / v['thin']:.2f} | {v['deg']:.0f}° | {v['lam'] / v['wide']:.3f} | "
              + "・".join(f"{p:.3f}" for w in SHOTS for p in v[w]) + " |")
    print()
    if names or len(got) < 2:
        return
    lam, seen = np.array([v["lam"] for v in got]), np.array([v["lam"] / v["wide"] for v in got])
    order = np.argsort(seen)
    for w, s in SHOTS.items():
        inside = seen.min() < want[w] < seen.max()
        print(f"{s.title} の {want[w]:.3f} になる λ（真の λ ÷ 幅で）= {np.interp(want[w], seen[order], lam[order]):.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


# ------------------------------------------------------------------------------------------- the colours

def _laid(job: tuple) -> tuple:
    """One arrangement on the front and on the back, over the photo as it lies in the page and turned half round; `mirrored`: the cord's mirror image, which is what the threads of figures 1 and 2
    crossed the other way about make (`wound.py`)."""
    np.seterr(all="ignore")
    name, c, st, dan, own, mirrored = job
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    lk.COLOURINGS["_try"] = c
    faces = [drawn(sh, g, "_try", off) for off in (0.0, 180.0)]
    if mirrored:
        faces = [lk.Straight(f.rgb[::-1], f.width, f.spread) for f in faces]
    return tuple(r124.laid_over(lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread) if turned else st, dan, model, own, 3) for model in faces for turned in (False, True)) + (c, mirrored)


def colours(name: str) -> None:
    """Every arrangement of two teal and two violet threads among the yellow that comes back after three dans, as the book says its own does (a thread and the one three dans on in its loop go
    together: six pairs, two of them coloured), one that is another a dan along counted once; the photo as it lies in the page and turned half round, over the front and the back; and the
    figure's colours on the cord's mirror image."""
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
    s, st = SHOTS["textbook"], photo()
    dan, goes, three = period(st, s.dans), hd.goes(), hd.goes(3)
    pairs = sorted({tuple(sorted((y, int(three[y])))) for y in range(12)})
    jobs, seen = [], set()
    for a, b in itertools.permutations(pairs, 2):
        c = [pk.YELLOW] * 12
        for y in a:
            c[y] = pk.TEAL
        for y in b:
            c[y] = pk.VIOLET
        orbit, n = set(), tuple(c)
        for _ in range(3):
            orbit.add(n)
            n = tuple(n[int(np.nonzero(goes == y)[0][0])] for y in range(12))
        if not orbit & seen:
            jobs.append((name, pk.COLOURINGS["figure"] if pk.COLOURINGS["figure"] in orbit else tuple(c), st, dan, own, False))
        seen |= orbit
    jobs.append((name, pk.COLOURINGS["figure"], st, dan, own, True))
    with ProcessPoolExecutor(5) as pool:
        got = sorted(pool.map(_laid, jobs), key=lambda v: -max(v[:4]))
    names = {pk.YELLOW: "黄", pk.TEAL: "青緑", pk.VIOLET: "紫"}
    print(f"{s.title}、{name}（1面 左→右 / 4面 奥・手前 / 3面 右→左 / 2面 手前・奥）、{len(jobs) - 1} 通りと鏡に映したもの:")
    for a, b, a2, b2, c, mirrored in got:
        print(f"  頁のまま: 表 {a:+.3f}・裏 {a2:+.3f}  180° 回すと: 表 {b:+.3f}・裏 {b2:+.3f}  " + " / ".join("・".join(names[c[k]] for k in side) for side in hd.SIDES.values())
              + ("" if c != pk.COLOURINGS["figure"] else "  ← 図の配色、紐を鏡に映したもの（【1】【2】の交差の上下を逆に読んだ紐）" if mirrored else "  ← 図の配色"))


def vee(st: lk.Straight, dan: float) -> tuple[np.ndarray, float]:
    """((ROWS,) where a colour stands along the cord at each place across it, in widths, its mean taken off; the place of the tip of the 「く」, the parabola's top through the middle of the
    width). From the phase of the colours' three-dan wave, over stretches of six dans (Task 126's `heart`)."""
    q = r124.tint(st.rgb, 1.0)
    keep = slice(int(0.25 * ROWS), int(0.75 * ROWS))
    axis = np.linalg.eigh(np.cov((q - q.mean(axis=1, keepdims=True))[keep].reshape(-1, 3).T))[1][:, -1]
    v = q @ axis
    three, size = 3.0 * dan * ROWS, int(round(6.0 * dan * ROWS))
    turn = np.exp(-2j * np.pi * np.arange(size) / three)
    total = np.zeros(ROWS, dtype=complex)
    for at in range(0, v.shape[1] - size + 1, size):
        c = (v[:, at:at + size] - v[:, at:at + size].mean(axis=1, keepdims=True)) @ turn
        total += c * np.exp(-1j * np.angle(c[keep].sum()))
    ph = -np.unwrap(np.angle(total)) / (2.0 * np.pi) * 3.0 * dan
    ph -= ph[keep].mean()
    f = np.polyfit(np.arange(ROWS)[keep] / ROWS, ph[keep], 2)
    return ph, float(-f[1] / (2.0 * f[0]))


def vees(names: list[str]) -> None:
    """The photo turned half round (`colours`: it is the back, the tassel at 地), the solves' backs, and the same mirrored."""
    at, keep = [0.3, 0.4, 0.5, 0.6, 0.7], slice(int(0.25 * ROWS), int(0.75 * ROWS))
    st = photo()
    want = vee(lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread), period(st, 3))
    print("| 幅の中の所（上の縁 0、下の縁 1） | " + " | ".join(f"{a:g}" for a in at) + " | 「く」の先が居る所 | 写真との差（幅に対する rms） |\n|" + "---|" * (len(at) + 3))
    rows = [("写真（180° 回したもの）", want)]
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
        m = drawn(sh, g, "figure", 180.0)
        rows += [(f"{nm} 裏", vee(m, own)), (f"{nm} 裏を鏡に映したもの（交差の上下が逆の紐）", vee(lk.Straight(m.rgb[::-1], m.width, m.spread), own))]
    for title, (ph, tip) in rows:
        print(f"| {title} | " + " | ".join(f"{np.interp(a * ROWS, np.arange(ROWS), ph):+.2f}" for a in at) + f" | {tip:.2f} | {np.sqrt(np.mean((ph - want[0])[keep] ** 2)):.3f} |")


def faces(name: str) -> None:
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    print(f"{name}: 面に見える色の割合（面の幅の中の所で分ける。縁 = 上下 15% ずつ、真ん中 = 残り 70%）\n\n| 配色 | 面 | 全体 | 真ん中 | 縁 |\n|---|---|---|---|---|")
    for title, col, use in (("組みはじめの図", "figure", hd.COLOURS), ("縁取り模様", "edged", hd.EDGED)):
        names = list(dict.fromkeys(use[y] for y in range(12)))
        ref = np.array([pk.AS[n] for n in names])
        ref = ref / ref.mean(axis=1, keepdims=True)
        for off, face in ((0.0, "表（1面の側）" if abs((pk.broad(sh)) - 90.0) < 45.0 else "0°"), (180.0, "裏")):
            q = r124.tint(drawn(sh, g, col, off).rgb, 0.7)
            on = np.argmin(((q[:, :, None] - ref[None, None]) ** 2).sum(axis=-1), axis=-1)
            e = int(0.15 * ROWS)
            part = lambda v: "・".join(f"{n} {(v == k).mean():.2f}" for k, n in enumerate(names))  # noqa: E731,B023
            print(f"| {title} | {face} | {part(on)} | {part(on[e:-e])} | {part(np.concatenate([on[:e], on[-e:]]))} |")


# ------------------------------------------------------------------------------------------- pictures

def beside(names: list[str], face: float = 180.0) -> str:
    """The photo as it lies in the page, over the solves' backs (天 right) and fronts."""
    strips = [(SHOTS["textbook"].title + "（右が房）", photo().rgb[:, ROWS // 2:])]
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        for off, said in ((180.0, "裏"), (0.0, "表")):
            strips.append((f"{pk.TAG}{float(g['lam']):g} D、組みはじめの図の配色、{said}、右が天", drawn(sh, g, "figure", off).rgb))
    return stacked(strips, f"beside-{pk.TAG}{names[0]}.png", 7.0)


def app() -> str:
    """The photo, which is of the back, turned to 天 right as the app is, over the app's 3D turned to its back, its 3D as it opens and its card
    (.build/task127/shots/: book-back.png at 0.65 and --yatsu-kongo-roll=180, book-solid.png at 0.65, book-card.png), read the same way."""
    st = photo()
    strips = []
    for title, st in ((SHOTS["textbook"].title + "（紐の裏。180° 回して右が天）", lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread)),
                      ("アプリの 3D の裏、0.65 倍（見本配色、画面の真ん中 7 割）", lk.app_strip("book-back.png", 0.7)),
                      ("アプリの 3D の表（開いたときの向き）", lk.app_strip("book-solid.png", 0.7)),
                      ("アプリのカード（表）", lk.app_strip("book-card.png", 0.94))):
        title += f"　1段 ÷ 幅 {period(st, 3):.3f}"
        print(title)
        strips.append((title, st.rgb))
    return stacked(strips, "app-beside.png", 7.0)


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        photos()
    elif what == "solves":
        solves(sys.argv[2:])
    elif what == "colours":
        colours(sys.argv[2])
    elif what == "vee":
        vees(sys.argv[2:])
    elif what == "faces":
        faces(sys.argv[2])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
