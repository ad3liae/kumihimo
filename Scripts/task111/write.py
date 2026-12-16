"""Task 111: the 短い形 of the braids that have one, written in Task 097's form (`Scripts/task097/FORMAT.md`, version 1) into Scripts/task111/export/ (which is committed), and
checked by Task 097's steps. **None of them is in the app**, and the files the app's were copied from are not touched: putting one in is another brief's.

    .build/task075/venv/bin/python Scripts/task111/write.py            # export/{the app's id}-short.json, .f32, of the shortest settled solve of each braid that passes the line
    .build/task075/venv/bin/python Scripts/task111/write.py check      # ten sections from the files alone, the numbers against the app's file, files spoilt on purpose

Names, numbers, colours, the yarns' tensions: the app's file's. A yarn's number is found from the points: every silk of the solve the app's file was written from is looked up in
that file (and the header made again from that solve has to be the file's own, or nothing is written).
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import replace

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import against as at  # noqa: E402

ag, fr, pu, rv = at.ag, at.fr, at.pu, at.rv
ck = rv.ss.by_path("check097", "task097", "check.py")                       # by its file: several tasks have a `check`
ex, rd = ck.ex, ck.rd
EXPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")
KEPT = ("numbering", "tension")                                             # the app's header's fields that Task 097's form has not


def files(name: str) -> tuple[str, str]:
    """(the app's id, the folder its file is in)"""
    folder, id_ = os.path.split(ag.BRAIDS[name].export)
    return id_, os.path.join(ag.REPO, "Scripts", folder)


def numbers(name: str) -> list[int]:
    """yarn (as the solve counts them, from 0) -> its number in the app's file"""
    id_, folder = files(name)
    sec, (sh, g) = rd.load(id_, folder), ag.now(name)
    unit, y = float(g["unit"]), np.asarray(g["yarn_of"])
    begins = np.array([p[0] for p in sec.lines])
    out: dict[int, int] = {}
    for f in range(sh.silks):
        p = sh.chain(f) / unit
        k = int(np.linalg.norm(begins - p[0], axis=1).argmin())
        if len(sec.lines[k]) != len(p) or np.abs(sec.lines[k] - p).max() > 1e-5 or out.setdefault(int(y[f]), int(sec.yarn[k])) != int(sec.yarn[k]):
            raise RuntimeError(f"{name}: silk {f} is not in the app's file")
    return [out[k] for k in range(len(out))]


def made(name: str, id_: str, sh: fr.Shape, g: dict, path: str) -> tuple[dict, bytes]:
    was = ag.header(name)
    way = was["making"]["laying"]
    rv.BRAIDS.setdefault(name, rv.Braid(name, float(g["lam"]), np.asarray(g["n"])))            # only its start's name is read, and it is written over below
    task = ex.Task(name, id_, was["name"], was["sources"], was["cyclesPerSection"], None, was["checkColouring"])
    head, raw = ex.header(task, sh, g, path, way, {way: ex.ratio(sh)}, numbers(name), False)
    return dict(head, **{k: was[k] for k in KEPT if k in was}), raw


def again(name: str) -> None:
    """The app's file made again from its own solve: the same silks, points and measures."""
    was = ag.header(name)
    sh, g = ag.now(name)
    head, _ = made(name, was["id"], sh, g, ag.BRAIDS[name].now)
    same = {k: head[k] == was[k] for k in ("silks", "points", "outline", "yarns", "section", "pitch", "silkDiameter")}
    if not all(same.values()):
        raise RuntimeError(f"{name}: the app's file does not come again: {same}")


def short(name: str) -> tuple[str, float] | None:
    tag, sh = ag.shortest(name)
    was, g0 = ag.now(name)
    w = ag.weights(name, g0["yarn_of"])
    off = pu.energy(sh, w) / pu.energy(was, w) - 1.0
    return (tag, off) if off <= at.LINE else None


def write() -> None:
    os.makedirs(EXPORT, exist_ok=True)
    for name, b in ag.BRAIDS.items():
        got = short(name)
        if got is None:
            print(f"{b.title}: no 短い形")
            continue
        again(name)
        tag, off = got
        path, was = ag.path_of(name, tag), ag.header(name)
        sh, g = fr.load(path)
        id_ = was["id"] + "-short"
        head, raw = made(name, id_, sh, g, path)
        m = head["making"]
        m["rule"] = was["making"]["rule"]
        m["layingText"] = was["making"]["layingText"]
        m["lengthOverAxisOtherLaying"] = was["making"]["lengthOverAxisOtherLaying"]
        m["solve"].update(start=str(g["began"]), task=111, tag=tag)
        m["shorterThan"] = {"file": f"Scripts/{b.export}.json", "by": round(-off, 6), "note": "アプリに入っている形より Σℓ（十六金剛ねじり組は Σ wᵢ ℓᵢ）がこの割合だけ短い。アプリには入れていない"}
        with open(os.path.join(EXPORT, id_ + ".json"), "w", encoding="utf-8") as f:
            f.write(ex.written(head) + "\n")
        with open(os.path.join(EXPORT, head["points"]["file"]), "wb") as f:
            f.write(raw)
        o, p = head["outline"], was["outline"]
        print(f"{id_}: {tag}, {100 * off:+.3f}%, turn {math.degrees(head['section']['turn']):+.3f} deg, {len(head['silks']['yarn'])} silks, {head['points']['count']} points, {len(raw) / 1000:.0f} kB; "
              f"outline {p['widest']} x {p['narrowest']} -> {o['widest']} x {o['narrowest']} D", flush=True)


def check() -> None:
    print(f"| 組み | 継ぎ目の離れ（D、基準 {ck.SEAM:g}） | {ck.SECTIONS} 区間の絹糸どうしの最短（太さ = 1） | 継ぎ目のそば | 0.999 より近い組 | 解から作った紐との差（D、点の数） | 次の番号がアプリのファイルと同じ | 巻き方の違う糸の組 |\n|" + "---|" * 8)
    spoilt = []
    for name in ag.BRAIDS:
        id_, folder = files(name)
        if not os.path.exists(os.path.join(EXPORT, id_ + "-short.json")):
            continue
        s, was = rd.load(id_ + "-short", EXPORT), rd.load(id_, folder)
        thick = float(s.head["silkDiameter"])

        def wound(t: rd.Section) -> str:
            if t.next_yarn != was.next_yarn:
                return "番号の行き先が違う"
            a, b = ck.home(ck.cores(t)[0]), ck.home(ck.cores(was)[0])
            i, j = np.triu_indices(len(a), 1)
            d = (a - b)[i, j]
            return f"{int((np.abs(d - round(float(np.median(d)))) > 0.5).sum())} / {len(d)}"
        lines, _ = rd.cord(s, ck.SECTIONS)
        low, under, seam = ck.nearest(lines, thick, s.length)
        off, n = ck.against(s, lines)
        print(f"| {s.head['name']} | {rd.seams(s).max():.1e} | {low:.5f} | {seam:.5f} | {under} | {off:.1e}（{n}） | {'同じ' if s.next_yarn == was.next_yarn else '違う'} | {wound(s)} |", flush=True)
        sec, nxt = s.head["section"], s.next.copy()
        nxt[[0, 1]] = nxt[[1, 0]]
        cells = []
        for t in (replace(s, head=dict(s.head, section=dict(sec, turn=sec["turn"] + 1e-4))), replace(s, head=dict(s.head, section=dict(sec, length=0.99 * sec["length"]))), replace(s, next=nxt)):
            lo, un, _ = ck.nearest(rd.cord(t, 3)[0], thick, t.length)
            cells.append(f"{rd.seams(t).max():.1e}、{lo:.4f}（{un}）")
        a, b = sorted(s.next_yarn)[:2]
        f = lambda q, a=a, b=b: {a: b, b: a}.get(q, q)  # noqa: E731
        cells.append(wound(replace(s, yarn=np.array([f(int(q)) for q in s.yarn]), head=dict(s.head, yarns=[dict(y, number=f(y["number"]), next=f(y["next"])) for y in s.head["yarns"]]))))
        spoilt.append(f"| {s.head['name']} | " + " | ".join(cells) + " |")
    print("\nわざと壊す（継ぎ目の離れ D、絹糸どうしの最短（0.999 より近い組））\n\n| 組み | ねじを 1e-4 rad 違える | 区間を 1% 詰める | 絹糸 2 本の行き先を入れかえる | 番号を 2 つ入れかえる: 巻き方の違う糸の組 |\n|" + "---|" * 5)
    print("\n".join(spoilt))


if __name__ == "__main__":
    np.seterr(all="ignore")
    check() if sys.argv[1:] == ["check"] else write()
