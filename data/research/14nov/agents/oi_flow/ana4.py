"""first rule scan (found only, sim on arena labels): the theme's pre-stated hypotheses, a few thresholds each."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
g = T
mv20 = T.x_mom1200_z; mv15 = T.x_mom900_z; m = T.minute
print("--- baselines: every minute CE / PE; the fade20 (0.6 em) on the table")
test("all CE", np.ones(len(T)), np.zeros(len(T)))
test("all PE", np.zeros(len(T)), np.ones(len(T)))
test("fade20 0.6 edge", mv20 <= -0.6, mv20 >= 0.6, edge_gap=20)
print("--- H1 abandon: writers covering on one side -> buy toward it (L=15)")
for x in (0.01, 0.02, 0.04):
    test(f"abandon15 x{x}", (T.ca15 <= -x) & (T.pb15 > -x / 2), (T.pb15 <= -x) & (T.ca15 > -x / 2))
for x in (0.004, 0.008):
    test(f"wall-abandon15 x{x}", T.dcw15 <= -x, T.dpw15 <= -x)
print("--- H2 follow writers' net flow / contrarian")
for L, x in ((5, 0.03), (15, 0.05), (15, 0.08), (30, 0.08)):
    f = T[f"nf{L}"]
    test(f"follow nf{L} x{x}", f >= x, f <= -x)
    test(f"contra nf{L} x{x}", f <= -x, f >= x)
print("--- H3 PCR capitulation at an extreme: drop + PCR falling -> CE; rally + PCR rising -> PE")
for z, q in ((0.4, 0.10), (0.4, 0.05), (0.3, 0.10)):
    test(f"pcrcap z{z} q{q}", (mv20 <= -z) & (T.dpcr15 <= -q), (mv20 >= z) & (T.dpcr15 >= q))
print("--- H4 additive fade: lower fade threshold when writers lean against the move")
for z in (0.3, 0.4):
    test(f"leanfade z{z} edge", (mv20 <= -z) & (T.pb15 > 0), (mv20 >= z) & (T.ca15 > 0), edge_gap=20)
print("--- H5 wall bounce: falling into the put wall -> CE; rising into the call wall -> PE")
for b in (0.1, 0.2):
    test(f"wallbounce b{b}", T.pwd_z.between(0, b) & (mv15 <= -0.1), T.cwd_z.between(0, b) & (mv15 >= 0.1))
    test(f"wallbreak b{b}", T.pwd_z.between(0, b) & (mv15 >= 0.1) & False | (T.pwd_z < 0), T.cwd_z < 0)
print("--- H6 max-pain gravity")
for a in (0.3, 0.5):
    test(f"maxpain a{a}", T.mpd_z <= -a, T.mpd_z >= a)
