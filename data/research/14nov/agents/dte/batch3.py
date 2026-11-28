import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, runner
from dtelib import sig_dte, move_events
import gen_dte_switch as SW

EX = SW.EXITS
NEAR, FAR = {0, 1, 2}, {3, 4}

def switch(ctx, L=30, z=0.45, m1n=330, m1e=330):
    d = ctx["D"]["dte"]; m1 = m1e if ctx["D"]["dte0"] else m1n
    mode = "mom" if d in NEAR else "fade"
    return sig_dte(ctx, NEAR | FAR, mode, L=L, z=z, m1=m1, exits=EX)

def multiscale(ctx):
    out = []
    for L, z in ((20, 0.37), (30, 0.45), (60, 0.64)):
        out += switch(ctx, L=L, z=z)
    return sorted(out, key=lambda s: s[0])

def orb(ctx):
    """first break of the 15-minute opening range after 09:30 (minute closes): follow on near days, fade on far."""
    D = ctx["D"]; fs = D["fs"]; d = D["dte"]
    hi = np.nanmax(fs[:900]); lo = np.nanmin(fs[:900])
    for m in range(15, 330):
        i = 60 * m + 59; f = fs[i]
        if f != f:
            continue
        s = 1 if f > hi else (-1 if f < lo else 0)
        if s:
            up = (s > 0) if d in NEAR else (s < 0)
            return [(i, "CE" if up else "PE", f"orb{d}", EX)]
    return []

V = {
    "switch_L30z45_m330": SW.signals,
    "switch_L30z45_m300n": lambda c: switch(c, m1n=300),
    "switch_L30z35_m330": lambda c: switch(c, z=0.35),
    "switch_multiscale": multiscale,
    "switch_orb15": orb,
}
t = time.time()
out = runner.score(V, "found", note="batch3: the dte switch as one system; last-entry time; lower z; multi-scale union; opening-range switch",
                   save_dir=r"D:\ApexOptions\data\research\14nov\agents\dte\trades")
R = pd.concat([o[0] for o in out.values()], ignore_index=True)
arena.report(R)
for k, (_, T) in out.items():
    if len(T):
        print(k, T.groupby("dte").ret.agg(["count", "mean"]).round(2).T.to_string().replace("\n", " | "))
print("secs", round(time.time() - t))
