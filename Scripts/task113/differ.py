"""Task 113 追補1: every_braid.sh で撮った2つの folder を、同じ名前の絵どうし画素ごとに比べる。

    .build/task075/venv/bin/python Scripts/task113/differ.py <前の folder> <後の folder>

違う画素の数と、いちばん大きな差（0〜255）を出す。時計は every_braid.sh が止めてあるので、
画面の全体を比べる。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

before, after = (Path(p) for p in sys.argv[1:3])
for path in sorted(before.glob("*.png")):
    other = after / path.name
    if not other.exists():
        print(f"{path.stem:24} 後が無い")
        continue
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    b = np.asarray(Image.open(other).convert("RGB")).astype(int)
    if a.shape != b.shape:
        print(f"{path.stem:24} 大きさが違う {a.shape} {b.shape}")
        continue
    d = np.abs(a - b).max(axis=2)
    print(f"{path.stem:24} 違う画素 {int((d > 0).sum()):8}  最大の差 {int(d.max()):3}")
