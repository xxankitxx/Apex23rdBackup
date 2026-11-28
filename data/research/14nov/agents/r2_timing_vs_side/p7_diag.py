"""pass 7 (FOUND only): is a side rule a disguised constant direction? CE share, results by chosen side, link to the
fade direction and to the time of day, at the er20 >= 0.25 entries of the label simulation."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import p6_simgrid as P
pd.set_option("display.width", 250)
A = P.A
for typ in ("normal", "expiry"):
    S = A[A.typ == typ]
    print(f"\n### {typ}: all minutes: CE mean {S.CE.mean():.2f}  PE mean {S.PE.mean():.2f}")
    m = S.er20 >= 0.25
    for k in ("fade20", "ivgap_rel", "ivgap_atm_rel", "skew_rel", "sis_lead"):
        s = np.nan_to_num(P.SIDE[k](S).to_numpy())
        f = S.fade20.to_numpy()
        sm = s[m.to_numpy()]
        print(f"  {k:14s} CE share all {np.mean(s > 0):.2f} | er>=.25: CE share {np.mean(sm > 0):.2f}, agree w fade20 {np.mean((sm * f[m.to_numpy()]) > 0):.2f}"
              f" | CE share by hour " + " ".join(f"{h}:{np.mean(s[(S.minute.to_numpy() // 60 == h - 9 + 0)] > 0):.2f}" for h in range(9, 15)))
        T = P.run(lambda d: d.er20 >= 0.25, P.SIDE[k], typ)
        if len(T):
            g = T.groupby("side").ret.agg(["size", "mean"]).round(2)
            print("     trades by side:", g.to_dict("index"), " days with trades", T.day.nunique())
    # the coin at the er>=0.25 entries of the fade20 account: side-averaged value
    T = P.run(lambda d: d.er20 >= 0.25, P.SIDE["fade20"], typ)
    J = T.assign(minute=(T.i_in - 60) // 60).merge(S[["day", "minute", "avg"]], on=["day", "minute"])
    print(f"  coin value at the fade20 account's entries: {J.avg.mean():.2f} (n {len(J)}); every-minute avg {S.avg.mean():.2f}")
