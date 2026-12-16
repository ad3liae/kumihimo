"""Task 111: a shorter shape and the app's read the way each braid's own brief reads its photo, and drawn beside the photo.

    .build/task075/venv/bin/python Scripts/task111/photo.py read  yotsu|kaku|yatsu|hira|maru|neji TAG [TAG ...]     # `app` is always first
    .build/task075/venv/bin/python Scripts/task111/photo.py beside (the same)                                       # .build/task111/peek/BRAID.png (outside git: the photos are the books')

One braid a process: the earlier tasks' modules do not all load together. Nothing is measured here in a new way:
丸四つ組 Task 097's `yotsu_photo` (the side most like the photo, Task 081's leans there), 角八つ組 Task 101's `photo`, 八つ金剛組 Task 096's `yatsu` (its eight sides), 平源氏組 and
丸源氏組 Task 096's `hira` and `maru`, 十六金剛ねじり組 Task 103's `picture` (Task 105's twelve sides).
"""
from __future__ import annotations

import math
import os
import shutil
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(_HERE))
BUILD = os.path.join(REPO, ".build", "task111")
RUNS, PEEK = os.path.join(BUILD, "runs"), os.path.join(BUILD, "peek")
APP = {"yotsu": "task099/runs/yotsu_zero", "kaku": "task101/runs/silks_least_zero_lam1.65", "yatsu": "task097/runs/yatsu2.75_n10_lam2.67_least", "hira": "task099/runs/hira_zero",
       "maru": "task099/runs/maru_zero", "neji": "task105/runs/lap_w0.5_least_lam1.65_h"}
SECTION = {"yotsu": "maru-yotsu-4", "yatsu": "yatsu-kongo-s-8", "hira": "hira-genji-16", "maru": "maru-genji-16"}
EARLIER = {"yotsu": "task097", "kaku": "task101", "yatsu": "task096", "hira": "task096", "maru": "task096", "neji": "task105"}


def stem(name: str, tag: str) -> str:
    """The file's name in this task's runs; the app's own is copied there, so that the earlier tasks' readers find it."""
    if tag == "app" and not os.path.exists(os.path.join(RUNS, f"{name}_app.npz")):
        shutil.copy(os.path.join(REPO, ".build", APP[name] + ".npz"), os.path.join(RUNS, f"{name}_app.npz"))
    return f"{name}_{tag}"


def label(tag: str) -> str:
    return "アプリの形" if tag == "app" else f"短い形（{tag}）"


# ---------------------------------------------------------------------------------------------- the readings

def yotsu(tags: list[str]) -> None:
    import yotsu_photo as yp
    fr, va = yp.fr, yp.va
    sys.path.insert(0, os.path.join(yp.fa._SCRIPTS, "task081"))
    import measure as ms
    photo, _ = yp.photo_layout(ms, say=False)
    r0 = ms.textbook_reading()
    print("| 形 | 1 サイクル ÷ 幅 | 写真との似かた（一番合う向き） | 紫の傾き（細かい / 粗い） | 緑・下の縁 | 束の W/T |\n|---|---|---|---|---|---|")
    print(f"| 写真（教科書 p.52） | {ms.textbook_period().ratio:.3f} | — | — / {r0.get('紫・中心の帯', ms.ph.COARSE).mean:+.1f}° | {r0.get('緑・下の縁', ms.ph.COARSE).mean:+.1f}° | — |")
    for tag in tags:
        sh, g = fr.load(os.path.join(RUNS, stem("yotsu", tag) + ".npz"))
        lines, purple = [sh.followed(f, 3) for f in range(sh.silks)], np.asarray(g["yarn_of"]) % 2 == 1
        v = np.array([yp.likeness(photo, yp.drawn_layout(lines, purple, sh.L, d))[0] for d in yp.ROLLS])
        s0 = va.yotsu_as_081(sh, g, ms)[1]
        s = yp.rolled(s0, float(yp.ROLLS[int(v.argmax())]))
        r = ms.read(s)
        print(f"| {label(tag)} | {s.braid.cycle / ms.lm.side_width(s):.3f} | {v.max():.3f}（{yp.ROLLS[int(v.argmax())]}°） | {r['fuji_fine']:+.1f}° / {r['fuji_coarse']:+.1f}° | {r['white_lower_coarse']:+.1f}° | {ms.br.measure(s0).ratio:.2f} |", flush=True)


def kaku(tags: list[str]) -> None:
    import photo as ph
    fr = ph.fr
    want = {w: ph.read((st := ph.straight(w)).rgb, st.width, w) for w in ph.SHOTS}
    import square as sq
    print("| 形 | " + " | ".join(f"{s.title}: 4 段 ÷ 幅・目の傾き" for s in ph.SHOTS.values()) + " | 4 倍の波 | 角 ÷ 辺 | 幅 最小〜最大（D） |\n|---|---|---|---|---|---|")
    print("| 写真 | " + " | ".join(f"{r.period:.3f}・{r.lean:+.1f}°" for r in want.values()) + " | | | |")
    sides = {}                                                          # the side the app's shape is most like the photo from, and the corner across from it: the others are read there too
    for tag in tags:
        sh, g = fr.load(os.path.join(RUNS, stem("kaku", tag) + ".npz"))
        c, cells = ph.Cord(sh, g["yarn_of"]), []
        for w, r in want.items():
            deg = ph.best_view(ph.Cord(sh, g["yarn_of"], 10), w, r)
            sides.setdefault(w, (deg, (deg + 180.0) % 360.0))
            rows = [(d, *ph.solve_read(c, w, d)) for d in (deg, *sides[w])]
            cells.append(f"{4 * sh.L / rows[0][2]:.3f}・{rows[0][1].lean:+.1f}°（{deg:.0f}° から）、同じ向きで " + "、".join(f"{d:.0f}°: {4 * sh.L / wide:.3f}・{got.lean:+.1f}°" for d, got, wide in rows[1:]))
        s = sq.Section(sh, float(g["unit"]), g["yarn_of"])
        ws = s.widths()[1]
        print(f"| {label(tag)} | " + " | ".join(cells) + f" | {s.waves()[0]:.3f}（{np.median(s.waves()[1]):.3f}） | {s.ratios()[0]:.3f} | {ws.min():.2f}〜{ws.max():.2f} |", flush=True)


def yatsu(tags: list[str]) -> None:
    import yatsu as ya
    ya.fa.BUILD = BUILD
    photo = ya.pp.photographs()["S"][0]
    print("| 形 | 帯（087 と同じ側） | 8 方向の平均（最小〜最大） | 色の縦周期 ÷ 幅（同じ側） | 8 方向の平均（最小〜最大） | 束の W/T 中央値 |\n|---|---|---|---|---|---|")
    print(f"| 写真（レシピ本 p.8 の S） | {photo.band:+.1f}° | | {photo.ratio:.3f} | | |")
    for tag, c in zip(tags, ya.cases([stem("yatsu", t) for t in tags])):
        v = []
        for k in range(ya.VIEWS):
            c.turn = 2.0 * math.pi * k / ya.VIEWS
            rd, _ = c.read()
            v.append((rd.reading.band, rd.ratio))
        c.turn, v = 0.0, np.array(v)
        print(f"| {label(tag)} | {v[0, 0]:+.1f}° | {v[:, 0].mean():+.1f}°（{v[:, 0].min():+.1f}〜{v[:, 0].max():+.1f}） | {v[0, 1]:.3f} | {v[:, 1].mean():.3f}（{v[:, 1].min():.3f}〜{v[:, 1].max():.3f}） | {np.median(ya.rows(c.solved)[0]):.2f} |", flush=True)


def hira(tags: list[str]) -> None:
    import hira as hi
    hi.fa.BUILD = BUILD
    for tag, c in zip(tags, hi.cases([stem("hira", t) for t in tags])):
        hi.ds.UNIT = c[1]["unit"]
        print(f"\n{label(tag)}")
        hi.rh.table([c])
        print(f"1 段 ÷ 幅: {float(c[1]['lam']) / hi.ds.measure(c[1]).width:.3f}", flush=True)


def maru(tags: list[str]) -> None:
    import maru as ma
    ma.fa.BUILD = BUILD
    cs = [(label(t), *c[1:]) for t, c in zip(tags, ma.cases([stem("maru", t) for t in tags]))]
    ma.table(cs)
    ma.rm.same_way(cs)


def neji(tags: list[str]) -> None:
    import compare as cp
    ph, fr = cp.ph, cp.fr
    want = ph.read(ph.photo())
    print("| 形（12 の向きの中央値） | 最大 ÷ 最小 | 1 回転 ÷ 幅 | 1 目で回る角 | 傾き 桃 | 傾き 水色 | 解そのものの 幅 ÷ 厚さ・1 回転 ÷ 幅 | 横 ÷ ほか |\n|---|---|---|---|---|---|---|---|")
    print(f"| 写真（レシピ本 p.20） | {want.flat:.2f} | {want.helix:.2f} | {360 / want.turn:.1f} | " + " | ".join(f"{v:+.0f}" for v in want.lean.values()) + " | | |")
    for page in (88, 89):
        g = ph.girth(ph.textbook(page))
        print(f"| 写真（教科書 p.{page}） | {g[2] / g[3]:.2f} | {g[0] / g[2]:.2f} | | | | | |")
    for tag in tags:
        path = os.path.join(RUNS, stem("neji", tag) + ".npz")
        got = np.array([cp._turned((path, 270.0 + 30.0 * k)) for k in range(12)])
        sh, g = fr.load(path)
        r = cp.rb.measured(sh, float(g["unit"]), g["yarn_of"])
        q = np.median(got, axis=0)
        print(f"| {label(tag)} | {q[0]:.2f} | {q[1]:.2f} | {q[2]:.1f} | {q[3]:+.0f} | {q[4]:+.0f} | {r.flat:.2f}・{r.helix:.2f} | {cp.rb.others(r):.2f} |", flush=True)


# --------------------------------------------------------------------------------------------- the pictures

def sheet(rows: list, name: str) -> None:
    from PIL import Image, ImageDraw, ImageFont
    f, pad = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 20), 8
    wide = max(max(im.width for _, im in rows), int(max(f.getlength(t) for t, _ in rows)))
    out = Image.new("RGB", (wide + 2 * pad, sum(im.height + 30 + pad for _, im in rows) + pad), "white")
    d, y = ImageDraw.Draw(out), pad
    for text, im in rows:
        d.text((pad, y), text, fill=(20, 20, 20), font=f)
        out.paste(im, (pad, y + 28))
        y += im.height + 30 + pad
    os.makedirs(PEEK, exist_ok=True)
    out.save(os.path.join(PEEK, name))
    print(os.path.join(PEEK, name))


def beside(name: str, tags: list[str]) -> None:
    if name == "kaku":
        import draw as dr
        ph, fr, rows = dr.ph, dr.fr, []
        for which, s in ph.SHOTS.items():
            st = ph.straight(which)
            r = ph.read(st.rgb, st.width, which)
            rows.append((f"{s.title} の写真", dr.photo(which)))
            deg = None                                                  # every shape from the side the app's is most like the photo from
            for tag in tags:
                sh, g = fr.load(os.path.join(RUNS, stem(name, tag) + ".npz"))
                c = ph.Cord(sh, g["yarn_of"], 2 + int(math.ceil(dr.LONG / dr.WIDE * 4.4 / float(g["lam"]))))
                deg = ph.best_view(c, which, r) if deg is None else deg
                rows.append((label(tag), dr.drawn(c, ph.as_shot(which), deg)[0]))
        return sheet(rows, "kaku.png")
    if name == "neji":
        import compare as cp
        from PIL import Image
        pc, ph, fr = cp.pc, cp.ph, cp.fr
        u, px, long = ph.photo(), 200.0, 2000
        want = ph.read(u)
        k, mid, half = px / want.wide, u.rgb.shape[1] // 2, int(0.62 * want.wide)
        im = Image.fromarray(u.rgb[::-1, mid - half:mid + half + 1].clip(0, 255).astype(np.uint8))
        im = im.resize((int(im.width * k), int(im.height * k)), Image.Resampling.LANCZOS).rotate(-90, expand=True)
        rows = [("レシピ本 p.20 の写真", im.crop((0, 0, long, im.height)))]
        for tag in tags:
            sh, g = fr.load(os.path.join(RUNS, stem(name, tag) + ".npz"))
            unit = float(g["unit"])
            img = pc.lying(pc.upright(sh, g["yarn_of"], cp.rb.measured(sh, unit, g["yarn_of"]).wide * unit, px, long, pc.phase(sh, g["yarn_of"], unit)))
            cut = (img.height - int(1.24 * px)) // 2
            rows.append((label(tag), img.crop((0, cut, long, img.height - cut))))
        return sheet(rows, "neji.png")
    import draw as dw                                                  # Task 097's: its folder is the first
    import export as ex
    sec, v, fr = dw.rd.load(SECTION[name]), dw.VIEWS[SECTION[name]], dw.fr
    number = {"yotsu": lambda: [1, 2, 3, 4], "yatsu": lambda: list(range(1, 9)), "hira": lambda: ex.genji_numbers(ex._after_a_dan("hira")), "maru": lambda: ex.genji_numbers(ex._after_a_dan("maru"))}[name]()
    long = dw.SECTIONS * sec.length
    wide = min(230.0, dw.WIDE / (long / sec.head["outline"]["widest"]))
    rows = [dw.photo_apart(SECTION[name], wide)]
    for tag in tags:
        sh, g = fr.load(os.path.join(RUNS, stem(name, tag) + ".npz"))
        lines = [sh.followed(f, dw.SECTIONS) for f in range(sh.silks)]
        rows.append((label(tag), dw.strip(lines, 1.0, dw.colours_of(sec, [number[int(y)] for y in g["yarn_of"]]), v.deg, wide, v.below)))
    full = max(im.width for _, im in rows[1:])
    sheet([(t, im.crop((0, 0, min(im.width, full), im.height))) for t, im in rows], f"{name}.png")


if __name__ == "__main__":
    np.seterr(all="ignore")
    what, braid, tags_ = sys.argv[1], sys.argv[2], ["app", *[t for t in sys.argv[3:] if t != "app"]]
    sys.path[0] = os.path.join(REPO, "Scripts", "task097" if what == "beside" and braid in SECTION else EARLIER[braid])      # this file is a `photo` too: its folder steps aside
    if what == "beside":
        beside(braid, tags_)
    else:
        dict(yotsu=yotsu, kaku=kaku, yatsu=yatsu, hira=hira, maru=maru, neji=neji)[braid](tags_)
