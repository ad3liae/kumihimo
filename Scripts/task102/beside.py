"""アプリの角八つ組の絵を、2 冊の写真と並べる（Task 102 の 1-7）。絵は `.build/task102/peek/`（git の外。写真は本のもの）。

アプリの絵は、比較画面の入ったビルド（Release に `SWIFT_ACTIVE_COMPILATION_CONDITIONS=DEBUG` を足したもの）で撮る。
配色は写真の色にいちばん近い 30 色（`--yatsu-kongo-colouring=504,505,…`、場所 1 から）で、形だけを比べるため。

    sh Scripts/task102/shoot.sh <Kumihimo.app> <UDID>                 # .build/task102/shots/ に撮る
    .build/task075/venv/bin/python Scripts/task102/beside.py          # recipe.png, textbook.png

写真のまっすぐの直し方と読み方は Task 101 の `photo.py`・`draw.py` のまま。**どの絵も紐の幅を同じに揃え、地が左。**
「4 段 ÷ 幅」は真ん中の列の色がひと回りする長さを、外形の幅で割ったもの。**アプリの絵ではカードだけで読む**: 3D は遠近で
周期が左右で変わり、並ぶのも 4 回ほどなので、読み違える（試した時は 5.61 と出た）。
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task101"))
import draw as dr  # noqa: E402
import photo as ph  # noqa: E402

SHOTS = ".build/task102/shots"
PEEK = ".build/task102/peek"
APART = 12                              # 地の色からこれだけ離れた画素が紐


def braid(name: str, share: float) -> tuple[Image.Image, float]:
    """(撮った絵の紐の帯（上下に幅の 6% ずつの余白）、紐の幅 px)。`share`: 画面の真ん中のこれだけを使う（3D は遠近で端が細る）。"""
    a = np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(float)
    x0, x1 = int(a.shape[1] * 0.03), int(a.shape[1] * 0.97)
    # 紐は、色のある画素が横いっぱいに続く行の帯。文字の行は途切れる。
    inked = (np.abs(a - np.median(a[:, x0:x1], axis=1, keepdims=True)).max(2) > APART)[:, x0:x1].mean(1)
    rows = np.flatnonzero(inked > 0.35)
    runs = np.split(rows, np.flatnonzero(np.diff(rows) > 6) + 1)
    top, bottom = max(((r[0], r[-1]) for r in runs), key=lambda r: r[1] - r[0])
    side = int((1 - share) / 2 * a.shape[1])
    part = a[:, max(side, x0):min(a.shape[1] - side, x1)]
    back = part[top - 30:top - 20].reshape(-1, 3).mean(0)
    on = np.abs(part[top - 20:bottom + 21] - back).max(2) > APART
    edges = [(np.flatnonzero(c)[0], np.flatnonzero(c)[-1] + 1) for c in on.T if c.any()]
    upper, lower = np.median([e[0] for e in edges]), np.median([e[1] for e in edges])
    width, pad = float(lower - upper), 0.06 * (lower - upper)
    y0, y1 = int(round(top - 20 + upper - pad)), int(round(top - 20 + lower + pad))
    return Image.fromarray(part[y0:y1].astype(np.uint8)), width


def period(im: Image.Image, width: float, which: str) -> float:
    """4 段 ÷ 幅。写真と同じ読みを、紐の幅を `ROWS` 行に揃えた帯に当てる。"""
    pad, scale = int(round((im.height - width) / 2)), ph.ROWS / width
    inside = im.crop((0, pad, im.width, im.height - pad)).resize((int(round(im.width * scale)), ph.ROWS), Image.Resampling.LANCZOS)
    return ph.read(np.asarray(inside).astype(float), ph.ROWS, which).period


def shown(im: Image.Image, width: float) -> Image.Image:
    px = dr.WIDE / width
    im = im.resize((int(round(im.width * px)), int(round(dr.WIDE * 1.12))), Image.Resampling.LANCZOS)
    return im.crop((0, 0, min(dr.LONG, im.width), im.height))


def main() -> None:
    dr.PEEK = PEEK
    os.makedirs(PEEK, exist_ok=True)
    for which, title in (("recipe", "レシピ本 p.5 の写真"), ("textbook", "教科書 p.58 の写真")):
        st = ph.straight(which)
        rows = [(f"{title}: 4 段 ÷ 幅 {ph.read(st.rgb, st.width, which).period:.2f}", dr.photo(which))]
        if which == "recipe":
            rows.append(("アプリの 3D（写真に近い色）、初めの向き", shown(*braid("recipe-solid.png", 0.7))))
            card = braid("recipe-card.png", 0.94)
            rows.append((f"アプリのカード（写真に近い色）: 4 段 ÷ 幅 {period(*card, which):.2f}", shown(*card)))
        else:
            rows.append(("アプリの 3D（写真に近い色）、写真と同じ側（初めの向きから紐の軸まわりに 90°）", shown(*braid("textbook-solid.png", 0.7))))
            rows.append(("アプリの 3D、見本配色（「組みはじめ」の図の色）、初めの向き", shown(*braid("figure-solid.png", 0.7))))
            rows.append(("アプリのカード、見本配色", shown(*braid("figure-card.png", 0.94))))
        dr.sheet(rows, f"{which}.png")


if __name__ == "__main__":
    main()
