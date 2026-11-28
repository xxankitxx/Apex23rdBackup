"""s06: drill into the gap finding. Per day: the raw gap, whether it was filled and when, and the account's / c20_9y's
trades with the gap and against it. Then the same split on every other family (their own trades, the same 13 days)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)

A = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\acct_table.pkl")
A["sgn"] = np.where(A.rr == "CE", 1, -1)
A["gap_raw"] = A.w_gap_pts * A.sgn
A["with_gap"] = A.w_gap_pts > 0
print("== account trades on NORMAL days: gap, filled, side, result ==")
N = A[~A.expiry]
print(N[["day", "time_in", "src", "rr", "gap_raw", "w_gap_pts", "w_gap_filled", "with_gap", "w_dte", "a_n", "a_n_loss_same_side", "ret", "pnl", "reason"]].to_string())

print("\n== per day (all 13): raw gap, account trades with / against ==")
rows = []
for d, g in A.groupby("day"):
    w, a = g[g.with_gap], g[~g.with_gap]
    rows.append({"day": d, "expiry": bool(g.expiry.iloc[0]), "dte": g.w_dte.iloc[0], "gap_raw": round(float(g.gap_raw.iloc[0]), 1),
                 "n_with": len(w), "W_with": int(w.win.sum()), "sum_with": round(w.ret.sum(), 1), "mean_with": round(w.ret.mean(), 1) if len(w) else None,
                 "n_agst": len(a), "W_agst": int(a.win.sum()), "sum_agst": round(a.ret.sum(), 1), "mean_agst": round(a.ret.mean(), 1) if len(a) else None,
                 "with_unfilled": int((w.w_gap_filled == False).sum()), "sum_with_unf": round(w[w.w_gap_filled == False].ret.sum(), 1)})
D = pd.DataFrame(rows); print(D.to_string())

print("\n== size of the gap (normal days): with-gap trades by |gap| ==")
N = N.copy(); N["gapabs"] = pd.cut(N.gap_raw.abs(), [0, 10, 20, 40, 80, 500])
print(tlib.grp(N, ["with_gap", "gapabs"]).to_string())
print(tlib.grp(N, ["with_gap", "w_gap_filled"]).to_string())
print("\n== expiry days: the same ==")
E = A[A.expiry].copy(); E["gapabs"] = pd.cut(E.gap_raw.abs(), [0, 10, 20, 40, 80, 500])
print(tlib.grp(E, ["with_gap", "w_gap_filled"]).to_string())

# ── every family: own trades, normal days, with the gap & unfilled against the rest (the same days, so NOT independent
#    evidence about other days; it only says whether the effect is the day's market or the c20 entry) ───────────────────
df = lab.trades()
df = df[(df.family != "account")].copy()
df["normal"] = ~df.expiry_day.astype(bool)
df["with_gap"] = df.w_gap_pts > 0
df["with_unf"] = df.with_gap & (df.w_gap_filled == False)
print("\n== all families, NORMAL days: trades with the gap & not filled / with & filled / against ==")
rows = []
for fam, g in df[df.normal].groupby("family"):
    a, b, c = g[g.with_unf], g[g.with_gap & ~g.with_unf], g[~g.with_gap]
    rows.append({"family": fam, "books": g.book.nunique(), "n_with_unf": len(a), "wr": round((a.ret_pct > 0).mean(), 2), "mean": round(a.ret_pct.mean(), 2),
                 "n_with_fill": len(b), "wr2": round((b.ret_pct > 0).mean(), 2), "mean2": round(b.ret_pct.mean(), 2),
                 "n_against": len(c), "wr3": round((c.ret_pct > 0).mean(), 2), "mean3": round(c.ret_pct.mean(), 2)})
print(pd.DataFrame(rows).to_string())
print("\n== all families pooled, NORMAL days, by day: mean ret with the gap vs against (share of books' trades) ==")
rows = []
for d, g in df[df.normal].groupby("day"):
    a, c = g[g.with_gap], g[~g.with_gap]
    u = g[g.with_unf]
    rows.append({"day": d, "n_with": len(a), "mean_with": round(a.ret_pct.mean(), 2), "wr_with": round((a.ret_pct > 0).mean(), 2),
                 "n_with_unf": len(u), "mean_with_unf": round(u.ret_pct.mean(), 2) if len(u) else None,
                 "n_agst": len(c), "mean_agst": round(c.ret_pct.mean(), 2), "wr_agst": round((c.ret_pct > 0).mean(), 2)})
print(pd.DataFrame(rows).to_string())
print("\n== the same on EXPIRY days ==")
rows = []
for d, g in df[~df.normal].groupby("day"):
    a, c = g[g.with_gap], g[~g.with_gap]
    rows.append({"day": d, "n_with": len(a), "mean_with": round(a.ret_pct.mean(), 2), "wr_with": round((a.ret_pct > 0).mean(), 2),
                 "n_agst": len(c), "mean_agst": round(c.ret_pct.mean(), 2), "wr_agst": round((c.ret_pct > 0).mean(), 2)})
print(pd.DataFrame(rows).to_string())
