"""s02: how real is each busy book's result? The engine fills at the next PRINT (LTP), gross. Here: where the fill sat
inside the quote, and the result re-priced (a) at the recorded quote: buy at entry_ask, sell at exit_bid; (b) gross
minus a flat cost of 0.25 % of premium a round trip (STT 0.1 % on the sale + exchange charges + brokerage, a rough
all-in retail figure). Nothing here is used by a rule; it is an audit of the books' own numbers."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
FAM = ["gen2_n", "gen2_p", "gen2_s", "v1_grid", "apex", "control", "c20"]
d = df[df.family.isin(FAM)].copy()
d["has_q"] = d.entry_ask.notna() & d.exit_bid.notna() & (d.entry_ask > 0) & (d.exit_bid > 0)
d["ret_ab"] = 100.0 * (d.exit_bid - d.entry_ask) / d.entry_ask
d["spr_in"] = d.entry_ask - d.entry_bid
d["pos_in"] = (d.entry - d.entry_bid) / (d.entry_ask - d.entry_bid).replace(0, np.nan)     # 0 = bought at the bid, 1 = at the ask
d["pos_out"] = (d.exit - d.exit_bid) / (d.exit_ask - d.exit_bid).replace(0, np.nan)        # 1 = sold at the ask, 0 = at the bid
d["ret_cost"] = d.ret_pct - 0.25
rows = []
for (fam, book), g in d.groupby(["family", "book"]):
    q = g[g.has_q]
    byd = g.groupby("day").ret_pct.sum()
    byd_ab = q.groupby("day").ret_ab.sum()
    rows.append({"family": fam, "book": book, "n": len(g), "n_quote": len(q), "sum_ltp": g.ret_pct.sum(), "mean_ltp": g.ret_pct.mean(),
                 "sum_ltp_onq": q.ret_pct.sum(), "sum_askbid": q.ret_ab.sum(), "mean_askbid": q.ret_ab.mean(),
                 "sum_mid": g.ret_pct_mid.sum() if g.ret_pct_mid.notna().any() else np.nan,
                 "sum_cost": g.ret_cost.sum(), "days_up_ltp": int((byd > 0).sum()), "days_up_ab": int((byd_ab > 0).sum()),
                 "days_ab": len(byd_ab),
                 "spr_in_med": q.spr_in.median(), "spr_pct": (100 * q.spr_in / q.entry).median(),
                 "pos_in": g.pos_in.clip(-1, 2).mean(), "pos_out": g.pos_out.clip(-1, 2).mean(),
                 "delay": g.fill_delay_s.mean(), "slip": g.fill_slip.mean() if g.fill_slip.notna().any() else np.nan})
t = pd.DataFrame(rows).sort_values(["family", "sum_ltp"], ascending=[True, False])
print(t.round(2).to_string(index=False))
t.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a14_gen2\o_fills.csv", index=False)
print()
g = d[d.book == "n02_ctl_mr"]
print("n02_ctl_mr sample of fills:")
print(g[["day", "time_in", "rr", "trigger_ltp", "entry", "entry_bid", "entry_ask", "exit", "exit_bid", "exit_ask", "ret_pct", "ret_ab", "ret_pct_mid", "fill_delay_s", "fill_slip", "hold_s", "reason"]].head(25).to_string())
print("\nn02_ctl_mr by day: LTP sum, ask-bid sum")
print(g.groupby("day").agg(n=("ret_pct", "size"), ltp=("ret_pct", "sum"), askbid=("ret_ab", "sum"), mid=("ret_pct_mid", "sum")).round(1).to_string())
