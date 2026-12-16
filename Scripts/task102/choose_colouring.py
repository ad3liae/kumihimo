"""角八つ組の見本配色を、教科書 p.58 の「組みはじめ」の図の糸玉の色から30色で選ぶ（Task 102 の 1-3）。

図は平らな色で刷ってあるので、糸玉の真ん中の円の画素の sRGB 中央値を取る。写真ではないので、Task 063 の
「光の当たった側の代表色」は使わない。30色（`docs/colours.md`）から CIEDE2000 でいちばん近い色を選ぶのは Task 065 と同じで、
違う色だった糸が同じ色に集まったら次に近い色で分ける（`Scripts/task065/choose_colourings.py` の決まり）。

頁の画像は本のものなので git の外（`.build/task101/photo/t-000.jpg`、取り出し方は `Scripts/task101/README.md`）。

    .build/task075/venv/bin/python Scripts/task102/choose_colouring.py    # リポジトリの根から
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

PAGE = ".build/task101/photo/t-000.jpg"
# 糸玉の真ん中（頁の画像の画素）。番号はアプリの台の場所で、1面の左から時計回り（`BraidMethodCatalog.kakuYatsu8StandHands`）。
BOBBINS = {
    1: ("1面 左", 1154, 1782), 2: ("1面 右", 1335, 1788),
    3: ("4面 奥", 1757, 2209), 4: ("4面 手前", 1751, 2391),
    5: ("3面 右", 1331, 2812), 6: ("3面 左", 1148, 2806),
    7: ("2面 手前", 725, 2385), 8: ("2面 奥", 731, 2202),
}
RADIUS = 22
# 図で同じ色に見える糸（役）。
ROLES = {"朱": [1, 4, 5, 8], "青": [2], "緑": [3], "黄": [6, 7]}


def disc(page, x, y):
    ys, xs = np.mgrid[-RADIUS:RADIUS + 1, -RADIUS:RADIUS + 1]
    inside = xs ** 2 + ys ** 2 <= RADIUS ** 2
    return page[y + ys[inside], x + xs[inside]] / 255


def main():
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float)
    colours = catalogue()
    print("| 場所 | 図の場所 | 測った値 |\n| --- | --- | --- |")
    for place, (name, x, y) in BOBBINS.items():
        r, g, b = np.median(disc(page, x, y), axis=0)
        print(f"| {place} | {name} | {r:.2f}, {g:.2f}, {b:.2f} |")
    measured = {
        role: tuple(np.median(np.concatenate([disc(page, *BOBBINS[p][1:]) for p in places]), axis=0))
        for role, places in ROLES.items()
    }
    pairs = sorted((entry, role) for role, rgb in measured.items() for entry in ranked(rgb, colours))
    chosen, used = {}, set()
    for entry, role in pairs:
        if role not in chosen and entry[1] not in used:
            chosen[role] = entry
            used.add(entry[1])
    print("\n| 図の色（役） | 場所 | 測った値 | 選んだ色 | ΔE00 | 近い順（上位3） |\n| --- | --- | --- | --- | --- | --- |")
    for role, (r, g, b) in measured.items():
        order = ranked((r, g, b), colours)[:3]
        delta, code, label, _ = chosen[role]
        moved = "" if order[0][1] == code else "（分けた）"
        near = " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order)
        print(f"| {role} | {', '.join(map(str, ROLES[role]))} | {r:.2f}, {g:.2f}, {b:.2f} | {code} {label}{moved} | {delta:.1f} | {near} |")


if __name__ == "__main__":
    main()
