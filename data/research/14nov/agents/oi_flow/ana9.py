"""short-horizon check: do OI flows carry information about the NEXT 5/15/30 minutes of the future (in em units),
beyond past price moves? Clustered by day. Found only. (Research label from later rows; never used by a rule.)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim
from ana5 import ols_cl, OI, CTL, T
T = T.sort_values(["day", "minute"]).reset_index(drop=True)
for k in (5, 15, 30):
    T[f"fw{k}"] = (T.groupby("day").F.shift(-k) - T.F) / T.em
for typ, g in (("normal", T[~T.exp]), ("expiry", T[T.exp])):
    for k in (5, 15, 30):
        h = g.dropna(subset=OI + CTL + [f"fw{k}"])
        s = []
        for f in OI:
            cc = [f] + CTL
            Z1 = ((h[cc] - h[cc].mean()) / h[cc].std()).clip(-4, 4).to_numpy()
            b, t = ols_cl(h[f"fw{k}"].to_numpy() * 100, Z1, h.day.to_numpy())
            s.append((f, b[0], t[0]))
        print(f"{typ} fw{k} (x100 em per sd): " + " ".join(f"{a}:{b:+.2f}({c:+.1f})" for a, b, c in sorted(s, key=lambda r: -abs(r[2]))[:10]))
