"""13 Dec: recompute every desk's entry-rule table from its own per-trade file, against trades.parquet. Prints and
writes out/recheck.csv. A rule column is any boolean column; True = the rule would refuse the trade."""
import os, sys, numpy as np, pandas as pd
R = os.path.dirname(os.path.abspath(__file__))
T = pd.read_parquet(os.path.join(R, "out", "trades.parquet"))
T["trig_sec"] = T.trig_sec.round(0)
rows = []
for desk in ("writer", "dealer", "futures", "flow", "stat"):
    p = os.path.join(R, desk, "trades_joined.parquet")
    if not os.path.exists(p):
        print(desk, "no file"); continue
    J = pd.read_parquet(p)
    J["trig_sec"] = J.trig_sec.round(0)
    M = T.merge(J, on=["day", "book", "side", "trig_sec"], how="left", suffixes=("", "_j"), indicator=True)
    ok = (M._merge == "both").sum()
    same = np.allclose(M.ret_pct, M.ret_pct_j, equal_nan=False) if "ret_pct_j" in M and ok == len(T) == len(M) else False
    print(f"{desk}: {len(J)} rows, matched {ok} of {len(T)}, merged rows {len(M)}, returns identical {same}")
    for c in J.columns:
        if J[c].dtype == bool and c not in ("lost", "expiry_day", "disc"):
            for nm, S in (("disc", M[M.day <= "2026-11-20"]), ("held", M[M.day > "2026-11-20"])):
                r = S[S[c] == True]
                rows.append(dict(desk=desk, rule=c, set=nm, refused=len(r), losers=int(r.lost.sum()), winners=int((~r.lost).sum()),
                                 sum_refused=round(r.ret_pct.sum(), 1), after_n=len(S) - len(r), after_lost=int(S.lost.sum() - r.lost.sum()),
                                 after_sum=round(S.ret_pct.sum() - r.ret_pct.sum(), 1)))
D = pd.DataFrame(rows)
W = D.pivot_table(index=["desk", "rule"], columns="set", values=["refused", "losers", "winners", "sum_refused"], aggfunc="first")
W.columns = [f"{a}_{b}" for a, b in W.columns]
W = W.reset_index()[["desk", "rule", "refused_disc", "losers_disc", "winners_disc", "sum_refused_disc", "refused_held", "losers_held", "winners_held", "sum_refused_held"]]
W["helps_both"] = (W.sum_refused_disc < 0) & (W.sum_refused_held < 0)
W["net_losers_both"] = (W.losers_disc > W.winners_disc) & (W.losers_held > W.winners_held)
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
print(W.to_string(index=False))
print("\nrules in all:", len(W), " refuse a losing sum in BOTH sets:", int(W.helps_both.sum()),
      " of those with at least 5 refused in each set:", int((W.helps_both & (W.refused_disc >= 5) & (W.refused_held >= 5)).sum()))
W.to_csv(os.path.join(R, "out", "recheck.csv"), index=False)
