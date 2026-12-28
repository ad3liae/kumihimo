"""Task 134: 変わり唐八つ組 on the disk of 32 slits, worked move by move from the textbook's p.62-63, beside 唐八つ組 (p.60-61, Task 125).

    .build/task075/venv/bin/python Scripts/task134/hands.py      # the moves, what passes over what, the permutation, the colours, what differs from 唐八つ組

**The same disk, the same 組みはじめ, the same seven figures: figures 5 and 6 alone change places.** 唐八つ組 takes the upper thread of each old pair down to the south first (12 -> 20, 29 -> 21)
and the lower one up to the north after it; 変わり唐八つ組 takes the lower one up first (13 -> 5, 28 -> 4). The one that goes first goes over the other, which still lies in its slit.

Everything else is Task 125's `hands.py`, with these orders put in it. `ORDERS`: `book`, this braid as printed; `swap`, with figure 4 before figure 3 (p.63 「【3】→【4】の工程は、【4】→【3】と逆にしても
構いません」); `kara`, `kara_swap`, 唐八つ組 the same two ways. KARA_ORDER in the environment picks the one that is solved (`base.py`), as in Task 125.
"""
from __future__ import annotations

import importlib.util
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hands125", os.path.join(_HERE, "..", "task125", "hands.py"))
kara = importlib.util.module_from_spec(_spec)
sys.modules["hands125"] = kara
_spec.loader.exec_module(kara)

KARA = kara.BOOK
# p.62-63: 1 「4→14」, 2 「5→27」, 3 「20→30」, 4 「21→11」, 5 「13→5、28→4」, 6 「12→20、29→21」, 7 「11→12、14→13、30→29、27→28」
BOOK = (((4, 14),), ((5, 27),), ((20, 30),), ((21, 11),), ((13, 5), (28, 4)), ((12, 20), (29, 21)), ((11, 12), (14, 13), (30, 29), (27, 28)))
SWAP = (BOOK[0], BOOK[1], BOOK[3], BOOK[2], *BOOK[4:])
kara.ORDERS.clear()
kara.ORDERS.update(book=BOOK, swap=SWAP, kara=KARA, kara_swap=kara.SWAP)
ORDERS, ORDER = kara.ORDERS, kara.ORDER
wd, so, fr, fa = kara.wd, kara.so, kara.fr, kara.fa
SLITS, YARNS, TOP, BEGIN, COLOURS, AFTER_A_DAN = kara.SLITS, kara.YARNS, kara.TOP, kara.BEGIN, kara.COLOURS, kara.AFTER_A_DAN      # the two 組みはじめ and 1段目終了 figures are alike
on, slit_angle, name, _by_path = kara.on, kara.slit_angle, kara.name, kara._by_path
Move, work, goes, way_of, carried, stands, first_shape, renamed = kara.Move, kara.work, kara.goes, kara.way_of, kara.carried, kara.stands, kara.first_shape, kara.renamed


def main() -> None:
    moves, states = work("book")
    print("教科書 p.62–63（7 手）\n\n| 手 | スリット | 動く糸 | 向き | 上を通る糸（通る順） |\n|---|---|---|---|---|")
    for m in moves:
        w = way_of(m)
        print(f"| {m.step + 1} | {m.frm}→{m.to} | {name(m.yarn)} | {'右回り' if w > 0 else '左回り'} {abs(w)} | {'・'.join(name(q) for q in m.passed) or '無し（寄せる）'} |")
    print(f"\n1 段のあとのスリットが組みはじめと同じ: {set(states[-1]) == set(BEGIN)}")
    g = goes("book")
    print("1 段で行く場所（番号 → 番号）: " + " ".join(f"{y + 1}→{g[y] + 1}" for y in range(YARNS)) + f"、唐八つ組と同じ {np.array_equal(g, goes('kara'))}")
    print(f"全部の糸が自分の場所に戻る: {next(d for d in range(1, 9) if np.array_equal(goes('book', d), np.arange(YARNS)))} 段")
    print(f"「1段目終了」の色の並びが図と同じ: {all(COLOURS[BEGIN[y]] == AFTER_A_DAN[n] for n, y in states[-1].items())}")
    print(f"色が戻る: {next(d for d in range(1, 9) if all(COLOURS[BEGIN[y]] == COLOURS[n] for n, y in work('book', d)[1][-1].items()))} 段")
    print(f"手の集まりが唐八つ組と同じ: {set(BOOK) == set(KARA)}、並びが違うのは {[k + 1 for k in range(7) if BOOK[k] != KARA[k]]} 手目")
    i, j = np.triu_indices(YARNS, 1)
    sh = {o: first_shape(1.0, 4, o) for o in ORDERS}
    base = carried("book")
    for o, title in (("kara", "唐八つ組"), ("swap", "変わり唐八つ組の【4】を先に"), ("kara_swap", "唐八つ組の【4】を先に")):
        d = (so.linked(sh[o])[0] - so.linked(sh["book"])[0])[i, j]
        other = carried(o)
        print(f"{title}: 1 段の置き換えと回り方が同じ {np.array_equal(goes(o), g) and all(other[y][0] == base[y][0] for y in base)}、巻き方の違う糸の組（4 段） {int((np.abs(d) > 0.5).sum())} / 28、上を通る糸が違うのは "
              + ("、".join(f"{name(y)}（こちら {'・'.join(name(q) for q in base[y][1])}、あちら {'・'.join(name(q) for q in other[y][1])}）" for y in range(YARNS) if set(other[y][1]) != set(base[y][1])) or "無し"))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
