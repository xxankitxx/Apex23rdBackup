"""13 Dec, dealer angle, step 1 tables: the size of the exposures, day by day, and what the futures tape could carry.

    py -3.13 research/oiregime13dec/dealer/maps.py      (descriptive; all 37 days; no outcome is fitted here)

Per day at 10:00, 13:30 and 15:00: delta of calls and of puts (lots), gamma (lots per point; crore of index per 1 %),
charm (lots per hour, total and call-minus-put), vanna (lots per vol point).  Then:
 hedge_cap = futures volume of the day / sum over minutes of gex_tot x |F[m+1]-F[m]|
            = the largest share of the standing gamma that could have been re-hedged minute by minute in NIFTY futures
              even if EVERY futures trade of the day were such a hedge.
 spot-vol beta: slope of 5-minute changes of ATM iv (vol points) on 5-minute % changes of F, per day (for vanna).
"""
import numpy as np
import pandas as pd
import lib as L

if __name__ == "__main__":
    s = pd.read_parquet(L.HERE + "/state.parquet")
    rows = []
    for day, g in s.groupby("day"):
        g = g.set_index("minute")
        r = dict(day=day, exp=bool(g.expiry_day.iloc[0]), sl=int(g.sess_left.iloc[0]))
        for m, nm in ((45, "1000"), (255, "1330"), (345, "1500")):
            x = g.loc[m]
            r[f"dexC_{nm}"] = x.dex_c / L.LOT
            r[f"dexP_{nm}"] = x.dex_p / L.LOT
            r[f"gex_{nm}"] = x.gex_tot / L.LOT
            r[f"g1pct_cr_{nm}"] = x.gex_tot * x.F ** 2 / 100 / 1e7
            r[f"charm_{nm}"] = x.charm_tot / L.LOT
            r[f"charmcp_{nm}"] = x.charm_cp / L.LOT
            r[f"vanna_{nm}"] = x.vanna_tot / L.LOT
        ok = ~g.after_gap.values[:-1].astype(bool)
        need = (g.gex_tot.values[:-1] * np.abs(np.diff(g.F.values)))[ok]
        r["need_lots"] = np.nansum(need) / L.LOT
        r["futvol_lots"] = g.fut_vol.sum() / L.LOT
        r["hedge_cap"] = r["futvol_lots"] / r["need_lots"]
        a = g[(g.index % 5 == 0) & (g.index >= 5)]
        dv = np.diff(a.atm_iv.values) * 100
        dr = np.diff(np.log(a.F.values)) * 100
        k = np.isfinite(dv) & np.isfinite(dr)
        r["spotvol_beta"] = np.polyfit(dr[k], dv[k], 1)[0]
        r["spotvol_corr"] = np.corrcoef(dr[k], dv[k])[0, 1]
        # flow per +1 % move through vanna (vol channel) against gamma, at 13:30
        x = g.loc[255]
        r["vanna_over_gamma_1pct"] = (x.vanna_tot * r["spotvol_beta"]) / (x.gex_tot * 0.01 * x.F)
        r["cov_C1"] = x.cov_C1
        r["C1_share"] = x.gex_C1 / x.gex_tot
        r["C2_share"] = x.gex_C2 / x.gex_tot
        r["cp_share"] = x.gex_cp / x.gex_tot
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(L.HERE + "/maps_days.csv", index=False)
    pd.set_option("display.width", 250)
    print(D[["day", "exp", "sl", "dexC_1330", "dexP_1330", "gex_1000", "gex_1330", "gex_1500", "g1pct_cr_1330", "charm_1330", "charmcp_1330",
             "vanna_1330", "hedge_cap", "spotvol_beta", "spotvol_corr", "vanna_over_gamma_1pct", "cp_share", "C1_share", "C2_share"]].round(3).to_string(index=False))
    print("\nby sessions left (medians):")
    print(D.groupby("sl")[["gex_1330", "g1pct_cr_1330", "charm_1330", "charmcp_1330", "vanna_1330", "hedge_cap", "spotvol_beta", "spotvol_corr",
                           "vanna_over_gamma_1pct", "futvol_lots", "need_lots"]].median().round(3).to_string())
    print("\nhedge_cap: min %.4f median %.4f max %.4f" % (D.hedge_cap.min(), D.hedge_cap.median(), D.hedge_cap.max()))
    print("spot-vol beta: days negative %d of %d, median %.3f vol points per +1 %%" % ((D.spotvol_beta < 0).sum(), len(D), D.spotvol_beta.median()))
    print("C2 share at 13:30 positive (aggressors net SOLD options today): %d of %d days" % ((D.C2_share > 0).sum(), len(D)))
    print("cp share at 13:30 positive: %d of %d days" % ((D.cp_share > 0).sum(), len(D)))
