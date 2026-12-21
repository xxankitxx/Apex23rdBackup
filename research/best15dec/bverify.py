"""15 Dec: the lead's own rebuild of the agents' leading rules (own code for each rule; only the account simulator is shared). Writes verify.json and own/<name>.json."""
import datetime as dt, json, os, sys
import numpy as np
import bkit as BK
K, fam, loss, tod = BK.K, BK.fam, BK.loss, BK.tod
HERE = os.path.dirname(os.path.abspath(__file__)); FL = {}
D = lambda s: dt.date.fromisoformat(s)
def days_out(day): return min((D(e) - D(day)).days for e in list(BK.EXPIRY) + ["2026-12-15"] if D(e) >= D(day))
def fmid(day):
    if day not in FL: FL[day] = BK.R.fl(day)
    return FL[day]
def idx_vs_open(day, trig):
    f = fmid(day); a = np.asarray(f["fmid"], float); i = int(min(max(float(trig) - f["t_open"], 0), len(a) - 1))
    ok = np.isfinite(a[:i + 1]); return float(a[:i + 1][ok][-1] - a[ok.argmax()]) if ok.any() else 0.0

def G(lead=60, all_=30, between=False):
    def rule(day, trig, m, t, closed, ctx):
        if closed and loss(closed[-1]):
            f1 = fam(closed[-1]["src"]); hit = False
            for x in reversed(closed[:-1]):
                if not loss(x): break
                if fam(x["src"]) == f1: hit = True; break
                if not between: break
            if hit and trig < float(closed[-1]["t_out"]) + 60 * all_: return "all rest"
        if fam(m["book"]) == "Leader":
            for x in closed:
                if loss(x) and fam(x["src"]) == "Leader" and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * lead: return "Leader rests"
    return rule
def B(line=BK.THR, early=None):
    def rule(day, trig, m, t, closed, ctx):
        f = ctx["feat"]
        if m["book"] == ctx["lead"] and f and np.isfinite(f["iv"]) and f["iv"] < (early if early and tod(trig) < 11 else line): return "B"
    return rule
def L45(mins=45):
    def rule(day, trig, m, t, closed, ctx):
        if fam(m["book"]) == "Leader" and any(loss(x) and x["rr"] == t["rr"] and float(x["t_out"]) <= trig < float(x["t_out"]) + 60 * mins for x in closed): return "Leader rests after any loss"
    return rule
def ORopen(day, trig, m, t, closed, ctx):
    if m["book"] == "spot_orb45":
        d = idx_vs_open(day, trig)
        if (d < 0 and t["rr"] == "CE") or (d > 0 and t["rr"] == "PE"): return "Opening range against the open"
def BRK13(day, trig, m, t, closed, ctx):
    if m["book"] == "noise_brk" and tod(trig) < 13: return "Breakout before 13:00"
def CAP5(day, trig, m, t, closed, ctx):
    if sum(loss(x) for x in closed) >= 5: return "5 losers today"
def C1(day, trig, m, t, closed, ctx):
    if m["book"] == "noise_brk" and days_out(day) == 6: return "Breakout 6 days out"
both = BK.both; BG = both(G(), B())
RULES = {"BG": BG, "G_loss_between": both(G(between=True), B()), "G40_loss_between": both(G(lead=40, between=True), B()),
         "L45": both(BG, L45()), "L30": both(BG, L45(30)), "ORopen": both(BG, ORopen), "BRK13": both(BG, BRK13), "CAP5": both(BG, CAP5),
         "L45_ORopen": both(BG, L45(), ORopen), "L45_ORopen_BRK13": both(BG, L45(), ORopen, BRK13),
         "C3": both(G(), B(early=15.0)), "C1": both(BG, C1), "C1_C3": both(G(), B(early=15.0), C1),
         "L45_C3": both(G(), B(early=15.0), L45()), "L45_ORopen_C3": both(G(), B(early=15.0), L45(), ORopen)}
if __name__ != "__main__": RULES = {}
out = {}; base_by, _ = (BK.run(BK.CONDUCTORS["four"]) if __name__ == "__main__" else (None, None)); bg_by = None
for cn in ("four", "cxe", "ts_fade"):
    for nm, rule in RULES.items():
        by, ref = BK.run(BK.CONDUCTORS[cn], rule); o, sc = BK.summary(by, ref, base_by)
        if cn == "four":
            if nm == "BG": bg_by = by
            o["vs_bg"] = BK.summary(by, ref, bg_by)[0]["days"]; BK.save(os.path.join(HERE, "own"), nm, by, "lead's own rebuild: " + nm, ref)
        out[cn + "|" + nm] = o; a = o["all36"]
        print(f"{cn:8s}{nm:18s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:9.2f}cr live {o['live10']['end_rs']:>9,d} ({o['live10']['lost']}/{o['live10']['trades']}) f18 {o['first18']['end_rs']/1e5:6.1f}L l18 {o['last18']['end_rs']/1e7:6.2f}cr nobig {o['no_big_days']['end_rs']/1e7:6.2f}cr costs {o['real_costs']['end_rs']/1e7:4.2f}cr livecosts {o['real_costs_live10']['end_rs']:,} fall {a['deepest_fall_pct']:.0f} ref {o['refused']} days {o['days']} vsBG {o.get('vs_bg')}", flush=True)
if __name__ == "__main__": json.dump(out, open(os.path.join(HERE, "verify.json"), "w"), indent=1)
