"""Task 134: a first look at a solve: the cord from its broad face, its edge and the back (Task 125's `peek.py`), in the textbook's three colourings. .build/task134/peek/<name>.png

    .build/task075/venv/bin/python Scripts/task134/peek.py NAME [colouring ...]        # KARA_ORDER=swap: the other order's solves

`figure`: p.62's 組みはじめ and heading (4・5・20・21 salmon, the rest violet); `tail`: p.63's left photo (20・21 alone another colour); `halves`: its right one (the far side 4・5・12・29 orange,
the near side violet).
"""
from __future__ import annotations

import os
import sys

import numpy as np

import base

p125 = base.by_path("peek125", "task125", "peek.py")                    # reads this folder's `base`
lk, broad, yarns, unit_of, COLOURINGS = p125.lk, p125.broad, p125.yarns, p125.unit_of, p125.COLOURINGS
SALMON, PALE, CREAM, GREEN, VIOLET, ORANGE, SKY, SAND = p125.SALMON, p125.PALE, p125.CREAM, p125.GREEN, p125.VIOLET, p125.ORANGE, p125.SKY, p125.SAND
WHITE, RED = (0.86, 0.84, 0.93), (0.96, 0.38, 0.22)                      # the yarns of p.63's photos
COLOURINGS |= {"tail": (VIOLET,) * 4 + (WHITE, WHITE) + (VIOLET,) * 2, "halves": (RED, RED, RED, VIOLET, VIOLET, VIOLET, VIOLET, RED)}
lk.COLOURINGS.update(COLOURINGS)
main = p125.main

if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(lk.PEEK, exist_ok=True)
    main(sys.argv[1], sys.argv[2:] or ["figure", "tail", "halves"])
