from h import *
R = 6; C = []
BKS = {"L": ["Leader"], "PB": ["apex_edge"], "NB": ["noise_brk"], "OR": ["spot_orb45"], "ALL": None}
late = lambda s: s["h1"] != "early"
for bn in ("L", "PB", "NB", "ALL"):
    C.append((bn + " after 10:15 while the first hour's range is unbroken", BKS[bn], None, lambda s, t: s["h1"] == "none"))
    C.append((bn + " after both sides of the first hour broke", BKS[bn], None, lambda s, t: s["h1"] == "both"))
    C.append((bn + " against the only side broken", BKS[bn], None, lambda s, t: (s["h1"] == "up" and t["rr"] == "PE") or (s["h1"] == "dn" and t["rr"] == "CE")))
    C.append((bn + " with the only side broken", BKS[bn], None, lambda s, t: (s["h1"] == "up" and t["rr"] == "CE") or (s["h1"] == "dn" and t["rr"] == "PE")))
    C.append((bn + " inside the first hour's range now", BKS[bn], None, lambda s, t: late(s) and s["h1now"] == 0))
    C.append((bn + " against: price beyond the range on the other side", BKS[bn], None, lambda s, t: late(s) and dk.sgn(t["rr"]) * s["h1now"] == -1))
_a, _b = (os.environ.get("SL", "0:999").split(":")); C = C[int(_a):int(_b)]
for n, b, sd, f in C: ev(n, mk(b, sd, f), R)
print("variants", len(C))
