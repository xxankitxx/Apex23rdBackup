"""expiry composites (found only, sim)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
E = T.exp.to_numpy(); Z = np.zeros(len(T), bool)
cw = T.dcw15 <= -0.008
for q in (0.15, 0.2, 0.3):
    test(f"dpcr15>={q} CE only", E & (T.dpcr15 >= q), Z)
    test(f"cwab | dpcr15>={q} CE", E & (cw | (T.dpcr15 >= q)), Z)
for q in (0.05, 0.08):
    test(f"nf15>={q} CE only", E & (T.nf15 >= q), Z)
test("cwab & nf15>0 CE", E & cw & (T.nf15 > 0), Z)
test("cwab & dpcr15>0 CE", E & cw & (T.dpcr15 > 0), Z)
