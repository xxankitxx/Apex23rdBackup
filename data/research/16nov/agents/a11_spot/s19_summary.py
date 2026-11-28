"""s19: one table from the 352-run scan (s06): each book blind, how many of the 22 scenarios clear the admission bar, and
which; plus the count of every test run in this folder."""
import pandas as pd, glob
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 200)
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("s06_scan_*_*.csv"))], ignore_index=True)
d["bar"] = (d.add_n >= 10) & (d.add_days >= 5) & (d.dSum > 0) & (d.better >= d.worse) & (d.dSum_noBestDiff > 0)
print("runs", len(d), "clear the bar", int(d.bar.sum()), "| sign-flip p <= 0.05:", int((d.p <= 0.05).sum()), "(of which with a positive difference:", int(((d.p <= 0.05) & (d.dSum > 0)).sum()), ")")
rows = []
for b, g in d.groupby("book", sort=False):
    a = g[g.cond == "all"].iloc[0]
    ok = g[g.bar]
    rows.append({"book": b, "blind dSum": a.dSum, "b/w": f"{a.better}/{a.worse}", "added": a.add_n, "added W/L": f"{a.add_W}/{a.add_L}", "added sum": a.add_sumret,
                 "c20 lost": f"{a.lost_c20} ({a.lost_sumret:+.0f})", "scen. clearing": len(ok),
                 "which (dSum)": "; ".join(f"{r.cond} {r.dSum:+.0f}" for r in ok.itertuples())})
print(pd.DataFrame(rows).to_string(index=False))
print("\nall bar-clearing rows:")
print(d[d.bar][["book", "cond", "sum", "dSum", "dSum_noBestDiff", "better", "worse", "p", "add_n", "add_days", "add_W", "add_L", "add_sumret", "lost_c20", "lost_sumret", "dSimple"]].to_string(index=False))
