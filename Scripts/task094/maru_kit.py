"""Task 094: Task 092's stage one and stage two, working 十六丸源氏組.

    .build/task075/venv/bin/python Scripts/task094/maru_kit.py tubes  <tubes.py's arguments>
    .build/task075/venv/bin/python Scripts/task094/maru_kit.py repeat <tube_repeat.py's arguments>
    .build/task075/venv/bin/python Scripts/task094/maru_kit.py silks  <dan_silks.py's arguments>
    .build/task075/venv/bin/python Scripts/task094/maru_kit.py ring tubes|repeat ...      # the control (`right_ring`)

Task 092's `tubes`, `dans`, `tube_repeat` and `dan_silks` take the braid from a module named `genji`, and nothing else in
them knows the hands. Importing this module gives them `maru_genji` under that name, before they are loaded, and sets the
numbers that are this task's. **092's files are not changed**; the settings live in this process only. So this module is
imported first, and never together with 092's own use of those modules.

**What is set**
- `genji` = maru_genji (four hands a dan).
- every yarn the same (the recipe book p.73: 組糸 1/16 を 16 玉分): H_OVER_V = 1, and N = 10 silks in all of them.
- 12 planes a hand, so that a dan keeps 092's 48 planes (four hands here, six there).
- the folders: .build/task094/.

092's `plan` cuts the hands before dan d0 by six a dan; every call here starts at d0 = 0, where that does not matter
(checked in `_plan`).
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCRIPTS = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
sys.path.insert(1, os.path.join(_SCRIPTS, "task092"))
if "genji" in sys.modules or "tubes" in sys.modules:
    raise ImportError("maru_kit must be imported before Task 092's modules")
import maru_genji as mg  # noqa: E402

sys.modules["genji"] = mg
import tubes as tb  # noqa: E402

PLANES_A_HAND = 12
N = 10                                  # silks a yarn (the instructions)

tb.PER_HAND = PLANES_A_HAND
tb.K1 = PLANES_A_HAND * mg.N_HANDS
tb.LEAD = PLANES_A_HAND
tb.H_OVER_V = 1.0
tb.BUILD = os.path.join(tb.REPO, ".build", "task094")
tb.RUNS = os.path.join(tb.BUILD, "runs")
tb.LOGS = os.path.join(tb.BUILD, "logs")
assert tb.HANDS == mg.N_HANDS and tb.K1 == 48

_plan092 = tb.plan


def _plan(lam, dans, d0=0, *args, **kw):
    if d0:
        raise NotImplementedError("092's plan counts six hands a dan before d0")
    return _plan092(lam, dans, 0, *args, **kw)


tb.plan = _plan
import dans as dn  # noqa: E402
import dan_silks as ds  # noqa: E402
import tube_repeat as tr  # noqa: E402

ds.N_V = ds.N_H = N
assert dn.gj is mg and ds.gj is mg and tr.gj is mg and ds.RUNS == tb.RUNS and dn.PEEK.startswith(tb.BUILD)


def right_ring() -> None:
    """The control: Task 078's `ring_radius` takes the radius from the **widest** gap between the angles (a maximum where
    the minimum is meant: `(2 sin(gap / 2)).max()`), so in a hand the yarns that stay are drawn in to 1.575 D, 0.6 D
    apart, where they need 2.69 D. It only shapes the first guess, and the solves push the yarns apart again (the twist
    check finds no pair wound otherwise). Here the yarns that stay (more than two angles) get the right radius; the two
    movers keep the old one (they go in beside the axis, as the reading `inside` wants). The runs go to runs-ring/."""
    import numpy as np
    old = tb.br.ring_radius

    def ring(diameter, angles):
        a = np.sort(np.mod(np.asarray(angles, dtype=float), 2.0 * np.pi))
        if len(a) <= 2:
            return old(diameter, angles)
        gaps = np.diff(np.concatenate([a, [a[0] + 2.0 * np.pi]]))
        return float(diameter / (2.0 * np.sin(np.minimum(gaps, np.pi) / 2.0)).min())
    tb.br.ring_radius = ring
    tb.RUNS = ds.RUNS = os.path.join(tb.BUILD, "runs-ring")
    tb.LOGS = os.path.join(tb.BUILD, "logs-ring")


if __name__ == "__main__":
    if sys.argv[1] == "ring":                # the control: ring tubes|repeat ...
        right_ring()
        del sys.argv[1]
    what, rest = sys.argv[1], sys.argv[2:]
    {"tubes": tb.main, "dans": dn.main, "repeat": tr.main, "silks": ds.main}[what](rest)
