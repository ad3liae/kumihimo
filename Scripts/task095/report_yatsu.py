"""Task 095: 八つ金剛組, the plane solves (089, 091) and the free ones beside each other: table, checks, pictures.

    .build/task075/venv/bin/python Scripts/task095/report_yatsu.py [--pictures] [--lam 2.75] [--runs yatsu4,yatsu4_s35,yatsu3,yatsu3_s35,yatsu2.75,...]

The measures are the older tasks' own (Task 090's `measure`, 089's per cycle, 087's reading of the band and the colour
period, 091's zoom). They want the silks on planes or as arrays of one length:
- the band and the colour period are read on the picture of the solved polylines themselves (`shapes.lines`), the outline's
  width from the silks on planes;
- W/T, the yarns' turns and the meetings are read on the silks cut at PER planes a cycle (`shapes.on_planes`).
Read the same way, 091's own shape gives 091's numbers (checked in the table's first lines).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import shapes as sp  # noqa: E402
import free as fr  # noqa: E402
import sources as so  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(_HERE), "task091"))
import finer as fn  # noqa: E402

tg, pd, w, sw, pp = fn.tg, fn.pd, fn.w, fn.sw, fn.pp
PEEK = os.path.join(so.BUILD, "task095", "peek")
pd.PEEK = PEEK
PER = {4.0: 64, 3.0: 128, 2.75: 128}     # planes a cycle the free silks are cut at: those of the plane solve beside it
CYCLES = 2


def old_solve(lam: float) -> pd.Solved:
    return pd.load(lam) if lam == 4.0 else fn.load(lam)[0]


class Case:
    """A shape with what the older measures need."""

    def __init__(self, label: str, sh: fr.Shape, lam: float, solved: pd.Solved | None = None, info: dict | None = None) -> None:
        self.label, self.sh, self.lam, self.info = label, sh, lam, info or {}
        base = old_solve(lam)
        self.unit = base.unit
        if solved is not None:
            self.solved = solved
        else:
            n = CYCLES * PER[lam]
            self.solved = replace(base, t=np.linspace(0.0, sh.L, n + 1), nodes=sp.on_planes(sh, n), psi=sh.psi, k1=PER[lam])

    def drawn(self, sections: int, step: float = 0.2) -> SimpleNamespace:
        return SimpleNamespace(nodes=sp.lines(self.sh, sections, step), yarn_of=self.solved.yarn_of, ply_of=self.solved.ply_of)

    def width_of(self, sections: int, turn: float = 0.0) -> float:
        """Task 087's outline (z's extent + 1, the median over planes) of the section copied, the silks on planes."""
        _, n = pd.copied(self.solved, sections)
        z = fn.ft.turned(n, turn)[..., 1]
        return float(np.median(z.max(0) - z.min(0)) + 1.0)

    def read(self):
        k = tg.sections_for(self.lam, tg.READ_LENGTH)
        ns, wide = self.drawn(k), self.width_of(k)
        old = w.outline
        w.outline = lambda nodes: wide
        try:
            rd = w.read_section(ns, self.lam * self.unit, self.unit, pp.photographs()["S"][0].width)
            img = pd.standing(ns, pp.photographs()["S"][0].width)
        finally:
            w.outline = old
        return rd, img

    def zoom(self, xc: float, turn: float, cycles: float, px_per: float) -> Image.Image:
        """Task 091's zoom_image on the polylines: the same stretch of x, the same turn, the same scale."""
        ns = self.drawn(3, 0.1)
        ns.nodes = fr.rotated(ns.nodes, turn)
        w.check_colours(ns)
        wide = self.width_of(3, turn)
        old = w.outline
        w.outline = lambda nodes: wide
        try:
            img, px = w.render(ns, px_per * wide, height_widths=1.4)
        finally:
            w.outline = old
        x0, half = float(ns.nodes[..., 0].min()), cycles * self.lam * self.unit / 2.0
        img = img.crop((int(round((xc - half - x0) * px)), 0, int(round((xc + half - x0) * px)), img.height))
        d = ImageDraw.Draw(img)
        xp = half * px
        d.polygon([(xp - 8, img.height - 1), (xp + 8, img.height - 1), (xp, img.height - 16)], fill=(200, 30, 30))
        return img.transpose(Image.Transpose.ROTATE_270)


def cases(lam: float, names: list[str]) -> list[Case]:
    name = f"yatsu{lam:g}"
    poly, pl = sp.plane_shape(name)
    s = old_solve(lam)
    out = [Case(f"{'089' if lam == 4 else '091'}（面 {pl.per // 2}）", poly, lam, s, dict(seconds=pl.seconds, done="settled"))]
    for nm in names:
        path = os.path.join(sp.RUNS, nm + ".npz")
        if nm.split("_")[0] in (name, name + "k64") and os.path.exists(path):
            sh, g = fr.load(path)
            more = "・090 から" if nm.startswith(name + "k64") else "・" + nm.split("_", 1)[1] if "_" in nm and not nm.endswith("s35") else ""
            out.append(Case(f"095（{g['s_max']:g} d_f{more}）", sh, lam, None, g))
    return out


def table(cs: list[Case]) -> list:
    photo = pp.photographs()["S"][0]
    base = float(cs[0].sh.lengths().sum())
    print(f"\n## {cs[0].lam:g} D（写真 p.8 の 7 S: 帯 {photo.band:+.1f}°、色の縦周期 ÷ 幅 {photo.ratio:.3f}）\n")
    print("| 形 | Σℓ / (80λ) | Σℓ の差 | ねじ（2 サイクル） | 糸の回る角（1 サイクル） | 束の W/T 中央値（1〜99%、最大） | 輪郭の幅 / D | 帯 | 色の縦周期（サイクル） | 色の縦周期 ÷ 幅 | 読み | 時間 |")
    print("|" + "---|" * 12)
    out = []
    for c in cs:
        rows = pd.cycle_rows(c.solved, True)
        wt = np.concatenate([r.wt for r in rows])
        turns = np.concatenate([r.turns for r in rows])
        rd, img = c.read()
        tot = float(c.sh.lengths().sum())
        out.append((c, rd, img))
        print(f"| {c.label} | {tot / (80 * c.sh.L):.4f} | {100 * (tot / base - 1):+.2f}% | {math.degrees(c.sh.psi):+.2f}° | {turns.mean():+.1f}° | "
              f"{np.median(wt):.2f}（{np.percentile(wt, 1):.2f}〜{np.percentile(wt, 99):.2f}、{wt.max():.2f}） | {rd.outline_d:.3f} | {rd.reading.band:+.1f}° | {rd.cycles:.2f} | {rd.ratio:.3f} | "
              f"{rd.which} | {c.info.get('done')}・{float(c.info.get('seconds', math.nan)):.0f} 秒 |", flush=True)
    return out


def meetings(c: Case, r: w.Run) -> tuple[int, int, int, int]:
    """Task 091's meetings_fine with the yarn's centre taken at equal shares of its silks' lengths, not at equal x: where
    silks go back along the axis, the middle of "the silks at this x" jumps (it made one pair of yarns seem to meet
    twice more). On the plane solves both readings agree."""
    s, at = c.solved, c.solved.t + c.solved.t[-1]
    mid = []
    for y in range(int(s.yarn_of.max()) + 1):
        q = []
        for f in np.nonzero(s.yarn_of == y)[0]:
            p = c.sh.followed(int(f), 4)
            u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            v = np.linspace(0.0, u[-1], 1200)
            q.append(np.stack([np.interp(v, u, p[:, k]) for k in range(3)], axis=1))
        q = np.mean(q, axis=0)
        x = np.maximum.accumulate(q[:, 0]) + np.arange(len(q)) * 1e-9
        mid.append(np.stack([np.interp(at, x, q[:, k]) for k in (1, 2)], axis=1))
    mid = fn.ft.turned(np.stack(mid), -s.psi)
    old = pd.centroids
    pd.centroids = lambda nodes, yarn_of: mid
    try:
        return fn.meetings_fine(s, r)
    finally:
        pd.centroids = old


def checks(cs: list[Case]) -> None:
    r = w.load("8S", tg.START)
    for c in cs:
        ang = np.unwrap(np.arctan2(*[pd.centroids(c.solved.nodes, c.solved.yarn_of)[..., k] for k in (1, 0)]), axis=1)
        turn = np.degrees(ang[:, -1] - ang[:, 0])
        same, n, m2, m1 = meetings(c, r)
        tw = fr.twist(c.sh, cs[0].sh)
        print(f"- {c.lam:g} D {c.label}: 交差の順と上下 {same} / {n}・出会い {m2}（一段目 {m1}）、8 本とも同じ向き {bool(np.all(turn > 0) or np.all(turn < 0))}"
              f"（{turn.min():+.1f}〜{turn.max():+.1f}°）、絹糸の巻き合いが面の解と違う組 {tw[1]}（最大の差 {tw[0]:.1e} 回、{tw[2]}）", flush=True)


def beside(panels: list[tuple[str, Image.Image]], path: str, gap: int = 24, head: int = 34) -> str:
    f = ImageFont.truetype(fn.FONT, 17) if os.path.exists(fn.FONT) else ImageFont.load_default()
    wide = [max(im.width, int(f.getlength(t)) + 8) for t, im in panels]
    out = Image.new("RGB", (sum(wide) + gap * (len(panels) - 1), max(im.height for _, im in panels) + head), "white")
    d = ImageDraw.Draw(out)
    x = 0
    for (t, im), v in zip(panels, wide):
        d.text((x + 4, 6), t, fill="black", font=f)
        out.paste(im, (x, head))
        x += v + gap
    os.makedirs(PEEK, exist_ok=True)
    out.save(path)
    return path


def place(lam: float) -> tuple[int, int, float, float]:
    """Task 091's zoom: (yarn, 090's gap, the turn about the axis, x in the middle of three copies)."""
    s64 = tg.load(lam)
    y, g, _ = fn.bundle_step(s64)
    return y, g, fn.facing(s64, y, g), 0.5 * float(s64.t[g] + s64.t[g + 1]) + float(s64.t[-1])


def matching(read: dict[float, list]) -> None:
    """The lambda at which the photograph's band and colour period / width are met, straight between two solved ones; the
    same kind of solve (091, 095 at 0.5, 095 at 0.35) at both. Outside the two it says so."""
    photo = pp.photographs()["S"][0]
    lams = sorted(read)
    for lo, hi in zip(lams, lams[1:]):
        kinds = {c.label: rd for c, rd, _ in read[lo]}
        for c, rd, _ in read[hi]:
            if c.label not in kinds:
                continue
            said = []
            for nm, want, a, b in (("帯", photo.band, kinds[c.label].reading.band, rd.reading.band), ("色の縦周期 ÷ 幅", photo.ratio, kinds[c.label].ratio, rd.ratio)):
                at = lo + (want - a) / (b - a) * (hi - lo)
                said.append(f"{nm} {a:.3f}〜{b:.3f} → {at:.2f} D（{'内挿' if lo <= at <= hi else '外挿'}）")
            print(f"- {lo:g} と {hi:g} D、{c.label}: " + "、".join(said))


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", action="store_true")
    ap.add_argument("--no-table", action="store_true")
    ap.add_argument("--lam", default="4,3,2.75")
    ap.add_argument("--runs", default="yatsu4,yatsu4_s35,yatsu3,yatsu3_s35,yatsu2.75,yatsu2.75_s35,yatsu2.75k64")
    a = ap.parse_args(argv)
    np.seterr(all="ignore")
    names, read = a.runs.split(","), {}
    for lam in (float(v) for v in a.lam.split(",")):
        cs = cases(lam, names)
        if len(cs) < 2:
            continue
        if not a.no_table:
            read[lam] = table(cs)
            checks(cs)
        if a.pictures and lam in (3.0, 2.75):
            y, g, turn, xc = place(lam)
            end = "" if lam == 3.0 else f"-{lam:g}"
            print(f"拡大図の所（091 と同じ）: 糸 {y}、090 の面 {g}〜{g + 1}")
            print(beside([(f"{c.label}、{lam:g} D", c.zoom(xc, turn, 2.0, fn.ZOOM_PX)) for c in cs[:3]], os.path.join(PEEK, f"yatsu-steps-zoom{end}.png")))
            if lam in read:
                shown = [(f"{c.label}、{lam:g} D", img) for c, _, img in read[lam][:2]]
                if lam != 3.0 and 3.0 in read:
                    shown.append((f"{read[3.0][1][0].label}、3 D", read[3.0][1][2]))
                keep = pd.PEEK
                pd.PEEK = os.path.join(PEEK, "_new")                       # the older tool always writes compare-photo.png
                try:
                    made = pd.compare_picture(shown)
                finally:
                    pd.PEEK = keep
                path = os.path.join(PEEK, f"compare-photo{end}.png")
                os.replace(made, path)
                os.rmdir(os.path.join(PEEK, "_new"))
                print(path)
    if len(read) > 1:
        print()
        matching(read)


if __name__ == "__main__":
    main(sys.argv[1:])
