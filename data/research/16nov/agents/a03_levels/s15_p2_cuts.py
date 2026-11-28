"""s15: P2 (normal days: the nearer of the day's extreme ahead / the next floor pivot ahead, in units of the +10 %
move) on the discovery sessions at neighbouring cuts: c20_9y's own trades and the account.  The cut 0.75 was taken
from the independent history (s12), not from these sessions."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import lab
import numpy as np
from s13_final import room, pivroom, admit_of

df = C.table(["c20_9y"])
R = C.perm_returns(df, 5000, 7)
near = np.fmin(df.f_ext_ahead_x10.to_numpy(float), np.nan_to_num(df.f_piv_next_ahead_x10.to_numpy(float), nan=99.0))
normal = (~df.day.isin(lab.EXPIRY)).to_numpy()
base = lab.account()
for cut in (0.4, 0.5, 0.6, 0.75, 0.9, 1.0, 1.25):
    m = normal & (near < cut)
    s = C.veto_stats(df, m, R)
    line = (f"cut {cut}: c20_9y blocks {s['n']} ({s['lose']} L, {s['win']} W) on {s['days']} days, sum {s['sum']:+.1f}, "
            f"mean {s['mean']:+.2f}, p {s.get('p', float('nan')):.4f}")
    if cut in (0.5, 0.6, 0.9, 1.0):
        fn = lambda w, rr, c=cut: w["dte"] > 0 and min(room(w, rr), pivroom(w)) < c  # noqa: E731
        c_ = lab.compare(lab.account(admit=admit_of(fn)), base, show=False)
        line += f" | account {c_['sum_diff']:+.1f}, better {c_['better']}, worse {c_['worse']}"
    print(line)
print("\nP2 at 0.75, the blocked trades:")
m = normal & (near < 0.75)
print(df.loc[m, ["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "f_ext_ahead", "f_piv_next_ahead", "f_need10_pts", "f_ext_ahead_x10", "f_piv_next_ahead_x10"]].round(2).to_string(index=False))
print("\nP1 at 0.5, the blocked trades:")
m = (df.f_ext_ahead_x10 < 0.5).to_numpy()
print(df.loc[m, ["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "f_ext_ahead", "f_need10_pts", "f_ext_ahead_x10"]].round(2).to_string(index=False))
nd = df[normal]
print(f"\nnormal days: {len(nd)} trades; P2 keeps {int((~(near[normal] < 0.75)).sum())}: kept winners {int((nd.ret_pct[~(near[normal] < 0.75)] > 0).sum())}, "
      f"kept sum {nd.ret_pct[~(near[normal] < 0.75)].sum():+.1f} (all {nd.ret_pct.sum():+.1f})")
