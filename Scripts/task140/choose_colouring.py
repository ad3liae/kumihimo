"""十二金剛返し組の見本配色を決めるために、教科書 p.42 の「組みはじめ」の図の糸の色を測り、十二金剛組 S・Z の図（p.41・p.40）と比べる（Task 140 の段階2）。

測り方と選び方は Task 130 の `choose_colouring.py` のまま。

    .build/task075/venv/bin/python Scripts/task140/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring130", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task130", "choose_colouring.py"))
_130 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_130)
c104 = _130.c104
PAGES = {"p.42（返し）": (".build/task140/photo/t-042.jpg", (400, 1540), {                                # スリット → 線の端（下の左上の角からの画素、600 dpi）
    1: (262, 191), 2: (317, 158), 6: (579, 134), 7: (639, 155), 12: (822, 429), 13: (822, 496), 17: (691, 726), 18: (634, 764), 22: (375, 787), 23: (313, 760), 28: (133, 490), 29: (133, 422)}), **_130.PAGES}


if __name__ == "__main__":
    colours = c104.catalogue()
    for title, (path, corner, ends) in PAGES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        got = {s: c104.core(page, corner, ends, s) for s in c104.SLITS}
        print(f"\n## {title}")
        print("スリットごとの平均: " + "、".join(f"{s} {c104.three(got[s].mean(0))}" for s in c104.SLITS))
        _130.choose({r: tuple(np.concatenate([got[s] for s in slits]).mean(0)) for r, slits in _130.ROLES.items()}, colours)
