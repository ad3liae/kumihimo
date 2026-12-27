"""Task 134, stage two: ten silks a yarn: Task 129's `silks.py` (its words and options, `dans` too) on this braid's hands and cores.

    .build/task075/venv/bin/python Scripts/task134/silks.py laid
    .build/task075/venv/bin/python Scripts/task134/silks.py ladder least|own [--turn zero|free] [--to 2.25] [--step 0.25]
    .build/task075/venv/bin/python Scripts/task134/silks.py rung|back|respace|table|dans ...
"""
import os
import runpy

import base

if __name__ == "__main__":
    runpy.run_path(os.path.join(base.fa._SCRIPTS, "task129", "silks.py"), run_name="__main__")
