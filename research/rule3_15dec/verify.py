"""15 Dec: my own rebuilds of the agents' leading rules (separate code from theirs). Writes own/<name>.json and verify_own.json."""
import json, os, time
import numpy as np
import r3kit as R
K = R.K; fam = R.fam; HERE = os.path.dirname(os.path.abspath(__file__)); OWN = os.path.join(HERE, "own")
loss = lambda x: (x.get("pnl_rs") or 0) <= 0
tod = lambda t: (float(t) + 19800) % 86400 / 3600.0


def fut(day, t):
    D = R.fl(day); a = D["fmid"]; i = int(min(max(round(float(t) - D["t_open"]), 0), len(a) - 1))
    while i > 0 and not np.isfinite(a[i]):
        i -= 1
    return float(a[i])


def rest(mins=60, who=None, lift=None, only=None, until=None):
    """rule 3 on the side that lost. who: families it applies to; lift(day, trig, t, x) -> True ends the rest early;
    only(day, x, ctx) -> the loss counts; until: hour after which the rule is off."""
    if isinstance(mins, (int, float)):
        mins = {None: mins}
    def rule(day, trig, m, t, closed, ctx):
        f = fam(m["book"]); mm = mins.get(f, mins.get(None))
        if mm is None or (who and f not in who) or (until and tod(trig) >= until):
            return None
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * mm:
                break
            if loss(x) and fam(x["src"]) == f and x["rr"] == t["rr"]:
                if only and not only(day, x, ctx):
                    continue
                if lift and lift(day, trig, t, x):
                    continue
                return "rest"
        return None
    return rule


def fav(pts):
    return lambda day, trig, t, x: (fut(day, trig) - fut(day, x["t_out"])) * (1 if t["rr"] == "CE" else -1) >= pts


def gave_back(day, x, ctx):
    src = ctx["info"].get((x["src"], x["t_in"]))
    b = R.bidpath(day, src) if src else None
    if b is None:
        return True
    n = int(round(float(x["t_out"]) - float(x["t_in"])))
    return float(b[:max(n, 1)].max()) >= float(x["entry"]) * 1.01


def fam2(mins=30):
    def rule(day, trig, m, t, closed, ctx):
        if len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) and fam(closed[-1]["src"]) == fam(closed[-2]["src"]) and trig < float(closed[-1]["t_out"]) + 60.0 * mins:
            return "family lost twice in a row"
        return None
    return rule


def both(*rules):
    def rule(day, trig, m, t, closed, ctx):
        for r in rules:
            msg = r(day, trig, m, t, closed, ctx)
            if msg:
                return msg
        return None
    return rule


def after_any(who, mins=60):
    def rule(day, trig, m, t, closed, ctx):
        if fam(m["book"]) not in who:
            return None
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * mins:
                break
            if loss(x) and x["rr"] == t["rr"]:
                return "rest after any book's loss"
        return None
    return rule


RULES = [
    ("four", "Today's four, no rule", None, None),
    ("r3", "Rule 3 as tested: family rests 60 min on the side that lost", rest(60), "148.84 cr, 101/239"),
    ("leader60", "Only the Leader rests 60 min", rest(60, who=("Leader",)), "114.10 cr, 106/249"),
    ("leader60_brk15", "Leader rests 60 min, Breakout 15 min", rest({"Leader": 60, "noise_brk": 15}), "189.45 cr, 103/244"),
    ("r3_fav30", "Rule 3, rest lifted once the future has moved 30 points the trade's way since the loss", rest(60, lift=fav(30)), "262.32 cr, 101/243"),
    ("r3_fav20", "Same at 20 points", rest(60, lift=fav(20)), "206.70 cr, 105/249"),
    ("r3_giveback", "Rule 3 only after a loss that was 1 % in profit first", rest(60, only=gave_back), "184.2 cr, 101/243"),
    ("r3_before13", "Rule 3 only before 13:00", rest(60, until=13.0), "232.7 cr, 102/242"),
    ("fam2_30", "One family loses twice in a row: every book rests 30 min", fam2(30), "223.86 cr, 105/249"),
    ("leader60_fam2_30", "Leader rests 60 min + the twice-in-a-row rest", both(rest(60, who=("Leader",)), fam2(30)), "275.91 cr, 102/246"),
    ("lead_brk_after_any", "Leader and Breakout rest 60 min after any book's loss on that side", after_any(("Leader", "noise_brk")), "319.3 cr, 93/228"),
    ("r3_45", "Rule 3 at 45 min", rest(45), "73.9 cr"), ("r3_75", "Rule 3 at 75 min", rest(75), "131.87 cr, 97/235"), ("r3_90", "Rule 3 at 90 min", rest(90), "35.1 cr"),
]
base_by, _ = R.run(None); out = {}
key = lambda x: (x["src"], round(float(x["t_in"])))
for name, how, rule, claim in RULES:
    by, ref = R.run(rule); sc = R.save(OWN, name, by, how, ref)
    better = worse = same = 0
    for d in K.DAYS:
        if {key(x) for x in by[d]} == {key(x) for x in base_by[d]}:
            same += 1
        else:
            a = next(r for r in sc["day_by_day"] if r["day"] == d)["day_pct"]; b = next(r for r in out["four"]["_dbd"] if r["day"] == d)["day_pct"] if "four" in out else a
            better += a > b; worse += a < b
    out[name] = {"how": how, "agent_said": claim, "all36": sc["all36"], "live10": sc["live10"], "first18": sc["first18"], "last18": sc["last18"], "no_big_days": sc["no_big_days"],
                 "real_costs": sc["real_costs"], "real_costs_live10": sc["real_costs_live10"], "refused_losers": sum(r["ret_pct"] <= 0 for r in ref), "refused_winners": sum(r["ret_pct"] > 0 for r in ref),
                 "refused_big_winners": sum(r["ret_pct"] >= 20 for r in ref), "days_changed_better": int(better), "days_changed_worse": int(worse), "days_same_trades": same, "_dbd": sc["day_by_day"]}
    a = sc["all36"]; print(f"{name:20s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:8.2f}cr live {sc['live10']['end_rs']:>9,d} f18 {sc['first18']['end_rs']/1e5:6.1f}L l18 {sc['last18']['end_rs']/1e7:5.2f}cr nobig {sc['no_big_days']['end_rs']/1e7:5.2f}cr costs {sc['real_costs']['end_rs']/1e7:4.2f}cr fall {a['deepest_fall_pct']:.1f} | refused L{out[name]['refused_losers']} W{out[name]['refused_winners']} big{out[name]['refused_big_winners']} | days +{better} -{worse} ={same} | agent: {claim}")
for v in out.values():
    v.pop("_dbd")
json.dump(out, open(os.path.join(HERE, "verify_own.json"), "w"), indent=1)
