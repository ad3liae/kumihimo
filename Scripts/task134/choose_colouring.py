"""変わり唐八つ組の見本配色を、教科書 p.62 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 134 の段階2）。測り方は Task 123・125 の `choose_colouring.py` のまま。
隣の唐八つ組（p.60）の同じ図も同じやり方で測り、2つの図が同じ2色で刷ってあるかを見る（同じなら唐八つ組と同じ2色にする）。

    .build/task075/venv/bin/python Scripts/task134/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring125", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task125", "choose_colouring.py"))
c125 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c125)
cc, ROLES = c125.cc, c125.ROLES
# 頁 → 図の左上（600 dpi の画素）。線の端は唐八つ組の図のもの（図の大きさは同じ）
PAGES = {"唐八つ組 p.60": (".build/task134/photo/p-060.jpg", (450, 2110)), "変わり唐八つ組 p.62": (".build/task134/photo/p-062.jpg", None)}


def corner(page: np.ndarray) -> tuple[int, int]:
    """唐八つ組の図との、いちばん重なるずれ（紫とサーモンの線の画素で）。"""
    k, (x0, y0) = np.asarray(Image.open(PAGES["唐八つ組 p.60"][0]).convert("RGB"), dtype=float), PAGES["唐八つ組 p.60"][1]
    coloured = lambda im: (im.max(axis=-1) - im.min(axis=-1) > 60.0).astype(float)  # noqa: E731
    ref = coloured(k[y0:y0 + 820, x0:x0 + 820])
    score = lambda dx, dy, s: (ref[::s, ::s] * coloured(page[y0 + dy:y0 + dy + 820:s, x0 + dx:x0 + dx + 820:s])).sum()  # noqa: E731
    _, dx, dy = max((score(dx, dy, 4), dx, dy) for dx in range(-60, 61, 4) for dy in range(-60, 61, 4))
    _, dx, dy = max((score(a, b, 2), a, b) for a in range(dx - 4, dx + 5) for b in range(dy - 4, dy + 5))
    return x0 + dx, y0 + dy


if __name__ == "__main__":
    colours = cc.catalogue()
    for title, (path, at) in PAGES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        cc.CORNER = at or corner(page)
        print(f"\n## {title}「組みはじめ」の図（左上 {cc.CORNER}）\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
        for place, slit in enumerate(sorted(cc.ENDS), 1):
            px = cc.core(page, slit)
            print(f"| {place} | {slit} | {cc.three(px.mean(0))} | {cc.three(np.median(px, axis=0))} |")
        cc.choose({r: tuple(np.concatenate([cc.core(page, s) for s in slits]).mean(0)) for r, slits in ROLES.items()}, colours)
