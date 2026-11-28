"""s08: the one idea with a standalone lean (CH-break: a new 10-minute high / low while the option is cheap against
delivered movement, rent >= 1): its neighbours, its complement (the same trigger with rent < 1), and the variants
meant to fit beside a PULLBACK main family (a short clock; only moves too small to arm the champion). Twin run.

    py -3.13 -B s08_ch.py a|b
"""
import sys
import time

import numpy as np

import common as C
import rules as R
import s05_run as S5
import twin as TW
from common import FL


def ch_small(c, big):
    """CH-break rent900>=1, split by whether the last 20 minutes hold a champion-size impulse (40+ points, either way)."""
    st = R.ch_brk(c, 900, 1.0)
    imp = np.abs(c.f["mom1200"]) >= 40.0
    return {s: (m & imp) if big else (m & ~imp & np.isfinite(c.f["mom1200"])) for s, m in st.items()}


def ch_lt(c):
    """the complement: the same trigger with rent900 < 1."""
    return R._sides(c, lambda c, s, sg: R.brk(c, 600, sg) & (R.rent(c, s, 900) < 1.0))


SETS = {
    "a": {
        "CH-brk rent900>=1 (base)": lambda c: R.ch_brk(c, 900, 1.0),
        "CH-brk rent900<1 (complement)": ch_lt,
        "CH-brk rent900>=1.25": lambda c: R.ch_brk(c, 900, 1.25),
        "CH-brk rent900>=1.5": lambda c: R.ch_brk(c, 900, 1.5),
        "CH-brk rent900>=1, 5-min hi/lo": lambda c: R.ch_brk(c, 900, 1.0, 300),
        "CH-brk rent900>=1, 20-min hi/lo": lambda c: R.ch_brk(c, 900, 1.0, 1200),
    },
    "b": {
        "CH-brk, no 40-pt impulse in 20m": lambda c: ch_small(c, False),
        "CH-brk, WITH a 40-pt impulse": lambda c: ch_small(c, True),
    },
}
SHORT = {"CH-brk rent900>=1, 15-min clock": lambda c: R.ch_brk(c, 900, 1.0),
         "CH-brk no impulse, 15-min clock": lambda c: ch_small(c, False)}

if __name__ == "__main__":
    t0 = time.time()
    for w in (sys.argv[1:] or ["a", "b"]):
        print(f"\n=== {w} ===", flush=True)
        out, nsig = S5.run(SETS[w])
        S5.report(out, nsig)
        if w == "b":
            out, nsig = S5.run(SHORT, P=lambda c: c.D["P"] if c.exp else dict(FL.NORM, hold=900))
            S5.report(out, nsig)
        print(f"   [{time.time() - t0:.0f} s]", flush=True)
