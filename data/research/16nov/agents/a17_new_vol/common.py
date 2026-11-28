"""a17_new_vol: shared helpers. DISCOVERY sessions only (lab.fast_days()); the sealed sessions are never loaded.

    import common as C
    for day in C.DAYS: D = C.load(day); X = C.feat(D)
"""
import os
import sys
import time
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LABDIR = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, LABDIR)
import lab  # noqa: E402

from apex import fastlab as FL  # noqa: E402

warnings.simplefilter("ignore")
np.seterr(all="ignore")

DAYS = [d for d in lab.fast_days() if d in lab.DISCOVERY and d not in lab.SEALED]
EXPIRY = lab.EXPIRY
N = FL.N


def load(day):
    if day in lab.SEALED or day not in lab.DISCOVERY:
        raise ValueError(f"{day} is sealed or not a discovery session")
    return FL.load_day(day)


def dte(D):
    from apex.engine.council.thr_d1 import days_to_expiry
    return days_to_expiry(D["day"], D["expiry"])


def hm(i):
    return FL.hm(i)


class Timer:
    def __init__(self):
        self.t = time.time()

    def lap(self, msg=""):
        t = time.time()
        print(f"   [{t - self.t:.1f} s] {msg}", flush=True)
        self.t = t
