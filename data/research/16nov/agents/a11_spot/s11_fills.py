"""s11: are the retest book's results honest about the spread? entry vs the ask, exit vs the bid, and the result
re-priced at ask-in / bid-out where the quotes are recorded."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
df = lab.trades()
for b in ("spot_dc12_t12", "c20_9y", "spot_ft_prem10", "spot_pb45"):
    g = df[df.book == b].copy()
    g["quiet"] = g.w_rv_ratio < 1
    ok = g.entry_ask.notna() & g.exit_bid.notna() & (g.entry_ask > 0) & (g.exit_bid > 0)
    x = g[ok].copy()
    x["in_vs_ask_pct"] = 100 * (x.entry - x.entry_ask) / x.entry
    x["out_vs_bid_pct"] = 100 * (x.exit - x.exit_bid) / x.exit
    x["ret_ab"] = 100 * (x.exit_bid - x.entry_ask) / x.entry_ask
    x["spread_in_pct"] = 100 * (x.entry_ask - x.entry_bid) / x.entry
    print(f"\n{b}: trades {len(g)}, with quotes {len(x)}")
    print(f"   entry - ask: mean {x.in_vs_ask_pct.mean():+.3f} % (median {x.in_vs_ask_pct.median():+.3f}); exit - bid: mean {x.out_vs_bid_pct.mean():+.3f} % (median {x.out_vs_bid_pct.median():+.3f}); spread at entry {x.spread_in_pct.mean():.3f} %")
    print(f"   recorded mean ret {x.ret_pct.mean():+.2f} %  -> ask-in/bid-out {x.ret_ab.mean():+.2f} %;  sums {x.ret_pct.sum():+.1f} -> {x.ret_ab.sum():+.1f}; fill delay median {g.fill_delay_s.median()} s, late_entry {g.late_entry.fillna(False).astype(bool).sum() if 'late_entry' in g else 'na'}")
    if b == "spot_dc12_t12":
        for q, y in x.groupby("quiet"):
            print(f"   quiet={q}: n {len(y)} recorded mean {y.ret_pct.mean():+.2f} win {(y.ret_pct > 0).mean():.2f} | ask/bid mean {y.ret_ab.mean():+.2f} win {(y.ret_ab > 0).mean():.2f} sum {y.ret_ab.sum():+.1f}")
        print(g.groupby("src").agg(n=("ret_pct", "size"), mean=("ret_pct", "mean")).round(2).to_string())
        print("   16 Nov (live) quiet vs hot:"); y = g[g.day == "2026-11-16"]
        print(y.groupby("quiet").agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
