"""Add-on rules tried ON TOP of filter B + rule G (today's four). Each returns a reason starting 'A:' so its own refusals can be counted.
   py -3.13 addons.py <batch> <of>     runs slice batch/of of the variant list, writes sweep_<batch>.json"""
import json, sys
from a3c import *
FAMS = ["Leader", "OpenRange", "Pullback", "Breakout"]
F = lambda b: NAME[b]

def rest(who, after, mins, side="same", only_against=False, until=None, before=None):
    """book `who` ('any' = every book) takes no trade for `mins` minutes after a losing trade of `after` ('any' = any book; 'own' = the same book)
    side: 'same' the side that lost, 'any' either side, 'other' the opposite side. only_against: only losses taken against the day's direction
    (call lost with the index under the open at the exit, put lost with it over)."""
    def rule(day, trig, m, t, closed, ctx):
        b = F(m["book"])
        if who != "any" and b != who: return None
        if before is not None and tod(trig) >= before: return None
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * mins: break
            if not loss(x): continue
            xb = F(x["src"])
            if after == "own" and xb != b: continue
            if after not in ("any", "own") and xb != after: continue
            if side == "same" and x["rr"] != t["rr"]: continue
            if side == "other" and x["rr"] == t["rr"]: continue
            if only_against and with_open(day, x["t_out"], x["rr"]): continue
            return "A: %s rests %d after %s loss (%s side%s)" % (who, mins, after, side, ", against the day" if only_against else "")
        return None
    return rule

def or_with_open(who="OpenRange"):
    def rule(day, trig, m, t, closed, ctx):
        if (who == "any" or F(m["book"]) == who) and not with_open(day, trig, t["rr"]):
            return "A: %s against the open" % who
    return rule

def hours(who, lo, hi):
    def rule(day, trig, m, t, closed, ctx):
        if (who == "any" or F(m["book"]) == who) and lo <= tod(trig) < hi:
            return "A: %s not %g-%g" % (who, lo, hi)
    return rule

def side_off(who, side):
    def rule(day, trig, m, t, closed, ctx):
        if F(m["book"]) == who and t["rr"] == side: return "A: %s no %s" % (who, side)
    return rule

def cap(n, who="any"):
    def rule(day, trig, m, t, closed, ctx):
        if (who == "any" or F(m["book"]) == who) and sum(loss(x) for x in closed) >= n: return "A: %d losers today, %s stops" % (n, who)
    return rule

def first_loss_gate(who):
    """`who` waits until some OTHER book has closed a winning trade on that side today (cluster: Breakout with no loser of its own yet loses half)."""
    def rule(day, trig, m, t, closed, ctx):
        if F(m["book"]) == who and not any((not loss(x)) and x["rr"] == t["rr"] for x in closed): return "A: %s waits for a winner on that side" % who
    return rule

def far_dte(who, lo=5):
    def rule(day, trig, m, t, closed, ctx):
        f = ctx["feat"]
        if (who == "any" or F(m["book"]) == who) and f and f.get("dte") is not None and f["dte"] >= lo: return "A: %s not %d+ days from expiry" % (who, lo)
    return rule

V = {}
MINS = (10, 15, 20, 30, 45, 60)
# the brief's candidates, with neighbours
for n in MINS:
    V[f"brk_own_{n}"] = rest("Breakout", "Breakout", n)
    V[f"brk_own_{n}_anyside"] = rest("Breakout", "Breakout", n, "any")
    V[f"brk_after_pull_{n}"] = rest("Breakout", "Pullback", n)
    V[f"brk_after_pull_{n}_anyside"] = rest("Breakout", "Pullback", n, "any")
    V[f"lead_after_any_{n}"] = rest("Leader", "any", n)
    V[f"pull_own_{n}"] = rest("Pullback", "Pullback", n)
    V[f"or_own_{n}"] = rest("OpenRange", "OpenRange", n)
    V[f"pull_after_any_{n}"] = rest("Pullback", "any", n)
    V[f"or_after_any_{n}"] = rest("OpenRange", "any", n)
    V[f"brk_after_any_{n}"] = rest("Breakout", "any", n)
for n in (30, 60, 90, 120, 180, 400):
    V[f"against_all_{n}"] = rest("any", "any", n, "same", only_against=True)
    V[f"against_lead_{n}"] = rest("Leader", "any", n, "same", only_against=True)
    V[f"against_own_{n}"] = rest("any", "own", n, "same", only_against=True)
    V[f"against_nonlead_{n}"] = both_nl = BK.both(*[rest(w, "any", n, "same", only_against=True) for w in FAMS[1:]])
# the full grid: who rests after whose loss (not already above)
for who in FAMS:
    for aft in FAMS:
        for sd in ("same", "other"):
            for n in (15, 30, 60):
                if who == "Leader" and aft == "Leader" and sd == "same": continue      # that is rule G itself
                V.setdefault(f"grid_{who}_after_{aft}_{sd}_{n}", rest(who, aft, n, sd))
# from the cluster table (found by looking at these same 36 days: hindsight)
V["cl_or_with_open"] = or_with_open("OpenRange")
V["cl_pull_with_open"] = or_with_open("Pullback")
V["cl_lead_with_open"] = or_with_open("Leader")
V["cl_all_with_open"] = or_with_open("any")
V["cl_or_no_puts"] = side_off("OpenRange", "PE")
V["cl_brk_no_puts"] = side_off("Breakout", "PE")
V["cl_pull_no_puts"] = side_off("Pullback", "PE")
V["cl_pull_not_11"] = hours("Pullback", 11, 12)
V["cl_all_not_11"] = hours("any", 11, 12)
V["cl_lead_not_11"] = hours("Leader", 11, 12)
V["cl_lead_not_10_12"] = hours("Leader", 10, 12)
V["cl_lead_not_14"] = hours("Leader", 14, 24)
V["cl_all_not_14"] = hours("any", 14, 24)
V["cl_or_not_13on"] = hours("OpenRange", 13, 24)
V["cl_or_not_11on"] = hours("OpenRange", 11, 24)
V["cl_brk_not_before_13"] = hours("Breakout", 0, 13)
V["cl_brk_not_10_13"] = hours("Breakout", 10, 13)
V["cl_brk_not_12"] = hours("Breakout", 12, 13)
V["cl_brk_off"] = hours("Breakout", 0, 24)
for n in (3, 4, 5, 6): V[f"cl_cap_{n}"] = cap(n)
V["cl_brk_waits_winner"] = first_loss_gate("Breakout")
V["cl_far_dte5_brk"] = far_dte("Breakout", 5)
V["cl_far_dte5_pull"] = far_dte("Pullback", 5)
V["cl_far_dte5_lead"] = far_dte("Leader", 5)
V["cl_far_dte5_all"] = far_dte("any", 5)

def stack(*names): return BK.both(*[V[n] for n in names])
def run_one(rule, spec=FOUR, bg=None):
    return BK.run(spec, BK.both(bg or BK.bg(), rule))
def score(by, ref, base_by):
    o, sc = BK.summary(by, ref, base_by); s = bucket(o)
    a = [r for r in ref if r["rule"].startswith("A:")]
    s["addon_refused"] = [sum(r["ret_pct"] <= 0 for r in a), sum(0 < r["ret_pct"] < 20 for r in a), sum(r["ret_pct"] >= 20 for r in a)]
    s["addon_refused_list"] = [(r["day"], r["time"], NAME[r["book"]], r["side"], r["ret_pct"]) for r in a]
    return s, sc

if __name__ == "__main__":
    import time, glob
    t0 = time.time(); P = os.path.join(HERE, "sweep.json")
    out = json.load(open(P)) if os.path.exists(P) else {}
    for f in glob.glob(os.path.join(HERE, "sweep_[0-9].json")): out.update(json.load(open(f)))
    base_by, _ = BK.run(FOUR)
    for nm in sorted(V):
        if nm in out: continue
        if time.time() - t0 > 30: break
        by, ref = run_one(V[nm]); s, _ = score(by, ref, base_by); out[nm] = s
        print(line(nm, s, "addon refused " + str(s["addon_refused"])), flush=True)
    json.dump(out, open(P, "w"), indent=1)
    print("done", len(out), "of", len(V))
