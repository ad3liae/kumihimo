"""十六金剛ねじり組 Z・S の見本配色を、教科書 p.88・p.89 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 104 の 2-3）。

この図はディスクなので糸玉が無く、糸は太い線で刷ってある。線の端（切り込みのそば）から反対の端へ向かって 4〜35% の所の、線の芯
（幅 ±4 画素）を測る。真ん中は線どうしが重なるので使わない。**網点で刷ってある色**（灰緑・紫がかった紺）は、画素の中央値だと
網点の点か地のどちらかに寄るので、**平均**を取る（目に見える色）。中央値も並べて書く。
30色（`docs/colours.md`）から CIEDE2000 でいちばん近い色を選び、違う色だった糸が同じ色に集まったら次に近い色で分けるのは Task 102 と同じ。

頁の画像は本のものなので git の外（`.build/task103/photo/t88-000.jpg`・`t88-001.jpg`、取り出し方は `Scripts/task103/README.md`）。

    .build/task075/venv/bin/python Scripts/task104/choose_colouring.py    # リポジトリの根から
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

# 切り込み → 線の端（下の左上の角からの画素）。アプリの場所は切り込み 8 から時計回りに 1, 2, …（`Scripts/task103/nejiri.py` の `on_disk`）。
PAGES = {
    "p.88（Z）": (".build/task103/photo/t88-000.jpg", (459, 1598), {
        32: (150, 195), 1: (196, 145), 5: (444, 70), 6: (506, 78), 8: (625, 148), 9: (665, 192), 11: (732, 314), 12: (744, 373),
        16: (668, 623), 17: (624, 670), 21: (375, 736), 22: (314, 725), 24: (196, 664), 25: (150, 620), 27: (88, 504), 28: (74, 443)}),
    "p.89（S）": (".build/task103/photo/t88-001.jpg", (390, 1613), {
        32: (145, 195), 1: (191, 146), 5: (442, 70), 6: (503, 75), 8: (623, 147), 9: (667, 187), 11: (736, 306), 12: (747, 365),
        16: (672, 619), 17: (629, 665), 21: (379, 735), 22: (317, 723), 24: (199, 665), 25: (152, 621), 27: (89, 505), 28: (74, 443)}),
}
SLITS = [8, 9, 11, 12, 16, 17, 21, 22, 24, 25, 27, 28, 32, 1, 5, 6]                                    # 場所 1 から
ROLES = {"桃": [32, 1, 16, 17], "灰緑": [8, 9, 24, 25], "紺": [5, 6, 11, 12, 21, 22, 27, 28]}          # 図で同じ色に見える糸
HALF = 4


def core(page, corner, ends, slit):
    """線の芯の画素 (n, 3)、0〜1。"""
    a = np.array(ends[slit], float)
    b = np.array(ends[SLITS[(SLITS.index(slit) + 8) % 16]], float)
    along = (b - a) / np.hypot(*(b - a))
    side = np.array([-along[1], along[0]])
    s = np.arange(0.04, 0.35, 1.0 / np.hypot(*(b - a)))[:, None, None] * np.hypot(*(b - a))
    at = np.array(corner) + a + s * along + np.arange(-HALF, HALF + 1)[None, :, None] * side
    x, y = np.rint(at[..., 0]).astype(int), np.rint(at[..., 1]).astype(int)
    return page[y, x].reshape(-1, 3) / 255


def three(v):
    return ", ".join(f"{c:.2f}" for c in v)


def main():
    colours = catalogue()
    for title, (path, corner, ends) in PAGES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        print(f"\n## {title}\n\n| 場所 | 切り込み | 平均 | 中央値 |\n| --- | --- | --- | --- |")
        for place, slit in enumerate(SLITS, 1):
            px = core(page, corner, ends, slit)
            print(f"| {place} | {slit} | {three(px.mean(0))} | {three(np.median(px, axis=0))} |")
        measured = {r: tuple(np.concatenate([core(page, corner, ends, s) for s in slits]).mean(0)) for r, slits in ROLES.items()}
        pairs = sorted((entry, role) for role, rgb in measured.items() for entry in ranked(rgb, colours))
        chosen, used = {}, set()
        for entry, role in pairs:
            if role not in chosen and entry[1] not in used:
                chosen[role] = entry
                used.add(entry[1])
        print("\n| 図の色（役） | 場所 | 測った値 | 選んだ色 | ΔE00 | 近い順（上位3） |\n| --- | --- | --- | --- | --- | --- |")
        for role, rgb in measured.items():
            order = ranked(rgb, colours)[:3]
            delta, code, label, _ = chosen[role]
            moved = "" if order[0][1] == code else "（分けた）"
            near = " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order)
            places = ", ".join(str(SLITS.index(s) + 1) for s in sorted(ROLES[role], key=SLITS.index))
            print(f"| {role} | {places} | {three(rgb)} | {code} {label}{moved} | {delta:.1f} | {near} |")


if __name__ == "__main__":
    main()
