"""Task 099: the braids solved with the turn held at 0 written over Task 097's, in the same form (`Scripts/task097/FORMAT.md`).

    .build/task075/venv/bin/python Scripts/task099/write.py               # 丸四つ組, 平源氏組, 丸源氏組 into Scripts/task097/export/
    .build/task075/venv/bin/python Scripts/task099/write.py cords|numbers|sees|weight   # Task 097's checks on what is there now

The header and the points are made by Task 097's `export.header`; what differs is which solve they are of. The two 八つ金剛 files are not written.
`lengthOverAxisOtherLaying` stays what Task 097 found for the way of laying it did not take, its turn free.
"""
from __future__ import annotations

import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import zero as sv  # noqa: E402
import export as ex  # noqa: E402

HELD = "。区間のねじの角は 0 に固定（Task 099）"


def write() -> None:
    for task in ex.TASKS:
        if task.name not in sv.NAMES:
            continue
        way, ways = ex.chosen(task.name)
        if way != sv.TAKEN[task.name]:
            raise RuntimeError("not the way of laying that Task 097 took")
        path = sv.run_path(task.name, "zero")
        sh, g = sv.fr.load(path)
        if str(g["done"]) != "settled" or sh.psi != 0.0:
            raise RuntimeError(f"{path}: not a settled solve with no turn")
        ways = dict(ways, **{way: ex.ratio(sh)})
        head, raw = ex.header(task, sh, g, path, way, ways, task.number or ex.genji_numbers(ex._after_a_dan(task.name)), False)
        head["making"]["rule"] += HELD
        head["making"]["solve"].update(start=str(g["start"]), task=99)
        with open(os.path.join(ex.EXPORT, head["id"] + ".json"), "w", encoding="utf-8") as f:
            f.write(ex.written(head) + "\n")
        with open(os.path.join(ex.EXPORT, head["points"]["file"]), "wb") as f:
            f.write(raw)
        print(f"{head['id']}: turn {head['section']['turn']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; numbers go "
              + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]), flush=True)


if __name__ == "__main__":
    np.seterr(all="ignore")
    if len(sys.argv) < 2:
        write()
    else:
        ck = sv.rv.ss.by_path("check097", "task097", "check.py")             # by its file: several tasks have a `check`
        dict(cords=ck.cords, numbers=ck.numbers, sees=ck.sees, weight=ck.weight)[sys.argv[1]]()
