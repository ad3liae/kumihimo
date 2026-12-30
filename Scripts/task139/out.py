"""Task 139: the five braids that take a new shape, in Task 097's form (`Scripts/task097/FORMAT.md`, version 1), into Scripts/task139/export/ (which is committed), by the writers and the checks of the
tasks they came from (129's, 130's, 137's `out.py`: the numbers, the places, the mirror are theirs; their own exports are left as they are).

    .build/task075/venv/bin/python Scripts/task139/out.py 129|130|137            # 十六金剛組 S・Z, 十二金剛組 S・Z (Task 138's solves), 十六金剛返し組 (this task's)
    .build/task075/venv/bin/python Scripts/task139/out.py 129|130|137 check      # that task's checks on the new files, its parts at once
    .build/task075/venv/bin/python Scripts/task139/out.py before                 # the new files beside the ones they replace

One process reads one task's modules.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
EXPORT = os.path.join(_HERE, "export")
SOLVES138 = os.path.join(_SCRIPTS, "..", ".build", "task138", "solves")
HELD = "一様な所の 1 段の角は 19.0° に固定（『うつくしい組ひもと小物のレシピ』p.20 の写真 15・16 から。Task 138・139）"
# (the solve's folder, its name, the task that solved it, what its making says of the turn in place of the old words, the files)
TAKES = {
    "129": (os.path.join(SOLVES138, "16B19", "runs"), "silks_tight_least_lam2.13", 138, ("ねじの角は自由（Task 083・090）", "ねじの角は固定。" + HELD), ("juroku-kongo-s-16", "juroku-kongo-z-16")),
    "130": (os.path.join(SOLVES138, "12A", "runs"), "silks_loose_least_lam1.85", 138, None, ("juni-kongo-s-12", "juni-kongo-z-12")),
    "137": (os.path.join(_SCRIPTS, "..", ".build", "task139", "runs"), "silks_loose_lam2.13", 139, ("その鏡（Task 137）", "その鏡（Task 137・139）。" + HELD), ("juroku-kongo-gaeshi-16",)),
}


def theirs(task: str):
    """That task's `out`, reading the new solve and writing here."""
    sys.path.insert(0, os.path.join(_SCRIPTS, f"task{task}"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("out", os.path.join(_SCRIPTS, f"task{task}", "out.py"))
    o = importlib.util.module_from_spec(spec)
    sys.modules["out"] = o
    spec.loader.exec_module(o)
    o.one.RUNS, o.TAKEN, o.EXPORT = os.path.abspath(TAKES[task][0]), TAKES[task][1], EXPORT
    if task == "137":
        o.LAM = 2.13
    else:
        o.LADDER = {"least": o.TAKEN}
    return o


def write(task: str) -> None:
    o = theirs(task)
    o.write(o.TAKEN) if task == "137" else o.write()
    _, _, by, words, files = TAKES[task]
    for nm in files:
        path = os.path.join(EXPORT, nm + ".json")
        with open(path, encoding="utf-8") as f:
            head = json.load(f)
        m = head["making"]
        m["solve"]["task"], m["layingText"] = by, m["layingText"].split("。")[0]
        if words:
            if words[0] not in m["rule"]:
                raise RuntimeError(f"{nm}: its making has other words")
            m["rule"] = m["rule"].replace(*words)
        with open(path, "w", encoding="utf-8") as f:
            f.write(o.ex.written(head) + "\n")


def check(task: str, part: str | None) -> None:
    o = theirs(task)
    all_of = {f.__name__: f for f in (o.PARTS.values() if isinstance(o.PARTS, dict) else o.PARTS)}
    if part:
        all_of[part]()
        return
    parts = list(all_of)
    runs = [subprocess.Popen([sys.executable, "-W", "ignore", os.path.abspath(__file__), task, "check", nm], stdout=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS="1")) for nm in parts]
    for nm, run in zip(parts, runs):
        print(run.communicate()[0], end="")
        if run.returncode:
            raise RuntimeError(f"{nm}: did not finish")


def before() -> None:
    print("| 組み | λ / D | 区間 / D | 1 段の角 | 外形の幅 / D | Σℓ ÷（糸 × L） | 点 | 点のファイル |\n|" + "---|" * 8)
    for task, (*_, files) in TAKES.items():
        for nm in files:
            for folder, t in ((os.path.join(_SCRIPTS, f"task{task}", "export"), "いま"), (EXPORT, "新しい")):
                if not os.path.exists(os.path.join(folder, nm + ".json")):
                    continue
                with open(os.path.join(folder, nm + ".json"), encoding="utf-8") as f:
                    h = json.load(f)
                turn = "—" if h["section"]["yarnsHomeAfter"] == 1 else f"{np.degrees(h['section']['turn']):+.2f}°"
                print(f"| {h['name']}、{t} | {h['pitch']:g} | {h['section']['length']:.2f} | {turn} | {h['outline']['narrowest']:.2f}〜{h['outline']['widest']:.2f} | {h['making']['lengthOverAxis']:.5f} | "
                      f"{h['points']['count']:,} | {h['points']['bytes'] / 1000:.0f} kB |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1] == "before":
        before()
    elif sys.argv[2:3] == ["check"]:
        check(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        write(sys.argv[1])
