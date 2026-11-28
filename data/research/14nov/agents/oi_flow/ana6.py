"""expiry-day writer-flow rules (found only, sim)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
E = T.exp.to_numpy()
print(T[T.exp][["dpcr15", "dpcr30", "dcw15", "dpw15", "pcr"]].describe(percentiles=[.05, .1, .25, .5, .75, .9, .95]).T.round(3).to_string())
for q in (0.05, 0.1, 0.15, 0.2, 0.3):
    test(f"X1 dpcr15 q{q}", E & (T.dpcr15 >= q), E & (T.dpcr15 <= -q))
for q in (0.1, 0.2):
    test(f"X1r dpcr15/pcr q{q}", E & (T.dpcr15 / T.pcr >= q), E & (T.dpcr15 / T.pcr <= -q))
for q in (0.1, 0.2, 0.3):
    test(f"X1b dpcr30 q{q}", E & (T.dpcr30 >= q), E & (T.dpcr30 <= -q))
for x in (0.005, 0.006, 0.008, 0.010, 0.012, 0.016):
    test(f"X2 wallab15 x{x}", E & (T.dcw15 <= -x), E & (T.dpw15 <= -x))
for x in (0.004, 0.008):
    test(f"X2b wallab5 x{x}", E & (T.dcw5 <= -x), E & (T.dpw5 <= -x))
test("X1 q0.1 CE only", E & (T.dpcr15 >= 0.1), np.zeros(len(T)))
test("X1 q0.1 PE only", np.zeros(len(T)), E & (T.dpcr15 <= -0.1))
test("X2 x0.008 CE only", E & (T.dcw15 <= -0.008), np.zeros(len(T)))
test("X2 x0.008 PE only", np.zeros(len(T)), E & (T.dpw15 <= -0.008))
for q, x in ((0.1, 0.008), (0.15, 0.008), (0.1, 0.012)):
    test(f"X3 union q{q} x{x}", E & ((T.dpcr15 >= q) | (T.dcw15 <= -x)), E & ((T.dpcr15 <= -q) | (T.dpw15 <= -x)))
    test(f"X3 inter q{q/2} x{x/2}", E & ((T.dpcr15 >= q / 2) & (T.dcw15 <= -x / 2)), E & ((T.dpcr15 <= -q / 2) & (T.dpw15 <= -x / 2)))
