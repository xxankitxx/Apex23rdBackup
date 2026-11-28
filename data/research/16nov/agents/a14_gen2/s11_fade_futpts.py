"""s11: the bridge between s09/s10 (history, futures points) and the discovery sessions (engine, option premium):
the engine's own n02_ctl_mr trades on the 13 discovery sessions scored in FUTURES points from the recorded fut_in /
fut_out, range mode on against off. If the discovery window shows the fade positive in futures points in range mode
while 472 earlier sessions do not, the window is the unusual thing, not the rule."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
d = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_cells.pkl")
for book in ("n02_ctl_mr", "n01_ctl_price", "n02_relax"):
    g = d[d.book == book].copy()
    sgn = np.where(g.rr == "CE", 1.0, -1.0)
    g["fpts"] = (g.fut_out - g.fut_in) * sgn
    g["rm"] = g.c_rm_on.fillna(False).astype(bool)
    g["prem_pts"] = g.exit - g.entry
    g["ab_pts"] = g.exit_bid - g.entry_ask
    print(f"\n{book}: trades {len(g)}, with futures prices {int(g.fpts.notna().sum())}; reasons {g.reason.str.slice(0, 6).value_counts().to_dict()}")
    rows = []
    for lab, gg in (("all", g), ("range mode ON", g[g.rm]), ("range mode OFF", g[~g.rm])):
        ds = gg.groupby("day").fpts.sum()
        rows.append({"cell": lab, "trades": len(gg), "days": gg.day.nunique(), "fut_pts_mean": gg.fpts.mean(), "fut_win": (gg.fpts > 0).mean(),
                     "fut_days_up": int((ds > 0).sum()), "fut_days_dn": int((ds < 0).sum()),
                     "prem_pts_ltp": gg.prem_pts.mean(), "prem_pts_askbid": gg.ab_pts.mean(), "ret_ltp": gg.ret_pct.mean(),
                     "ret_askbid": gg.ret_ab.mean(), "delta": gg.delta_in.abs().mean(),
                     "prem_per_fut_pt": (gg.prem_pts / gg.fpts.replace(0, np.nan)).median()})
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    if book == "n02_ctl_mr":
        byd = g.groupby(["day", "rm"]).agg(n=("fpts", "size"), fut=("fpts", "sum"), prem_ltp=("prem_pts", "sum"), prem_ab=("ab_pts", "sum"),
                                           ret_ab=("ret_ab", "sum")).round(1)
        print(byd.to_string())
        # what a fade should earn in premium given its futures points and delta, against what the book recorded
        on = g[g.rm]
        print(f"range mode ON: futures points x |delta| = {float((on.fpts * on.delta_in.abs()).mean()):+.3f} premium pts a trade expected; "
              f"recorded at LTP {on.prem_pts.mean():+.3f}, at ask-in/bid-out {on.ab_pts.mean():+.3f}")
        off = g[~g.rm]
        print(f"range mode OFF: futures points x |delta| = {float((off.fpts * off.delta_in.abs()).mean()):+.3f} expected; "
              f"recorded at LTP {off.prem_pts.mean():+.3f}, at ask-in/bid-out {off.ab_pts.mean():+.3f}")
