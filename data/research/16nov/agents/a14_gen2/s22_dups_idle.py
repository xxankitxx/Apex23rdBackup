"""s22: two facts for the report. (1) Which charter books are trade-for-trade the same on the 13 sessions (same day,
entry second, contract, entry and exit price)? (2) How idle is the live account: minutes in a position per day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C

lab = C.lab
df = lab.trades()
d = df[df.family.isin(C.FAM)]
sig = {}
for b, g in d.groupby("book"):
    sig[b] = frozenset(zip(g.day, g.t_in.round().astype(int), g.key, g.entry.round(2), g.exit.round(2)))
books = sorted(sig)
seen, groups = set(), []
for b in books:
    if b in seen:
        continue
    same = [x for x in books if sig[x] == sig[b]]
    seen.update(same)
    if len(same) > 1:
        groups.append(same)
print("identical trade lists:")
for g in groups:
    print("  ", g, "trades", len(sig[g[0]]))
near = []
for i, a in enumerate(books):
    for b in books[i + 1:]:
        if sig[a] != sig[b] and len(sig[a]) >= 5:
            j = len(sig[a] & sig[b]) / max(len(sig[a] | sig[b]), 1)
            if j >= 0.6:
                near.append((a, b, round(j, 2), len(sig[a]), len(sig[b])))
print("nearly the same (share of trades in common >= 0.6):")
for x in sorted(near, key=lambda v: -v[2]):
    print("  ", x)
print("distinct trade lists among the", len(books), "charter books:", len({v for v in sig.values()}))
base = C.base()
occ = {x: base[x]["occupied_min"] for x in lab.DISCOVERY}
print("\nlive account, minutes in a position by day:", {k[5:]: v for k, v in occ.items()})
print("mean", round(sum(occ.values()) / len(occ), 1), "of about 360 tradable minutes; trades a day", round(103 / 13, 1))
