import dk, json, numpy as np
from dk import AK
A = AK.alpha(); led = A["sc"]["ledger"]
rows = []
for r in led:
    d = r["day"]; s = dk.at(d, r["t_in"] - 1); sg = dk.sgn(r["side"]); x = {"day": d, "book": r["book"], "side": r["side"], "ret": r["ret_pct"], "lg": float(np.log1p(r["ret_pct"] / 100)), "sec": s["sec"]}
    for m in (15, 30, 45, 60, 90):
        if s["sec"] >= m * 60:
            c = dk.clock(d, m); x["c%d" % m] = c["cross"]; x["rr%d" % m] = c["rngrel"]; x["mv%d" % m] = c["now"]; x["amv%d" % m] = sg * c["now"]; x["pos%d" % m] = c["pos"] if sg > 0 else 1 - c["pos"]
            x["eff%d" % m] = abs(c["now"]) / c["rng"] if c["rng"] > 0 else 0
    y = dk.yres(d)
    if y: x["ypct"] = y[0]; x["ylost"] = y[1]; x["ytr"] = y[2]
    x["ydir"] = s["ydir"]; x["aydir"] = sg * s["ydir"] if s["ydir"] == s["ydir"] else None; x["gap"] = s["gap"]; x["dow"] = s["dow"]; x["dte"] = s["dte"]; x["exp"] = s["exp"]
    x["yrng"] = s["yrng"]; x["rng5"] = s["rng5"]; x["h1"] = s["h1"]; x["ah1"] = sg * s["h1now"]
    rows.append(x)
json.dump(rows, open("alpha_trades_clock.json", "w"), default=str)
conds = {}
def add(n, f): conds[n] = f
g = lambda r, k: r.get(k)
for m in (15, 30, 45, 60, 90):
    for th in (0, 1, 2, 3, 5, 8):
        add("c%d<=%d" % (m, th), lambda r, m=m, th=th: g(r, "c%d" % m) is not None and r["c%d" % m] <= th); add("c%d>%d" % (m, th), lambda r, m=m, th=th: g(r, "c%d" % m) is not None and r["c%d" % m] > th)
    for th in (0.3, 0.4, 0.5, 0.6, 0.8):
        add("rr%d<%.1f" % (m, th), lambda r, m=m, th=th: g(r, "rr%d" % m) is not None and r["rr%d" % m] < th); add("rr%d>%.1f" % (m, th), lambda r, m=m, th=th: g(r, "rr%d" % m) is not None and r["rr%d" % m] > th)
    for th in (0.2, 0.35, 0.5, 0.65, 0.8):
        add("eff%d<%.2f" % (m, th), lambda r, m=m, th=th: g(r, "eff%d" % m) is not None and r["eff%d" % m] < th); add("eff%d>%.2f" % (m, th), lambda r, m=m, th=th: g(r, "eff%d" % m) is not None and r["eff%d" % m] > th)
    for th in (-0.3, -0.15, 0, 0.15, 0.3):
        add("amv%d<%.2f" % (m, th), lambda r, m=m, th=th: g(r, "amv%d" % m) is not None and r["amv%d" % m] < th); add("amv%d>%.2f" % (m, th), lambda r, m=m, th=th: g(r, "amv%d" % m) is not None and r["amv%d" % m] > th)
    for th in (0.25, 0.5, 0.75):
        add("pos%d<%.2f" % (m, th), lambda r, m=m, th=th: g(r, "pos%d" % m) is not None and r["pos%d" % m] < th); add("pos%d>%.2f" % (m, th), lambda r, m=m, th=th: g(r, "pos%d" % m) is not None and r["pos%d" % m] > th)
for th in (-10, 0, 10, 30, 50, 100):
    add("ypct<%d" % th, lambda r, th=th: g(r, "ypct") is not None and r["ypct"] < th); add("ypct>%d" % th, lambda r, th=th: g(r, "ypct") is not None and r["ypct"] > th)
for th in (0, 1, 2, 3): add("ylost>%d" % th, lambda r, th=th: g(r, "ylost") is not None and r["ylost"] > th); add("ylost<=%d" % th, lambda r, th=th: g(r, "ylost") is not None and r["ylost"] <= th)
for th in (-0.5, -0.2, 0, 0.2, 0.5):
    add("aydir<%.1f" % th, lambda r, th=th: g(r, "aydir") is not None and r["aydir"] < th); add("aydir>%.1f" % th, lambda r, th=th: g(r, "aydir") is not None and r["aydir"] > th)
    add("ydir<%.1f" % th, lambda r, th=th: r["ydir"] == r["ydir"] and r["ydir"] < th); add("ydir>%.1f" % th, lambda r, th=th: r["ydir"] == r["ydir"] and r["ydir"] > th)
for th in (0.9, 1.1, 1.3, 1.6): add("yrng<%.1f" % th, lambda r, th=th: r["yrng"] == r["yrng"] and r["yrng"] < th); add("yrng>%.1f" % th, lambda r, th=th: r["yrng"] == r["yrng"] and r["yrng"] > th)
for v in range(5): add("dow=%d" % v, lambda r, v=v: r["dow"] == v)
for v in range(7): add("dte=%d" % v, lambda r, v=v: r["dte"] == v)
for v in (2, 3, 4): add("dte>=%d" % v, lambda r, v=v: r["dte"] >= v)
out = []
for b in ["ts_c20_9y", "apex_edge", "noise_brk", "spot_orb45", "ALL"]:
    for sd in ("CE", "PE", "any"):
        base = [r for r in rows if (b == "ALL" or r["book"] == b) and (sd == "any" or r["side"] == sd)]
        for cn, cf in conds.items():
            x = [r for r in base if cf(r)]
            if len(x) < 4: continue
            L = sum(r["ret"] <= 0 for r in x); B = sum(r["ret"] >= 20 for r in x); sl = sum(r["lg"] for r in x); nd = len({r["day"] for r in x})
            out.append((sl, nd, "%-40s n%3d L%3d big%2d days%2d sumlog %+.2f" % ("%s %s %s" % (b, sd, cn), len(x), L, B, nd, sl)))
out.sort()
print("--- days>=8, most negative")
k = 0
for sl, nd, s in out:
    if nd >= 8: print(s); k += 1
    if k >= 60: break
print(len(out))
