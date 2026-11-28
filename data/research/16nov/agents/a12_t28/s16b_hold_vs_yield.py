"""s16b: HOLD (s04 re-run with the account's delta rule) against YIELD (s10), whole book, no gate: the table and the
medians by family. Reads the two csv files only."""
import statistics
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
A = r"D:\ApexOptions\data\research\16nov\agents\a12_t28"
h = pd.read_csv(A + r"\s04_pool_blind.csv"); h = h[h["mode"] == "behind"].set_index("book")
y = pd.read_csv(A + r"\s10_yield_blind.csv").set_index("variant")
bt = pd.read_csv(r"D:\ApexOptions\data\research\16nov\disc\books.csv").set_index("book")
t = pd.DataFrame({"family": bt.loc[y.index, "family"], "hold_diff": h.loc[y.index, "diff"], "hold_b": h.loc[y.index, "better"], "hold_w": h.loc[y.index, "worse"],
                  "hold_trades": h.loc[y.index, "taken"], "hold_own_sum": h.loc[y.index, "taken_sum_ret"],
                  "yield_diff": y["diff"], "yield_b": y["better"], "yield_w": y["worse"], "yield_p": y["p"], "guest_trades": y["g_n"], "guest_sum": y["g_sum"], "cut": y["g_cut"]})
t["yield_minus_hold"] = (t.yield_diff - t.hold_diff).round(1)
print(t.sort_values("yield_diff", ascending=False).to_string())
D46 = ["t28_d46", "t28_core", "t28_core_fill", "t28_all", "t28_d46_fill"]
ok = t[~t.index.isin(D46)]
for fam, g in ok.groupby("family"):
    print(f"{fam}: {len(g)} books; HOLD median {statistics.median(g.hold_diff):+.1f}, books up {int((g.hold_diff > 0).sum())}, books with better days > worse days {int((g.hold_b > g.hold_w).sum())}; "
          f"YIELD median {statistics.median(g.yield_diff):+.1f}, books up {int((g.yield_diff > 0).sum())}, better days > worse days {int((g.yield_b > g.yield_w).sum())}; "
          f"yielding beats holding in {int((g.yield_minus_hold > 0).sum())} of {len(g)}")
both = ok[ok.family.isin(["t28", "lvl"])]
print(f"t28 + lvl together ({len(both)} books): HOLD median {statistics.median(both.hold_diff):+.1f}; YIELD median {statistics.median(both.yield_diff):+.1f}; "
      f"yielding beats holding in {int((both.yield_minus_hold > 0).sum())} of {len(both)}")
print("the five delta-0.46 books (t28_d46, t28_core, t28_core_fill, t28_all, t28_d46_fill) are left out: the account's |delta| >= 0.52 rule refuses their normal-day trades.")
