"""アプリの十六金剛ねじり組の絵を、2 冊の写真 3 枚と並べる（Task 104 の 2-8）。絵は `.build/task104/peek/`（git の外。写真は本のもの）。

    sh Scripts/task104/shoot.sh <Kumihimo.app> <UDID>                 # .build/task104/shots/ に撮る
    .build/task075/venv/bin/python Scripts/task104/beside.py          # textbook-z.png, textbook-s.png, recipe.png

配色は写真の糸の色にいちばん近い 30 色で、形だけを比べるため。見本配色（「組みはじめ」の図の色）の絵も下に並べる。
**どの絵も、いちばん広い所の幅を同じに揃え、地（組みはじめ）が左。**
「1 回転 ÷ 幅」は、幅の波（広い所と狭い所）を Task 103 の `photo.py` の `girth` で合わせて読む。**アプリの絵ではカードだけで読む**: 3D は遠近で
端が細り、波の長さも左右で変わる。教科書の写真の幅の波は、地の白と白い糸が近いので、Task 103 の縁の取り方のまま。
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task103"))
import photo as ph  # noqa: E402

OUT = os.environ.get("OUT", ".build/task104")
SHOTS, PEEK = os.path.join(OUT, "shots"), os.path.join(OUT, "peek")
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
APART = 12                              # 地の色からこれだけ離れた画素が紐
WIDE, LONG, PAD = 150, 1500, 8          # px


def said(u: ph.Upright, turns: tuple[float, float] = (1.4, 3.2)) -> tuple[str, float]:
    p, _, a, b = ph.girth(u, turns)
    return f"1 回転 ÷ 幅 {p / a:.2f}、幅の最大 ÷ 最小 {a / b:.2f}", 2 * a


def photo(u: ph.Upright) -> tuple[str, Image.Image]:
    text, wide = said(u)
    mid, half = u.rgb.shape[1] // 2, int(0.62 * wide)
    im = Image.fromarray(u.rgb[::-1, mid - half:mid + half + 1].clip(0, 255).astype(np.uint8)).rotate(-90, expand=True)
    k = WIDE / wide
    return text, im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS).crop((0, 0, LONG, int(im.height * k)))


def app(name: str, share: float) -> tuple[str, Image.Image]:
    """(読み、紐の帯)。`share`: 画面の真ん中のこれだけを使う（3D は遠近で端が細る）。"""
    a = np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(float)
    side = int((1 - share) / 2 * a.shape[1])
    a = a[:, side:a.shape[1] - side]
    ground = a[:, :4].mean(1)[:, None]                                  # 行ごとの地。紐の行だけ、下で上の行の地に替える
    rows = np.flatnonzero((np.abs(a - np.median(a, axis=1, keepdims=True)).max(2) > APART).mean(1) > 0.35)
    runs = np.split(rows, np.flatnonzero(np.diff(rows) > 6) + 1)
    top, bottom = max(((r[0], r[-1]) for r in runs), key=lambda r: r[1] - r[0])
    reach = int(0.35 * (bottom - top))
    top, bottom = top - reach, bottom + reach                           # 狭い所で測った帯を、広い所まで
    ground = a[top - 6:top].reshape(-1, 3).mean(0)
    on = np.abs(a[top:bottom] - ground).max(2) > APART
    upper = np.array([np.flatnonzero(c)[0] if c.any() else np.nan for c in on.T])
    lower = np.array([np.flatnonzero(c)[-1] + 1 if c.any() else np.nan for c in on.T])
    u = ph.Upright(np.zeros((len(upper), 3, 3)), ph.nd.median_filter(lower - upper, 5))
    text, wide = said(u)
    mid, half = top + int(round(np.nanmean(upper + lower) / 2)), int(0.62 * wide)
    im = Image.fromarray(a[mid - half:mid + half + 1].astype(np.uint8))
    k = WIDE / wide
    return text, im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS).crop((0, 0, min(LONG, int(im.width * k)), int(im.height * k)))


def drawn(name: str) -> bool:
    """撮った画面に紐が出ているか: 色か濃さのある画素が半分を超える行が、紐の太さぶんある（文字の行はまばらで、地は淡い灰）。"""
    a = np.asarray(Image.open(os.path.join(SHOTS, name)).convert("RGB")).astype(int)
    a = a[:, int(a.shape[1] * 0.04):int(a.shape[1] * 0.96)]
    inked = ((a.max(2) - a.min(2) > 18) | (a.max(2) < 215)).mean(1) > 0.5                  # 白い糸は地と見分けないので、半分あればよい
    return int(inked.sum()) > 0.03 * a.shape[1]


def sheet(rows: list[tuple[str, Image.Image]], name: str) -> None:
    font = ImageFont.truetype(FONT, 20)
    out = Image.new("RGB", (max(im.width for _, im in rows) + 2 * PAD, sum(im.height + 30 + PAD for _, im in rows) + PAD), "white")
    draw, y = ImageDraw.Draw(out), PAD
    for text, im in rows:
        draw.text((PAD, y), text, fill=(20, 20, 20), font=font)
        out.paste(im, (PAD, y + 28))
        y += im.height + 30 + PAD
        print("  " + text)
    out.save(os.path.join(PEEK, name))
    print(name)


def main() -> None:
    os.makedirs(PEEK, exist_ok=True)
    for name, title, u, short in (("textbook-z", "教科書 p.88 の写真", ph.textbook(88), "z"), ("textbook-s", "教科書 p.89 の写真", ph.textbook(89), "s"),
                                  ("recipe", "レシピ本 p.20 の写真", ph.photo(), "recipe")):
        read, im = photo(u)
        rows = [(f"{title}: {read}", im)]
        rows.append(("アプリの 3D（写真に近い色）、初めの向き、0.65 倍", app(f"{short}-solid.png", 0.7)[1]))
        read, im = app(f"{short}-card.png", 0.94)
        rows.append((f"アプリのカード（写真に近い色）: {read}", im))
        if short != "recipe":
            rows.append(("アプリのカード、見本配色（「組みはじめ」の図の色）", app(f"{short}-book-card.png", 0.94)[1]))
        sheet(rows, f"{name}.png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["drawn"]:
        raise SystemExit(0 if drawn(sys.argv[2]) else 1)
    main()
