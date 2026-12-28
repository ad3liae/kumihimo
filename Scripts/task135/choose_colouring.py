"""丸唐組と平唐組の見本配色（どちらもレシピ本の配色 b: 105 と 158）を、p.21 の写真の糸の色から30色で選ぶ（Task 135 の段階2）。

写真 19 b と 20 b の紐（まっすぐに直した帯、`read_photos.photo`）の画素を、黄（赤が青より 0.20 より多く勝つ）と水色（青が赤より 0.12 より多く勝つ）に分け、色ごとに、目の縁の混ざった画素を
落として（2 画素はがす）平均を取る。紐の片側は紐自身の陰なので、明るい側の半分（紐の幅の、光の当たる側）だけの平均と、さらにその明るい半分の平均でも選び、同じ色になるかを見る。
30色から CIEDE2000 でいちばん近い色を選ぶのは Task 102・104・131 と同じ。写真は git の外。

    .build/task075/venv/bin/python Scripts/task135/choose_colouring.py    # リポジトリの根から
"""
import os
import subprocess
import sys

import numpy as np
from scipy.ndimage import binary_erosion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "colours"))


def three(v) -> str:
    return ", ".join(f"{c:.2f}" for c in v)


def of(title: str, rgb: np.ndarray) -> None:
    from nearest import catalogue, ranked
    colours = catalogue()
    im = rgb / 255.0
    r, b = im[..., 0], im[..., 2]
    light = im.mean(-1)
    lit = np.zeros(light.shape, bool)
    half = im.shape[0] // 2
    lit[half:] = True                                                   # the page's left side of a cord, lying below here, is the lit one
    if light[:half].mean() > light[half:].mean():
        lit = ~lit
    said = lambda v, n: " / ".join(f"{c} {label} {d:.1f}" for d, c, label, _ in ranked(tuple(v), colours)[:n])  # noqa: E731
    for name, m in {"105（黄）": r - b > 0.20, "158（水色）": b - r > 0.12}.items():
        whole, bright = im[binary_erosion(m, iterations=2)], im[binary_erosion(m, iterations=2) & lit]
        top = bright[bright.mean(-1) >= np.median(bright.mean(-1))]
        print(f"| {title} | {name} | {len(whole):,} | {three(whole.mean(0))} → {said(whole.mean(0), 3)} | {three(bright.mean(0))} → {said(bright.mean(0), 3)} | {three(top.mean(0))} → {said(top.mean(0), 3)} |")


if __name__ == "__main__":
    if os.environ.get("TASK135_ONE"):
        import read_photos as rp
        of(rp.SHOTS["b"].title, rp.photo("b").rgb)
    else:
        print("| 写真 | 糸 | 画素 | 平均 → 近い順（上位3） | 明るい側の半分 | その明るい半分 |\n|---|---|---|---|---|---|", flush=True)
        for braid in ("maru", "hira"):                                  # `base` takes one braid a process
            subprocess.run([sys.executable, __file__], env=dict(os.environ, TASK135=braid, TASK135_ONE="1"), check=True)
