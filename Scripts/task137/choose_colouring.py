"""十六金剛返し組の見本配色を、レシピ本 p.64 の「糸の配色と配置」の図の4色から30色で選ぶ（Task 137 の段階2）。

図の糸は平らに刷ってある線で、場所ごとに色が決まっている（1・2 と、その向かいの 9・10 が桃 132。時計回りに黄緑 120、水色 158、黄 172）。円の中の、灰の地でも白でもない画素を色相で4つに分け、
縁の混ざった画素を2画素はがして平均を取る。30色から CIEDE2000 でいちばん近い色を選び、同じ色に集まったら分けるのは Task 102・104 と同じ。頁の画像は本のものなので git の外。

**黄だけは、いちばん近い 502 レモンでなく 503 マスタードにする。** 差は 0.5 しか無く、502 は黄緑に選んだ 530 薄黄緑と近すぎて（ΔE 9.8。503 なら 22.5）2色が見分けにくい。p.20 の写真の
糸（172、`peek.py` の値）にも 502 より 503 が近い（いちばん近いのは 520 キャメル）。最後の2行がその数字。

    .build/task075/venv/bin/python Scripts/task137/choose_colouring.py    # リポジトリの根から
"""
import colorsys
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

PAGE, CENTRE, RADIUS = ".build/task137/read/r66-000.jpg", (1546, 390), 134          # 画素。円と、円から少し出た線の端まで
HUES = {"桃（132）": 345, "黄緑（120）": 85, "水色（158）": 200, "黄（172）": 42}        # 度。場所 1・2 から時計回りに、対ごと

PHOTO_172 = (0.74, 0.60, 0.30)                                                       # `peek.AS`, Task 129's reading of p.20


def three(v) -> str:
    return ", ".join(f"{c:.2f}" for c in v)


def main() -> None:
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float) / 255
    y, x = np.mgrid[:page.shape[0], :page.shape[1]]
    disc = np.hypot(x - CENTRE[0], y - CENTRE[1]) < RADIUS
    strong = disc & (page.max(-1) - page.min(-1) > 0.12)
    hue = np.full(disc.shape, np.nan)
    hue[strong] = [360 * colorsys.rgb_to_hsv(*p)[0] for p in page[strong]]
    colours = catalogue()
    measured, where = {}, {}
    for name, h in HUES.items():
        m = binary_erosion(strong & (np.abs((hue - h + 180) % 360 - 180) < 22), iterations=2)
        measured[name] = page[m]
        a = np.degrees(np.arctan2(x[m] - CENTRE[0], CENTRE[1] - y[m])) % 180
        where[name] = np.degrees(np.angle(np.exp(2j * np.radians(a)).mean())) / 2 % 180
    chosen, used = {}, set()
    for entry, name in sorted((e, n) for n, px in measured.items() for e in ranked(tuple(px.mean(0)), colours)):
        if name not in chosen and entry[1] not in used:
            chosen[name] = entry
            used.add(entry[1])
    print("| 図の色 | 場所 | 図の中の向き（上から時計回り） | 画素 | 測った値 | 選んだ色 | ΔE00 | 近い順（上位4） |\n|" + " --- |" * 8)
    for k, (name, px) in enumerate(measured.items()):
        order = ranked(tuple(px.mean(0)), colours)[:4]
        delta, code, label, _ = chosen[name]
        places = "・".join(str(p) for p in (2 * k + 1, 2 * k + 2, 2 * k + 9, 2 * k + 10))
        print(f"| {name} | {places} | {where[name]:.0f}° | {len(px):,} | {three(px.mean(0))} | {code} {label}{'' if order[0][1] == code else '（分けた）'} | {delta:.1f} | "
              + " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order) + " |")
    of = {code: rgb for code, _, _, rgb in colours}
    apart = lambda a, b: next(d for d, c, _, _ in ranked(of[a], colours) if c == b)  # noqa: E731
    print("\n黄緑の 530 薄黄緑との差（ΔE00）: 502 レモン " + f"{apart('502', '530'):.1f}、503 マスタード {apart('503', '530'):.1f}")
    print(f"写真の糸 172（{three(PHOTO_172)}）に近い順: " + " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in ranked(PHOTO_172, colours) if c in ("520", "503", "502")))


if __name__ == "__main__":
    main()
