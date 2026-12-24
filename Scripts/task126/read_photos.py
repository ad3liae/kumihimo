"""Task 126: the two books' photos of 江戸源氏組 read, and pictures of the solves read by the same code (Task 124's `period`, `tint`, `laid_over`, `stacked`).

    .build/task075/venv/bin/python Scripts/task126/read_photos.py photos        # the three photos: width, a dan / width, how much of the width the thick threads take
    .build/task075/venv/bin/python Scripts/task126/read_photos.py solves [NAME ...]        # every settled silk solve of the ladders, drawn as each photo is, read the same way; the lambda asked for
    .build/task075/venv/bin/python Scripts/task126/read_photos.py colours NAME  # which thread has which colour, front or back, which end the tassel is at: every arrangement laid over the photos
    .build/task075/venv/bin/python Scripts/task126/read_photos.py heart NAME ...     # the shape of the 「ハート」 in the photos and in solves
    .build/task075/venv/bin/python Scripts/task126/read_photos.py beside NAME   # the photos and that solve one above the other, .build/task126/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task126/read_photos.py app           # the photos and the app's card and 3D (.build/task126/shots/)

**The photos** (outside git; README): the recipe book p.16, 14 a (red, its thin threads silver) and p.17, 14 b (the thick ones pale and dark by turns, thin ones red, with its tassel), the file's own
pixels, the braid about 80 px wide, untwisted 組糸; the textbook p.74's heading (600 dpi, about 160 px), plied yarn, 3 : 1 thick (the recipe book 4.5 : 1).
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, binary_opening, gaussian_filter

import base
import peek as pk

sys.modules.setdefault("peek", pk)
r124 = base.by_path("photos124", "task124", "read_photos.py")
lk, one, two, fr, hd = pk.lk, base.one, base.two, base.fr, base.hd
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
r124.ROWS, r124.PEEK = ROWS, PEEK
lk.APP = os.path.join(os.path.dirname(PHOTOS), "shots")          # the app's comparison screen, whichever solves are read
Shot, period, stacked, WAY = r124.Shot, r124.period, r124.stacked, r124.WAY
SHOTS = {"a": Shot("レシピ本 p.16 の 14 a", "n18-000.jpg", "recipe", (0, 1440, 1920, 1580), False, "a", 1),
         "b": Shot("レシピ本 p.17 の 14 b", "n19-000.jpg", "recipe", (0, 1430, 760, 1590), False, "b", 2),
         "textbook": Shot("教科書 p.74 の頭", "t-074.jpg", "textbook", (0, 700, 2640, 1010), False, "figure", 2)}
GROUND = 255.0 * np.asarray(lk.d97.GROUND)


def cord(im: np.ndarray, which: str) -> np.ndarray:
    """Where the photo is cord."""
    soft = gaussian_filter(im, (0.8, 2.0, 0.0))
    r, b, mean = soft[..., 0], soft[..., 2], soft.mean(axis=-1)
    if which == "textbook":                                             # white paper; the cord's own shadow on it is grey
        return binary_fill_holes(binary_closing(soft.max(axis=-1) - soft.min(axis=-1) > 60.0, iterations=6))
    if which == "b":
        return binary_fill_holes(binary_closing(r - b > 42.0, iterations=3))
    red = binary_closing(r - b > 45.0, iterations=3)                    # a: the red, and next to it silver: lighter than the concrete above, than the cord's shadow below
    n = im.shape[0]
    mid = np.array([np.nonzero(c)[0].mean() if c.any() else n / 2 for c in red.T])
    y = np.arange(n)[:, None]
    silver = np.where(y < mid[None], mean > 185.0, mean > 78.0) & (np.abs(y - mid[None]) < 45)
    return binary_fill_holes(binary_opening(red | silver, iterations=1))


def photo(which: str) -> lk.Straight:
    s = SHOTS[which]
    im = np.asarray(Image.open(os.path.join(PHOTOS, s.file)).convert("RGB").crop(s.box)).astype(float)
    return lk.straight(np.where(cord(im, which)[..., None], im, GROUND), "render")


def thick_part(st: lk.Straight, which: str) -> tuple[float, float]:
    """(the share of the width the thick threads take, where their middle stands): by hue against the thin ones'."""
    q = r124.tint(st.rgb, 1.5)
    if which in ("a", "a-drawn"):
        on = q[..., 0] - q[..., 2] > 0.6                                # red, not silver
    elif which == "b":
        on = q[..., 1] > 0.5                                            # pale or brick, not red
    else:
        on = q[..., 0] > q[..., 1]                                      # yellow or violet, not teal
    row = on.mean(axis=1)
    return float(row.sum() / ROWS), float((row * (np.arange(ROWS) + 0.5)).sum() / row.sum() / ROWS)


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px） | 色が戻るまで | 1段 ÷ 幅 | 3 つに分けて | 太い糸が占める幅 | その真ん中 |\n|---|---|---|---|---|---|---|")
    out = {}
    for w, s in SHOTS.items():
        st = photo(w)
        n = st.rgb.shape[1] // 3
        part = [period(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.dans) for k in range(3)]
        out[w] = period(st, s.dans)
        share, at = thick_part(st, w)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | {s.dans} 段 | {out[w]:.3f} | " + "・".join(f"{p:.3f}" for p in part) + f" | {share:.2f} | {at:.2f} |")
        Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    return out


def drawn(sh: fr.Shape, g: dict, colouring: str, off: float = 0.0) -> lk.Straight:
    """The broad face, drawn and straightened as the photos are, the two cut ends left out."""
    st = lk.straight(lk.drawn(sh, pk.yarns(sh, g), colouring, pk.broad(sh) + off, pk.unit_of(g)), "render")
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
    out = dict(name=name, lam=float(g["lam"]), way=str(g["way"]), wide=lk.width_of(sh, deg) / unit, thin=lk.width_of(sh, deg + 90.0) / unit, e=base.energy(sh), deg=deg)
    for w, s in SHOTS.items():
        st = drawn(sh, g, s.colouring)
        out[w] = period(st, s.dans)
        out[w + "-share"] = thick_part(st, w if w != "a" else "a-drawn")[0]
    return out


def solves(names: list[str]) -> None:
    want = photos()
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(_one, names or [nm for nm, _, _ in ladders()]))
    print("\n| 解 | λ / D | 敷き方 | Σwℓ ÷（Σw・L） | 幅（D） | 厚さ（D） | 幅 ÷ 厚さ | 広い面の向き | λ ÷ 幅 | 1段 ÷ 幅の読み a・b・教科書の配色 | 太い糸が占める幅 b の配色 |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for v in got:
        print(f"| {v['name']} | {v['lam']:g} | {WAY[v['way']]} | {v['e']:.5f} | {v['wide']:.2f} | {v['thin']:.2f} | {v['wide'] / v['thin']:.2f} | {v['deg']:.0f}° | {v['lam'] / v['wide']:.3f} | "
              + "・".join(f"{v[w]:.3f}" for w in SHOTS) + f" | {v['b-share']:.2f} |")
    print()
    if names:
        return
    for way in two.WAYS:
        rows = sorted((v for v in got if v["way"] == way), key=lambda v: v["lam"])
        if len(rows) < 2:
            continue
        lam, seen = np.array([v["lam"] for v in rows]), np.array([v["lam"] / v["wide"] for v in rows])
        order = np.argsort(seen)
        for w, s in SHOTS.items():
            inside = seen.min() <= want[w] <= seen.max()
            print(f"{WAY[way]}、{s.title} の {want[w]:.3f} になる λ（真の λ ÷ 幅で）= {np.interp(want[w], seen[order], lam[order]):.3f} D" + ("" if inside else "（解けた範囲の外: 端の値）"))


# ------------------------------------------------------------------------------------------- the colours

NAMES = {pk.PEACH: "142", pk.BRICK: "143", pk.YELLOW: "黄", pk.VIOLET: "紫", pk.RED: "140", pk.TEAL: "青緑", pk.SILVER: "173"}


def _laid(job: tuple) -> tuple:
    """One arrangement on the front and on the back, over the photo as it lies in the page and turned half round."""
    np.seterr(all="ignore")
    name, c, st, dan, own = job
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    lk.COLOURINGS["_try"] = c
    faces = [drawn(sh, g, "_try", off) for off in (0.0, 180.0)]
    return tuple(r124.laid_over(lk.Straight(st.rgb[::-1, ::-1], st.width, st.spread) if turned else st, dan, model, own, 2) for model in faces for turned in (False, True)) + (c,)


def colours(name: str) -> None:
    """The two colourings of two colours of thick thread: every arrangement of them on the four thick threads (one that is another a dan along is counted once), the photo as it lies in the
    page and turned half round, over the front and the back; and the two kinds of thread the other way about (thin ones in the thick ones' colours), which no arrangement of the thick ones should
    lose to. The colours cannot tell the front from the back (the two threads of a pair go together, a dan along): what tells them is the way the 「ハート」 points (`heart`)."""
    sh, g = fr.load(os.path.join(one.RUNS, name + ".npz"))
    goes = hd.goes()
    own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
    for w in ("b", "textbook"):
        s, st = SHOTS[w], photo(w)
        dan = period(st, s.dans)
        book = pk.COLOURINGS[s.colouring]
        x, y, thin = book[0], book[6], book[2]
        jobs, seen = [], set()
        for on in itertools.combinations(hd.THICK, 2):
            c = [thin] * 12
            for k in hd.THICK:
                c[k] = x if k in on else y
            n = [None] * 12
            for k in range(12):
                n[goes[k]] = c[k]
            if tuple(n) in seen:
                continue
            seen.add(tuple(c))
            jobs.append((name, tuple(c), st, dan, own))
        for on in ((2, 3, 4, 5), (2, 3, 8, 9), (2, 5, 8, 11)):          # the wrong way about: thin threads in the thick ones' two colours
            jobs.append((name, tuple(thin if k in hd.THICK else x if k in on else y for k in range(12)), st, dan, own))
        with ProcessPoolExecutor(4) as pool:
            got = sorted(pool.map(_laid, jobs), key=lambda v: -max(v[:4]))
        print(f"\n{s.title}、{name}（1面 左・右 / 4面 奥→手前 / 3面 右・左 / 2面 手前→奥）:")
        for a, b, a2, b2, c in got:
            print(f"  頁のまま: 表 {a:+.3f}・裏 {a2:+.3f}  180° 回すと: 表 {b:+.3f}・裏 {b2:+.3f}  " + " / ".join("・".join(NAMES[c[k]] for k in side) for side in ((0, 1), (2, 3, 4, 5), (6, 7), (8, 9, 10, 11)))
                  + ("  ← 図の配色" if c == book else ""))


# ------------------------------------------------------------------------------------------- the 「ハート」

def heart(st: lk.Straight, dan: float) -> tuple[np.ndarray, float, float, float]:
    """((ROWS,) where a dan's colour stands along the cord at each place across it, in widths, towards 天, its mean taken off; the angle of the upper and of the lower half of the middle from the
    cord's length, degrees; the share of the width between the two halves' turn and the middle). From the phase of the colours' two-dan wave, over stretches of four dans."""
    q = r124.tint(st.rgb, 1.0)
    keep = slice(int(0.2 * ROWS), int(0.8 * ROWS))
    axis = np.linalg.eigh(np.cov((q - q.mean(axis=1, keepdims=True))[keep].reshape(-1, 3).T))[1][:, -1]
    v = q @ axis
    two_, size = 2.0 * dan * ROWS, int(round(4.0 * dan * ROWS))
    turn = np.exp(-2j * np.pi * np.arange(size) / two_)
    total = np.zeros(ROWS, dtype=complex)
    for at in range(0, v.shape[1] - size + 1, size):
        c = (v[:, at:at + size] - v[:, at:at + size].mean(axis=1, keepdims=True)) @ turn
        total += c * np.exp(-1j * np.angle(c[keep].sum()))
    ph = -np.unwrap(np.angle(total)) / (2.0 * np.pi) * 2.0 * dan
    ph -= ph[keep].mean()
    x = np.arange(ROWS) / ROWS
    f = np.polyfit(x[keep], ph[keep], 2)
    tip = -f[1] / (2.0 * f[0])
    ang = [np.degrees(np.arctan2(1.0, np.polyfit(x[a:b], ph[a:b], 1)[0])) for a, b in ((int(0.22 * ROWS), int(0.46 * ROWS)), (int(0.54 * ROWS), int(0.78 * ROWS)))]
    return ph, ang[0], ang[1], float(tip)


def hearts(names: list[str]) -> None:
    at = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    got = {}
    for w in ("b", "textbook"):
        got[SHOTS[w].title] = (heart(photo(w), period(photo(w), 2)), thick_part(photo(w), w)[0])
    for nm in names:
        sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
        own = float(g["lam"]) / (lk.width_of(sh, pk.broad(sh)) / pk.unit_of(g))
        for w, off, face in (("b", 0.0, "表"), ("b", 180.0, "裏"), ("textbook", 180.0, "裏")):
            st = drawn(sh, g, SHOTS[w].colouring, off)
            got[f"{nm}、{w} の配色、{face}"] = (heart(st, own), thick_part(st, w)[0])
    print("| 幅の中の所（上の縁 0、下の縁 1） | " + " | ".join(f"{a:g}" for a in at) + " | 紐の向きからの角 上半分・下半分 | 先が居る所 | 太い糸が占める幅 |\n|" + "---|" * (len(at) + 4))
    x = np.arange(ROWS) / ROWS
    for title, ((ph, up, down, tip), share) in got.items():
        print(f"| {title} | " + " | ".join(f"{np.interp(a, x, ph):+.2f}" for a in at) + f" | {up:.0f}°・{down:.0f}° | {tip:.2f} | {share:.2f} |")


# ------------------------------------------------------------------------------------------- pictures

def beside(names: list[str]) -> str:
    """The back, 天 right: the way the photos lie (`heart`)."""
    strips = []
    for w, said in (("a", "a の配色（太い糸 140、細い糸 173）"), ("b", "b の配色（太い糸 142・143、細い糸 140）"), ("textbook", "教科書の組みはじめの図の配色")):
        strips.append((SHOTS[w].title + ("（右が房）" if w != "a" else ""), photo(w).rgb[:, ROWS // 2:]))
        for nm in names:
            sh, g = fr.load(os.path.join(one.RUNS, nm + ".npz"))
            strips.append((f"{float(g['lam']):g} D（{base.SILKS}、張力 {base.PULL}）、{said}、裏、右が天", drawn(sh, g, SHOTS[w].colouring, 180.0).rgb))
    return stacked(strips, f"beside-{os.path.basename(one.BUILD)}-{names[0]}.png", 7.0)


def app() -> str:
    """The photos over the app's card and 3D (.build/task126/shots/book-card.png, book-solid.png at 0.65), read the same way; 天 right."""
    strips = []
    for title, st in ((SHOTS["b"].title + "（右が房）", photo("b")), (SHOTS["textbook"].title + "（右が房）", photo("textbook")),
                      ("アプリのカード（見本配色）", lk.app_strip("book-card.png", 0.94)), ("アプリの 3D、0.65 倍（同じ配色、画面の真ん中 7 割）", lk.app_strip("book-solid.png", 0.7))):
        title += f"　1段 ÷ 幅 {period(st, 2):.3f}"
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
    elif what == "heart":
        hearts(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2:]))
    elif what == "app":
        print(app())
