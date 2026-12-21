from h import *
R = 4; C = []
part = os.environ.get("PART", "a")
_at = dk.at
def at2(day, when):
    s = _at(day, when); s["day"] = day; y = dk.yres(day); s["ypct"] = y[0] if y else float("nan"); s["ylost"] = y[1] if y else -1; s["ytr"] = y[2] if y else -1; return s
dk.at = at2
BK = {"L": ["Leader"], "PB": ["apex_edge"], "NB": ["noise_brk"], "OR": ["spot_orb45"], "ALL": None}
if part == "a":      # yesterday's account result
    for bn in ("L", "PB", "NB", "ALL"):
        C.append((bn + " after a losing day", BK[bn], None, lambda s, t: s["ypct"] < 0))
        C.append((bn + " after a day over +50%", BK[bn], None, lambda s, t: s["ypct"] > 50))
        C.append((bn + " after a day over +100%", BK[bn], None, lambda s, t: s["ypct"] > 100))
        C.append((bn + " after 3+ losers yesterday", BK[bn], None, lambda s, t: s["ylost"] >= 3))
        C.append((bn + " before 10:15 after a losing day", BK[bn], None, lambda s, t: s["ypct"] < 0 and s["sec"] < 3600))
        C.append((bn + " before 10:15 after a +50% day", BK[bn], None, lambda s, t: s["ypct"] > 50 and s["sec"] < 3600))
if part == "b":      # yesterday's direction
    for bn in ("L", "PB", "NB", "OR", "ALL"):
        for th in (0.0, 0.3, 0.5):
            C.append((bn + " with yesterday's direction >%.1f" % th, BK[bn], None, lambda s, t, th=th: al(s, t, "ydir") > th))
            C.append((bn + " against yesterday's direction >%.1f" % th, BK[bn], None, lambda s, t, th=th: al(s, t, "ydir") < -th))
    for bn in ("L", "PB", "NB", "ALL"):
        C.append((bn + " after a wide day (yrng>1.3)", BK[bn], None, lambda s, t: s["yrng"] > 1.3))
        C.append((bn + " after a narrow day (yrng<0.9)", BK[bn], None, lambda s, t: s["yrng"] < 0.9))
if part == "c":      # calendar crossed with book and side
    for bn in ("PB", "NB", "OR"):
        for sd in ("CE", "PE", None):
            for dw in range(5): C.append(("%s %s dow=%d" % (bn, sd or "any", dw), BK[bn], sd, lambda s, t, dw=dw: s["dow"] == dw))
if part == "d":
    for bn in ("PB", "NB", "OR", "L"):
        for sd in ("CE", "PE", None):
            for name, f in (("expiry", lambda s, t: s["dte"] == 0), ("dte1", lambda s, t: s["dte"] == 1), ("dte>=3", lambda s, t: s["dte"] >= 3), ("dte>=5", lambda s, t: s["dte"] >= 5)):
                if bn == "L" and sd is None: continue
                C.append(("%s %s %s" % (bn, sd or "any", name), BK[bn], sd, f))
_a, _b = (os.environ.get("SL", "0:999").split(":")); C = C[int(_a):int(_b)]
for n, b, sd, f in C: ev(n, mk(b, sd, f), R, quiet=True)
print("variants", len(C))
