from h import *
R = 3; NB = ["noise_brk"]; C = []
part = os.environ.get("PART", "a")
def ck(m, f):
    """true when the trade comes after minute m and the day's snapshot at minute m satisfies f(c, t)."""
    return lambda s, t: s["sec"] >= m * 60 and f(dk.clock(s["day"], m), t)
_at = dk.at
def at2(day, when):
    s = _at(day, when); s["day"] = day; return s
dk.at = at2
eff = lambda c: abs(c["now"]) / c["rng"] if c["rng"] > 0 else 0
if part == "a":
    for m in (10, 15, 20, 30):
        for th in (0, 1, 2, 3): C.append(("NB cross%d<=%d" % (m, th), NB, None, ck(m, lambda c, t, th=th: c["cross"] <= th)))
    for m in (15, 30):
        for th in (0.3, 0.4, 0.5, 0.6): C.append(("NB rngrel%d<%.1f" % (m, th), NB, None, ck(m, lambda c, t, th=th: c["rngrel"] < th)))
    for th in (0.5, 0.65, 0.8, 0.9): C.append(("NB eff15>%.2f" % th, NB, None, ck(15, lambda c, t, th=th: eff(c) > th)))
if part == "b":
    for m in (45, 60):
        for th in (0.35, 0.5, 0.65):
            C.append(("ALL PE eff%d<%.2f" % (m, th), None, "PE", ck(m, lambda c, t, th=th: eff(c) < th)))
            C.append(("L PE eff%d<%.2f" % (m, th), ["Leader"], "PE", ck(m, lambda c, t, th=th: eff(c) < th)))
            C.append(("ALL any eff%d<%.2f" % (m, th), None, None, ck(m, lambda c, t, th=th: eff(c) < th)))
    for th in (0.65, 0.8, 0.9):
        C.append(("ALL CE eff15>%.2f" % th, None, "CE", ck(15, lambda c, t, th=th: eff(c) > th)))
    for th in (0.15, 0.3, 0.5):
        C.append(("ALL CE m15>%.2f" % th, None, "CE", ck(15, lambda c, t, th=th: c["now"] > th)))
        C.append(("ALL with m15>%.2f" % th, None, None, ck(15, lambda c, t, th=th: dk.sgn(t["rr"]) * c["now"] > th)))
    for th in (1, 2, 3): C.append(("PB PE cross90>%d" % th, ["apex_edge"], "PE", ck(90, lambda c, t, th=th: c["cross"] > th)))
    for th in (1, 2): C.append(("OR PE cross45>%d" % th, ["spot_orb45"], "PE", ck(45, lambda c, t, th=th: c["cross"] > th)))
_a, _b = (os.environ.get("SL", "0:999").split(":")); C = C[int(_a):int(_b)]
for n, b, sd, f in C: ev(n, mk(b, sd, f), R)
