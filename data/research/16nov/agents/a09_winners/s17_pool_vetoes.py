"""s17: the pool undoes c20_9y's two entry vetoes (IV-rich, OI wall): a trigger c20_9y refused is still taken through a
sibling that has no such veto. Which siblings, and what the account looks like without them. Six pool variants.
Screen with fastacc, the two that matter confirmed with lab.account."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import fastacc as fa

pd.set_option("display.width", 250)
base = fa.account()
rows = []
V = {
    "c20_9y alone": ["c20_9y"],
    "c20_9y + c20_9t": ["c20_9y", "c20_9t"],
    "c20_9y + c20_9s": ["c20_9y", "c20_9s"],
    "c20_9y + c20_9v": ["c20_9y", "c20_9v"],
    "c20_9y + c20_9x": ["c20_9y", "c20_9x"],
    "live pool without c20_9s": ["c20_9y", "c20_9v", "c20_9x", "c20_9t"],
}
for name, mem in V.items():
    r = fa.account(members=mem)
    c = fa.cmp(r, base)
    own = {}
    for d in r:
        for x in r[d]["trades"]:
            own[x["src"]] = own.get(x["src"], 0) + 1
    rows.append(dict(pool=name, sum=round(sum(r[d]["ret_day_pct"] for d in r), 1), change=c["sum_diff"], better=c["better"], worse=c["worse"],
                     p_exact=round(fa.signflip_exact(c["diff"]), 3), trades=sum(r[d]["n"] for d in r), owners=str(own),
                     last5=round(sum(r[d]["ret_day_pct"] for d in lab.DISCOVERY[-5:]), 1)))
print(pd.DataFrame(rows).to_string(index=False))
print()
# the trades the siblings took that c20_9y did not have: expiry or normal, and how they ended (book level, c20_9x's own trades)
df = lab.trades()
y = df[df.book == "c20_9y"].assign(trig_s=lambda x: x.trigger_t.round(0))[["day", "trig_s", "key"]].assign(in_y=True)
x = df[df.book == "c20_9x"].assign(trig_s=lambda x: x.trigger_t.round(0))
m = x.merge(y, on=["day", "trig_s", "key"], how="left")
only = m[m.in_y.isna()]
print("c20_9x trades with no c20_9y trade on the same trigger: %d of %d, on %d days; winners %d; sum %+.1f %%, mean %+.2f %%"
      % (len(only), len(x), only.day.nunique(), (only.ret_pct > 0).sum(), only.ret_pct.sum(), only.ret_pct.mean()))
print(only.groupby("expiry_day").agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())), sum_ret=("ret_pct", "sum")).round(1).to_string())
both = m[m.in_y.notna()]
print("c20_9x trades WITH a c20_9y trade on the same trigger: %d; winners %d; sum %+.1f %%, mean %+.2f %%" % (len(both), (both.ret_pct > 0).sum(), both.ret_pct.sum(), both.ret_pct.mean()))
print()
print("confirmed with lab.account:")
b0 = lab.account()
for name in ("c20_9y + c20_9t",):
    r = lab.account(members=V[name])
    print(name)
    lab.summary(r, show=True)
    lab.compare(r, b0)
