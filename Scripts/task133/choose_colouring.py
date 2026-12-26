"""鎖つなぎ組と八つ土筆組の見本配色を、教科書 p.54・p.56 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 133 の段階2）。

測り方と選び方は Task 126 の `choose_colouring.py` のまま（台の外に描いてある糸玉の中、中心から 11 画素まで、600 dpi。糸の線も並べて測る。`docs/colours.md` の30色から CIEDE2000 で
いちばん近い色、同じ色に集まったら分ける）。2つの図は同じ桃と青緑で刷ってあるので、合わせた平均でも選び、それを両方の見本配色にする。

    .build/task075/venv/bin/python Scripts/task133/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring126", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task126", "choose_colouring.py"))
c126 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c126)
cc = c126.cc

# アプリの場所 1〜8 → 糸玉の中心のおよそ（頁の画素）。1面の中央から時計回り。桃の2本の場所
FIGURES = {
    "鎖つなぎ組（p.54）": (".build/task133/photo/t-054.jpg", (1243, 2324), (1, 5), {
        1: (1247, 1785), 2: (1654, 1980), 3: (1778, 2327), 4: (1578, 2738), 5: (1244, 2856), 6: (838, 2665), 7: (712, 2320), 8: (905, 1909)}),
    "八つ土筆組（p.56）": (".build/task133/photo/t-056.jpg", (856, 2506), (2, 6), {
        1: (859, 2109), 2: (1162, 2251), 3: (1252, 2511), 4: (1101, 2815), 5: (853, 2900), 6: (554, 2759), 7: (462, 2501), 8: (606, 2197)}),
}

if __name__ == "__main__":
    colours, both = cc.catalogue(), {"桃": [], "青緑": []}
    for title, (path, c126.MIDDLE, pink, c126.BALLS) in FIGURES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        print(f"\n## {title}\n\n| 場所 | 糸玉の中心 | 糸玉の平均 | 中央値 | 糸の線の平均 |\n| --- | --- | --- | --- | --- |")
        of = {"桃": [], "青緑": []}
        for place in c126.BALLS:
            px = c126.ball(page, place)
            of["桃" if place in pink else "青緑"].append(px)
            print(f"| {place} | {c126.centre(page, c126.BALLS[place])} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} | {cc.three(c126.line(page, place).mean(0))} |")
        cc.choose({role: tuple(np.concatenate(px).mean(0)) for role, px in of.items()}, colours)
        for role in both:
            both[role] += of[role]
    print("\n## 2つの図を合わせて（これを両方の見本配色にする）")
    cc.choose({role: tuple(np.concatenate(px).mean(0)) for role, px in both.items()}, colours)
