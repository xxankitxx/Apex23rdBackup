import g2, collections
r, by, ref = g2.row("bg", {"mins": 60}, {"mins": 30}, keep=True)
for x in ref: print(x)
r, by, ref = g2.row("b+p2 only", None, {"mins": 30}, keep=True); g2.show(r)
print(collections.Counter(x["rule"][:3] for x in ref))
r, by, ref = g2.row("b only", None, None, keep=True); g2.show(r)
items = []
for u in (13.0, 14.0):
    for mins in (40, 60, 75):
        for lift in (None, 30):
            for gb in (False, True):
                items.append(("p1_m%d_l%s_gb%d_u%d" % (mins, lift or 0, gb, u), {"mins": mins, "lift": lift, "giveback": gb, "until": u}, {"mins": 30}))
g2.batch("part1_until", items)
