"""Task 131, stage two: ten silks a yarn: Task 123's `two.py` (its words and options) on this braid's hands and cores; Task 129's `dans` too.

    .build/task075/venv/bin/python Scripts/task131/silks.py round|flat|flatb laid
    .build/task075/venv/bin/python Scripts/task131/silks.py round|flat|flatb ladder least|own --turn free|zero [--to 1.25] [--step 0.5]
    .build/task075/venv/bin/python Scripts/task131/silks.py round|flat|flatb rung|back|respace|table|dans ...      # the table's 「÷（80 L）」 is over the 160 here
"""
import os
import runpy
import sys

import base

if __name__ == "__main__":
    base.use_shape(sys.argv.pop(1))
    runpy.run_path(os.path.join(base.fa._SCRIPTS, "task129", "silks.py"), run_name="__main__")
