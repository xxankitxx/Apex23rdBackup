from ck import *
from s2_helpers import theta_rule, dte_rule, bands_rule
from s4_tod import b_tod, hour_rule, WIN
TH = BK.THR
L = ("ts_c20_9y",); K = ("noise_brk",); LK = L + K
jobs = [
 ("C1 BG + Breakout off 6 days out", both(BK.bg(), dte_rule(6, K))),
 ("C2 BG + Leader and Breakout off 6 days out", both(BK.bg(), dte_rule(6, LK))),
 ("C2t BG + Leader, Breakout off when theta > -0.020", both(BK.bg(), theta_rule(-0.020, LK))),
 ("C3 G + B line 15 before 11:00", both(G(), b_tod({"morning": 15.0}))),
 ("C1+C3", both(G(), b_tod({"morning": 15.0}), dte_rule(6, K))),
 ("C2+C3", both(G(), b_tod({"morning": 15.0}), dte_rule(6, LK))),
 ("C2t+C3", both(G(), b_tod({"morning": 15.0}), theta_rule(-0.020, LK))),
 ("C1 + B off on d34", both(G(), b_tod({}, bands=("d57",)), dte_rule(6, K))),
 ("C1 + Leader no entry after 14:00", both(BK.bg(), dte_rule(6, K), hour_rule(14, 16, L))),
 ("C3 + Leader no entry after 14:00", both(G(), b_tod({"morning": 15.0}), hour_rule(14, 16, L))),
 ("C1+C3 + Pullback no entry 11-12", both(G(), b_tod({"morning": 15.0}), dte_rule(6, K), hour_rule(11, 12, ("apex_edge",)))),
 ("C1 morning only (before 11)", both(BK.bg(), lambda d, tr, m, t, c, x: dte_rule(6, K)(d, tr, m, t, c, x) if BK.tod(tr) < 11 else None)),
 ("C1 after 11 only", both(BK.bg(), lambda d, tr, m, t, c, x: dte_rule(6, K)(d, tr, m, t, c, x) if BK.tod(tr) >= 11 else None)),
 ("Breakout off 5 and 6 days out", both(BK.bg(), dte_rule(5, K))),
 ("Breakout off on exactly 5 days out", both(BK.bg(), lambda d, tr, m, t, c, x: "C: 5 days" if m["book"] == "noise_brk" and DTE[d] == 5 else None)),
 ("Breakout off on exactly 4 days out", both(BK.bg(), lambda d, tr, m, t, c, x: "C: 4 days" if m["book"] == "noise_brk" and DTE[d] == 4 else None)),
 ("Breakout off on exactly 1 day out", both(BK.bg(), lambda d, tr, m, t, c, x: "C: 1 day" if m["book"] == "noise_brk" and DTE[d] == 1 else None)),
 ("Breakout off every day", both(BK.bg(), lambda d, tr, m, t, c, x: "C: brk" if m["book"] == "noise_brk" else None)),
 ("four + Breakout off 6 days out (no B, no G)", dte_rule(6, K)),
]
if __name__ == "__main__":
    b0, b1, r1 = base()
    rows = [row(*j, keep=True) for j in jobs]
    for r in rows: print(line(r))
    store("res_s5.json", rows)
    pct = lambda by: {x["day"]: x["day_pct"] for x in BK.K.evaluate(by)["day_by_day"]}
    p1 = pct(b1); p0 = pct(b0)
    for nm in ("C1 BG", "C2 BG", "C3 G"):
        r = next(x for x in rows if x["name"].startswith(nm)); p = pct(r["_by"])
        print("\n", r["name"], ": days whose result differs from plain B+G (day %: four / B+G / this)")
        for d in DAYS:
            if abs(p[d] - p1[d]) > 0.05: print("  ", d, band(d), "dte", DTE[d], p0[d], p1[d], p[d], "trades", len(b1[d]), "->", len(r["_by"][d]))
        bgk = {(x["day"], x["time"], x["book"]) for x in r1}
        print("   extra refusals:", [(x["day"][5:], x["time"], x["book"][:5], x["ret_pct"]) for x in r["_ref"] if (x["day"], x["time"], x["book"]) not in bgk])
