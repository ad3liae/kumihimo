"""Task 140: the textbook's heading photo of 十二金剛返し組 (p.42) read: where it turns, a dan / the width, so how many dan each way.

    .build/task075/venv/bin/python Scripts/task140/read_photos.py            # the table; the photo laid straight, .build/task140/peek/_photo42.png (as on the page, the tassel to the right: that end is 地, `ends.py`)
    .build/task075/venv/bin/python Scripts/task140/read_photos.py marks      # that with a ring where the reading has every 目, .build/task140/peek/marks42.png

Nothing new is measured with: the straightening is Task 129's (`photo`), the turns Task 137's (`read`), a dan Task 138's (`reading.py`, proved on solves), read off the plain parts alone, from `AWAY`
of a width past one turn to as much before the next, those that lean the other way mirrored. Only the cord to the right of the yellow disc is read, whose colour the outline could not be told from.
"""
from __future__ import annotations

import os
import runpy
import sys

import numpy as np
from PIL import Image, ImageDraw

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
BUILD = os.path.join(_SCRIPTS, "..", ".build")
HOME = os.path.join(BUILD, "task140")
sys.path.insert(0, os.path.join(_SCRIPTS, "task137"))
_r137 = runpy.run_path(os.path.join(_SCRIPTS, "task137", "read_photos.py"), run_name="read137")
r129 = _r137["reader"]()
sys.path.append(os.path.join(_SCRIPTS, "task138"))
import reading as rd  # noqa: E402

ROWS, HANDS, AWAY = r129.ROWS, 3, 0.5
P = lambda task, page: os.path.join(BUILD, f"task{task}", "photo", f"t-{page}.jpg")  # noqa: E731
r129.SHOTS["t42"] = r129.Shot("教科書 p.42 の頭（十二返し）", P(140, "042"), (1010, 735, 2880, 945), False, "textbook", "S", "figure")
r129.SHOTS["t41"] = r129.Shot("教科書 p.41 の頭（十二 S）", P(130, "041"), (0, 720, 2780, 935), False, "textbook", "S", "figure")


def straight(which: str, share: float = 0.5):
    r129.SHARE = share
    st = r129.photo(which)
    r129.SHARE = 0.5
    return st


def parts(rgb: np.ndarray, turns: np.ndarray) -> list[tuple[float, float]]:
    ends = [-AWAY, *turns, rgb.shape[1] / ROWS + AWAY]
    return [(a + AWAY, b - AWAY) for a, b in zip(ends, ends[1:])]


def pieces(rgb: np.ndarray, turns: np.ndarray, which: slice = slice(None)) -> list[np.ndarray]:
    """The plain parts at least 1.2 widths long; those whose bands fall to the right mirrored: which they are, the 目 say."""
    cut = [(j % 2, rgb[:, int(a * ROWS):int(b * ROWS)]) for j, (a, b) in enumerate(parts(rgb, turns)) if b - a > 1.2][which]
    ways = [[c if j == rises else c[::-1] for j, c in cut] for rises in (0, 1)]
    return max(ways, key=lambda p: rd.dan(p, 1, HANDS).fit)


def main() -> None:
    st = straight("t42")
    os.makedirs(os.path.join(HOME, "peek"), exist_ok=True)
    Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8)).save(os.path.join(HOME, "peek", "_photo42.png"))
    turns = _r137["read"](st.rgb)["turns"]
    gap = np.diff(turns)
    print(f"{r129.SHOTS['t42'].title}: 幅 {st.width:.1f} px、長さは幅の {st.rgb.shape[1] / ROWS:.2f} 倍")
    print("返し目（幅の何倍の所か）: " + "、".join(f"{v:.2f}" for v in turns) + "。間 ÷ 幅: " + "、".join(f"{v:.2f}" for v in gap) + f"（平均 {gap.mean():.2f}、1 工程 ÷ 幅 {2 * gap.mean():.2f}）")
    print("\n| 読み方 | 1 段 ÷ 幅 | 1 段の角（目の並びから） | 目の重なり | 片道の段数（返し目の間 ÷ 1 段） |\n|---|---|---|---|---|")
    ways = [("一様な所を全部", 0.5, slice(None)), ("1 つおき（前の向き）", 0.5, slice(0, None, 2)), ("1 つおき（後の向き）", 0.5, slice(1, None, 2)), ("輪郭を 1/4 に取る", 0.25, slice(None)), ("輪郭を 3/4 に取る", 0.75, slice(None))]
    for what, share, which in ways:
        s = straight("t42", share)
        t = turns * st.width / s.width
        d = rd.dan(pieces(s.rgb, t, which), 1, HANDS)
        print(f"| {what} | {d.along:.3f} | {abs(d.turn):.1f}° | {d.fit:.2f} | {np.diff(t).mean() / d.along:.1f} |")
    s = straight("t41")
    d = rd.dan(s.rgb, 1, HANDS)
    print(f"| 比べ: 教科書 p.41 の頭（十二 S） | {d.along:.3f} | {abs(d.turn):.1f}° | {d.fit:.2f} | — |")


def marks() -> None:
    st = straight("t42")
    turns = _r137["read"](st.rgb)["turns"]
    d = rd.dan(pieces(st.rgb, turns), 1, HANDS)
    ink = ((255, 0, 0), (0, 0, 255), (0, 0, 0))
    big, rows = 2, []
    for a, b in parts(st.rgb, turns):
        if b - a < 1.2:
            continue
        cut = st.rgb[:, int(a * ROWS):int(b * ROWS)]
        flip = max((False, True), key=lambda f: rd.dan(cut[::-1] if f else cut, 1, HANDS).fit)
        cut = cut[::-1] if flip else cut
        im = Image.fromarray(np.clip(cut, 0, 255).astype(np.uint8)).resize((cut.shape[1] * big, ROWS * big), 3)
        plain, dr = im.copy(), ImageDraw.Draw(im)
        for x, y, h in rd.eyes(cut, d, HANDS):
            dr.ellipse([x * big * ROWS - 7, y * big * ROWS - 7, x * big * ROWS + 7, y * big * ROWS + 7], outline=ink[int(h)], width=3)
        rows.append((plain, im))
    out = Image.new("RGB", (sum(p.width + 20 for p, _ in rows), 2 * ROWS * big + 10), "white")
    x = 0
    for p, m in rows:
        out.paste(p, (x, 0))
        out.paste(m, (x, ROWS * big + 10))
        x += p.width + 20
    out.save(os.path.join(HOME, "peek", "marks42.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    marks() if sys.argv[1:] == ["marks"] else main()
