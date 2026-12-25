"""Task 130, stage two: ten silks a yarn: Task 129's `silks.py` (its words and options, `dans` too) on this braid's hands and cores. The turn is free: give `--turn free`.

    .build/task075/venv/bin/python Scripts/task130/silks.py laid
    .build/task075/venv/bin/python Scripts/task130/silks.py ladder least|own --turn free [--to 1.25] [--step 0.5]
    .build/task075/venv/bin/python Scripts/task130/silks.py rung|back|respace|table|dans ...      # the table's 「÷（80 L）」 is over the 120 here
"""
import runpy
import os

import base

if __name__ == "__main__":
    runpy.run_path(os.path.join(base.fa._SCRIPTS, "task129", "silks.py"), run_name="__main__")
