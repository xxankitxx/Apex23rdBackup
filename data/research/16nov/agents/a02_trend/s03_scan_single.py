"""s03: every single trend item as a yes/no veto on c20_9y's own trades (ALL / expiry breakouts / normal pullbacks)."""
from scanlib import *

df = load()
g = book(df, "c20_9y").reset_index(drop=True)
c = candidates(g)
print("candidates tested:", len(c), "by scope:", pd.Series([x["scope"] for x in c]).value_counts().to_dict())
t = evaluate(g, c)
t["bar"] = bar(t)
t.to_csv(os.path.join(HERE, "out_s03_scan_single.csv"), index=False)
print("\nexpected number with p<=0.05 by chance:", round(0.05 * len(t), 1), " observed:", int((t.p <= 0.05).sum()))
print("p<=0.01 expected", round(0.01 * len(t), 1), "observed", int((t.p <= 0.01).sum()))
for sc in ("ALL", "EXP", "NORM"):
    s = t[t.scope == sc].sort_values("p").head(18)
    print(f"\n=== scope {sc}: best 18 by shuffle p ({(t.scope == sc).sum()} tested) ===")
    print(s.to_string(index=False))
print("\ncandidates that clear the book-level bar (n>=8, days>=4, mean<0, winners<=1/3, p<=0.05):")
print(t[t.bar].sort_values("p").to_string(index=False))
print("\nsmallest family-wise p:", t.p_fw.min())
