"""s03: the pre-registered question. "As a yes/no check on an entry that is already firing, does DISAGREEING flow mark
the losers?"  One condition per item at its NATURAL threshold (zero for a signed item, 0.5 for a share, 1 for a ratio):
written down before any result was seen, no threshold tuned. 44 conditions.

For each: what it blocks on c20_9y (trades, winners, losers, sum, days, shuffle p), the same split by entry mode
(EXP brk on expiry days, NORM pb on the others), the same on the four live siblings, the MIRROR condition (block when
flow AGREES) as a control, and the live account with the veto applied to every pool book (lab.account + lab.compare).
"""
import numpy as np
import pandas as pd

import flowlib as F
from flowlib import D, lab

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 60)

# name, block(w, t) -> True = flow DISAGREES with the trade, mirror(w, t) -> True = flow AGREES
H = [
    ("agg_net<0", lambda w, t: w["agg_net"] < 0, lambda w, t: w["agg_net"] > 0),
    ("fut_imb_q<0", lambda w, t: w["fut_imb_q"] < 0, lambda w, t: w["fut_imb_q"] > 0),
    ("fut_imb_o<0", lambda w, t: w["fut_imb_o"] < 0, lambda w, t: w["fut_imb_o"] > 0),
    ("fut_imb_t_chg30<0", lambda w, t: w["fut_imb_t_chg30"] < 0, lambda w, t: w["fut_imb_t_chg30"] > 0),
    ("e_fut_imb5<0", lambda w, t: w["e_fut_imb5"] < 0, lambda w, t: w["e_fut_imb5"] > 0),
    ("e_fut_ofi60<0", lambda w, t: w["e_fut_ofi60"] < 0, lambda w, t: w["e_fut_ofi60"] > 0),
    ("with_vol_share60<0.5", lambda w, t: w["with_vol_share60"] < 0.5, lambda w, t: w["with_vol_share60"] > 0.5),
    ("with_vol_share300<0.5", lambda w, t: w["with_vol_share300"] < 0.5, lambda w, t: w["with_vol_share300"] > 0.5),
    ("cp_vol_tilt60<0.5", lambda w, t: w["cp_vol_tilt60"] < 0.5, lambda w, t: w["cp_vol_tilt60"] > 0.5),
    ("cp_vol_tilt_chg<0", lambda w, t: w["cp_vol_tilt_chg"] < 0, lambda w, t: w["cp_vol_tilt_chg"] > 0),
    ("oi_net_help5<0", lambda w, t: w["oi_net_help5"] < 0, lambda w, t: w["oi_net_help5"] > 0),
    ("oi_net_help15<0", lambda w, t: w["oi_net_help15"] < 0, lambda w, t: w["oi_net_help15"] > 0),
    ("oi_net_help30<0", lambda w, t: w["oi_net_help30"] < 0, lambda w, t: w["oi_net_help30"] > 0),
    ("fut_buildup_with False", lambda w, t: w["fut_buildup_with"] is False, lambda w, t: w["fut_buildup_with"] is True),
    ("fut fresh AGAINST", lambda w, t: (w["fut_buildup"] == "SHORT-BUILD" and D(t) > 0) or (w["fut_buildup"] == "LONG-BUILD" and D(t) < 0),
     lambda w, t: (w["fut_buildup"] == "LONG-BUILD" and D(t) > 0) or (w["fut_buildup"] == "SHORT-BUILD" and D(t) < 0)),
    ("basis_chg60<0", lambda w, t: w["basis_chg60"] < 0, lambda w, t: w["basis_chg60"] > 0),
    ("e_basis_dev<0", lambda w, t: w["e_basis_dev"] < 0, lambda w, t: w["e_basis_dev"] > 0),
    ("opt_imb_chg30<0", lambda w, t: w["opt_imb_chg30"] < 0, lambda w, t: w["opt_imb_chg30"] > 0),
    ("opt_depth_ratio<1", lambda w, t: w["opt_depth_ratio"] < 1, lambda w, t: w["opt_depth_ratio"] > 1),
    ("hk_ratio<1", lambda w, t: w["hk_ratio"] < 1, lambda w, t: w["hk_ratio"] > 1),
    ("fut_opp_q REFILLING", lambda w, t: w["fut_opp_q"] == "REFILLING", lambda w, t: w["fut_opp_q"] in ("DRAIN-SLOW", "DRAIN-FAST", "PULLED")),
    ("fut_opp_o REFILLING", lambda w, t: w["fut_opp_o"] == "REFILLING", lambda w, t: w["fut_opp_o"] in ("DRAIN-SLOW", "DRAIN-FAST", "PULLED")),
    ("fut_opp q&o REFILLING", lambda w, t: w["fut_opp_q"] == "REFILLING" and w["fut_opp_o"] == "REFILLING",
     lambda w, t: w["fut_opp_q"] in ("DRAIN-SLOW", "DRAIN-FAST", "PULLED") and w["fut_opp_o"] in ("DRAIN-SLOW", "DRAIN-FAST", "PULLED")),
    ("pcr_chg30 against", lambda w, t: w["pcr_chg30"] * D(t) < 0, lambda w, t: w["pcr_chg30"] * D(t) > 0),
    ("pcr side against", lambda w, t: (w["pcr"] - 1) * D(t) < 0, lambda w, t: (w["pcr"] - 1) * D(t) > 0),
    ("fut_oi_chg5<0", lambda w, t: w["fut_oi_chg5"] < 0, lambda w, t: w["fut_oi_chg5"] > 0),
    ("fut_oi_chg30<0", lambda w, t: w["fut_oi_chg30"] < 0, lambda w, t: w["fut_oi_chg30"] > 0),
    ("fut_vol_surge<1", lambda w, t: w["fut_vol_surge"] < 1, lambda w, t: w["fut_vol_surge"] > 1),
    ("fut_vol_accel<1", lambda w, t: w["fut_vol_accel"] < 1, lambda w, t: w["fut_vol_accel"] > 1),
    ("fut_vol_vs_norm<1", lambda w, t: w["fut_vol_vs_norm"] < 1, lambda w, t: w["fut_vol_vs_norm"] > 1),
    ("rest_opp>rest_with", lambda w, t: w["rest_opp_rs"] > w["rest_with_rs"], lambda w, t: w["rest_opp_rs"] < w["rest_with_rs"]),
    ("oi_own_chg5>0", lambda w, t: w["oi_own_chg5"] > 0, lambda w, t: w["oi_own_chg5"] < 0),
    ("oi_own_chg15>0", lambda w, t: w["oi_own_chg15"] > 0, lambda w, t: w["oi_own_chg15"] < 0),
    ("oi_own_chg30>0", lambda w, t: w["oi_own_chg30"] > 0, lambda w, t: w["oi_own_chg30"] < 0),
    ("oi_other_chg5<0", lambda w, t: w["oi_other_chg5"] < 0, lambda w, t: w["oi_other_chg5"] > 0),
    ("oi_other_chg15<0", lambda w, t: w["oi_other_chg15"] < 0, lambda w, t: w["oi_other_chg15"] > 0),
    ("oi_other_chg30<0", lambda w, t: w["oi_other_chg30"] < 0, lambda w, t: w["oi_other_chg30"] > 0),
    ("oi_own5>oi_other5", lambda w, t: w["oi_own_chg5"] > w["oi_other_chg5"], lambda w, t: w["oi_own_chg5"] < w["oi_other_chg5"]),
    ("oi_own15>oi_other15", lambda w, t: w["oi_own_chg15"] > w["oi_other_chg15"], lambda w, t: w["oi_own_chg15"] < w["oi_other_chg15"]),
    ("own_vs_opp_oi>1", lambda w, t: w["own_vs_opp_oi"] > 1, lambda w, t: w["own_vs_opp_oi"] < 1),
    ("fut_lead<0", lambda w, t: w["fut_lead"] < 0, lambda w, t: w["fut_lead"] > 0),
    ("opt_lead<0", lambda w, t: w["opt_lead"] < 0, lambda w, t: w["opt_lead"] > 0),
    ("kyle_lambda<=0", lambda w, t: w["kyle_lambda"] <= 0, lambda w, t: w["kyle_lambda"] > 0),
    ("basis against", lambda w, t: w["basis"] * D(t) < 0, lambda w, t: w["basis"] * D(t) > 0),
]

if __name__ == "__main__":
    RY = F.rows("c20_9y")
    FY = F.frame(RY)
    RS = F.rows(["c20_9s", "c20_9v", "c20_9x", "c20_9t"])
    FS = F.frame(RS)
    print(f"c20_9y {len(RY)} trades, mean {FY.ret_pct.mean():.2f}, winners {(FY.ret_pct > 0).sum()};  siblings pooled {len(RS)} trades")
    base = F.base()
    lab.summary(base, show=True)
    out = []
    for name, blk, mir in H:
        m = F.mask(blk, RY)
        s = F.veto_stats(FY, m)
        r = {"cond": name, "ok_n": F.evaluable(blk, RY), "blk": s["blk"], "W": s["blk_w"], "L": s["blk_l"], "sum": s["blk_sum"], "mean": s["blk_mean"],
             "days": s["days"], "p": s["p"]}
        for mode in ("EXP", "NORM"):
            sel = (FY["mode"] == mode).to_numpy()
            b = FY.ret_pct.to_numpy()[sel & m]
            r[mode] = f"{len(b)}:{int((b > 0).sum())}W:{b.sum():+.0f}"
        mm = F.mask(mir, RY)
        s2 = F.veto_stats(FY, mm)
        r.update({"mir_blk": s2["blk"], "mir_W": s2["blk_w"], "mir_sum": s2["blk_sum"], "mir_p": s2["p"]})
        ss = F.veto_stats(FS, F.mask(blk, RS))
        r.update({"sib_blk": ss["blk"], "sib_W": ss["blk_w"], "sib_sum": ss["blk_sum"], "sib_p": ss["p"]})
        if s["blk"] >= 1:
            res = F.acct(blk)
            c = lab.compare(res, base, show=False)
            sm = lab.summary(res)
            r.update({"acct": sm["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p_sf": c["p_signflip"],
                      "tr": sm["trades"], "aW": sm["winners"], "aL": sm["losers"]})
        out.append(r)
        print(r, flush=True)
    T = pd.DataFrame(out)
    T.to_csv("s03_hypotheses.csv", index=False)
    print()
    print(T.to_string())
    bar_trade = (T.blk >= 8) & (T.days >= 4) & (T["mean"] < 0) & (T.W <= T.blk / 3 + 0.5) & (T.p <= 0.05)
    bar_acct = (T["diff"] > 0) & (T.better > T.worse)
    print(f"\nconditions tested: {len(T)}")
    print(f"blocked trades lose on average: {int((T['mean'] < 0).sum())};  shuffle p <= 0.05: {int((T.p <= 0.05).sum())} (chance expects {0.05 * len(T):.1f}); "
          f"MIRROR conditions with shuffle p <= 0.05: {int((T.mir_p <= 0.05).sum())}")
    print(f"account sum goes up: {int((T['diff'] > 0).sum())}; account better on more days than worse: {int((T.better > T.worse).sum())}")
    print(f"clear the whole trade-level bar: {int(bar_trade.sum())};  clear trade-level AND account bar: {int((bar_trade & bar_acct).sum())}")
    print(T[bar_trade | ((T.p <= 0.10) & bar_acct)].to_string())
