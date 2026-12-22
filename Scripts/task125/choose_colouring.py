"""唐八つ組の見本配色を、教科書 p.60 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 125 の段階2）。測り方は Task 123 の `choose_colouring.py` のまま
（線の芯を測り、CIEDE2000 でいちばん近い色。集まったら分ける）。図は2色で、頁の頭の写真も図のとおりの配色で組んである（`read_photos.py colours`）。

    .build/task075/venv/bin/python Scripts/task125/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring123", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task123", "choose_colouring.py"))
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

cc.PAGE, cc.CORNER = ".build/task125/photo/t-000.jpg", (450, 2110)
cc.ENDS = {4: (374, 65), 5: (440, 65), 12: (748, 377), 13: (748, 443), 20: (436, 748), 21: (370, 748), 28: (63, 435), 29: (63, 369)}
ROLES = {"サーモン": [4, 5, 20, 21], "紫": [12, 13, 28, 29]}
PHOTO = {"サーモン": (0.97, 0.62, 0.45), "紫": (0.42, 0.16, 0.45)}      # 頁の頭の写真の糸の、影でない所（`peek.py` の ORANGE・VIOLET）


if __name__ == "__main__":
    colours = cc.catalogue()
    page = np.asarray(Image.open(cc.PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
    for place, slit in enumerate(sorted(cc.ENDS), 1):
        px = cc.core(page, slit)
        print(f"| {place} | {slit} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} |")
    cc.choose({r: tuple(np.concatenate([cc.core(page, s) for s in slits]).mean(0)) for r, slits in ROLES.items()}, colours)
    print("\n## 頁の頭の写真の2色（比べるため）")
    cc.choose(PHOTO, colours)
