"""Task 097: the exported sections read, and cords of them put together. **Needs nothing but the exported files** (numpy and the standard library; no solver,
no earlier task): what the app has to do, in the shortest form. The format is `FORMAT.md`.

    .build/task075/venv/bin/python Scripts/task097/read.py            # what is in every exported file
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import sys
from dataclasses import dataclass

import numpy as np

EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")


@dataclass(frozen=True)
class Section:
    head: dict
    lines: list[np.ndarray]             # silk by silk (points, 3), D: from its first point to the first point of the silk it goes on as
    yarn: np.ndarray                    # (silks,) the number of the yarn each silk is of
    next: np.ndarray                    # (silks,) the silk (index) each goes on as in the next section

    @property
    def length(self) -> float:
        return float(self.head["section"]["length"])

    @property
    def turn(self) -> float:
        return float(self.head["section"]["turn"])

    @property
    def next_yarn(self) -> dict[int, int]:
        return {y["number"]: y["next"] for y in self.head["yarns"]}


def load(name: str, folder: str = EXPORT) -> Section:
    """Section `name` (the app's recipe id)."""
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        head = json.load(f)
    if (head["format"], head["formatVersion"]) != ("kumihimo-section", 1):
        raise ValueError("not a section this reads")
    with open(os.path.join(folder, head["points"]["file"]), "rb") as f:
        raw = f.read()
    if len(raw) != head["points"]["bytes"] or hashlib.sha256(raw).hexdigest() != head["points"]["sha256"]:
        raise ValueError("the points are not the ones the header was written with")
    xyz = np.frombuffer(raw, dtype="<f4").reshape(-1, 3).astype(float)
    s = head["silks"]
    lines = [xyz[a:a + n] for a, n in zip(s["firstPoint"], s["pointCount"])]
    return Section(head, lines, np.array(s["yarn"]), np.array(s["next"]))


def placed(p: np.ndarray, sec: Section, k: int) -> np.ndarray:
    """Points of section 0 where section k has them: turned k times the turn about the axis, then moved k lengths along it (from the numbers
    themselves each time, so nothing adds up over a long cord)."""
    a = k * sec.turn
    c, s = math.cos(a), math.sin(a)
    return np.stack([p[:, 0] + k * sec.length, c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]], axis=1)


def thread_of(sec: Section, k: int) -> dict[int, int]:
    """The thread (the number its colour goes by: the place it began the cord at) that yarn `number` of section k is a piece of."""
    out = {n: n for n in sec.next_yarn}
    for _ in range(k):
        out = {sec.next_yarn[n]: t for n, t in out.items()}
    return out


def tiles(sec: Section, sections: int):
    """(section k, silk, its thread, its points placed), tube by tube: as the app draws them."""
    for k in range(sections):
        thread = thread_of(sec, k)
        for f, p in enumerate(sec.lines):
            yield k, f, thread[int(sec.yarn[f])], placed(p, sec, k)


def cord(sec: Section, sections: int) -> tuple[list[np.ndarray], list[int]]:
    """(every silk followed through the whole cord as one line, the silk that begins section 0 being the line's number; the line's thread). Where two
    sections meet the point is taken once, from the later one."""
    lines, threads = [], []
    for f0 in range(len(sec.lines)):
        f, out = f0, []
        for k in range(sections):
            p = placed(sec.lines[f], sec, k)
            out.append(p if k == sections - 1 else p[:-1])
            f = int(sec.next[f])
        lines.append(np.concatenate(out))
        threads.append(int(sec.yarn[f0]))
    return lines, threads


def seams(sec: Section) -> np.ndarray:
    """(silks,) how far each silk's last point is from where the silk it goes on as begins the next section, D."""
    return np.array([np.linalg.norm(p[-1] - placed(sec.lines[g][:1], sec, 1)[0]) for p, g in zip(sec.lines, sec.next)])


def names(folder: str = EXPORT) -> list[str]:
    return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(folder, "*.json")))


if __name__ == "__main__":
    for nm in sys.argv[1:] or names():
        s = load(nm)
        h = s.head
        print(f"{nm}（{h['name']}）: λ {h['pitch']:g} D、区間 {s.length:.4f} D、ねじ {math.degrees(s.turn):+.3f}°、糸 {len(h['yarns'])} 本、絹糸 {len(s.lines)} 本（太さ {h['silkDiameter']:.4f} D）、"
              f"点 {sum(len(p) for p in s.lines)}、継ぎ目の離れ {seams(s).max():.1e} D、次の番号 " + " ".join(f"{a}→{b}" for a, b in s.next_yarn.items()))
