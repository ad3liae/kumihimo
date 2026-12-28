"""Task 135, stage two: ten silks a yarn: Task 129's `silks.py` (its words and options, `dans` too) on this braid's hands and cores (TASK135=maru | hira).

    TASK135=maru .build/task075/venv/bin/python Scripts/task135/silks.py laid
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/silks.py ladder least|own [--turn zero|free] [--to 1.5] [--step 0.5]
    TASK135=maru .build/task075/venv/bin/python Scripts/task135/silks.py rung|back|respace|table|dans ...      # the table's 「÷（80 L）」 is over the 160 here
"""
import os
import runpy

import base

if __name__ == "__main__":
    runpy.run_path(os.path.join(base.fa._SCRIPTS, "task129", "silks.py"), run_name="__main__")
