"""江戸八つ組の見本配色を、教科書 p.64 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 123 の段階2）。

測り方は Task 113 と同じ考え。ディスクの図で糸玉が無いので、太い線で刷ってある糸の、端から反対の端へ向かって 4〜35% の所の芯（幅 ±4 画素）を測る。
図は向かい合う2本を1本の線で描く（4・20、5・21、12・28、13・29）。線の両端から測り、両方を合わせる。網点で刷ってあるので平均を取り、中央値も並べる。
30色（`docs/colours.md`）から CIEDE2000 でいちばん近い色を選び、2色が同じ色に集まったら次に近い色で分ける。比べるために、頁の頭の写真の4色
（`look.py` が写真から読んだ値）と、Task 065 が写真から選んだ4色も並べる。

頁の画像は本のものなので git の外（`.build/task123/photo/t-000.jpg`、600 dpi）。

    .build/task075/venv/bin/python Scripts/task123/choose_colouring.py    # リポジトリの根から
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

PAGE, CORNER = ".build/task123/photo/t-000.jpg", (420, 1560)
# スリット → 線の端（CORNER からの画素）。アプリの場所は 4, 5, 12, 13, 20, 21, 28, 29 の順に 1〜8（`BraidMethodCatalog.edoYatsuStartingSlits`）。
ENDS = {4: (425, 112), 5: (490, 112), 12: (795, 422), 13: (795, 487), 20: (488, 788), 21: (421, 788), 28: (117, 482), 29: (117, 416)}
OPPOSITE = {4: 20, 20: 4, 5: 21, 21: 5, 12: 28, 28: 12, 13: 29, 29: 13}
ROLES = {"マゼンタ": [4, 20], "生成り（図は灰）": [5, 21], "シアン": [12, 28], "黄緑": [13, 29]}
HALF = 4
PHOTO = {"マゼンタ": (0.95, 0.40, 0.62), "生成り（図は灰）": (0.95, 0.92, 0.90), "シアン": (0.12, 0.67, 0.80), "黄緑": (0.76, 0.83, 0.62)}


def core(page, slit):
    """線の芯の画素 (n, 3)、0〜1。"""
    a = np.array(ENDS[slit], float)
    b = np.array(ENDS[OPPOSITE[slit]], float)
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
    for place, slit in enumerate(sorted(ENDS), 1):
        px = core(page, slit)
        print(f"| {place} | {slit} | {three(px.mean(0))} | {three(np.median(px, axis=0))} |")
    choose({r: tuple(np.concatenate([core(page, s) for s in slits]).mean(0)) for r, slits in ROLES.items()}, colours)
    print("\n## 頁の頭の写真（比べるため。写真は図と違う配色で組んである: 列の色の組がマゼンタと黄緑、シアンと生成り）")
    choose(PHOTO, colours)


if __name__ == "__main__":
    main()
