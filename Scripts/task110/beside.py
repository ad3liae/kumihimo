"""アプリの十六金剛ねじり組を、2 冊の写真 3 枚・前の形（w = 1、Task 104）と並べる（Task 110 の 1-3）。絵は `.build/task110/peek/`（git の外。写真は本のもの）。

    OUT=.build/task110 sh Scripts/task104/shoot.sh <Kumihimo.app> <UDID>              # .build/task110/shots/ に撮る
    .build/task075/venv/bin/python Scripts/task110/beside.py                          # textbook-z.png, textbook-s.png, recipe.png

読み方も縮尺も Task 104 の `beside.py` のもの（「1 回転 ÷ 幅」と平たさはカードで読む）。前の形は Task 104 が撮った `.build/task104/shots/` のカード。
"""
from __future__ import annotations

import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("beside104", os.path.join(_HERE, "..", "task104", "beside.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
WAS, NOW = ".build/task104/shots", ".build/task110/shots"


def card(folder: str, short: str) -> tuple:
    bs.SHOTS = folder
    return bs.app(f"{short}-card.png", 0.94)


def main() -> None:
    bs.PEEK = ".build/task110/peek"
    os.makedirs(bs.PEEK, exist_ok=True)
    for name, title, u, short in (("textbook-z", "教科書 p.88 の写真", bs.ph.textbook(88), "z"), ("textbook-s", "教科書 p.89 の写真", bs.ph.textbook(89), "s"),
                                  ("recipe", "レシピ本 p.20 の写真", bs.ph.photo(), "recipe")):
        read, im = bs.photo(u)
        rows = [(f"{title}: {read}", im)]
        for folder, which in ((NOW, "今のカード（横の糸 w = 0.5）"), (WAS, "前のカード（w = 1、Task 104）")):
            read, im = card(folder, short)
            rows.append((f"{which}: {read}", im))
        bs.SHOTS = NOW
        rows.insert(2, ("今の 3D、初めの向き、0.65 倍", bs.app(f"{short}-solid.png", 0.7)[1]))
        bs.sheet(rows, f"{name}.png")


if __name__ == "__main__":
    main()
