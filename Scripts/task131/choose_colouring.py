"""内記組の見本配色を、レシピ本 p.22 の写真の糸の色から30色で選ぶ（Task 131 の段階2）。

p.68 の「糸の配色と配置」は、場所 3・11 が 144（赤）、7・15 が 169（白）、残りの 12 本が 155。**図の 155 は明るい青で刷ってあるが、写真の糸は紺**なので、写真で測る（作者の指示書「紺・赤・白」）。
写真の画素を、赤（赤が緑より 0.24 より多く勝つ）・白（いちばん暗い色も 0.62 より明るい）・紺（青が赤より 0.10 より多く勝つ）に分け、色ごとに、目の縁の混ざった画素を落として（3 画素はがす）平均を取る。
糸の間の陰で暗く出るので、明るい方から半分だけの平均でも選び、同じ色になるかを見る。30色から CIEDE2000 でいちばん近い色を選ぶのは Task 102・104 と同じ。

写真は本のものなので git の外（`.build/task131/photo/recipe.png`、取り出し方は README）。

    .build/task075/venv/bin/python Scripts/task131/choose_colouring.py    # リポジトリの根から
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "colours"))
from nearest import catalogue, ranked  # noqa: E402

PHOTO = ".build/task131/photo/recipe.png"
PLACES = {"紺": [1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16], "赤": [3, 11], "白": [7, 15]}


def three(v) -> str:
    return ", ".join(f"{c:.2f}" for c in v)


def main() -> None:
    im = np.asarray(Image.open(PHOTO).convert("RGB"), dtype=float) / 255.0
    r, g, b = (im[..., k] for k in range(3))
    inside = (np.cumsum(b - r > 0.10, axis=0) > 0) & (np.cumsum((b - r > 0.10)[::-1], axis=0)[::-1] > 0)            # between the navy's top and bottom in every column: not the paper
    masks = {"紺": (b - r > 0.10) & (im.max(-1) < 0.62), "赤": r - g > 0.24, "白": im.min(-1) > 0.62}
    colours = catalogue()
    print("| 糸 | 場所 | 画素 | 平均 | 近い順（上位4） | 明るい半分の平均 | 近い順（上位2） |\n|---|---|---|---|---|---|---|")
    for name, m in masks.items():
        px = im[binary_erosion(m & inside, iterations=3)]
        light = px.mean(-1)
        top = px[light >= np.median(light)]
        said = lambda rgb, n: " / ".join(f"{c} {label} {d:.1f}" for d, c, label, _ in ranked(tuple(rgb), colours)[:n])  # noqa: E731
        print(f"| {name} | {', '.join(map(str, PLACES[name]))} | {len(px):,} | {three(px.mean(0))} | {said(px.mean(0), 4)} | {three(top.mean(0))} | {said(top.mean(0), 2)} |")


if __name__ == "__main__":
    main()
