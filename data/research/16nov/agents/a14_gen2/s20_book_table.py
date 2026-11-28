"""s20: one line per distinct charter book for the report: its own record, what it does to the live account when it is
admitted behind the c20 books with no condition, and its best scenario cell (lowest p among cells with >= 10 trades
on >= 5 days and a positive ask-bid sum) with that cell's first-half / second-half split. Built from s02, s04, s05."""
import pandas as pd

OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 200); pd.set_option("display.max_colwidth", 60)
f = pd.read_csv(OUT + r"\o_fills.csv").set_index("book")
a = pd.read_csv(OUT + r"\o_admit_plain.csv").set_index("book")
s = pd.read_csv(OUT + r"\o_scenarios.csv")
o = pd.read_csv(OUT + r"\o_overview.csv").set_index("book")
rows = []
for b in a.index:
    q = s[(s.book == b) & (s.n >= 10) & (s.days >= 5) & (s.sum_ab > 0)].sort_values("p_pos")
    best = q.iloc[0] if len(q) else None
    rows.append({"book": b, "family": o.loc[b, "family"], "trades": int(f.loc[b, "n"]), "days": int(o.loc[b, "days"]),
                 "sum_ltp": round(f.loc[b, "sum_ltp"], 0), "sum_askbid": round(f.loc[b, "sum_askbid"], 0),
                 "mean_askbid": round(f.loc[b, "mean_askbid"], 2), "up/dn": f"{int(o.loc[b, 'days_up'])}/{int(o.loc[b, 'days_dn'])}",
                 "acct_diff": a.loc[b, "diff"], "acct_wo_best": a.loc[b, "diff_wo_best"], "better/worse": f"{int(a.loc[b, 'better'])}/{int(a.loc[b, 'worse'])}",
                 "taken": int(a.loc[b, "book_trades"]),
                 "best_cell": "-" if best is None else best.cell, "cell_n": 0 if best is None else int(best.n),
                 "cell_days": 0 if best is None else int(best.days),
                 "cell_ab": 0 if best is None else round(best.sum_ab, 0), "cell_updn": "-" if best is None else f"{int(best.up)}/{int(best.dn)}",
                 "cell_p": 1.0 if best is None else round(best.p_pos, 3), "cell_psel": 1.0 if best is None else round(best.p_sel, 3),
                 "cell_early": 0 if best is None else round(best.early_ab, 0), "cell_late": 0 if best is None else round(best.late_ab, 0)})
t = pd.DataFrame(rows).sort_values(["family", "acct_diff"], ascending=[True, False])
print(t.to_string(index=False))
t.to_csv(OUT + r"\o_book_table.csv", index=False)
print("\nmarkdown:\n")
print("| book | trades | days | sum % LTP | sum % ask-bid | days up/down | account diff | without best day | days better/worse | best cell | cell trades (days) | cell ask-bid % | cell up/down | first half / second half |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for _, r in t.iterrows():
    print(f"| `{r.book}` | {r.trades} | {r.days} | {r.sum_ltp:+.0f} | {r.sum_askbid:+.0f} | {r['up/dn']} | {r.acct_diff:+.0f} | {r.acct_wo_best:+.0f} | {r['better/worse']} | "
          f"{r.best_cell} | {r.cell_n} ({r.cell_days}) | {r.cell_ab:+.0f} | {r.cell_updn} | {r.cell_early:+.0f} / {r.cell_late:+.0f} |")
