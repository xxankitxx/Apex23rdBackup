import sys, g2
c = sys.argv[1]; NW = lambda m: {"mins": m, "mode": "nowin"}
items = [("%s_g_%d_%d" % (c, a, b), {"mins": a}, {"mins": b}) for a in (0, 40, 60, 75) for b in (0, 20, 30, 40, 50)]
items += [("%s_40_nw30" % c, {"mins": 40}, NW(30)), ("%s_60_nw30" % c, {"mins": 60}, NW(30)), ("%s_60_nw40" % c, {"mins": 60}, NW(40))]
g2.batch("other_" + c, items, cname=c)
