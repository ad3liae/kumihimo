"""Task 140, stage one: a yarn as one tube of D: Task 137's `tubes.py` (its words) on this braid's hands. The first shape is given the uniform cord's turn: -29.2 deg a dan, 11.25 of them the disk's.

    .build/task075/venv/bin/python Scripts/task140/tubes.py ladder textbook6 5 4 3.5 3 --turned -18 [--threads 3]
    .build/task075/venv/bin/python Scripts/task140/tubes.py table       # its 「÷（16 L）」 is over the twelve here
"""
import os
import runpy

import base

if __name__ == "__main__":
    runpy.run_path(os.path.join(base._SCRIPTS, "task137", "tubes.py"), run_name="__main__")
