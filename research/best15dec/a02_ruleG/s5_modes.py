import g2
items = []
for mode in ("nowin", "any"):
    for mins in (20, 30, 40, 50):
        for fk, fv in (("any", None), ("B", ["noise_brk"]), ("L", ["Leader"])):
            for ss in (False, True):
                items.append(("p2_m%d_%s_all_ss%d_%s" % (mins, fk, ss, mode), {"mins": 60}, {"mins": mins, "fams": fv, "same_side": ss, "mode": mode}))
g2.batch("part2_modes", items)
