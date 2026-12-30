"""Task 138: a dan of the 金剛 braids in the books' photos, read by `reading.py` (proved on the solves by `check.py`).

    .build/task075/venv/bin/python Scripts/task138/photos.py            # the table; .build/task138/read.json
    .build/task075/venv/bin/python Scripts/task138/photos.py marks      # the photos laid straight with a mark where the reading has every 目, .build/task138/peek/marks-*.png

The photos are the books' (outside git: `.build/task129/photo/`, `task130/photo/`, `task137/photo/`, `task138/photo/`), straightened by Task 129's `photo`. Of 17 (十六金剛返し) only the plain
parts are read: from 0.5 of a width past one turn to 0.5 before the next, those that lean the other way mirrored, all as one.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task129"))
import base  # noqa: E402
import read_photos as r129  # noqa: E402

sys.path.append(_HERE)
import reading as rd  # noqa: E402

lk, Shot = r129.lk, r129.Shot
BUILD = os.path.join(base.fa.REPO, ".build")
HOME = os.path.join(BUILD, "task138")
R22, R10 = os.path.join(BUILD, "task129", "photo", "r22-000.jpg"), os.path.join(HOME, "photo", "r10-000.jpg")
T = lambda task, page: os.path.join(BUILD, f"task{task}", "photo", f"t-{page}.jpg")  # noqa: E731
# the key's second letter: S or Z; hands a dan
SHOTS = {"16S": (Shot("レシピ本 p.20 の 15（十六 S）", R22, (700, 60, 880, 1010), True, "recipe", "S", "recipe"), 4),
         "16Z": (Shot("レシピ本 p.20 の 16（十六 Z）", R22, (410, 60, 590, 1010), True, "recipe", "Z", "recipe"), 4),
         "17": (Shot("レシピ本 p.20 の 17（十六返しの一様な所）", R22, (985, 60, 1130, 1010), True, "recipe", "S", "recipe"), 4),
         "t16S": (Shot("教科書 p.45 の頭（十六 S）", T(129, "045"), (0, 745, 2700, 935), False, "textbook", "S", "figure"), 4),
         "t16Z": (Shot("教科書 p.44 の頭（十六 Z）", T(129, "044"), (950, 745, 2700, 935), False, "textbook", "Z", "figure"), 4),
         "t12S": (Shot("教科書 p.41 の頭（十二 S）", T(130, "041"), (0, 720, 2780, 935), False, "textbook", "S", "figure"), 3),
         "t12Z": (Shot("教科書 p.40 の頭（十二 Z）", T(130, "040"), (980, 720, 2850, 950), False, "textbook", "Z", "figure"), 3),
         "8S": (Shot("レシピ本 p.8 の 7（八つ S）", R10, (1265, 1250, 1445, 1836), True, "recipe", "S", "recipe"), 2),
         "8Za": (Shot("レシピ本 p.8 の 8 a（八つ Z）", R10, (980, 1060, 1160, 1836), True, "recipe", "Z", "recipe"), 2),
         "8Zb": (Shot("レシピ本 p.8 の 8 b（八つ Z）", R10, (715, 1130, 895, 1836), True, "recipe", "Z", "recipe"), 2),
         "t8S": (Shot("教科書 p.37 の頭（八つ S）", T(130, "037"), (0, 775, 2840, 970), False, "textbook", "S", "figure"), 2),
         "t8Z": (Shot("教科書 p.36 の頭（八つ Z）", T(130, "036"), (1000, 765, 2990, 935), False, "textbook", "Z", "figure"), 2)}
r129.SHOTS.update({k: v[0] for k, v in SHOTS.items()})
AWAY = 0.5


def turns() -> list[float]:
    """Where 17 turns: Task 137's own reading, whose modules want a process of their own."""
    import subprocess
    code = ("import runpy, sys; sys.path.insert(0, 'Scripts/task137'); p = runpy.run_path('Scripts/task137/read_photos.py', run_name='r137'); r = p['reader'](); "
            "r.SHOTS['r17'] = r.Shot('', 'r22-000.jpg', (985, 60, 1130, 1010), True, 'recipe', 'S', 'recipe'); print(*p['read'](r.photo('r17').rgb)['turns'])")
    out = subprocess.run([sys.executable, "-c", code], cwd=base.fa.REPO, capture_output=True, text=True, check=True).stdout
    return [float(v) for v in out.split()]


def pieces(k: str, share: float) -> tuple[list[np.ndarray], int, float]:
    """(the strips to read, + or - , the width in px)."""
    r129.SHARE = share
    st = r129.photo(k)
    r129.SHARE = 0.5
    if k != "17":
        return [st.rgb], 1 if SHOTS[k][0].braid == "S" else -1, st.width
    long, at = st.rgb.shape[1] / lk.ROWS, SHOTS[k][2]
    ends = [0.0 - AWAY, *at, long + AWAY]
    out = []
    for j, (a, b) in enumerate(zip(ends, ends[1:])):
        cut = st.rgb[:, int((a + AWAY) * lk.ROWS):int((b - AWAY) * lk.ROWS)]
        if cut.shape[1] > 1.2 * lk.ROWS:
            out.append((j % 2, cut))
    ways = [[c if j == rises else c[::-1] for j, c in out] for rises in (0, 1)]      # one kind of part rises to the right, the other is mirrored: which, the 目 say
    return max(ways, key=lambda p: rd.dan(p, 1, SHOTS[k][1]).fit), 1, st.width


def colours(rgb: np.ndarray, d: rd.Dan) -> float:
    """The colours' period / width by Task 129's reading; it may take twice the period for it, which the 目's own turn (`d`) tells."""
    long = r129.period(r129.lk.Straight(rgb, 0.0, (0.0, 0.0)))
    return long / max(1, round(long / d.period))


def read(job: tuple[str, float, str, list[float] | None]) -> tuple[rd.Dan, float, float, float]:
    np.seterr(all="ignore")
    k, share, part, at = job
    if at is not None:
        SHOTS[k] = (*SHOTS[k][:2], at)
    p, sign, w = pieces(k, share)
    if part != "all":
        if len(p) > 1:
            p = p[::2] if part == "first" else p[1::2]
        else:
            n = p[0].shape[1] // 2
            p = [p[0][:, :n] if part == "first" else p[0][:, n:]]
    d = rd.dan(p, sign, SHOTS[k][1])
    long = float("nan") if len(p) > 1 else colours(p[0], d)
    return d, w, long, 180.0 * d.along / long


def main() -> None:
    at = turns()
    print("17 の返し目（幅の何倍の所か）:", "・".join(f"{v:.2f}" for v in at), "\n")
    ways = [(0.5, "all"), (0.5, "first"), (0.5, "second"), (0.25, "all"), (0.75, "all")]
    jobs = [(k, s, p, at if k == "17" else None) for k in SHOTS for s, p in ways]
    with ProcessPoolExecutor(5) as pool:
        got = list(pool.map(read, jobs))
    print("| 写真 | 幅（px） | 1段 ÷ 幅 | 前半・後半 | 輪郭を 1/4・3/4 に取ると | 色の周期 ÷ 幅 | 1段の角（180° × 1段 ÷ 色の周期） | 前半・後半 | 目の並びから直に読んだ角 | 目の重なり |\n|---|---|---|---|---|---|---|---|---|---|")
    out = {}
    for j, k in enumerate(SHOTS):
        a, f, s, lo, hi = got[5 * j:5 * j + 5]
        print(f"| {SHOTS[k][0].title} | {a[1]:.1f} | **{a[0].along:.3f}** | {f[0].along:.3f}・{s[0].along:.3f} | {lo[0].along:.3f}・{hi[0].along:.3f} | {a[2]:.3f} | **{a[3]:.1f}°** | {f[3]:.1f}・{s[3]:.1f} | {a[0].turn:+.1f}° | {a[0].fit:.2f} |")
        out[k] = dict(along=a[0].along, turn=a[3], period=a[2], width=a[1])
    json.dump(out, open(os.path.join(HOME, "read.json"), "w"))


def marks() -> None:
    """The middle 10 widths or so of each photo of sixteen and eight threads, four times as large, a ring where the lattice read has each 目; a hand's 目 (a band's) in one colour."""
    at = turns()
    ink = ((255, 0, 0), (0, 0, 255), (0, 0, 0), (255, 255, 255))
    font = ImageFont.truetype(lk.d97.FONT, 20)
    for name, keys in (("16", ("16S", "16Z", "17")), ("8", ("8S", "8Za", "8Zb")), ("t", ("t16S", "t16Z", "t12S", "t12Z"))):
        rows = []
        for k in keys:
            SHOTS[k] = (*SHOTS[k][:2], at)
            p, sign, _ = pieces(k, 0.5)
            d = rd.dan(p, sign, SHOTS[k][1])
            for rgb in (p[:3] if len(p) > 1 else p[:1]):
                rgb = rgb[:, :int(7 * lk.ROWS)] if len(p) == 1 else rgb
                im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((rgb.shape[1] * 2, rgb.shape[0] * 2), Image.Resampling.BICUBIC)
                plain, dr = im.copy(), ImageDraw.Draw(im)
                for x, y, h in rd.eyes(rgb, d, SHOTS[k][1]):
                    c = (x * 2 * lk.ROWS, y * 2 * lk.ROWS)
                    dr.ellipse([c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7], outline=ink[int(h)], width=3)
                rows.append((f"{SHOTS[k][0].title}　1段 ÷ 幅 {d.along:.3f}", plain, im))
        out = Image.new("RGB", (max(i.width for _, i, _ in rows), sum(2 * i.height + 32 for _, i, _ in rows)), "white")
        y = 0
        for t, a, b in rows:
            ImageDraw.Draw(out).text((4, y), t, fill=(0, 0, 0), font=font)
            out.paste(a, (0, y + 28))
            out.paste(b, (0, y + 30 + a.height))
            y += 2 * a.height + 32
        os.makedirs(os.path.join(HOME, "peek"), exist_ok=True)
        out.save(os.path.join(HOME, "peek", f"marks-{name}.png"))
        print(os.path.join(HOME, "peek", f"marks-{name}.png"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    marks() if sys.argv[1:] == ["marks"] else main()
