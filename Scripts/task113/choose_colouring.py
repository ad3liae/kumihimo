"""八つ金剛返し組の見本配色を、教科書 p.38 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 113 の 1-2）。

測り方は Task 104 と同じ。ディスクの図で糸玉が無いので、太い線で刷ってある糸の、端から反対の端へ向かって 4〜35% の所の芯（幅 ±4 画素）を測る。
網点で刷ってあるので平均を取り、中央値も並べる。30色（`docs/colours.md`）から CIEDE2000 でいちばん近い色を選び、2色が同じ色に集まったら
次に近い色で分ける。比べるために、頁の頭の写真の色（`Scripts/task112/export/` の checkColouring）からも同じように引く。

頁の画像は本のものなので git の外（`.build/task112/photo/t-002.jpg`、取り出し方は `Scripts/task112/README.md`）。

    .build/task075/venv/bin/python Scripts/task113/choose_colouring.py    # リポジトリの根から
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

PAGE, CORNER = ".build/task112/photo/t-002.jpg", (460, 1580)
# スリット → 線の端（上の左上の角からの画素）。アプリの場所は、この順に 1, 2, …（`BraidMethodCatalog.yatsuKongoGaeshiStartingSlits`）。
ENDS = {1: (203, 160), 2: (262, 122), 9: (690, 210), 10: (728, 260), 17: (637, 692), 18: (578, 730), 25: (152, 640), 26: (115, 583)}
SLITS = list(ENDS)
ROLES = {"橙": [1, 2, 17, 18], "桃": [9, 10, 25, 26]}
HALF = 4


def core(page, slit):
    """線の芯の画素 (n, 3)、0〜1。"""
    a = np.array(ENDS[slit], float)
    b = np.array(ENDS[SLITS[(SLITS.index(slit) + 4) % 8]], float)
    long = np.hypot(*(b - a))
    along = (b - a) / long
    side = np.array([-along[1], along[0]])
    s = np.arange(0.04 * long, 0.35 * long)[:, None, None]
    at = np.array(CORNER) + a + s * along + np.arange(-HALF, HALF + 1)[None, :, None] * side
    x, y = np.rint(at[..., 0]).astype(int), np.rint(at[..., 1]).astype(int)
    return page[y, x].reshape(-1, 3) / 255


def three(v):
    return ", ".join(f"{c:.2f}" for c in v)


def choose(measured, colours):
    pairs = sorted((entry, role) for role, rgb in measured.items() for entry in ranked(rgb, colours))
    chosen, used = {}, set()
    for entry, role in pairs:
        if role not in chosen and entry[1] not in used:
            chosen[role] = entry
            used.add(entry[1])
    print("\n| 色（役） | 測った値 | 選んだ色 | ΔE00 | 近い順（上位4） |\n| --- | --- | --- | --- | --- |")
    for role, rgb in measured.items():
        order = ranked(rgb, colours)[:4]
        delta, code, label, _ = chosen[role]
        print(f"| {role} | {three(rgb)} | {code} {label}{'' if order[0][1] == code else '（分けた）'} | {delta:.1f} | "
              + " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order) + " |")


def main():
    colours = catalogue()
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
    for place, slit in enumerate(SLITS, 1):
        px = core(page, slit)
        print(f"| {place} | {slit} | {three(px.mean(0))} | {three(np.median(px, axis=0))} |")
    choose({r: tuple(np.concatenate([core(page, s) for s in slits]).mean(0)) for r, slits in ROLES.items()}, colours)
    print("\n## 頁の頭の写真（比べるため）")
    with open("Scripts/task112/export/yatsu-kongo-gaeshi-8.json") as f:
        choose({r: tuple(v) for r, v in json.load(f)["checkColouring"]["colours"].items()}, colours)


if __name__ == "__main__":
    main()
