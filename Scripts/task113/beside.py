"""アプリの八つ金剛返し組の絵を、教科書 p.38 の頁の頭の写真と並べる（Task 113 の 1-7）。絵は `.build/task113/peek/`（git の外。写真は本のもの）。

    sh Scripts/task113/shoot.sh <Kumihimo.app> <UDID>                 # .build/task113/shots/ に撮る
    .build/task075/venv/bin/python Scripts/task113/beside.py          # textbook.png

**どの絵も、いちばん広い所の幅を同じに揃える。** 写真は Task 112 の `shots.photo_strip` で真っすぐにし、112 の `sheet.py` と同じく左右を返す
（結んだ端が地の側だと、返し目の斜めの目が解と同じ縁に来る）。アプリの絵は右が天。写真に近い色（503・505）と、見本配色（図の色、504・505）を並べる。
1 工程の長さは、紐の真ん中の縞が自分に一番似るずらしで、写真もアプリのカードも 112 の同じコードで読む。
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task112"))
import shots as st  # noqa: E402

SHOTS, PEEK = ".build/task113/shots", ".build/task113/peek"
FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
APART = 12                              # 地の色からこれだけ離れた画素が紐
LONG, PAD = 1500, 8                     # px


def band(name: str, share: float) -> np.ndarray:
    """画面の紐の帯を、写真の帯と同じ大きさ（1 幅 ＝ st.OUT px、幅の 2 倍の高さ）に。`share`: 画面の真ん中のこれだけ（3D は遠近で端が細る）。"""
    a = np.asarray(Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB"), dtype=float)
    side = int((1 - share) / 2 * a.shape[1])
    a = a[:, side:a.shape[1] - side]
    rows = np.flatnonzero((a.max(2) - a.min(2) > 25).mean(1) > 0.5)
    runs = np.split(rows, np.flatnonzero(np.diff(rows) > 6) + 1)
    top, bottom = max(((r[0], r[-1]) for r in runs), key=lambda r: r[1] - r[0])
    reach = int(0.3 * (bottom - top))
    ground = a[top - reach - 4:top - reach].reshape(-1, 3).mean(0)
    on = np.flatnonzero((np.abs(a[top - reach:bottom + reach] - ground).max(2) > APART).any(1)) + top - reach
    wide, mid = on[-1] - on[0] + 1, (on[0] + on[-1]) // 2
    half = min(wide, mid, len(a) - mid)
    im = Image.fromarray(a[mid - half:mid + half].astype(np.uint8))
    k = st.OUT / wide
    im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS)
    out = np.full((2 * st.OUT, im.width, 3), ground)
    v = np.asarray(im, dtype=float)
    at = st.OUT - len(v) // 2
    out[at:at + len(v)] = v
    return out


def main() -> None:
    os.makedirs(PEEK, exist_ok=True)
    photo = st.photo_strip()[0][::-1, ::-1]
    rows = [("教科書 p.38 の写真（左右を返して、左が地）", photo),
            ("アプリの 3D、0.65 倍、写真に近い色（503・505）", band("photo-solid", 0.7)),
            ("アプリのカード、写真に近い色（503・505）", band("photo-card", 0.94)),
            ("アプリの 3D、0.65 倍、見本配色（組みはじめの図の色、504・505）", band("book-solid", 0.7)),
            ("アプリのカード、見本配色", band("book-card", 0.94))]
    font = ImageFont.truetype(FONT, 20)
    high = int(1.3 * st.OUT)
    out = Image.new("RGB", (LONG + 2 * PAD, len(rows) * (high + 30 + PAD) + PAD), "white")
    draw, y = ImageDraw.Draw(out), PAD
    for text, strip in rows:
        draw.text((PAD, y), text, fill=(20, 20, 20), font=font)
        cut = strip[st.OUT - high // 2:st.OUT + high // 2, :LONG]
        out.paste(Image.fromarray(cut.clip(0, 255).astype(np.uint8)), (PAD, y + 28))
        y += high + 30 + PAD
        print(f"{text}: 帯の長さ {strip.shape[1] / st.OUT:.1f} 幅")
    out.save(os.path.join(PEEK, "textbook.png"))


if __name__ == "__main__":
    main()
