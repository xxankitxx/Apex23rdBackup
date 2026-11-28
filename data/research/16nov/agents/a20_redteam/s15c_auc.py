"""s15c: a leak detector. For every photograph item, how well does it alone separate winners from losers over ALL
books' trades (AUC, 0.5 = not at all), pooled and as the mean inside the 40 books with the most trades? An item that
knew the future would stand far out from the rest."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
import rt
import lab

pd.set_option("display.width", 300); pd.set_option("display.max_rows", 400)
df = lab.trades()
df = df[~df.family.isin(["account", "raw"])].reset_index(drop=True)
A = pd.read_csv("col_audit.csv").set_index("col")
wc = [c for c in df.columns if c.startswith("w_")]
win = df.win.to_numpy(bool)
codes, _names = pd.factorize(df.book)
bidx = [np.flatnonzero(codes == b) for b in pd.Series(codes).value_counts().head(40).index]


def auc(v, w):
    r = rankdata(v)
    n1, n0 = w.sum(), (~w).sum()
    return (r[w].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


rows = []
for c in wc:
    s = df[c]
    if str(s.dtype) in ("bool", "boolean"):
        v = s.astype("float64").to_numpy(dtype=float, na_value=np.nan)
    elif s.dtype.kind in "fiu":
        v = s.to_numpy(float)
    else:
        continue
    ok = ~np.isnan(v)
    if ok.sum() < 2000 or len(np.unique(v[ok])) < 2:
        continue
    inb = []
    for ix in bidx:
        ix = ix[ok[ix]]
        w = win[ix]
        if len(ix) >= 40 and w.sum() >= 8 and (~w).sum() >= 8 and v[ix].min() != v[ix].max():
            inb.append(auc(v[ix], w))
    rows.append({"item": c[2:], "n": int(ok.sum()), "auc": round(float(auc(v[ok], win[ok])), 3), "auc_in_book": round(float(np.mean(inb)), 3) if inb else np.nan,
                 "books": len(inb), "health": rt.is_health(c), "between": A.between_share.get(c, np.nan)})
L = pd.DataFrame(rows)
L["dist"] = (L.auc_in_book - 0.5).abs()
L["dist_pooled"] = (L.auc - 0.5).abs()
print("items compared:", len(L), "; |AUC - 0.5| inside books: median", round(float(L.dist.median()), 3), " 95th pct", round(float(L.dist.quantile(.95)), 3), " max", round(float(L.dist.max()), 3))
print("pooled over all trades: median", round(float(L.dist_pooled.median()), 3), " 95th pct", round(float(L.dist_pooled.quantile(.95)), 3), " max", round(float(L.dist_pooled.max()), 3))
print("\nthe 15 that separate best inside books:")
print(L.sort_values("dist", ascending=False).head(15).to_string(index=False))
print("\nthe 12 that separate best pooled:")
print(L.sort_values("dist_pooled", ascending=False).head(12).to_string(index=False))
L.to_csv("leak_auc.csv", index=False)
