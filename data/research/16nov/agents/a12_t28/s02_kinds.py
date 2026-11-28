"""s02: what kinds of trades the t28 / lvl / edge books take (entry kind from `why`), and how similar the books are."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import numpy as np

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
df = lab.trades()
fam = df[df.family.isin(["t28", "lvl", "edge"])].copy()


def kind(w):
    w = str(w)
    if "FILL" in w.upper():
        return "filler"
    if "impulse" in w:
        return "pullback"
    if "came back" in w or "retest" in w.lower():
        return "retest"
    return "other"


fam["kind"] = fam.why.map(kind)
print(fam.ep_type.value_counts(dropna=False).head(10))
print(fam.groupby("kind").why.apply(lambda s: s.iloc[0]))
print(fam[fam.kind == "other"].why.head(10).tolist())
print(fam.groupby(["kind", "expiry_day"]).agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), days=("day", "nunique")).round(2))
print(fam.groupby(["book", "kind"]).agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum"), days=("day", "nunique")).round(2).to_string())
print(fam.reason.str.split(" ").str[0].value_counts())
print(fam.groupby(["kind", fam.reason.str.split("(").str[0].str.strip().str.slice(0, 30)]).agg(n=("ret_pct", "size"), mean=("ret_pct", "mean")).round(2).to_string())

# similarity: for each pair of books, the share of trades of A that have a twin in B (same day, same contract, trigger within 5 s)
books = sorted(fam.book.unique())
keys = {b: set(zip(g.day, g.key, (g.trigger_t.fillna(g.t_in) // 5).astype(int))) | set(zip(g.day, g.key, (g.trigger_t.fillna(g.t_in) // 5).astype(int) + 1))
        for b, g in fam.groupby("book")}
own = {b: list(zip(g.day, g.key, (g.trigger_t.fillna(g.t_in) // 5).astype(int))) for b, g in fam.groupby("book")}
ref = ["lvl_trail_re", "t28_gap", "t28_fill", "edge_gate_trail", "edge_bracket_only", "edge_breakout", "t28_fwd", "t28_ivfall"]
rows = []
for b in books:
    r = {"book": b, "n": len(own[b])}
    for c in ref:
        r[c] = round(np.mean([k in keys[c] for k in own[b]]), 2)
    rows.append(r)
print("share of the row book's trades that the column book also took (same contract, trigger within ~5 s):")
print(pd.DataFrame(rows).to_string(index=False))

# daily result correlation between books
piv = fam.groupby(["book", "day"]).ret_pct.sum().unstack(fill_value=0.0)
print(piv.T.corr().round(2)[ref].to_string())

# overlap with the live family: share of each book's trades that start while c20_9y is in a trade, or within 60 s of a c20_9y trigger
c = df[df.book == "c20_9y"]
for b in ref:
    g = fam[fam.book == b]
    inside = 0; same = 0
    for _, t in g.iterrows():
        cd = c[c.day == t.day]
        tr = t.trigger_t if pd.notna(t.trigger_t) else t.t_in
        inside += bool(((cd.trigger_t <= tr) & (cd.t_out > tr)).any())
        same += bool(((cd.trigger_t - tr).abs() <= 60).any())
    print(f"{b}: {len(g)} trades; {inside} start while c20_9y holds a trade ({inside/len(g):.0%}); {same} within 60 s of a c20_9y trigger")
