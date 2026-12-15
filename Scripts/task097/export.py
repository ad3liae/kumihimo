"""Task 097: the solved repeats written the way the app reads them (`FORMAT.md`), into Scripts/task097/export/ (which is committed).

    .build/task075/venv/bin/python Scripts/task097/export.py            # 八つ金剛組 S and Z; the other three are Task 099's now (`LATER`)
    .build/task075/venv/bin/python Scripts/task097/export.py layings    # both ways of laying each, and which is taken

Of the two ways the bundles were laid (`resolve.py`) the one with the shorter sum of lengths is written. 八つ金剛 Z is S seen in a mirror (y -> -y).

**The yarns' numbers are the app's**: the stand place (1 at the north, clockwise) at which the yarn is when the section begins. This module knows them from the
earlier tasks (`Task.number`); `check.py numbers` holds them against the app's own tables.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from dataclasses import dataclass, field

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import starts as ss  # noqa: E402
import resolve as rv  # noqa: E402

fa, fr, bu = ss.fa, ss.fr, rv.bu
EXPORT = os.path.join(_HERE, "export")
TEXTBOOK, RECIPES = "かわいい組ひもの教科書", "うつくしい組ひもと小物のレシピ"

# the stand places of the four faces, in the order Task 092 and 094 count a face's yarns in (faces 1 north, 2 west, 3 south, 4 east; west to east, north to
# south): `genji.BOARD_FACES`, written out here because 092's and 094's modules do not load in one process
GENJI_PLACES = (15, 16, 1, 2, 14, 13, 12, 11, 10, 9, 8, 7, 3, 4, 5, 6)


def genji_numbers(after: np.ndarray) -> list[int]:
    """yarn (as Tasks 092-096 name it) -> the place it is at when the section begins. The repeats solved in those tasks are the second dan, with the yarns named
    by the places they were set on at before the first: `after` is who is at each place after one dan."""
    out = [0] * 16
    for place, yarn in enumerate(after):
        out[int(yarn)] = GENJI_PLACES[place]
    return out


def _after_a_dan(name: str) -> np.ndarray:
    """Worked by the earlier task's own module, 092's `genji` or 094's `maru_genji`, in a process of its own (they do not load together)."""
    import subprocess
    code = {"hira": "import genji as g", "maru": "import maru_genji as g"}[name]
    task = {"hira": "task092", "maru": "task094"}[name]
    got = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {os.path.join(fa._SCRIPTS, task)!r}); {code}; print(*g.dan_permutation())"],
                         check=True, capture_output=True, text=True).stdout
    return np.array([int(v) for v in got.split()[-16:]])


@dataclass(frozen=True)
class Task:
    name: str                           # `resolve.BRAIDS`
    id: str                             # the app's recipe id
    title: str
    sources: list[dict]
    cycles: int                         # in a section
    number: list[int] | None            # yarn -> its number; None: the 源氏's, worked
    colouring: dict = field(default_factory=dict)


def _book(title: str, page: int) -> dict:
    return {"book": title, "page": page}


def _colouring(book: dict, where: str, colours: dict[str, tuple], names: dict[int, str]) -> dict:
    return {"source": dict(book, colouring=where), "colours": {k: [round(float(c), 3) for c in v] for k, v in colours.items()},
            "yarns": {str(n): names[n] for n in sorted(names)}}


_FACES = {"north": (15, 16, 1, 2), "east": (3, 4, 5, 6), "south": (10, 9, 8, 7), "west": (14, 13, 12, 11)}
KONGO = _colouring(_book(RECIPES, 54), "p.8 の写真の色（Task 086 が写真から読んだ値）", {"黄": (0.933, 0.882, 0.718), "橙": (0.651, 0.306, 0.184)},
                   {n: "黄" if n in (1, 2, 5, 6) else "橙" for n in range(1, 9)})
TASKS = [
    Task("yotsu", "maru-yotsu-4", "丸四つ組", [_book(TEXTBOOK, 52)], 1, [1, 2, 3, 4],
         _colouring(_book(TEXTBOOK, 52), "見出しの写真の色（Task 081 が写真から読んだ値）", {"緑": (0.740, 0.794, 0.639), "紫": (0.539, 0.345, 0.539)},
                    {1: "緑", 2: "紫", 3: "緑", 4: "紫"})),
    Task("yatsu", "yatsu-kongo-s-8", "八つ金剛組S", [_book(TEXTBOOK, 37), _book(RECIPES, 54)], 2, list(range(1, 9)), KONGO),
    Task("hira", "hira-genji-16", "十六平源氏組", [_book(RECIPES, 72), _book(TEXTBOOK, 96)], 1, None,
         _colouring(_book(RECIPES, 72), "縦 155・横 169（Task 092 の絵の色）", {"青": (0.11, 0.15, 0.42), "白": (0.93, 0.93, 0.90)},
                    {n: "青" if n in _FACES["north"] + _FACES["south"] else "白" for n in range(1, 17)})),
    Task("maru", "maru-genji-16", "十六丸源氏組", [_book(RECIPES, 73), _book(TEXTBOOK, 94)], 1, None,
         _colouring(_book(RECIPES, 73), "a、155・169（Task 094 の絵の色）", {"青": (0.20, 0.27, 0.66), "白": (0.95, 0.95, 0.93)},
                    {n: "青" if n in (15, 16, 14, 13, 8, 7, 5, 6) else "白" for n in range(1, 17)})),
]
# S's yarn numbers in the mirror: a slit n of the disk is seen at 9 - n (the book's top, between slits 4 and 5, stays where it is), so places 1, 2 change over,
# 3, 4 and 7, 8, and 5, 6
MIRRORED = {1: 2, 2: 1, 3: 8, 4: 7, 5: 6, 6: 5, 7: 4, 8: 3}
Z_ID, Z_TITLE, Z_SOURCES = "yatsu-kongo-z-8", "八つ金剛組Z", [_book(TEXTBOOK, 36), _book(RECIPES, 55)]

# What is in `export/` for these is a later solve, the section's turn held at 0. Writing this task's over it would bring the slow turn back:
# Scripts/task099/write.py writes them
LATER = {"yotsu": 99, "hira": 99, "maru": 99}

WAY_TEXT = {"own": "束は出発の解と同じだけ回る", "least": "束は一番回らない（ねじらない）"}


def run(name: str, way: str) -> tuple[str, fr.Shape, dict]:
    path = os.path.join(rv.RUNS, rv.stem(name, way) + ".npz")
    sh, g = fr.load(path)
    return path, sh, g


def ratio(sh: fr.Shape) -> float:
    return float(sh.lengths().sum() / (sh.silks * sh.L))


def chosen(name: str) -> tuple[str, dict[str, float]]:
    """(the way of laying with the shorter sum, {way: sum / (silks x section)}); only solves that settled."""
    out = {}
    for way in rv.WAYS:
        if os.path.exists(os.path.join(rv.RUNS, rv.stem(name, way) + ".npz")):
            _, sh, g = run(name, way)
            if str(g["done"]) == "settled":
                out[way] = ratio(sh)
    return min(out, key=out.get), out


def overlap(sh: fr.Shape) -> float:
    prob = fa.Fast(sh, threads=4)
    return float(prob.overlap(prob.start()))


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def outline(lines: list[np.ndarray], L: float, psi: float, thick: float) -> dict:
    """How much room the braid takes, the section's slow turn taken off (so a long flat braid is as wide as it looks), silks' thickness counted."""
    p = np.concatenate(lines)
    a = -psi * p[:, 0] / L
    y, z = np.cos(a) * p[:, 1] - np.sin(a) * p[:, 2], np.sin(a) * p[:, 1] + np.cos(a) * p[:, 2]
    degs = np.arange(0.0, 180.0, 1.0)
    ext = np.array([np.ptp(y * math.cos(t) + z * math.sin(t)) for t in np.radians(degs)]) + thick
    return {"radius": round(float(np.hypot(p[:, 1], p[:, 2]).max() + thick / 2.0), 4), "widest": round(float(ext.max()), 4), "widestAngle": round(math.radians(float(degs[ext.argmax()])), 4),
            "narrowest": round(float(ext.min()), 4), "narrowestAngle": round(math.radians(float(degs[ext.argmin()])), 4)}


def header(task: Task, sh: fr.Shape, g: dict, path: str, way: str, ways: dict[str, float], number: list[int], mirror: bool) -> tuple[dict, bytes]:
    unit, thick = float(g["unit"]), 1.0 / float(g["unit"])
    yarn_of = np.asarray(g["yarn_of"])
    num = np.array([number[int(y)] for y in yarn_of])
    if mirror:
        num = np.array([MIRRORED[int(v)] for v in num])
    order = np.lexsort((np.arange(sh.silks), num))                        # silks of yarn 1 first, then 2, ...
    back = np.empty(sh.silks, dtype=int)
    back[order] = np.arange(sh.silks)
    flip = np.array([1.0, -1.0, 1.0]) if mirror else np.ones(3)
    lines = [sh.chain(int(f)) * flip / unit for f in order]
    nxt = back[sh.src[order]]
    L, psi = sh.L / unit, float(sh.psi) * (-1.0 if mirror else 1.0)
    num = num[order]
    goes = {}
    for f, n in enumerate(num):
        goes.setdefault(int(n), set()).add(int(num[nxt[f]]))
    if any(len(v) != 1 for v in goes.values()):
        raise RuntimeError("a yarn's silks go on as silks of two yarns")
    count = [len(p) for p in lines]
    data = np.concatenate(lines).astype("<f4")
    raw = data.tobytes()
    home, cur = 1, nxt.copy()
    while not np.array_equal(cur, np.arange(len(cur))):
        home, cur = home + 1, nxt[cur]
    yarns_home = 1
    now = {n: next(iter(v)) for n, v in goes.items()}
    step = dict(now)
    while any(a != b for a, b in now.items()):
        yarns_home, now = yarns_home + 1, {n: step[m] for n, m in now.items()}
    id_ = Z_ID if mirror else task.id
    making = {
        "rule": "絹糸の長さの和が最小、重なり無し、曲げ無し（ℓ_b = 0）。点は 3 次元で自由、区間の繰り返しの条件つき（Task 095）",
        "laying": way, "layingText": WAY_TEXT[way] + ("。両方の敷き方が同じになる組み" if len(ways) == 1 else ""),
        "lengthOverAxis": round(ratio(sh), 5),
        "lengthOverAxisOtherLaying": round(next(v for k, v in ways.items() if k != way), 5) if len(ways) > 1 else None,
        "greatestOverlap": float(f"{overlap(sh) * thick:.2e}"),
        "solve": {"file": os.path.basename(path), "sha256": _sha(path), "start": rv.BRAIDS[task.name].start, "task": 97},
        "mirrorOf": task.id if mirror else None,
    }
    head = {
        "format": "kumihimo-section", "formatVersion": 1, "id": id_, "name": Z_TITLE if mirror else task.title,
        "sources": Z_SOURCES if mirror else task.sources,
        "axes": {"unit": "D", "x": "天（右）の向き。紐の軸", "y": "上から見て右（東）", "z": "上から見て奥（北、台の 1 面）", "turn": "上（天）から見て反時計回りが正、rad", "hand": "右手系"},
        "pitch": float(g["lam"]), "cyclesPerSection": task.cycles,
        "section": {"length": L, "turn": psi, "yarnsHomeAfter": yarns_home, "silksHomeAfter": home},
        "silkDiameter": thick,
        "yarns": [{"number": n, "silks": int((num == n).sum()), "diameter": round(bu.outer(int((num == n).sum())) * thick, 5), "next": next(iter(goes[n]))} for n in sorted(goes)],
        "silks": {"yarn": num.tolist(), "next": nxt.tolist(), "firstPoint": np.concatenate([[0], np.cumsum(count)[:-1]]).tolist(), "pointCount": count},
        "points": {"file": id_ + ".f32", "type": "float32, little-endian, x y z", "count": len(data), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()},
        "outline": outline(lines, L, psi, thick),
        "checkColouring": dict(KONGO, source=dict(_book(RECIPES, 55), colouring="S と同じ色を同じ場所に（本の a）")) if mirror else task.colouring,
        "making": making,
    }
    return head, raw


def written(value, depth: int = 0) -> str:
    """JSON with the short lists and objects on one line, so that a change of the solve shows where it is."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or len(flat) < 150 or depth >= 2:
        return flat
    pad = "  " * (depth + 1)
    if isinstance(value, dict):
        return "{\n" + ",\n".join(f"{pad}{json.dumps(k, ensure_ascii=False)}: {written(v, depth + 1)}" for k, v in value.items()) + "\n" + "  " * depth + "}"
    return "[\n" + ",\n".join(pad + written(v, depth + 1) for v in value) + "\n" + "  " * depth + "]"


def write(task: Task, mirror: bool = False) -> None:
    way, ways = chosen(task.name)
    path, sh, g = run(task.name, way)
    number = task.number or genji_numbers(_after_a_dan(task.name))
    head, raw = header(task, sh, g, path, way, ways, number, mirror)
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, head["id"] + ".json"), "w", encoding="utf-8") as f:
        f.write(written(head) + "\n")
    with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
        f.write(raw)
    print(f"{head['id']}: {head['making']['laying']}, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {head['points']['bytes'] / 1000:.0f} kB; numbers go "
          + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; home after {head['section']['yarnsHomeAfter']} (silks {head['section']['silksHomeAfter']})", flush=True)


def layings() -> None:
    print("| 組み | own: Σℓ / (絹糸 × 区間) | least | 採った方 |\n|---|---|---|---|")
    for name in rv.BRAIDS:
        way, ways = chosen(name)
        print(f"| {name} | " + " | ".join(f"{ways[w]:.4f}" if w in ways else "—" for w in rv.WAYS) + f" | {way} |")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:] == ["layings"]:
        layings()
    else:
        for t in TASKS:
            if t.name in LATER:
                print(f"{t.id}: Task {LATER[t.name]}'s, not written here (Scripts/task{LATER[t.name]:03d}/write.py)")
                continue
            write(t)
            if t.name == "yatsu":
                write(t, mirror=True)
