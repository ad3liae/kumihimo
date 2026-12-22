"""八つ瀬組の見本配色を、教科書 p.66 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 124 の段階2）。測り方は Task 123 の `choose_colouring.py` のまま
（線の芯を測り、CIEDE2000 でいちばん近い色。集まったら分ける）。図は江戸八つ組と同じ4色で、頁の頭の写真も図のとおりの配色で組んである（`read_photos.py colours`）。

    .build/task075/venv/bin/python Scripts/task124/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring123", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task123", "choose_colouring.py"))
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

cc.PAGE, cc.CORNER = ".build/task124/photo/t-000.jpg", (420, 1360)
cc.ENDS = {4: (434, 330), 5: (502, 330), 12: (812, 636), 13: (812, 703), 20: (500, 1013), 21: (432, 1013), 28: (128, 701), 29: (128, 634)}


if __name__ == "__main__":
    colours = cc.catalogue()
    page = np.asarray(Image.open(cc.PAGE).convert("RGB"), dtype=float)
    print("## 図（組みはじめ）\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
    for place, slit in enumerate(sorted(cc.ENDS), 1):
        px = cc.core(page, slit)
        print(f"| {place} | {slit} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} |")
    cc.choose({r: tuple(np.concatenate([cc.core(page, s) for s in slits]).mean(0)) for r, slits in cc.ROLES.items()}, colours)
    print("\n## 頁の頭の写真の4色（比べるため。Task 123 が p.64 の写真から読んだ値）")
    cc.choose(cc.PHOTO, colours)
