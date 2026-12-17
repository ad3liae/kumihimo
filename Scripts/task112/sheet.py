"""Task 112: the solves drawn in p.38's colours in slanting light, two rounds long, under the photos; and the drawings read by the photo's own code.

    .build/task075/venv/bin/python Scripts/task112/sheet.py [NAME]       # .build/task112/peek/sheet.png: p.38, the solve from two sides, the recipe book's 17 (another braid of the kind)
    .build/task075/venv/bin/python Scripts/task112/shots.py solve [NAME]  # a round over the width and the stripes' slopes of the drawing, seen from eight sides

The cord lies with 地 at the left and 天 at the right. The drawing is Task 097's (`draw.strip`: every silk a string of balls, Task 093's light).
"""
from __future__ import annotations

import importlib
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import along as al  # noqa: E402
import one  # noqa: E402
import shots as st  # noqa: E402

fr, fa, hd = one.fr, one.fa, one.hd
sys.path.insert(1, os.path.join(fa._SCRIPTS, "task097"))
import draw as dr  # noqa: E402



def light() -> None:
    """Task 093's light for `draw.strip`, loaded while every other task's modules stand aside: many share a name (as Task 103's `picture.shade`)."""
    if "maru_report" in sys.modules:
        return
    ours = os.path.abspath(fa._SCRIPTS)
    away = {k: m for k, m in sys.modules.items() if k != "__main__" and os.path.abspath(getattr(m, "__file__", None) or "/").startswith(ours)}
    for k in away:
        del sys.modules[k]
    path = list(sys.path)
    sys.path[:] = [os.path.join(ours, "task094")] + [q for q in path if not os.path.abspath(q).startswith(ours)]
    importlib.import_module("maru_report")
    mine = sys.modules["maru_report"]
    sys.path[:] = path
    sys.modules.update(away)
    sys.modules["maru_report"] = mine


KARASHI, MOMO = (0.90, 0.76, 0.47), (0.90, 0.60, 0.65)
RECIPE = os.path.join(one.BUILD, "photo", "r22-000.jpg")
SEVENTEEN = (1012, 0, 1122, 1075)       # px of the recipe book's p.20: the cord 17, 十六金剛返し組


def cord_of(name: str) -> tuple[str, fr.Shape, dict]:
    if name in ("app-s", "app-z"):
        return (name, *fr.load(al.APP_S if name == "app-s" else al.APP_Z))
    if name:
        return (name, *fr.load(os.path.join(one.RUNS, name + ".npz")))
    import two
    return two.shortest()


def colours(yarn: np.ndarray) -> np.ndarray:
    return np.where(al.DARK[yarn][:, None], KARASHI, MOMO)


def drawn(sh: fr.Shape, g: dict, deg: float, sections: int, wide: float) -> Image.Image:
    light()
    middle = np.concatenate([sh.chain(f)[:-1] for f in range(sh.silks)]).mean(axis=0) * np.array([0.0, 1.0, 1.0]) if abs(sh.psi) < 1e-9 else np.zeros(3)
    yarn = np.asarray(g["yarn_of"]).astype(int)
    return dr.strip([sh.followed(f, sections) - middle for f in range(sh.silks)], 1.0, colours(yarn), deg, wide, False)


def straight(im: Image.Image, wide: int = st.OUT) -> np.ndarray:
    """The drawing as `shots.photo_strip` gives the photo: 2 x wide rows about the cord's middle; its ragged ends cut off."""
    v = np.asarray(im.convert("RGB"), dtype=float)
    on = np.abs(v - 255.0 * dr.GROUND).sum(axis=2) > 30.0
    rows = np.flatnonzero(on.mean(axis=1) > 0.3)
    mid = int(round(0.5 * (rows[0] + rows[-1])))
    out = np.full((2 * wide, v.shape[1], 3), 200.0)
    a, b = mid - wide, mid + wide
    out[max(0, -a):2 * wide - max(0, b - len(v))] = v[max(0, a):min(len(v), b)]
    return out[:, wide:-wide]


def read_solve(name: str) -> None:
    nm, sh, g = cord_of(name)
    sections = 3 if sh.L / float(g.get("unit", 1.0)) > 10.0 else 8
    got = []
    for deg in range(0, 360, 45):
        strip = straight(drawn(sh, g, float(deg) + 5.0, sections, st.OUT))
        s = st.stripe(strip)
        if "app" in nm:
            """Uniform: no turning back; the slope alone."""
            v = st.lean(s, 100, s.shape[1] - 100)
            print(f"{nm}、{deg + 5}° から: 帯 {v[0]:.0f}°（似かた {v[1]:.2f}）", flush=True)
            got.append((np.nan, v[0], np.nan))
            continue
        r = st.read(strip, f"{nm}、{deg + 5}° から", rounds=None)
        st.halves_of(r["stripe"], "  折り返しごとに")
        down, up = min(r["slopes"]), max(r["slopes"])
        got.append((r["period"], down, up))
    got = np.array(got)
    print(f"{nm}: 8 方向の平均（最小〜最大）: 1 工程 ÷ 幅 {got[:, 0].mean():.2f}（{got[:, 0].min():.2f}〜{got[:, 0].max():.2f}）、S の帯 {got[:, 1].mean():.0f}°（{got[:, 1].min():.0f}〜{got[:, 1].max():.0f}）、Z の帯 "
          f"{got[:, 2].mean():.0f}°（{got[:, 2].min():.0f}〜{got[:, 2].max():.0f}）")


def beside(sh: fr.Shape, g: dict, photo: np.ndarray) -> tuple[float, int, float, float]:
    """(the side, the column of the photo's strip the solve's first laid there is most like, the likeness of the stripes over two rounds, the likeness with the photo the other end up) of the view
    most like the photo's left part (p.38's regular one)."""
    best, other = (-2.0, 0.0, 0), -2.0
    for end in (True, False):
        strip = photo[::-1, ::-1] if end else photo
        s = st.stripe(strip)
        half = s[:, s.shape[1] // 2:] if end else s[:, : s.shape[1] // 2]
        base = s.shape[1] // 2 if end else 0
        for deg in range(0, 360, 10):
            v = st.stripe(straight(drawn(sh, g, float(deg), 3, st.OUT)))
            n = min(v.shape[1], int(round(2.0 * 4.0 * st.OUT)))
            v = v[:, :n] - v[:, :n].mean()
            for x in range(0, half.shape[1] - n, 6):
                w = half[:, x:x + n] - half[:, x:x + n].mean()
                like = float((v * w).sum() / math.sqrt((v * v).sum() * (w * w).sum()))
                if end and like > best[0]:
                    best = (like, float(deg), base + x)
                if not end:
                    other = max(other, like)
    return best[1], best[2], best[0], other


def sheet(name: str) -> str:
    """The photo is turned end for end: at its turnings one からし leaf lies aslant, as in the solve only when the tied end is 地 (the leaf leans the same way turned or not, the edge it lies at does
    not)."""
    nm, sh, g = cord_of(name)
    wide = 150
    photo, _, _ = st.photo_strip()
    deg, at, like, other = beside(sh, g, photo)
    print(f"写真に一番似る側 {deg:g}°、縞の似かた {like:.2f}（写真を回さないと {other:.2f}）")
    turned = photo[::-1, ::-1]
    n = int(round(8.2 * st.OUT))
    ph = Image.fromarray(np.clip(turned[:, at:at + n], 0, 255).astype(np.uint8))
    k = wide / st.OUT
    long = round(n * k)
    items = [("教科書 p.38 の写真（撚り糸かもしれない。180° 回して地を左に）", ph.resize((long, round(ph.height * k)), Image.LANCZOS))]
    for d, text in ((deg, "写真に一番似る側"), (deg + 90.0, "そこから 90° 回した側")):
        im = drawn(sh, g, d, 3, wide)
        items.append((f"解（絹糸 10 本、λ {float(g['lam']):g} D、{text}）", im.crop((wide, 0, wide + long, im.height))))
    re = Image.open(RECIPE).convert("RGB").crop(SEVENTEEN).transpose(Image.Transpose.ROTATE_270)                    # its tassel at the left
    items.append(("レシピ本 p.20 の 17 十六金剛返し組（別の組み方。折り返す模様の形だけを見る）", re.resize((long, round(re.height * long / re.width)), Image.LANCZOS)))
    font = ImageFont.truetype(dr.FONT, 18)
    out = Image.new("RGB", (long + 20, sum(im.height + 34 for _, im in items) + 10), "white")
    d, y = ImageDraw.Draw(out), 6
    for text, im in items:
        d.text((10, y), text, fill="black", font=font)
        out.paste(im, (10, y + 26))
        y += im.height + 34
    path = os.path.join(one.BUILD, "peek", "sheet.png")
    out.save(path)
    print(path)
    return path


if __name__ == "__main__":
    np.seterr(all="ignore")
    sheet(sys.argv[1] if len(sys.argv) > 1 else "")
