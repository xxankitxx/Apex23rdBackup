import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena, runner
from dtelib import sig_dte, H60

def H(h, sl=0.30):
    return dict(sl=sl, trail=999.0, hold=h, floor=None)

V = {
    "momALL_L30z45_h60": lambda c: sig_dte(c, {0, 1, 2, 3, 4}, "mom", exits=H60),
    "mom3_L30z45_h60": lambda c: sig_dte(c, {3}, "mom", exits=H60),
    "mom4_L30z45_h60": lambda c: sig_dte(c, {4}, "mom", exits=H60),
    "mom12_L20z45_h60": lambda c: sig_dte(c, {1, 2}, "mom", L=20, exits=H60),
    "mom12_L45z45_h60": lambda c: sig_dte(c, {1, 2}, "mom", L=45, exits=H60),
    "mom12_L30z35_h60": lambda c: sig_dte(c, {1, 2}, "mom", z=0.35, exits=H60),
    "mom12_L30z55_h60": lambda c: sig_dte(c, {1, 2}, "mom", z=0.55, exits=H60),
    "mom12_L30z45_h45": lambda c: sig_dte(c, {1, 2}, "mom", exits=H(2700)),
    "mom12_L30z45_h90": lambda c: sig_dte(c, {1, 2}, "mom", exits=H(5400)),
    "mom12_L30z45_h60sl20": lambda c: sig_dte(c, {1, 2}, "mom", exits=H(3600, 0.20)),
    "fade3_L20z60_h60": lambda c: sig_dte(c, {3}, "fade", L=20, z=0.6, exits=H60),
    "fade3_L60z60_h60": lambda c: sig_dte(c, {3}, "fade", L=60, z=0.6, exits=H60),
    "fade34_L30z45_h60": lambda c: sig_dte(c, {3, 4}, "fade", exits=H60),
    "fadeALL_L30z45_h60": lambda c: sig_dte(c, {0, 1, 2, 3, 4}, "fade", exits=H60),
}
t = time.time()
out = runner.score(V, "found", note="batch2: dte profile under 60-min hold, plateau over L/z/hold/sl",
                   save_dir=r"D:\ApexOptions\data\research\14nov\agents\dte\trades")
R = pd.concat([o[0] for o in out.values()], ignore_index=True)
R = R[R.trades > 0]
arena.report(R)
for k, (_, T) in out.items():
    if len(T):
        print(k, T.groupby("dte").ret.agg(["count", "mean"]).round(2).T.to_string().replace("\n", " | "))
print("secs", round(time.time() - t))
