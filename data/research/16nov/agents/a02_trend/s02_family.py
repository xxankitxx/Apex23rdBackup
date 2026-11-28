"""s02: the c20 family and twins by entry mode (EXP breakout on expiry days, NORM pullback on other days)."""
from common import *

df = load()
bt = lab.books_table()
fam = df[df.family.isin(["c20", "c20_twin"])].copy()
fam["mode"] = np.where(fam.expiry_day.astype(bool), "EXP", "NORM")
print("why prefixes by mode (c20 + twins):")
fam["why3"] = fam.why.astype(str).str.split().str[:3].str.join(" ")
print(fam.groupby(["mode", "why3"]).size())
print()
rows = []
for b, g in fam.groupby("book"):
    r = {"book": b, "family": g.family.iloc[0]}
    for md in ("EXP", "NORM"):
        h = g[g["mode"] == md]
        r.update({f"{md}_n": len(h), f"{md}_w": int((h.ret_pct > 0).sum()), f"{md}_sum": round(h.ret_pct.sum(), 1),
                  f"{md}_mean": round(h.ret_pct.mean(), 2) if len(h) else np.nan, f"{md}_days": h.day.nunique()})
    rows.append(r)
print(pd.DataFrame(rows).to_string())

print("\nc20_9y NORM (pullback) trades by day:")
g = fam[(fam.book == "c20_9y") & (fam["mode"] == "NORM")]
print(g.groupby("day").agg(n=("ret_pct", "size"), w=("ret_pct", lambda x: int((x > 0).sum())), s=("ret_pct", "sum")).round(1))
print("\nc20_9y EXP trades by day:")
g = fam[(fam.book == "c20_9y") & (fam["mode"] == "EXP")]
print(g.groupby("day").agg(n=("ret_pct", "size"), w=("ret_pct", lambda x: int((x > 0).sum())), s=("ret_pct", "sum")).round(1))

# how the live account's trades split
acc = lab.account()
rows = []
for d, r in acc.items():
    for t in r["trades"]:
        rows.append({"day": d, "exp": d in lab.EXPIRY, "src": t["src"], "ret": t["ret_pct"], "pnl": t["pnl_rs"]})
a = pd.DataFrame(rows)
print("\nlive account trades by mode:")
print(a.groupby("exp").agg(n=("ret", "size"), w=("ret", lambda x: int((x > 0).sum())), s=("ret", "sum"), mean=("ret", "mean")).round(2))
lab.summary(acc, show=True)

# unique triggers in the family: how many distinct signals are there?
fam["tb"] = (fam.trigger_t.fillna(fam.t_in) // 60).astype(int)
u = fam.groupby(["day", "mode", "rr", "tb"]).agg(n_books=("book", "nunique"), mean_ret=("ret_pct", "mean")).reset_index()
print("\nunique (day, side, trigger minute) signals across c20 + twins:", len(u))
print(u.groupby("mode").agg(n=("mean_ret", "size"), w=("mean_ret", lambda x: int((x > 0).sum())), mean=("mean_ret", "mean")).round(2))
print(u.groupby(["mode", "day"]).agg(n=("mean_ret", "size"), w=("mean_ret", lambda x: int((x > 0).sum())), s=("mean_ret", "sum")).round(1))

print("\nother families: ep_type counts")
print(df.groupby(["family", "ep_type"]).size().to_string())
