from h import *
R = 5; NB = ["noise_brk"]; C = []
part = os.environ.get("PART", "a")
_at = dk.at
def at2(day, when):
    s = _at(day, when); s["day"] = day; return s
dk.at = at2
def ck(m, f): return lambda s, t: s["sec"] >= m * 60 and f(dk.clock(s["day"], m), t)
BKS = {"L": ["Leader"], "PB": ["apex_edge"], "NB": NB, "OR": ["spot_orb45"], "ALL": None}
if part == "a":
    for m in (20, 25, 30, 35, 40, 45, 60):
        for th in (0.4, 0.45, 0.5, 0.55):
            C.append(("NB quiet start: range%d<%.2f of 5-day" % (m, th), NB, None, ck(m, lambda c, t, th=th: c["rngrel"] < th)))
if part == "b":
    for th in (0.35, 0.45, 0.55, 0.65): C.append(("NB range30 under %.2f%%" % th, NB, None, ck(30, lambda c, t, th=th: c["rng"] < th)))
    for bn in ("L", "PB", "OR", "ALL"):
        for th in (0.4, 0.5): C.append(("%s quiet start: range30<%.1f of 5-day" % (bn, th), BKS[bn], None, ck(30, lambda c, t, th=th: c["rngrel"] < th)))
    for sd in ("CE", "PE"):
        for th in (0.4, 0.5, 0.6): C.append(("NB %s quiet start range30<%.1f" % (sd, th), NB, sd, ck(30, lambda c, t, th=th: c["rngrel"] < th)))
    q = ck(30, lambda c, t: c["rngrel"] < 0.5)
    C.append(("NB quiet30 or PE", NB, None, lambda s, t: q(s, t) or t["rr"] == "PE"))
    C.append(("NB quiet30 or against m45", NB, None, lambda s, t: q(s, t) or al(s, t, "m45") < 0.15))
    C.append(("NB quiet30 and range so far<0.8", NB, None, lambda s, t: q(s, t) and s["rngrel"] < 0.8))
    C.append(("NB quiet30 and range so far<1.0", NB, None, lambda s, t: q(s, t) and s["rngrel"] < 1.0))
    C.append(("NB quiet30, until 13:00", NB, None, lambda s, t: q(s, t) and s["sec"] < 13500))
    C.append(("NB quiet30, until 12:00", NB, None, lambda s, t: q(s, t) and s["sec"] < 9900))
    C.append(("NB quiet30, not expiry day", NB, None, lambda s, t: q(s, t) and not s["exp"]))
_a, _b = (os.environ.get("SL", "0:999").split(":")); C = C[int(_a):int(_b)]
for n, b, sd, f in C: ev(n, mk(b, sd, f), R)
print("variants", len(C))
