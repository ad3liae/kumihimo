"""十二平唐組の見本配色を、教科書 p.72 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 127 の段階2）。

測り方と選び方は Task 126 の `choose_colouring.py` のまま（台の外に描いてある糸玉の中、中心から 11 画素まで、600 dpi。糸の線も並べて測る。`docs/colours.md` の30色から CIEDE2000 で
いちばん近い色、同じ色に集まったら分ける）。

    .build/task075/venv/bin/python Scripts/task127/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring126", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task126", "choose_colouring.py"))
c126 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c126)
cc = c126.cc

PAGE = ".build/task127/photo/t-072.jpg"
# アプリの場所 1〜12 → 糸玉の中心のおよそ（頁の画素）。1面 左→右、4面 奥・手前、3面 右→左、2面 手前・奥
c126.BALLS = {1: (975, 1881), 2: (1090, 1835), 3: (1387, 1839), 4: (1501, 1887), 5: (1748, 2242), 6: (1741, 2425), 7: (1491, 2760), 8: (1376, 2806), 9: (1079, 2804), 10: (965, 2755), 11: (716, 2415), 12: (723, 2230)}
c126.MIDDLE = (1232, 2322)
ROLES = {"黄（1面と、2・4面）": [1, 2, 3, 4, 5, 6, 11, 12], "青緑（3面の両端）": [7, 10], "紫（3面の中の2本）": [8, 9]}

if __name__ == "__main__":
    colours = cc.catalogue()
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | 糸玉の中心 | 糸玉の平均 | 中央値 | 糸の線の平均 |\n| --- | --- | --- | --- | --- |")
    for place in c126.BALLS:
        px = c126.ball(page, place)
        print(f"| {place} | {c126.centre(page, c126.BALLS[place])} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} | {cc.three(c126.line(page, place).mean(0))} |")
    cc.choose({r: tuple(np.concatenate([c126.ball(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
    print("\n## 同じ図の糸の線（比べるため）")
    cc.choose({r: tuple(np.concatenate([c126.line(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
