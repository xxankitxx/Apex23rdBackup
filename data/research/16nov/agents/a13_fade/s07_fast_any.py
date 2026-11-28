"""s07: step the day-type-free twins of the thrust and fade books (ideas.py) through the fastlab discovery sessions and
save the trades (fast_any.pkl). Usage: py -3.13 -B s07_fast_any.py <first day index> <last day index, exclusive>
Sealed sessions are never loaded: the day list is lab.fast_days() (discovery only) and lab.play_class refuses others."""
import os
import pickle
import sys
import time
import warnings

import common as C
from common import lab
import ideas

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fast_any.pkl")
CLASSES = {"thr_sis_any": ideas.ThrSisAny, "thr_hw_any": ideas.ThrHwAny, "orbfade_any": ideas.OrbFadeAny,
           "fade20_any": ideas.Fade20Any, "fade60_any": ideas.Fade60Any}

from apex import fastlab as FL   # noqa: E402

days = lab.fast_days()
a, b = int(sys.argv[1]), int(sys.argv[2])
store = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {}
for day in days[a:b]:
    assert day in lab.DISCOVERY and day not in lab.SEALED
    if day in store and all(k in store[day] for k in CLASSES):
        print(day, "cached")
        continue
    t0 = time.time()
    D = FL.load_day(day)
    if D is None:
        print(day, "no fastlab day")
        continue
    L = FL.live_day(D)
    t1 = time.time()
    store.setdefault(day, {})
    for name, cls in CLASSES.items():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tr = lab.play_class(D, L, cls)
        store[day][name] = tr
        print(f"{day} {name:12s} trades {len(tr):3d} sum {sum(t['ret'] for t in tr):+7.1f}  ({time.time() - t1:.0f} s)", flush=True)
        t1 = time.time()
    pickle.dump(store, open(OUT, "wb"))
    print(day, "done in", round(time.time() - t0), "s", flush=True)
print("fast days:", days)
