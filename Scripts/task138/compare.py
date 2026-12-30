"""Task 138: the shipped solve, A and B beside the photos: numbers, and the pictures of the cord at one width.

    .build/task075/venv/bin/python Scripts/task138/compare.py 129|130 table  [NAME ...]    # the numbers; the solves' readings are off pictures drawn as the photos (`check.py`), four sides
    .build/task075/venv/bin/python Scripts/task138/compare.py 129|130 beside [NAME ...]    # .build/task138/peek/beside-*.png and eyes-*.png (the 目 larger)
    .build/task075/venv/bin/python Scripts/task138/compare.py 129|130 checks [NAME ...]    # Task 129's checks: overlap over ten sections, by the joints, which braid

NAME: a solve of that task, or CASE-WAY of Task 138's (16A-tight); without names the shipped one and the shortest of every case.
"""
from __future__ import annotations

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as ck  # noqa: E402

rd, r129, lk, base, shapes = ck.rd, ck.r129, ck.lk, ck.base, ck.shapes
sk = base.by_path("silks138", "task138", "silks.py")
PEEK = os.path.join(ck.HOME, "peek")
SHIPPED = {"129": "silks_tight_least_lam2.6", "130": "silks_loose_least_lam2"}[ck.TASK]
HANDS, CARRIED = {"129": (4, 8), "130": (3, 6)}[ck.TASK]
SAID = {"16A": "A（1段を合わせ、角は自由）", "16B22": "B の途中（角 22.3° に固定）", "16B19": "B（1段も角も合わせる）", "12A": "A（1段を合わせ、角は自由）",
        "12B26": "B の途中（角 25.8° に固定）", "12B22": "B（1段も角も合わせる）"}


def path(name: str) -> str:
    c, _, w = name.partition("-")
    return os.path.abspath(sk.file_of(c, w)) if c in sk.CASES else name


def best() -> list[str]:
    """The shipped one and every case's shortest settled solve."""
    out = [SHIPPED]
    for c, v in sk.CASES.items():
        if str(v[0]) == ck.TASK:
            got = [(length(f"{c}-{w}"), w) for w in sk.WAYS if sk.done(c, w)]
            out += [f"{c}-{min(got)[1]}"] if got else []
    return out


def length(name: str) -> float:
    sh, _, _, _ = ck.load(path(name))
    return base.energy(sh)


def title(name: str) -> str:
    return "いま載せている解" if name == SHIPPED else SAID[name.partition("-")[0]] if name.partition("-")[0] in SAID else name


def _side(job: tuple[str, str, float]) -> tuple:
    np.seterr(all="ignore")
    st = ck.side(path(job[0]), job[1], job[2])
    d = rd.dan(st.rgb, +1, HANDS)
    return d.along, r129.period(st), r129.leans(st)


def books():
    """Task 138's photos, told to the module of this process that reads them."""
    import photos as ph
    r129.SHOTS.update({k: r129.Shot(*vars(v[0]).values()) for k, v in ph.SHOTS.items()})
    return ph


def _shot(k: str) -> tuple:
    np.seterr(all="ignore")
    ph = books()
    st = r129.photo(k)
    sign = 1 if ph.SHOTS[k][0].braid == "S" else -1
    d = rd.dan(st.rgb, sign, HANDS)
    return d.along, r129.period(st), r129.leans(st)


SHOTS = {"129": ("16S", "16Z", "t16S", "t16Z"), "130": ("t12S", "t12Z")}[ck.TASK]


def read(names: list[str]) -> tuple[dict, dict]:
    kinds = ("recipe", "textbook") if ck.TASK == "129" else ("textbook",)
    jobs = [(nm, k, float(d)) for nm in names for k in kinds for d in (0, 45, 90, 135)]
    with ProcessPoolExecutor(4) as pool:
        a, b = pool.map(_side, jobs), pool.map(_shot, SHOTS)
        a, b = list(a), list(b)
    return {(nm, k): [v for j, v in zip(jobs, a) if j[:2] == (nm, k)] for nm in names for k in kinds}, dict(zip(SHOTS, b))


def table(names: list[str]) -> None:
    ph = books()
    print("| 解 | λ / D | 1段 ÷ 幅 | 1段の角 | 色の周期 ÷ 幅 | 外形の幅 / D | 切り口の幅 ÷ 厚さ（中央値・最大） | Σℓ ÷（糸 × L） | 運ぶ糸1本あたり / D | 1本の糸の長さ（紐の幅の1倍ぶんの紐に） |\n|---|---|---|---|---|---|---|---|---|---|")
    for nm in names:
        sh, unit, _, dans = ck.load(path(nm))
        m = shapes.measured(sh, unit)
        w, lam, turn = float(m["ws"].mean()), sh.L / unit / dans, abs(math.degrees(sh.psi)) / dans
        print(f"| {title(nm)}（{nm}） | {lam:g} | {lam / w:.3f} | {turn:.2f}° | {180.0 / turn * lam / w:.3f} | {w:.3f} | {np.median(m['ratio']):.3f}・{m['ratio'].max():.3f} | {base.energy(sh):.5f} | {lam / CARRIED:.3f} | "
              f"{base.energy(sh) * w:.2f} D |", flush=True)
    solves, shots = read(names)
    print("\n同じ読み方（解は写真の大きさ・写りに描いて、4方向の平均）\n\n| | 1段 ÷ 幅 | 1段の角 | 色の周期 ÷ 幅 | 帯の傾き（ぼかし3つ） |\n|---|---|---|---|---|")

    def row(t: str, v: list) -> None:
        a, p = np.mean([q[0] for q in v]), np.mean([q[1] for q in v])
        ln = np.abs(np.array([q[2] for q in v])).mean(axis=0)
        print(f"| {t} | {a:.3f} | {180.0 * a / p:.1f}° | {p:.3f} | " + "・".join(f"{x:.1f}" for x in ln) + "° |")
    for (nm, k), v in solves.items():
        row(f"{title(nm)}（{'レシピ本' if k == 'recipe' else '教科書'}の写り）", v)
    for k, v in shots.items():
        row(ph.SHOTS[k][0].title, [v])


GROUPS = {"129": (("16S", "recipe"), ("16Z", "recipeZ"), ("t16S", "figure")), "130": (("t12S", "figure"), ("t12Z", "figureZ"))}[ck.TASK]


def flat(job: tuple[str, str, float, float]) -> np.ndarray:
    """The solve drawn `px` a width and `long` widths, 地 at the left; in the mirror for a Z's colours."""
    np.seterr(all="ignore")
    name, colouring, px, long = job
    sh, unit, yn, _ = ck.load(path(name))
    w = float(np.mean([lk.width_of(sh, d) for d in range(0, 180, 45)]))
    im = lk.drawn(sh, yn, colouring, 20.0, unit, px, sections=int((long + 1.4) * w / sh.L) + 1)
    st = lk.straight(im, "render").rgb
    st = st[:, lk.ROWS:lk.ROWS + int(long * lk.ROWS)]
    return st[::-1] if colouring.endswith("Z") else st


def photographed(k: str, long: float) -> np.ndarray:
    """天 to the right, from half a width in."""
    rgb = r129.photo(k).rgb
    rgb = rgb[::-1, ::-1] if r129.SHOTS[k].kind == "recipe" else rgb
    return rgb[:, lk.ROWS // 2:lk.ROWS // 2 + int(long * lk.ROWS)]


def beside(names: list[str]) -> str:
    """One picture a braid (`beside-`), and the 目 larger with a scale in tenths of the width (`eyes-`)."""
    ph = books()
    font = ImageFont.truetype(lk.d97.FONT, 22)
    done = []
    sizes = (("beside", 9.0, 180, 190.0, GROUPS), ("eyes", 2.6, 560, 300.0, GROUPS[:2]))
    jobs = [(n, col, px, long) for _, long, _, px, groups in sizes for _, col in groups for n in names]
    with ProcessPoolExecutor(4) as pool:
        drawn = dict(zip(jobs, pool.map(flat, jobs)))
    for what, long, big, px, groups in sizes:
        ims = []
        for k, col in groups:
            z = col.endswith("Z")
            ims.append((ph.SHOTS[k][0].title + "（写真）", photographed(k, long)))
            ims += [(title(n) + ("、鏡に映したもの" if z else ""), drawn[n, col, px, long]) for n in names]
        f = big / lk.ROWS
        pics = [(t, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((int(a.shape[1] * f), big), Image.Resampling.LANCZOS)) for t, a in ims]
        cols = 2 if what == "eyes" else 1
        each = len(names) + 1
        out = Image.new("RGB", (cols * (int(long * big) + 12), (len(pics) // cols) * (big + 34 + (16 if cols == 2 else 0))), "white")
        d = ImageDraw.Draw(out)
        for i, (t, im) in enumerate(pics):
            c, line = (i // each, i % each) if cols == 2 else (0, i)
            x, y = c * (int(long * big) + 12), line * (big + 34 + (16 if cols == 2 else 0))
            d.text((x + 6, y + 4), t, fill=(0, 0, 0), font=font)
            out.paste(im, (x, y + 32))
            if cols == 2:
                for m in range(int(long * 10) + 1):
                    d.line([(x + m * big / 10, y + 32 + big), (x + m * big / 10, y + 32 + big + (12 if m % 5 == 0 else 6))], fill=(0, 0, 0), width=2)
        p = os.path.join(PEEK, f"{what}-{'16' if ck.TASK == '129' else '12'}.png")
        out.save(p)
        done.append(p)
    return "\n".join(done)


def _checked(name: str) -> str:
    np.seterr(all="ignore")
    sh, _, yn, _ = ck.load(path(name))
    wound = base.by_path("wound138", f"task{ck.TASK}", "wound.py")
    at = base.by_path("check097", "task097", "check.py")
    lines = [sh.followed(f, at.SECTIONS) for f in range(sh.silks)]
    low, under, seam = at.nearest(lines, 1.0, sh.L)
    return f"| {title(name)}（{name}） | {low:.5f} | {seam:.5f} | {under} | {wound.said(sh, yn)} |"


def checks(names: list[str]) -> None:
    """Task 129's: the silks' nearest over ten sections and by the joints, and which braid it is."""
    print("| 解 | 10 区間の絹糸どうしの最短（絹糸の太さ = 1） | 継ぎ目のそば | 0.999 より近い組 | どの組みひもか |\n|---|---|---|---|---|")
    with ProcessPoolExecutor(2) as pool:
        for v in pool.map(_checked, names):
            print(v, flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(PEEK, exist_ok=True)
    what, names = sys.argv[2], sys.argv[3:] or best()
    print(beside(names)) if what == "beside" else dict(table=table, checks=checks)[what](names)
