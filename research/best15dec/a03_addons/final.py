"""Saves the rule cards and summary.json; prints which days and which refused trades carry each add-on's gain over plain B + G."""
import json
import addons as A, check as CK
from a3c import *
S = CK.S
CARDS = [("a1_leader_rests_45_after_any_loss", ("L45",), "B + G + the Leader takes no trade for 45 minutes on a side where ANY book has just lost"),
         ("a2_openrange_only_with_the_open", ("ORopen",), "B + G + Opening range trades only when the index is on its side of the day's open (call above, put below). Found in the cluster table of these same days"),
         ("a3_breakout_only_from_13h", ("BRK13",), "B + G + Breakout takes no trade before 13:00. Found in the cluster table of these same days"),
         ("a4_stop_after_5_losers", ("CAP5",), "B + G + no new trade once the account has 5 losing trades that day. Found in the cluster table"),
         ("s1_leader45_plus_openrange", ("L45", "ORopen"), "B + G + Leader rests 45 min after any book's loss on that side + Opening range only with the open"),
         ("s2_leader45_openrange_breakout13", ("L45", "ORopen", "BRK13"), "B + G + Leader rests 45 min after any loss on that side + Opening range only with the open + Breakout only from 13:00")]
base_by, _ = BK.run(A.FOUR); bg_by, bg_ref = BK.run(A.FOUR, BK.bg()); bg_s, bg_sc = A.score(bg_by, bg_ref, base_by)
q = {r["day"]: r["day_pct"] for r in bg_sc["day_by_day"]}; out = {"B+G": bg_s}
print(line("B + G", bg_s))
for name, parts, how in CARDS:
    by, ref = A.run_one(BK.both(*[S[p] for p in parts])); s, sc = A.score(by, ref, base_by)
    BK.save(HERE, name, by, how, ref)
    p = {r["day"]: r["day_pct"] for r in sc["day_by_day"]}
    fac = sorted(((1 + p[d] / 100) / (1 + q[d] / 100), d) for d in K.DAYS if abs(p[d] - q[d]) > 1e-6)
    s["vs_BG_days"] = [sum(f > 1 for f, _ in fac), sum(f < 1 for f, _ in fac)]
    s["vs_BG_day_factors"] = [(d, round(f, 3)) for f, d in fac]
    tot = s["end"] / bg_s["end"]; top2 = fac[-1][0] * (fac[-2][0] if len(fac) > 1 else 1)
    s["gain_x"] = round(tot, 2); s["gain_x_without_best_2_days"] = round(tot / top2, 2)
    out[name] = s
    print(line(name, s, "ref " + str(s["addon_refused"])))
    print("   vs B+G: days better/worse", s["vs_BG_days"], "money x", s["gain_x"], "without its 2 best days x", s["gain_x_without_best_2_days"])
    print("   day factors", s["vs_BG_day_factors"])
    print("   refused by the add-on:", s["addon_refused_list"])
sw = json.load(open(os.path.join(HERE, "sweep.json"))); ck = json.load(open(os.path.join(HERE, "checks.json")))
json.dump({"note": "every run is today's four + filter B + rule G + the named add-on unless the name starts o_ (another conductor) ; p_ = placebo. addon_refused = [losers, small winners, wins 20 %+] turned away by the add-on itself",
           "count_sweep": len(sw), "count_checks": len(ck), "saved_cards": out, "sweep": sw, "checks": ck}, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
print("runs", len(sw) + len(ck))
