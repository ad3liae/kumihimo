"""Task 140: which end of p.42's cord is 天? Its colours alone cannot say: three colours go round in the book's order from one end, and in the other order from the other, whichever cord it is.
The turns can: a hand-over lies over the dan before it and under the dan after it, so its 目 are not the same from the two ends.

    .build/task075/venv/bin/python Scripts/task140/ends.py [NAME]        # the table, and .build/task140/peek/ends.png: two of the photo's turns, and the solve's most like them, for each reading

For each reading (天 to the right as the page lies, or to the left: the photo turned half round) the solve is drawn in the only order of the colours that the photo allows then, begun with each of the
three (the photo's runs are about ten dan and not six, so another pair may stand at its turns), from sixteen sides, shortened along the cord to the photo's dan, and laid on each turn of the photo
where the colours agree best (`alike`'s measure, Task 137's). 天 to the left is the reading in which the colours stand on the disk as p.42's own figure has them.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)                          # a worker is given the parent's paths, on which other tasks' `judge` come first
import judge as jd  # noqa: E402

pk, lk, hd = jd.pk, jd.lk, jd.hd
R, HALF, DAN = pk.R, 1.0, 0.318                    # DAN: the photo's dan / width (`read_photos.py`)
TURNS = (2.975, 6.242, 9.708, 12.875, 16.275)      # its turns, widths from the left as the page lies (`read_photos.py`)
OF = list(dict.fromkeys(hd.FIGURE[y] for y in range(hd.YARNS)))
for _way, _sign in (("left", 1), ("right", -1)):   # which end 天 is at; the colours round the stand as in the figure, or the other way about
    for _by in range(3):
        lk.COLOURINGS[f"{_way}-{_by}"] = tuple(jd.AS[OF[(_sign * (OF.index(hd.FIGURE[y]) + _by)) % 3]] for y in range(hd.YARNS))


def drawn(nm: str, deg: float, colouring: str) -> np.ndarray:
    st = pk.strip(nm, deg, colouring)
    sh, g = pk.load(nm)
    short = DAN / (float(g["lam"]) / WIDE)
    im = Image.fromarray(np.clip(st.rgb, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((int(im.width * short), im.height), Image.LANCZOS)).astype(float)


WIDE = 4.889                                       # the solve's width where it is plain, D (`judge.py along`: 1.025 of 4.768)


def tint(rgb: np.ndarray) -> np.ndarray:
    """Task 137's, less its own mean: these three colours are all of them warm, and without that the reddest place is the one most like any other."""
    q = pk.tint(rgb)[int(0.12 * R):int(0.88 * R), ::2]
    return q - q.mean(axis=(0, 1))


def _job(job: tuple) -> list[tuple[float, int]]:
    from scipy.signal import fftconvolve
    np.seterr(all="ignore")
    nm, deg, col = job
    ph = pk.photo()
    n = ph.shape[1] / R
    left = col.startswith("left")
    a, b, out = tint(ph[::-1, ::-1] if left else ph), tint(drawn(nm, deg, col)), []
    for t in TURNS:
        t = n - t if left else t
        q = a[:, max(0, int((t - HALF) * R / 2)):int((t + HALF) * R / 2)]
        own = np.convolve((b ** 2).sum(axis=(0, 2)), np.ones(q.shape[1]), "valid")
        v = sum(fftconvolve(b[..., c], q[::-1, ::-1, c], mode="valid")[0] for c in range(3)) / np.sqrt((q ** 2).sum() * own)
        out.append((float(v.max()), int(v.argmax()) * 2 + int(HALF * R)))
    return out


def main(nm: str) -> None:
    jobs = [(nm, 22.5 * k, f"{way}-{by}") for way in ("left", "right") for by in range(3) for k in range(16)]
    with ProcessPoolExecutor(3) as pool:
        got = dict(zip(jobs, pool.map(_job, jobs, chunksize=4)))
    ph = pk.photo()
    n, big, w = ph.shape[1] / R, 3, int(2 * HALF * R)
    out = Image.new("RGB", (4 * (w * big + 20), 2 * (R * big + 34)), "white")
    print("| 読み方 | " + " | ".join(f"返し目 {k + 1}" for k in range(5)) + " | 平均 |\n|---|---|---|---|---|---|---|")
    for col0, way in enumerate(("left", "right")):
        cells, sums = [], []
        for k in range(5):
            v, job = max((g[k][0], j) for j, g in got.items() if j[2].startswith(way))
            sums.append(v)
            cells.append(f"{v:.3f}（{job[1]:g}°）")
            if k in (1, 2):
                t = n - TURNS[k] if way == "left" else TURNS[k]
                at, x = got[job][k][1], (2 * col0 + k - 1) * (w * big + 20)
                p = ph[::-1, ::-1] if way == "left" else ph
                for row, (im, what) in enumerate(((p[:, int((t - HALF) * R):][:, :w], f"p.42、天が{'左（回して右に）' if way == 'left' else '右'}、返し目 {k + 1}"), (drawn(*job)[:, max(0, at - w // 2):][:, :w], f"解、{v:.2f}"))):
                    ImageDraw.Draw(out).text((x + 6, row * (R * big + 34) + 4), what, fill=(0, 0, 0), font=pk.FONT)
                    out.paste(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((im.shape[1] * big, R * big), 3), (x, row * (R * big + 34) + 30))
        print(f"| 天が{'左（房と逆の端）' if way == 'left' else '右（房のある端）'} | " + " | ".join(cells) + f" | **{np.mean(sums):.3f}** |")
    path = os.path.join(lk.PEEK, "ends.png")
    out.save(path)
    print(path)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1] if len(sys.argv) > 1 else "silks_step_lam1.85")
