import json, sys
from a07 import *
rows = sum((json.load(open(os.path.join(HERE, f"s2_{w}.json"))) for w in "abc"), [])
print(len(rows))
groups = []
for x in rows:
    if x["group"] not in groups: groups.append(x["group"])
for g in groups:
    rs = [x for x in rows if x["group"] == g]
    print(f"\n== {g} ({len(rs)})")
    if len(rs) <= 50:
        for x in rs: print(show(x))
    else:
        for x in sorted(rs, key=lambda x: -x["all36"])[:12]: print(show(x))
        print(" ...worst:")
        for x in sorted(rs, key=lambda x: -x["all36"])[-4:]: print(show(x))
    # unseen: choose on one half, read the other
    b1 = max(rs, key=lambda x: x["first18"]); b2 = max(rs, key=lambda x: x["last18"])
    r1 = sorted(rs, key=lambda x: -x["last18"]).index(b1) + 1; r2 = sorted(rs, key=lambda x: -x["first18"]).index(b2) + 1
    print(f" chosen on first 18: {b1['name']} -> last18 {cr(b1['last18'])} (rank {r1} of {len(rs)})")
    print(f" chosen on last 18 : {b2['name']} -> first18 {cr(b2['first18'])} (rank {r2} of {len(rs)})")
