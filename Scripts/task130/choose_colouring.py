"""十二金剛組 S・Z の見本配色を、教科書 p.41・p.40 の「組みはじめ」の図の糸の色から30色で選ぶ（Task 130 の段階2）。

ディスクの図なので糸玉が無く、糸は太い線で刷ってある。測り方と選び方は Task 104・129 の `choose_colouring.py` のまま（線の端から反対の端へ 4〜35% の所の、線の芯の平均。30色から CIEDE2000 で
いちばん近い色、同じ色に集まったら分ける）。S と Z は同じスリットに同じ色が刷ってあるので、2つの頁を合わせた平均でも選び、それを S と Z の見本配色にする。選んだ色どうしの隔たりも書く。

    .build/task075/venv/bin/python Scripts/task130/choose_colouring.py    # リポジトリの根から
"""
import importlib.util
import os

import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location("colouring104", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task104", "choose_colouring.py"))
_104 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_104)

# スリット → 線の端（下の左上の角からの画素、600 dpi）
PAGES = {
    "p.41（S）": (".build/task130/photo/t-041.jpg", (280, 1500), {
        1: (290, 255), 2: (347, 222), 6: (612, 192), 7: (672, 213), 12: (858, 485), 13: (858, 552), 17: (735, 785), 18: (679, 822), 22: (416, 851), 23: (354, 823), 28: (168, 557), 29: (168, 490)}),
    "p.40（Z）": (".build/task130/photo/t-040.jpg", (280, 1500), {
        1: (374, 227), 2: (430, 190), 6: (688, 174), 7: (752, 196), 12: (930, 463), 13: (930, 530), 17: (801, 764), 18: (743, 801), 22: (487, 815), 23: (433, 791), 28: (245, 522), 29: (245, 455)}),
}
SLITS = [1, 2, 6, 7, 12, 13, 17, 18, 22, 23, 28, 29]                                                    # 場所 1 から
ROLES = {"朱": [1, 2, 17, 18], "サーモン": [6, 7, 22, 23], "灰みの藤": [12, 13, 28, 29]}


class c104:                                                                                             # 向かいは 6 つ先（Task 104 の `core` は 16 本の 8 つ先）
    ranked, catalogue, three, HALF, SLITS = staticmethod(_104.ranked), staticmethod(_104.catalogue), staticmethod(_104.three), _104.HALF, SLITS

    @staticmethod
    def core(page, corner, ends, slit):
        a = np.array(ends[slit], float)
        b = np.array(ends[SLITS[(SLITS.index(slit) + 6) % 12]], float)
        long = np.hypot(*(b - a))
        along = (b - a) / long
        side = np.array([-along[1], along[0]])
        s = np.arange(0.04, 0.35, 1.0 / long)[:, None, None] * long
        at = np.array(corner) + a + s * along + np.arange(-c104.HALF, c104.HALF + 1)[None, :, None] * side
        return page[np.rint(at[..., 1]).astype(int), np.rint(at[..., 0]).astype(int)].reshape(-1, 3) / 255


def choose(measured: dict[str, tuple], colours: list) -> None:
    pairs = sorted((entry, role) for role, rgb in measured.items() for entry in c104.ranked(rgb, colours))
    chosen, used = {}, set()
    for entry, role in pairs:
        if role not in chosen and entry[1] not in used:
            chosen[role] = entry
            used.add(entry[1])
    print("\n| 図の色（役） | 場所 | 測った値 | 選んだ色 | ΔE00 | 近い順（上位4） |\n| --- | --- | --- | --- | --- | --- |")
    for role, rgb in measured.items():
        order = c104.ranked(rgb, colours)[:4]
        delta, code, label, _ = chosen[role]
        moved = "" if order[0][1] == code else "（分けた）"
        print(f"| {role} | {', '.join(str(c104.SLITS.index(s) + 1) for s in ROLES[role])} | {c104.three(rgb)} | {code} {label}{moved} | {delta:.1f} | " + " / ".join(f"{c} {n} {d:.1f}" for d, c, n, _ in order) + " |")


if __name__ == "__main__":
    colours = c104.catalogue()
    both = {r: [] for r in ROLES}
    for title, (path, corner, ends) in PAGES.items():
        page = np.asarray(Image.open(path).convert("RGB"), dtype=float)
        got = {s: c104.core(page, corner, ends, s) for s in c104.SLITS}
        print(f"\n## {title}\n\n| 場所 | スリット | 平均 | 中央値 |\n| --- | --- | --- | --- |")
        for place, slit in enumerate(c104.SLITS, 1):
            print(f"| {place} | {slit} | {c104.three(got[slit].mean(0))} | {c104.three(np.median(got[slit], axis=0))} |")
        for r, slits in ROLES.items():
            both[r].append(np.concatenate([got[s] for s in slits]))
        choose({r: tuple(v[-1].mean(0)) for r, v in both.items()}, colours)
    print("\n## 2つの頁を合わせて（これを S と Z の見本配色にする）")
    choose({r: tuple(np.concatenate(v).mean(0)) for r, v in both.items()}, colours)
