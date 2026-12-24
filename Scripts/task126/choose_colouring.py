"""江戸源氏組の見本配色を、教科書 p.74 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 126 の段階2）。

丸台の図なので、台の外に描いてある糸玉の中（中心から 11 画素まで、600 dpi）を測る（Task 067 の丸台の組みと同じ所）。糸の線も並べて測る。選び方は Task 123 の `choose_colouring.py` のまま
（`docs/colours.md` の30色から CIEDE2000 でいちばん近い色。同じ色に集まったら分ける）。

    .build/task075/venv/bin/python Scripts/task126/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring123", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task123", "choose_colouring.py"))
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

PAGE = ".build/task126/photo/t-074.jpg"
# アプリの場所 1〜12 → 糸玉の中心のおよそ（頁の画素）。1面 左・右、4面 奥→手前、3面 右・左、2面 手前→奥
BALLS = {1: (1022, 1866), 2: (1455, 1866), 3: (1740, 2177), 4: (1737, 2278), 5: (1735, 2380), 6: (1740, 2480), 7: (1447, 2790), 8: (1020, 2790), 9: (735, 2474), 10: (722, 2372), 11: (724, 2272), 12: (738, 2172)}
MIDDLE = (1237, 2328)
ROLES = {"黄（1面、太い糸）": [1, 2], "紫（3面、太い糸）": [7, 8], "青緑（2・4面、細い糸）": [3, 4, 5, 6, 9, 10, 11, 12]}
R = 11


def centre(page: np.ndarray, at: tuple[int, int]) -> tuple[int, int]:
    """糸玉の色の付いた画素の重心（始めの点から 45 画素の中、線の分は半径で落ちる）。"""
    x, y = at
    for size in (45, 30, 26):
        box = page[y - size:y + size + 1, x - size:x + size + 1]
        on = box.max(axis=-1) - box.min(axis=-1) > 70
        yy, xx = np.nonzero(on)
        x, y = int(round(x - size + np.median(xx))), int(round(y - size + np.median(yy)))
    return x, y


def ball(page: np.ndarray, place: int) -> np.ndarray:
    x, y = centre(page, BALLS[place])
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    on = xx ** 2 + yy ** 2 <= R * R
    return page[y + yy[on], x + xx[on]] / 255.0


def line(page: np.ndarray, place: int) -> np.ndarray:
    """糸の線の芯: 糸玉から真ん中へ 25〜60% の所、幅 ±3 画素。"""
    a, b = np.array(centre(page, BALLS[place]), float), np.array(MIDDLE, float)
    long = np.hypot(*(b - a))
    along = (b - a) / long
    side = np.array([-along[1], along[0]])
    s = np.arange(0.25 * long, 0.6 * long)
    out = []
    for v in s:                                                         # 線の真ん中を、線を横切る向きの彩度の重心で取る
        across = np.arange(-14, 15)
        p = a + v * along + across[:, None] * side
        q = page[np.rint(p[:, 1]).astype(int), np.rint(p[:, 0]).astype(int)]
        sat = q.max(axis=-1) - q.min(axis=-1)
        c = int(round((sat * across).sum() / max(sat.sum(), 1.0)))
        out.append(q[max(c + 14 - 3, 0):c + 14 + 4])
    return np.concatenate(out) / 255.0


if __name__ == "__main__":
    colours = cc.catalogue()
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | 糸玉の中心 | 糸玉の平均 | 中央値 | 糸の線の平均 |\n| --- | --- | --- | --- | --- |")
    for place in BALLS:
        px = ball(page, place)
        print(f"| {place} | {centre(page, BALLS[place])} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} | {cc.three(line(page, place).mean(0))} |")
    cc.choose({r: tuple(np.concatenate([ball(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
    print("\n## 同じ図の糸の線（比べるため）")
    cc.choose({r: tuple(np.concatenate([line(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
