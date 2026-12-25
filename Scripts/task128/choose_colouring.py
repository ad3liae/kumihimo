"""綾杉組の見本配色を、教科書 p.76 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 128 の段階2）。

測り方と選び方は Task 126 の `choose_colouring.py` のまま（台の外に描いてある糸玉の中、中心から 11 画素まで、600 dpi。糸の線も並べて測る。`docs/colours.md` の30色から CIEDE2000 で
いちばん近い色、同じ色に集まったら分ける）。黒い糸玉には彩度が無いので、糸玉の中心は、彩度ではなく地の色から離れた画素で取る（`centre`）。

    .build/task075/venv/bin/python Scripts/task128/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring126", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task126", "choose_colouring.py"))
c126 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c126)
cc = c126.cc

PAGE = ".build/task128/photo/t-076.jpg"
# アプリの場所 1〜12 → 糸玉の中心のおよそ（頁の画素）。1面 左→右、3面 右→左
c126.BALLS = {1: (629, 2215), 2: (697, 2174), 3: (771, 2148), 4: (957, 2150), 5: (1031, 2179), 6: (1098, 2221), 7: (1094, 2825), 8: (1027, 2866), 9: (952, 2894), 10: (764, 2892), 11: (689, 2862), 12: (622, 2820)}
c126.MIDDLE = (862, 2520)
GROUND = np.array([239.0, 230.0, 218.0])        # 図の地の色
ROLES = {"黒（1面の左の3本と、3面の右の3本）": [1, 2, 3, 7, 8, 9], "桃（1面の右の3本と、3面の左の3本）": [4, 5, 6, 10, 11, 12]}


def centre(page: np.ndarray, at: tuple[int, int]) -> tuple[int, int]:
    x, y = at
    for size in (32, 30, 26):
        box = page[y - size:y + size + 1, x - size:x + size + 1]
        yy, xx = np.nonzero(np.abs(box - GROUND).max(axis=-1) > 60)
        x, y = int(round(x - size + np.median(xx))), int(round(y - size + np.median(yy)))
    return x, y


def line(page: np.ndarray, place: int) -> np.ndarray:
    """糸の線の芯: 糸玉から真ん中へ 25〜60% の所、幅 ±3 画素。線の真ん中は、白い台からの暗さの重心で取る。"""
    a, b = np.array(centre(page, c126.BALLS[place]), float), np.array(c126.MIDDLE, float)
    long = np.hypot(*(b - a))
    along = (b - a) / long
    side = np.array([-along[1], along[0]])
    out = []
    for v in np.arange(0.25 * long, 0.6 * long):
        across = np.arange(-14, 15)
        p = a + v * along + across[:, None] * side
        q = page[np.rint(p[:, 1]).astype(int), np.rint(p[:, 0]).astype(int)]
        dark = np.clip(235.0 - q.min(axis=-1), 0.0, None)
        c = int(round((dark * across).sum() / max(dark.sum(), 1.0)))
        out.append(q[max(c + 14 - 3, 0):c + 14 + 4])
    return np.concatenate(out) / 255.0


c126.centre, c126.line = centre, line

if __name__ == "__main__":
    colours = cc.catalogue()
    page = np.asarray(Image.open(PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | 糸玉の中心 | 糸玉の平均 | 中央値 | 糸の線の平均 |\n| --- | --- | --- | --- | --- |")
    for place in c126.BALLS:
        px = c126.ball(page, place)
        print(f"| {place} | {centre(page, c126.BALLS[place])} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} | {cc.three(line(page, place).mean(0))} |")
    cc.choose({r: tuple(np.concatenate([c126.ball(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
    print("\n## 同じ図の糸の線（比べるため）")
    cc.choose({r: tuple(np.concatenate([line(page, p) for p in places]).mean(0)) for r, places in ROLES.items()}, colours)
