import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena, runner
from dtelib import sig_dte, LOOSE, H60

V = {
    "fade3_L30z45_def": lambda c: sig_dte(c, {3}, "fade"),
    "fade3_L30z45_h60": lambda c: sig_dte(c, {3}, "fade", exits=H60),
    "fade234_L30z45_def": lambda c: sig_dte(c, {2, 3, 4}, "fade"),
    "fadeALL_L30z45_def": lambda c: sig_dte(c, {0, 1, 2, 3, 4}, "fade"),
    "mom12_L30z45_def": lambda c: sig_dte(c, {1, 2}, "mom"),
    "mom12_L30z45_h60": lambda c: sig_dte(c, {1, 2}, "mom", exits=H60),
    "mom0_L30z45_def": lambda c: sig_dte(c, {0}, "mom"),
    "mom0_L30z45_h60": lambda c: sig_dte(c, {0}, "mom", exits=H60),
    "momALL_L30z45_def": lambda c: sig_dte(c, {0, 1, 2, 3, 4}, "mom"),
}
t = time.time()
out = runner.score(V, "found", note="batch1: dte-gated fade vs momentum, L30 z0.45, default vs 60-min hold exits",
                   save_dir=r"D:\ApexOptions\data\research\14nov\agents\dte\trades")
R = pd.concat([o[0] for o in out.values()], ignore_index=True)
arena.report(R)
for k, (_, T) in out.items():
    if len(T):
        print(k, T.groupby("dte").ret.agg(["count", "mean"]).round(2).T.to_string())
print("secs", round(time.time() - t))
