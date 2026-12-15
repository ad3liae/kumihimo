"""Task 097: the solves this task exports, measured the way the earlier ones were, beside them.

    .build/task075/venv/bin/python Scripts/task097/values.py yotsu|yatsu|hira|maru     # one braid a process (092's and 094's modules do not load together)

The measures are the earlier tasks' own, unchanged: 丸四つ組 Task 081's and 080's, 八つ金剛 Task 096's `yatsu.py`, 平源氏 and 丸源氏 Task 096's `hira.py` and
`maru.py`. The earlier solves are read again here, not copied from their briefs.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import starts as ss  # noqa: E402
import resolve as rv  # noqa: E402

fa, fr = ss.fa, ss.fr
OLD = {"yotsu": "081 の N = 19（面に縛った作り、両端を留めた 4 サイクル）"}
PEEK = os.path.join(ss.BUILD, "peek")


def _runs(name: str) -> list[str]:
    return [rv.stem(name, w) for w in rv.WAYS if os.path.exists(os.path.join(rv.RUNS, rv.stem(name, w) + ".npz"))]


def both(table, cases, earlier: list[str], name: str) -> None:
    """The earlier task's table for its runs (.build/task096/) and for this task's: the same `cases` and `table`, told where to read."""
    table(cases(earlier))
    had, fa.BUILD = fa.BUILD, ss.BUILD
    try:
        table(cases(_runs(name)))
    finally:
        fa.BUILD = had


def yatsu() -> None:
    import yatsu as ya
    both(ya.table, ya.cases, ["yatsu2.75_n10_least", "yatsu2.75_n10_lam2.98_least"], "yatsu")


def hira() -> None:
    """The pattern's period is one dan by the repeat itself, so beside Task 092's reading of it (which picks a lag of the picture's correlation, and not always the
    dan's) the dan over the width is written."""
    import hira as hi

    def table(cs: list) -> None:
        for c in cs:
            hi.ds.UNIT = c[1]["unit"]
            hi.rh.table([c])
            print(f"1 段 ÷ 幅: {float(c[1]['lam']) / hi.ds.measure(c[1]).width:.3f}")
    both(table, hi.cases, ["095"], "hira")


def maru() -> None:
    import maru as ma
    both(lambda cs: (ma.table(cs), ma.rm.same_way(cs)), ma.cases, ["maru2.4_n10", "maru2.4_n10_lam2.6"], "maru")


def yotsu_as_081(sh: fr.Shape, g: dict, ms):
    """The repeat unrolled into the four cycles that Task 081's measures take (its solve's planes), the yarns named by where they begin."""
    s096 = ss.by_path("shapes095", "task095", "shapes.py")
    s = ms.sv.load(19, 3.0)
    k = (len(s.stations) - 1) // 4
    q = s096.on_planes(sh, k)                                              # (silks, k + 1, 2), x = 0 .. L
    out = []
    for f in range(sh.silks):
        now, row = f, []
        for m in range(4):
            a = (m - 2) * sh.psi
            c, t = math.cos(a), math.sin(a)
            p = q[now]
            p = np.stack([c * p[:, 0] - t * p[:, 1], t * p[:, 0] + c * p[:, 1]], axis=1)
            row.append(p if m == 3 else p[:-1])
            now = int(sh.src[now])
        out.append(np.concatenate(row))
    nodes = ms.br._positions(s.stations, np.stack(out))
    return s, replace(s, nodes=nodes, first=nodes, yarn_of=np.asarray(g["yarn_of"]), ply_of=np.zeros(sh.silks, dtype=int))


def yotsu() -> None:
    sys.path.insert(0, os.path.join(fa._SCRIPTS, "task081"))
    import measure as ms
    tp, tb = ms.textbook_period(), ms.textbook_reading()
    print(f"教科書 p.52 の写真: 1 サイクル ÷ 紐幅 {tp.ratio:.3f}、紫・中心の帯の筋 {tb.get('紫・中心の帯', ms.ph.COARSE).mean:+.1f}°、緑・下の縁 {tb.get('緑・下の縁', ms.ph.COARSE).mean:+.1f}°（粗い読み）\n")
    print("| 形 | Σℓ / (絹糸 × 長さ) | 1 サイクル（糸の回りから、D） | 1 サイクル ÷ 横から見た幅 | 横から見た幅（D） | 外径（D） | 束の W/T | 紫（横の対）の絹糸の傾き（細かい / 粗い） | 緑の下の縁の傾き（粗い） | 糸の回り（中央 2 サイクル、北 東 南 西） |\n|" + "---|" * 10)
    rows = []
    for name in _runs("yotsuOut") + _runs("yotsu"):                                     # the carried threads outside (as 081), then inside
        sh, g = fr.load(os.path.join(rv.RUNS, name + ".npz"))
        old, new = yotsu_as_081(sh, g, ms)
        if not rows:
            rows.append((OLD["yotsu"], old, old.report.total_length / (old.braid.filaments * old.braid.length)))
        rows.append((f"097 {'内' if 'yotsu3in' in name else '外'}の読み、{'ねじらない' if name.endswith('least') else '出発と同じ回り方'}（{g['done']}）", new, float(sh.lengths().sum() / (sh.silks * sh.L))))
    for label, s, ratio in rows:
        m, w, r = ms.br.measure(s), ms.lm.side_width(s), ms.read(s)
        print(f"| {label} | {ratio:.4f} | {m.cycle / s.braid.unit:.3f} | {m.cycle / w:.3f} | {w / s.braid.unit:.3f} | {m.outer / s.braid.unit:.3f} | {m.ratio:.2f} | {r['fuji_fine']:+.1f}° / {r['fuji_coarse']:+.1f}° | {r['white_lower_coarse']:+.1f}° | "
              + " ".join(f"{t:+.2f}" for t in m.turns) + " |", flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    dict(yotsu=yotsu, yatsu=yatsu, hira=hira, maru=maru)[sys.argv[1]]()
