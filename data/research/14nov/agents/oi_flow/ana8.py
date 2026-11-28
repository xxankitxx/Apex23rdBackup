"""the expiry call-wall-abandon CE rule: edge vs level, by days to expiry on normal days (found only, sim)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
E = T.exp.to_numpy(); Z = np.zeros(len(T), bool)
test("CWab15 CE x0.008 edge5", E & (T.dcw15 <= -0.008), Z, edge_gap=5)
test("CWab15 CE x0.008 cool300", E & (T.dcw15 <= -0.008), Z, cool=300)
for d in (1, 2, 3, 4):
    test(f"CWab15 CE x0.008 normal dte{d}", (~E) & (T.dte == d) & (T.dcw15 <= -0.008), Z)
