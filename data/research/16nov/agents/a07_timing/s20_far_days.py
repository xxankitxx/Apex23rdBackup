"""s20: the calendar scenario 'far normal days' (not expiry, not the session before expiry: 21, 29 Oct, 4, 11, 12, 13 Nov),
where the live family made +27 % in six days. Which extra books (behind the pool) clear the bar there, and the
session-before-expiry and expiry scenarios for comparison. From admit_scan.csv (no new simulation)."""
import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
T = pd.read_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.csv")
cols = ["book", "family", "place", "scen", "taken", "tdays", "wins", "own_ret", "sum", "exbest", "better", "worse"]
B = T[T.place != "first"]
for sc in ("far", "before_exp", "expiry"):
    X = B[(B.scen == sc)]
    print(f"\n== scenario {sc}: cleared {int(X.ok.sum())} of {len(X)}; by placement: {X[X.ok].groupby('place').size().to_dict()} ==")
    print("   share of books that raise the account, by placement:", X[X.taken > 0].groupby("place")["sum"].apply(lambda s: round(float((s > 0).mean()), 2)).to_dict())
    print(X.sort_values("exbest", ascending=False)[cols].head(12).to_string(index=False))
print("\n== far days, by family and placement: books raising the account / books (median change) ==")
X = B[(B.scen == "far") & (B.taken > 0)]
g = X.groupby(["family", "place"]).agg(up=("sum", lambda s: int((s > 0).sum())), n=("sum", "size"), med=("sum", "median"))
g["txt"] = g.up.astype(str) + "/" + g.n.astype(str) + " (" + g.med.round(0).astype(int).astype(str) + ")"
print(g.txt.unstack().to_string())
