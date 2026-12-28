"""Size of the differences found by numeric_parity.py: save the three results from each Python, then compare."""
import os, sys, numpy as np, pandas as pd
tag = sys.argv[1]
rng = np.random.default_rng(213)
x = 24000 + np.cumsum(rng.normal(0, 4, 4000)); v = rng.uniform(1e3, 1e5, 4000); r = rng.normal(0, 1, (300, 8))
s = pd.Series(x); sv = pd.Series(v)
np.save(f"nd_{tag}_lstsq.npy", np.linalg.lstsq(r, r[:, 0] * 2 + r[:, 1], rcond=None)[0])
np.save(f"nd_{tag}_polyfit.npy", np.polyfit(np.arange(200.), x[:200], 2))
np.save(f"nd_{tag}_corr.npy", s.rolling(30).corr(sv).to_numpy())
np.save(f"nd_{tag}_polyfit1.npy", np.polyfit(np.arange(30.), x[:30], 1))
np.save(f"nd_{tag}_solve.npy", np.linalg.solve(r[:8].T @ r[:8] + np.eye(8), r[0]))
