import sys, g2
FAMS = {"any": None, "L": ["Leader"], "LB": ["Leader", "noise_brk"], "B": ["noise_brk"], "P": ["Pullback"], "O": ["Opening range"], "notL": ["noise_brk", "Pullback", "Opening range"]}
mins = int(sys.argv[1]); modes = sys.argv[2].split(",")
items = []
for fk, fv in FAMS.items():
    for who in ("all", "family"):
        for ss in (False, True):
            for mode in modes:
                items.append(("p2_m%d_%s_%s_ss%d_%s" % (mins, fk, who, ss, mode), {"mins": 60}, {"mins": mins, "fams": fv, "who": who, "same_side": ss, "mode": mode}))
g2.batch("part2_m%d_%s" % (mins, "_".join(modes)), items)
