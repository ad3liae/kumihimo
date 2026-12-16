"""Task 104: 十六金剛ねじり組 S, the mirror (y -> -y) of the Z that Task 103 wrote, as a file of its own in Scripts/task104/export/ (committed), the way Task 097 wrote
八つ金剛 Z from S (`Scripts/task097/export.py`, `mirror=True`). Nothing is solved: Z's own file is read, and no point but its y changes.

    .build/task075/venv/bin/python Scripts/task104/mirror.py            # export/jyuroku-kongo-nejiri-s-16.json, .f32
    .build/task075/venv/bin/python Scripts/task104/mirror.py check      # against Z's file, against the textbook's p.89, and Task 097's steps from the files alone

**The numbers.** A number is the place a thread is at when the section begins, and the textbook begins S (p.89) in the same slits as Z (p.88), the threads that come up
as the ridge in the same four. The mirror that keeps them there is the one that takes 北左 to 北右: n -> 3 - n round the sixteen (slit n -> 17 - n of the disk). p.89's
own figures are p.88's under slit n -> 33 - n; the two differ by half a turn, which this braid's hands do not see (`check` says so).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "task103"))
import nejiri as nj  # noqa: E402
import export as ex  # noqa: E402   (Task 097's: `outline`, `written`)

FROM, EXPORT = os.path.join(_HERE, "..", "task103", "export"), os.path.join(_HERE, "export")
Z_ID, S_ID = "jyuroku-kongo-nejiri-16", "jyuroku-kongo-nejiri-s-16"
# p.89, written down from its own figures: the slits it begins in are p.88's
DISK_S = (((16, 2), (32, 18)), ((21, 13), (11, 23)), ((24, 10), (8, 26)), ((27, 7), (5, 29)))
END_S = (1, 2, 6, 7, 9, 10, 12, 13, 17, 18, 22, 23, 25, 26, 28, 29)                    # 「1段目終了」


def mirrored(n: int) -> int:
    return (2 - n) % 16 + 1


def files(folder: str, name: str) -> tuple[dict, np.ndarray]:
    with open(os.path.join(folder, name + ".json"), encoding="utf-8") as f:
        head = json.load(f)
    with open(os.path.join(folder, head["points"]["file"]), "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != head["points"]["sha256"]:
        raise RuntimeError(f"{name}: not the points its header was written with")
    return head, np.frombuffer(raw, dtype="<f4").reshape(-1, 3)


def write() -> None:
    z, points = files(FROM, Z_ID)
    yarn, nxt = np.array(z["silks"]["yarn"]), np.array(z["silks"]["next"])
    lines = [points[a:a + n] * np.array([1, -1, 1], dtype="<f4") for a, n in zip(z["silks"]["firstPoint"], z["silks"]["pointCount"])]
    num = np.array([mirrored(int(n)) for n in yarn])
    order = np.lexsort((np.arange(len(num)), num))                                     # silks of thread 1 first, then 2, ... as in every file
    back = np.empty(len(num), dtype=int)
    back[order] = np.arange(len(num))
    lines = [lines[f] for f in order]
    count = [len(p) for p in lines]
    raw = np.concatenate(lines).astype("<f4").tobytes()
    turn = -z["section"]["turn"]
    by = {mirrored(y["number"]): dict(y, number=mirrored(y["number"]), next=mirrored(y["next"])) for y in z["yarns"]}
    head = dict(
        z, id=S_ID, name="十六金剛ねじり組S", sources=[ex._book(ex.TEXTBOOK, 89)], section=dict(z["section"], turn=turn), yarns=[by[n] for n in sorted(by)],
        silks={"yarn": num[order].tolist(), "next": back[nxt[order]].tolist(), "firstPoint": np.concatenate([[0], np.cumsum(count)[:-1]]).tolist(), "pointCount": count},
        points=dict(z["points"], file=S_ID + ".f32", sha256=hashlib.sha256(raw).hexdigest()),
        outline=ex.outline([p.astype(float) for p in lines], z["section"]["length"], turn, z["silkDiameter"]),
        making=dict(z["making"], mirrorOf=Z_ID),
        numbering=dict(z["numbering"], rule="区間の始まりで糸が居る場所。番号は Z と同じ場所（北の左から上から見て時計回り）。Z の n の糸は、鏡では 3 − n（16 で回る）の場所に居る"),
    )
    head["checkColouring"] = dict(z["checkColouring"], source=dict(z["checkColouring"]["source"], colouring="Z と同じ色を同じ場所に（" + z["checkColouring"]["source"]["colouring"] + "）"))
    os.makedirs(EXPORT, exist_ok=True)
    with open(os.path.join(EXPORT, S_ID + ".json"), "w", encoding="utf-8") as f:
        f.write(ex.written(head) + "\n")
    with open(os.path.join(EXPORT, S_ID + ".f32"), "wb") as f:
        f.write(raw)
    print(f"{S_ID}: turn {math.degrees(turn):+.3f}°, {len(count)} silks, {sum(count)} points; numbers go " + " ".join(f"{y['number']}→{y['next']}" for y in head["yarns"]) + f"; outline {head['outline']}")


def a_dan(hands: tuple, end: tuple) -> dict[int, int]:
    """Where a dan of the book's disk leaves the thread of each place, the places the slits of the start clockwise from slit 8 (`nejiri.on_disk`'s numbers)."""
    place = {n: (12 + k) % 16 + 1 for k, n in enumerate(nj.DISK_BEGIN)}
    at = dict(place)
    for hand in hands:
        for a, b in hand:
            if b in at:
                raise RuntimeError(f"slit {b} is taken")
            at[b] = at.pop(a)
    if tuple(sorted(at)) != tuple(sorted(end)):
        raise RuntimeError("the dan does not end in the book's slits")
    step = 1 if 2 in end and 1 in end else -1                                          # the slits stand one further on (S) or back (Z)
    return {thread: place[(n - step - 1) % 32 + 1] for n, thread in at.items()}


def check() -> None:
    z, zp = files(FROM, Z_ID)
    s, sp = files(EXPORT, S_ID)

    def one(head: dict, points: np.ndarray, thread: int) -> np.ndarray:
        return np.concatenate([points[a:a + n] for y, a, n in zip(head["silks"]["yarn"], head["silks"]["firstPoint"], head["silks"]["pointCount"]) if y == thread])
    same = all(np.array_equal(one(z, zp, n) * np.array([1, -1, 1], dtype="f4"), one(s, sp, mirrored(n))) for n in range(1, 17))
    print(f"点は Z の y の符号を変えただけ: {same}。ねじ {math.degrees(z['section']['turn']):+.3f}° と {math.degrees(s['section']['turn']):+.3f}°、外形 {z['outline']} と {s['outline']}")
    for head, hands, end, page in ((z, nj.DISK, nj.DISK_END, 88), (s, DISK_S, END_S, 89)):
        print(f"{head['id']} の次の番号は教科書 p.{page} の 1 段と同じ: {a_dan(hands, end) == {y['number']: y['next'] for y in head['yarns']}}")
    flip = lambda n: (33 - n - 1) % 32 + 1  # noqa: E731
    sets = [{(flip(a), flip(b)) for a, b in h} for h in nj.DISK]
    print(f"p.89 の 4 手は p.88 の切り込み n → 33 − n: {sets == [set(h) for h in DISK_S]}、終わりも: {tuple(sorted(flip(n) for n in nj.DISK_END)) == END_S}")
    goes = {y["number"]: y["next"] for y in z["yarns"]}
    print(f"Z の手順は半周ずらしても同じ: {all((goes[n] + 7) % 16 + 1 == goes[(n + 7) % 16 + 1] for n in goes)}")
    ck = nj.rv.ss.by_path("check097", "task097", "check.py")
    for head, folder in ((z, FROM), (s, EXPORT)):
        t = ck.rd.load(head["id"], folder)
        lines, _ = ck.rd.cord(t, ck.SECTIONS)
        low, under, seam = ck.nearest(lines, float(head["silkDiameter"]), t.length)
        print(f"{head['id']} を {ck.SECTIONS} 区間: 継ぎ目の離れ {ck.rd.seams(t).max():.1e} D、絹糸どうしの最短 {low:.5f} d_f（継ぎ目のそば {seam:.5f}）、0.999 より近い組 {under}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
