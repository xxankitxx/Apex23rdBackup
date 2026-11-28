"""short-covering quadrant (found only, sim, default ladder): call-wall OI down AND price up over the same 15 minutes
(textbook short covering) vs call-wall OI down with price down (long unwinding)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
E = T.exp.to_numpy(); Z = np.zeros(len(T), bool)
cw = T.dcw15 <= -0.008
test("cwab & mom15>0", E & cw & (T.x_mom900_z > 0), Z)
test("cwab & mom15<=0", E & cw & (T.x_mom900_z <= 0), Z)
test("cwab & mom5>0", E & cw & (T.x_mom300_z > 0), Z)
