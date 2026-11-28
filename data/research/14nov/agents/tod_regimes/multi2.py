"""found-only pass 2: plateau checks around the minimal time-of-day rule (S10 fade 09:45-13:00, S60 follow 13:00-14:30)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import multi, tod, arena


def F(z10=0.2, z60=0.5, cut=tod.T1300):
    return tod.make(regimes=[(tod.T0945, cut, "fade", ["S10"]), (cut, tod.T1430, "follow", ["S60"])], z=dict(S10=z10, S60=z60))


V = {"F_z10_0175": F(z10=0.175), "F_z10_0225": F(z10=0.225), "F_z60_045": F(z60=0.45), "F_z60_055": F(z60=0.55),
     "F_cut_1230": F(cut=13500 - 1800), "F_cut_1330": F(cut=13500 + 1800)}
t0 = time.time()
res = multi.score(V, note="found-only plateau pass 2 (multi2.py)")
R = pd.concat(res.values(), ignore_index=True)
R.to_csv(os.path.join(multi.H, "multi_found_pass2.csv"), index=False)
arena.report(R)
print("secs", round(time.time() - t0))
