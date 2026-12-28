"""E3: the same looks through the swings file of 25 Dec and today's.

One contract, one look a second, minutes 0 to 5 on the 09:15 grid, reference "today" (the exchange average, held at 100).
Minutes 0-4: opens above the line, touches it, closes above it and higher, traded. Minute 5: stays above, closes higher.
Case A: minute 5 has no traded volume. Case B: minute 5 traded. Case C: as B, with a previous-session line at 100 too.
"""
import importlib.util
import os
import sys

import _env

_env.private("follow")
OLD = os.path.join(_env.ROOT, "research", "ui30", "doc195", "18_work", "mirror", "apex", "option_swings.py")
NEW = os.path.join(_env.ROOT, "apex", "option_swings.py")


def load(path, name):
    import apex  # noqa: F401  the package, so the file's relative import of config works
    spec = importlib.util.spec_from_file_location("apex." + name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["apex." + name] = mod
    spec.loader.exec_module(mod)
    return mod


def run(mod, traded_next, prior):
    d = mod._Day("tok")
    closes = {0: 101.0, 1: 100.5, 2: 99.9, 3: 100.8, 4: 101.5, 5: 102.0}
    qty = 1000.0
    for minute in range(6):
        for s in range(60):
            px = closes[minute]
            if minute == 2 and s < 30:
                px = 99.9                        # the touch
            if minute == 5:
                px = 101.6 + 0.4 * s / 59        # stays above 100, ends at 102.0 > 101.5
            if minute < 5 or traded_next:
                qty += 10
            d.observe(minute * 60 + s, px, 100.0, qty, prior)
    d.observe(360, 102.0, 100.0, qty, prior)     # first look of minute 6 closes minute 5
    out = d.stages(6)
    return out


old, new = load(OLD, "option_swings_old25"), load(NEW, "option_swings_today")
for label, traded, prior in (("A next minute NOT traded", False, None),
                             ("B next minute traded", True, None),
                             ("C traded, both lines at 100", True, (100.0, 5000.0))):
    o, n = run(old, traded, prior), run(new, traded, prior)
    pick = lambda r: {k: r.get(k) for k in ("c5", "miss1", "c5_alt") if k in r}
    print(label)
    print("   25 Dec file:", pick(o))
    print("   today's    :", pick(n))
