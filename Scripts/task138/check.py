"""Task 138: the reading of `reading.py` on solves of known dan, drawn as the photos show the cord (their size, their ground, their colours) and straightened by Task 129's `photo`.

    .build/task075/venv/bin/python Scripts/task138/check.py 129 silks_least_free_lam2 silks_least_free_lam2.6 ...      # Task 129's solves (sixteen threads)
    .build/task075/venv/bin/python Scripts/task138/check.py 129 short NAME ...                                         # off four pieces of 2 widths, as the photo of 十六金剛返し has them
    .build/task075/venv/bin/python Scripts/task138/check.py 130 ...                                                    # Task 130's (twelve)
    .build/task075/venv/bin/python Scripts/task138/check.py 130 yatsu-kongo-s-8@task097                                 # an export; 八つ金剛 S's section is four dans

A process reads the solves of one task: the tasks' modules share their names.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

_HERE = os.path.dirname(os.path.abspath(__file__))
TASK = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("129", "130") else os.environ.get("TASK138", "129")
os.environ["TASK138"] = TASK            # a pool's processes read it
sys.path.insert(0, os.path.join(_HERE, "..", f"task{TASK}"))
import base  # noqa: E402
import read_photos as rp  # noqa: E402

sys.path.append(_HERE)
import reading as rd  # noqa: E402

shapes = base.by_path("shapes138", f"task{TASK}", "shapes.py")

r129 = rp if TASK == "129" else rp.r129
lk, pk, one, fr = rp.lk, rp.pk, base.one, base.fr
YELLOW, ORANGE = (0.95, 0.88, 0.58), (0.90, 0.46, 0.28)
lk.COLOURINGS["eight"] = (YELLOW, YELLOW, ORANGE, ORANGE) * 2          # the recipe book's p.8, as its photo shows them
HOME = os.path.join(base.fa.REPO, ".build", "task138")
DRAWN = os.path.join(HOME, "drawn-as-photos")
GROUND = dict(recipe=((48.0, 46.0, 44.0), (128.0, 124.0, 120.0)), textbook=((250.0, 250.0, 250.0), (240.0, 240.0, 240.0)))      # above the cord, below it
WIDE = dict(recipe=64.0, textbook=118.0)                                # px of the photos' cords
HANDS = {8: 2, 12: 3, 16: 4}
LONG = dict(recipe=15.0, textbook=22.0)                                 # widths of cord they show


def load(name: str) -> tuple[fr.Shape, float, np.ndarray, int]:
    """(the shape, D in its lengths, each silk's yarn, the dans in its section): a solve's name in its task's runs or its file, or an export as NAME@FOLDER."""
    if "@" in name:
        sh, unit, yn, head = shapes.exported(*name.split("@"))
        return sh, unit, yn - yn.min(), 4 if name.startswith("yatsu") else 1        # 八つ金剛 is exported with two of its cycles, four dans
    sh, g = fr.load(name if os.path.isabs(name) else os.path.join(one.RUNS, name + ".npz"))
    return sh, float(g["unit"]), pk.yarns(sh, g), max(1, round(sh.L / float(g["unit"]) / float(g["lam"])))


def coloured(yn: np.ndarray, kind: str) -> str:
    return "eight" if int(yn.max()) == 7 else "recipe" if kind == "recipe" and TASK == "129" else "figure"


def key(name: str) -> str:
    """A name for the pictures: Task 138's solves (…/solves/CASE/runs/silks_WAY_lamX.npz) are called alike in every case."""
    stem = os.path.basename(name).removesuffix(".npz")
    return f"{name.split(os.sep)[-3]}-{stem}" if os.path.isabs(name) else stem


def as_photo(name: str, kind: str, deg: float, out: str, long: float | None = None) -> None:
    """Drawn twice as large (`draw.strip` draws finer still and makes that small), its ground as the photo's, made small."""
    sh, unit, yn, _ = load(name)
    w = float(np.mean([lk.width_of(sh, d) for d in range(0, 180, 45)]))
    im = lk.drawn(sh, yn, coloured(yn, kind), deg, unit, 2.0 * WIDE[kind], sections=int((long or LONG[kind]) * w / sh.L) + 1)
    on = lk.mask_of(im, "render")
    rows = np.arange(im.shape[0])[:, None]
    mid = (on * rows).sum(axis=0) / np.maximum(on.sum(axis=0), 1)
    mid = np.where(on.any(axis=0), mid, im.shape[0] / 2)
    above = rows < mid[None]
    im = np.where(on[..., None], im, np.where(above[..., None], np.array(GROUND[kind][0]), np.array(GROUND[kind][1])))
    pad = int(0.35 * 2 * WIDE[kind])
    im = np.concatenate([np.broadcast_to(np.array(GROUND[kind][0]), (pad, *im.shape[1:])), im, np.broadcast_to(np.array(GROUND[kind][1]), (pad, *im.shape[1:]))])
    im = gaussian_filter(im, (1.0, 1.0, 0.0))                           # the lens and the print: half a px of the photo
    small = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((im.shape[1] // 2, im.shape[0] // 2), Image.Resampling.BOX)
    os.makedirs(DRAWN, exist_ok=True)
    small.save(out)


def side(name: str, kind: str, deg: float) -> lk.Straight:
    """The drawing as a photo from one side, straightened as the photos are."""
    f = os.path.join(DRAWN, f"{TASK}-{key(name)}-{kind}-{int(deg)}.png")
    if not os.path.exists(f):
        as_photo(name, kind, deg, f)
    w, h = Image.open(f).size
    m = int(WIDE[kind])
    r129.SHOTS["_"] = r129.Shot(f, f, (m, 0, w - m, h), False, kind, "S", "figure")
    return r129.photo("_")


def one_side(job: tuple[str, str, float]) -> tuple[rd.Dan, float, float]:
    np.seterr(all="ignore")
    st = side(*job)
    return rd.dan(st.rgb, +1, HANDS[int(load(job[0])[2].max()) + 1]), st.width, r129.period(st)


def main(names: list[str]) -> None:
    jobs = [(nm, k, float(d)) for nm in names for k in (("recipe", "textbook") if TASK == "129" or "@" in nm else ("textbook",)) for d in (0, 45, 90, 135)]
    with ProcessPoolExecutor(5) as pool:
        got = list(pool.map(one_side, jobs))
    print("| 解 | 見え方 | 1段 ÷ 幅: 数から | 読み（4方向） | 平均の差 | 色の周期 ÷ 幅: 数から・読み | 1段の角: 数から | 読み（180° × 1段 ÷ 色の周期、4方向） |\n|---|---|---|---|---|---|---|---|")
    for k in range(0, len(jobs), 4):
        nm, kind, _ = jobs[k]
        sh, unit, _, dans = load(nm)
        w = float(r129.widths(sh, unit).mean())
        true, turn = sh.L / unit / dans / w, abs(math.degrees(sh.psi)) / dans
        d, p = [v[0] for v in got[k:k + 4]], [v[2] for v in got[k:k + 4]]
        print(f"| {nm} | {kind} | {true:.3f} | " + "・".join(f"{v.along:.3f}" for v in d) + f" | {100 * (np.mean([v.along for v in d]) / true - 1):+.1f}% | {180.0 / turn * true:.2f}・{np.mean(p):.2f} | {turn:.1f}° | "
              + "・".join(f"{180.0 * v.along / q:.1f}" for v, q in zip(d, p)) + " |", flush=True)


def _short(job: tuple[str, float]) -> float:
    np.seterr(all="ignore")
    name, deg = job
    f = os.path.join(DRAWN, f"{TASK}-{name}-recipe-{int(deg)}.png")
    if not os.path.exists(f):
        as_photo(name, "recipe", deg, f)
    w, h = Image.open(f).size
    m = int(WIDE["recipe"])
    r129.SHOTS["_"] = r129.Shot(f, f, (m, 0, w - m, h), False, "recipe", "S", "figure")
    st = r129.photo("_")
    n = lk.ROWS
    cut = [st.rgb[:, int(a * n):int((a + 2.05) * n)] for a in (0.6, 3.7, 6.7, 9.7)]      # as long as the plain parts of the photo of 十六金剛返し, and as many
    return rd.dan(cut, +1, HANDS[int(load(name)[2].max()) + 1]).along


def short(names: list[str]) -> None:
    """Read off four pieces of 2 widths, as 17 is."""
    jobs = [(nm, float(d)) for nm in names for d in (0, 45, 90, 135)]
    with ProcessPoolExecutor(5) as pool:
        got = list(pool.map(_short, jobs))
    for k in range(0, len(jobs), 4):
        nm = jobs[k][0]
        sh, unit, _, dans = load(nm)
        true = sh.L / unit / dans / float(r129.widths(sh, unit).mean())
        print(f"{nm}: 幅の 2 倍の長さ 4 つで 1段 ÷ 幅 " + "・".join(f"{v:.3f}" for v in got[k:k + 4]) + f"（数から {true:.3f}、平均の差 {100 * (np.mean(got[k:k + 4]) / true - 1):+.1f}%）")


if __name__ == "__main__":
    np.seterr(all="ignore")
    short(sys.argv[3:]) if sys.argv[2:3] == ["short"] else main(sys.argv[2:])
