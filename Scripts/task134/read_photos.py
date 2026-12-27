"""Task 134: the textbook's photos of 変わり唐八つ組 (p.62's heading) and 唐八つ組 (p.60's, the same yarn on the same page layout) read by one code, and pictures of the solves read the same way.

    .build/task075/venv/bin/python Scripts/task134/read_photos.py photos        # the two headings: width, a dan / width, how they stand to each other
    .build/task075/venv/bin/python Scripts/task134/read_photos.py solves [NAME ...]   # every settled silk solve of the ladders (or those), read the same way; the lambda the heading asks for
    .build/task075/venv/bin/python Scripts/task134/read_photos.py colours NAME  # every arrangement of p.62's two colours, on either face, the tassel at either end, laid over the heading
    .build/task075/venv/bin/python Scripts/task134/read_photos.py vee NAME ...  # the shape of the 「く」: where a dan's colour stands across the cord
    .build/task075/venv/bin/python Scripts/task134/read_photos.py beside NAME   # the heading and the solve's two faces, .build/task134/peek/beside-NAME.png
    .build/task075/venv/bin/python Scripts/task134/read_photos.py faces NAME    # both faces in p.62's and p.63's three colourings, 唐八つ組's under them, .build/task134/peek/faces-NAME.png
    .build/task075/venv/bin/python Scripts/task134/read_photos.py arms NAME     # p.63's two photos: their straight arms, over the solve seen from the same side
    .build/task075/venv/bin/python Scripts/task134/read_photos.py app           # the heading over the app's card and 3D (.build/task134/shots/, `shoot.sh`)
    .build/task075/venv/bin/python Scripts/task134/read_photos.py both          # the app's 3D of this braid and 唐八つ組's, the same colourings, both faces

**Why 唐八つ組's heading too.** The recipe book has not this braid, so no photo of it is of untwisted silk. Both headings are of the same plied yarn, and 唐八つ組's lambda (2.35 D, Task 125) was
read off both books: what the textbook's two headings say of each other stands on that.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base
import peek as pk

r125 = base.by_path("photos125", "task125", "read_photos.py")           # reads this folder's `base` and `peek`
lk, one, two, fr = pk.lk, base.one, base.two, base.fr
ROWS, PEEK, PHOTOS = lk.ROWS, lk.PEEK, lk.PHOTOS
Shot, period, drawn, stacked, r124 = r125.Shot, r125.period, r125.drawn, r125.stacked, r125.r124
# p.62's cord is printed with 天 to the left (`colours`; its strands slant so too), p.60's with 天 to the right
SHOTS = {"kawari": Shot("教科書 p.62 の頭（変わり唐八つ）", "p-062.jpg", "textbook", (0, 740, 2640, 980), True, "figure", 2),
         "kara": Shot("教科書 p.60 の頭（唐八つ）", "p-060.jpg", "textbook", (0, 740, 2640, 980), False, "figure", 2)}
r125.SHOTS.clear()
r125.SHOTS.update(SHOTS)
photo, ladders = r125.photo, r125.ladders
KARA = "silks_least_zero_lam2.35"       # 唐八つ組 as taken (Task 125)
# colouring, the crop's corner on p.63 at 600 dpi, points along the middle (outward from the crossing or into it); what it is laid beside: degrees from the solve's front, 天 to the right or not.
# Which face and which end were judged by eye (the correlation of the colours goes by how far over the cord is tipped); the one cord of the left photo has 天 at its lower left end in both its arms.
ARMS = {"左の例（20・21 だけ違う色）、左下の腕": ("tail", (250, 3950), [(150, 1035), (330, 920), (500, 770)], 0.0, False),
        "左の例、右の腕": ("tail", (250, 3950), [(560, 735), (780, 690), (990, 625)], 180.0, False),
        "右の例（向こう側と手前）、下の腕": ("halves", (2150, 3950), [(640, 740), (655, 880), (660, 1035)], 180.0, False),
        "右の例、右の腕（横から見ている）": ("halves", (2150, 3950), [(670, 690), (820, 693), (970, 690)], 90.0, True)}


def of(name: str, runs: str = one.RUNS):
    return fr.load(os.path.join(runs, name + ".npz"))


def _one(name: str) -> dict:
    """As Task 125's, drawn once a face: both headings are of the one colouring."""
    np.seterr(all="ignore")
    sh, g = of(name)
    unit, deg = pk.unit_of(g), pk.broad(sh)
    read = float(np.mean([period(drawn(sh, g, "figure", off), 2) for off in (0.0, 180.0)]))
    return dict(name=name, lam=float(g["lam"]), way=str(g["way"]), wide=lk.width_of(sh, deg) / unit, thin=lk.width_of(sh, deg + 90.0) / unit, ratio=one.ratio(sh), **{w: read for w in SHOTS})


def arm(which: str) -> lk.Straight:
    """A short straight arm of a cord in p.63's photos, laid level."""
    from scipy.interpolate import splev, splprep
    from scipy.ndimage import map_coordinates
    _, (x0, y0), pts, _, _ = ARMS[which]
    page = np.asarray(r124.Image.open(os.path.join(PHOTOS, "p-063.jpg")).convert("RGB")).astype(float)
    p = np.array(pts, float) + [x0, y0]
    tck, _ = splprep(p.T, s=0, k=2)
    q = np.stack(splev(np.linspace(0, 1, 1000), tck), axis=1)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    v = np.arange(0.0, d[-1])
    q = np.stack([np.interp(v, d, q[:, k]) for k in range(2)], axis=1)
    t = np.gradient(q, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    at = q[None] + np.arange(-60, 61)[:, None, None] * np.stack([-t[:, 1], t[:, 0]], axis=1)[None]
    rgb = np.stack([map_coordinates(page[..., c], [at[..., 1], at[..., 0]], order=1) for c in range(3)], axis=-1)
    # the cord is coloured or dark, the paper and the shadow on it grey and light
    s = r124.gaussian_filter(rgb, (1.5, 1.5, 0.0))
    on = r125.binary_fill_holes(r125.binary_closing(np.pad(s.max(axis=-1) - s.min(axis=-1) > 40.0, 30, mode="edge"), structure=np.ones((3, 45))))[30:-30, 30:-30]   # the white yarn's strokes at the edge, bridged
    return lk.straight(np.where(on[..., None], rgb, 255.0), "textbook")


def arms(name: str) -> str:
    """Each arm over the solve in that colouring, seen from the side it shows and laid the way it lies: .build/task134/peek/arms-NAME.png."""
    sh, g = of(name)
    strips = []
    for which, (col, _, _, off, right) in ARMS.items():
        st = arm(which)
        strips.append((f"教科書 p.63、{which}（幅 {st.width:.0f} px）", st.rgb))
        seen = drawn(sh, g, col, off).rgb
        strips.append((f"解、{'表（北の側）' if off == 0.0 else '裏（南の側）' if off == 180.0 else '横から'}、{'右' if right else '左'}が天", seen if right else seen[::-1, ::-1]))
    return stacked(strips, f"arms-{name}.png", 7.0)


def faces(name: str) -> str:
    """Both broad faces in the three colourings, 天 right; 唐八つ組's two faces under each."""
    strips = []
    for col, said in (("figure", "頭の配色（4・5・20・21 と 12・13・28・29）"), ("tail", "p.63 左（20・21 だけ違う色）"), ("halves", "p.63 右（向こう側 4・5・12・29 と手前）")):
        for title, (sh, g) in (("変わり唐八つ", of(name)), ("唐八つ", of(KARA, base.KARA_RUNS))):
            for off, face in ((0.0, "表（北の側）"), (180.0, "裏（南の側）")):
                strips.append((f"{title}、{said}、{face}", drawn(sh, g, col, off).rgb))
    return stacked(strips, f"faces-{name}.png", 7.0)


def beside(name: str) -> str:
    sh, g = of(name)
    strips = [(SHOTS["kawari"].title + "（180° 回して、右が天）", photo("kawari").rgb[:, ROWS // 2:])]
    strips += [(f"変わり唐八つ {float(g['lam']):g} D、{face}", drawn(sh, g, "figure", off).rgb) for off, face in ((0.0, "表"), (180.0, "裏"))]
    strips.append((SHOTS["kara"].title + "（右が天）", photo("kara").rgb[:, ROWS // 2:]))
    k, h = of(KARA, base.KARA_RUNS)
    strips += [(f"唐八つ {float(h['lam']):g} D、{face}", drawn(k, h, "figure", off).rgb) for off, face in ((0.0, "表"), (180.0, "裏"))]
    return stacked(strips, f"beside-{name}.png", 7.0)


def app() -> str:
    """The heading over the app's card and 3D in the same two colours (`shoot.sh`: .build/task134/shots/), read the same way, and 唐八つ組's heading and card under them; 天 right."""
    strips = []
    for title, st in ((SHOTS["kawari"].title + "（180° 回して、右が天）", photo("kawari")), ("アプリのカード（見本配色）", lk.app_strip("kawari-card.png", 0.94)),
                      ("アプリの 3D、0.65 倍（同じ配色、画面の真ん中 7 割）", lk.app_strip("kawari-figure-front.png", 0.7)), ("アプリの 3D、裏", lk.app_strip("kawari-figure-behind.png", 0.7)),
                      (SHOTS["kara"].title + "（右が天）", photo("kara")), ("アプリの唐八つのカード（見本配色）", lk.app_strip("kara-card.png", 0.94))):
        title += f"　1段 ÷ 幅 {period(st, 2):.3f}"
        print(title)
        strips.append((title, st.rgb))
    return stacked(strips, "app-beside.png", 7.0)


def both() -> str:
    """The app's 3D of the two braids in the same three colourings, one above the other, both broad faces (`shoot.sh`): .build/task134/peek/app-both.png."""
    strips = []
    for col, said in (("figure", "見本配色"), ("tail", "p.63 左（20・21 だけ違う色）"), ("halves", "p.63 右（向こう側と手前）")):
        for braid, title in (("kawari", "変わり唐八つ"), ("kara", "唐八つ")):
            strips += [(f"{title}、{said}、{face}", lk.app_strip(f"{braid}-{col}-{side}.png", 0.7).rgb) for side, face in (("front", "正面"), ("behind", "裏（180° 回して）"))]
    return stacked(strips, "app-both.png", 7.0)


def photos() -> dict[str, float]:
    print("| 写真 | 紐の幅（px） | 色が戻るまで | 1段 ÷ 幅 | 3 つに分けて |\n|---|---|---|---|---|")
    out = {}
    for w, s in SHOTS.items():
        st = photo(w)
        n = st.rgb.shape[1] // 3
        part = [period(lk.Straight(st.rgb[:, k * n:(k + 1) * n], st.width, st.spread), s.dans) for k in range(3)]
        out[w] = period(st, s.dans)
        print(f"| {s.title} | {st.width:.1f}（{st.spread[0]:.0f}〜{st.spread[1]:.0f}） | {s.dans} 段 | {out[w]:.3f} | " + "・".join(f"{p:.3f}" for p in part) + " |")
        r124.Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(PEEK, f"_straight-{w}.png"))
    for shadow in (60.0, 75.0, 90.0):
        a, b = (photo(w, shadow) for w in ("kawari", "kara"))
        pa, pb = period(a, 2), period(b, 2)
        print(f"影を切る境 {shadow:.0f}: 1段 ÷ 幅 {pa:.3f}・{pb:.3f}（比 {pa / pb:.3f}）、1段 {pa * a.width:.1f}・{pb * b.width:.1f} px（**比 {pa * a.width / (pb * b.width):.3f}**）、幅 {a.width:.1f}・{b.width:.1f} px（比 {a.width / b.width:.3f}）")
    return out


if __name__ == "__main__":
    np.seterr(all="ignore")
    what = sys.argv[1] if len(sys.argv) > 1 else "photos"
    if what == "photos":
        photos()
    elif what == "solves":
        r125.photos, r125._one = photos, _one
        r125.solves(sys.argv[2:])
    elif what == "colours":
        r125.colours(sys.argv[2])
    elif what == "vee":
        r125.vees(sys.argv[2:])
    elif what == "beside":
        print(beside(sys.argv[2]))
    elif what == "faces":
        print(faces(sys.argv[2]))
    elif what == "arms":
        print(arms(sys.argv[2]))
    elif what == "app":
        print(app())
    elif what == "both":
        print(both())
