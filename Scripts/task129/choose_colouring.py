"""十六金剛組 S・Z の見本配色を、教科書 p.45・p.44 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 129 の段階2）。

ディスクの図なので糸玉が無く、糸は太い線で刷ってある。測り方と選び方は Task 104 の `choose_colouring.py` のまま（線の端から反対の端へ 4〜35% の所の、線の芯の平均。30色から CIEDE2000 で
いちばん近い色、同じ色に集まったら分ける）。S と Z は同じスリットに同じ色が刷ってあるので、2つの頁を合わせた平均でも選び、それを S と Z の見本配色にする。

    .build/task075/venv/bin/python Scripts/task129/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring104", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task104", "choose_colouring.py"))
c104 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c104)

# スリット → 線の端（下の左上の角からの画素、600 dpi）
PAGES = {
    "p.45（S）": (".build/task129/photo/t-045.jpg", (280, 1500), {
        1: (310, 265), 2: (358, 228), 5: (556, 190), 6: (619, 200), 9: (789, 314), 10: (828, 362), 13: (866, 562), 14: (858, 626),
        17: (741, 795), 18: (688, 832), 21: (492, 868), 22: (429, 860), 25: (262, 745), 26: (224, 692), 29: (185, 492), 30: (194, 430)}),
    "p.44（Z）": (".build/task129/photo/t-044.jpg", (280, 1500), {
        1: (371, 238), 2: (424, 198), 5: (621, 164), 6: (686, 174), 9: (848, 293), 10: (888, 344), 13: (925, 541), 14: (913, 603),
        17: (797, 770), 18: (743, 806), 21: (545, 842), 22: (485, 831), 25: (318, 712), 26: (281, 660), 29: (246, 465), 30: (256, 403)}),
}
c104.SLITS = [1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29, 30]                               # 場所 1 から
ROLES = {"灰": [1, 2, 17, 18], "藤鼠": [5, 6, 21, 22], "桃": [9, 10, 25, 26], "水色": [13, 14, 29, 30]}


def choose(measured: dict[str, tuple], colours: list) -> None:
    pairs = sorted((entry, role) for role, rgb in measured.items() for entry in c104.ranked(rgb, colours))
    chosen, used = {}, set()
    for entry, role in pairs:
        if role not in chosen and entry[1] not in used:
            chosen[role] = entry
            used.add(entry[1])
    print("\n| 図の色（役） | 場所 | 測った値 | 選んだ色 | ΔE00 | 近い順（上位4） |\n| --- | --- | --- | --- | --- | --- |")
    for role, rgb in measured.items():
        order = c104.ranked(rgb, colours)[:4]
        delta, code, label, _ = chosen[role]
        moved = "" if order[0][1] == code else "（分けた）"
        print(f"| {role} | {', '.join(str(c104.SLITS.index(s) + 1) for s in ROLES[role])} | {c104.three(rgb)} | {code} {label}{moved} | {delta:.1f} | " + " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order) + " |")


if __name__ == "__main__":
    colours = c104.catalogue()
    both = {r: [] for r in ROLES}
    for title, (path, corner, ends) in PAGES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        got = {s: c104.core(page, corner, ends, s) for s in c104.SLITS}
        print(f"\n## {title}\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
        for place, slit in enumerate(c104.SLITS, 1):
            print(f"| {place} | {slit} | {c104.three(got[slit].mean(0))} | {c104.three(np.median(got[slit], axis=0))} |")
        for r, slits in ROLES.items():
            both[r].append(np.concatenate([got[s] for s in slits]))
        choose({r: tuple(v[-1].mean(0)) for r, v in both.items()}, colours)
    print("\n## 2つの頁を合わせて（これを S と Z の見本配色にする）")
    choose({r: tuple(np.concatenate(v).mean(0)) for r, v in both.items()}, colours)
