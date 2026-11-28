"""s04: TIER 1. The vetoes a buyer's mathematics suggests, written down BEFORE looking at any veto result, with the
direction fixed by theory and round thresholds. Tested on c20_9y's own 88 trades (lab.veto_test's shuffle, in numpy),
then a family-wise test: the results are shuffled inside each day 2,000 times and the WHOLE list is re-run each time;
the family-wise p is the share of shuffles whose best veto is at least as good as the best one found.

The bar (README section 5): >= 8 blocked on >= 4 days, blocked trades lose on average, blocked winners <= about a
third, shuffle p <= 0.05; then the account must improve on more days than it worsens.
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
pd.set_option("display.max_colwidth", 60)

TIER1 = {
    "1 theta is expensive": ["theta_pct >= 0.6", "theta_pct >= 0.8", "theta_pct >= 1.0", "theta_be15 >= 12", "theta_be15 >= 15",
                             "theta_ratio >= 0.15", "theta_ratio >= 0.20"],
    "2 target far against movement delivered": ["m_z10_15 >= 1.2", "m_z10_15 >= 1.5", "m_z10_5 >= 1.8", "m_z10_5 >= 2.5", "m_p10_15 <= 0.20",
                                                "m_p10_15 <= 0.15", "m_er_need15 >= 0.40", "m_er_need15 >= 0.50", "m_x10_rng15 >= 0.85",
                                                "m_x10_rng15 >= 1.0"],
    "3 option rich against realised": ["e_iv_rv >= 2.5", "e_iv_rv >= 3.0", "m_iv_rv_own >= 3.0", "iv_vs_med >= 1.0", "iv_vs_med >= 2.0",
                                       "opt_iv_vs_atm >= 0.5", "opt_iv_vs_atm >= 1.0", "atm_iv_day_pos >= 0.8", "m_imp_vs_real >= 3.0"],
    "4a IV popping into the buy": ["opt_iv_chg5 >= 0.5", "opt_iv_chg5 >= 1.0", "atm_iv_chg5 >= 0.5", "opt_iv_chg1 >= 0.3"],
    "4b IV falling into the buy": ["opt_iv_chg5 <= -0.5", "opt_iv_chg5 <= -1.0", "atm_iv_chg5 <= -0.5", "opt_iv_chg1 <= -0.3"],
    "5 costs": ["spread_pct >= 0.30", "spread_be_pts >= 0.7", "m_cost15_pct >= 8", "m_cost15_pct >= 10"],
    "6 negative carry at the movement delivered": ["m_edge15_pct <= -6", "m_edge15_pct <= -8", "m_gamma_rent <= 0.15", "m_gamma_rent <= 0.25",
                                                   "gamma_theta <= 0.004"],
    "7 stop inside the noise": ["m_zstop5 <= 1.0", "m_zstop5 <= 0.8", "m_pstop_5 >= 0.3", "m_pstop_5 >= 0.4"],
    "8 the engine's own passage model": ["po_up5 <= 0.3", "po_up15 <= 0.85", "po_up15 <= 0.90", "po_dn15 >= 0.05", "po_dn15 >= 0.10",
                                         "po_ever <= 0.95"],
    "9 the premium's own path": ["prem_chg5_pct <= -5", "prem_chg5_pct <= -10", "prem_off_hi15_pct >= 10", "prem_off_hi15_pct >= 15",
                                 "prem_pos15 <= 0.3", "prem_resp1 <= 0.8", "prem_resp1 <= 0.9"],
    "10 gearing and time value": ["delta_abs <= 0.55", "gearing <= 70", "extrinsic_pct >= 70", "extrinsic_pct >= 80", "gearing >= 180",
                                  "premium <= 80"],
    "11 the market is not moving, or has used its move": ["speed15 <= 5", "range15 <= 35", "rv5 <= 9", "range_vs_strad <= 0.6",
                                                          "day_move_vs_strad <= -0.5", "day_move_vs_strad >= 1.5", "range_vs_strad >= 2.0"],
}
ALL = [(g, e) for g, es in TIER1.items() for e in es]


def run(book="c20_9y", n_fw=2000, show=True):
    d = gk.load()
    y = d[d.book == book].reset_index(drop=True)
    ns = gk.namespace(y)
    masks = {e: gk.block_mask(y, e, ns) for _, e in ALL}
    rows = []
    for g, e in ALL:
        st = gk.veto_stats(y, masks[e])
        ok_n = st["n"] >= 8 and st["days"] >= 4
        ok_loss = st["n"] > 0 and st["mean"] < 0
        ok_w = st["n"] > 0 and st["winners"] <= 0.36 * st["n"]
        rows.append(dict(group=g[:28], veto=e, **st, bar_n=ok_n, bar_loss=ok_loss, bar_win=ok_w, bar_p=(st["p"] <= 0.05),
                         own_bar=bool(ok_n and ok_loss and ok_w and st["p"] <= 0.05)))
    out = pd.DataFrame(rows)
    if show:
        print(f"TIER 1 on {book}: {len(y)} trades, {int((y.ret_pct > 0).sum())} winners, mean {y.ret_pct.mean():.2f} %; {len(ALL)} vetoes tested")
        print(out.sort_values("p").to_string(index=False))
        print(f"\nvetoes with shuffle p <= 0.05: {int((out.p <= 0.05).sum())} of {len(out)} (chance expects {0.05 * len(out):.1f});"
              f" clearing the whole own-trade bar: {int(out.own_bar.sum())}")
    # family-wise: best z among the vetoes that block >= 8 trades on >= 4 days
    ret = y["ret_pct"].values.astype(float)
    days = y["day"].values
    elig = [e for _, e in ALL if masks[e].sum() >= 8 and pd.Series(days[masks[e]]).nunique() >= 4]
    M = np.array([masks[e] for e in elig], float)                 # vetoes x trades
    day_ix = [np.where(days == dd)[0] for dd in np.unique(days)]

    def zs(r):
        e = np.zeros(len(elig)); v = np.zeros(len(elig))
        for ix in day_ix:
            k = M[:, ix].sum(axis=1); n = len(ix)
            e += k * r[ix].mean()
            v += k * r[ix].var() * (n - k) / max(n - 1, 1)
        with np.errstate(all="ignore"):
            return (M @ r - e) / np.sqrt(v)
    z_obs = zs(ret)
    rng = np.random.default_rng(11)
    best = np.empty(n_fw)
    for j in range(n_fw):
        r = ret.copy()
        for ix in day_ix:
            r[ix] = ret[rng.permutation(ix)]
        best[j] = np.nanmin(zs(r))
    zb = float(np.nanmin(z_obs))
    fw = float((best <= zb + 1e-12).mean())
    if show:
        print(f"\nfamily-wise: {len(elig)} vetoes block >= 8 trades on >= 4 days; the best is '{elig[int(np.nanargmin(z_obs))]}' with z {zb:.2f};"
              f" a shuffled world's best veto is at least that good in {fw:.1%} of {n_fw} shuffles (median best z {np.median(best):.2f})")
    return out, fw


if __name__ == "__main__":
    book = sys.argv[1] if len(sys.argv) > 1 else "c20_9y"
    out, fw = run(book)
    out.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a01_greeks\out_s04_{book}.csv", index=False)
