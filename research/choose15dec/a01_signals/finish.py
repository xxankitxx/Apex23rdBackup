"""a01: saves the full scorecards (K.save) of the rules to hand back and prints the worked days. APEX_PORT=8981 py -3.13 finish.py"""
import sys, os, pickle, json
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
HERE = os.path.dirname(os.path.abspath(__file__))
BY = pickle.load(open(os.path.join(HERE, "chosen_by_day.pkl"), "rb")); S = json.load(open(os.path.join(HERE, "summary.json")))["variants"]
keep = ["skip_two_losses_running", "minus_wr_all_0.4", "plusgate_market_losing_today_wr_all_0.58_topall", "plusgate_few_other_side_wr_all_0.5_top3"]
for n in keep:
    K.save(HERE, "best_" + n, BY[n], S[n]["how"] + " | setting chosen on the first 18 days only")
K.save(HERE, "todays_four", K.four_days(), "today's four under the live rules (baseline)")
p = os.path.join(HERE, "best_reorder_wr_all.json")
if os.path.exists(p): os.remove(p)       # identical to today's four, saved by mistake by rules.py
f = K.four_days(); by = BY["skip_two_losses_running"]; sc = K.evaluate(by)
print("live days: day, rule trades/lost/day%, four trades/day%")
for x in sc["day_by_day"]:
    if x["day"] in K.LIVE or x["day_pct"] != x["four_day_pct"]:
        print(x["day"], x["kind"], x["trades"], x["lost"], x["day_pct"], "| four", x["four_trades"], x["four_day_pct"], "LIVE" if x["day"] in K.LIVE else "")
for d in K.LIVE:
    a = [(t["src"], t["time_in"], t["time_out"], t["rr"], t["ret_pct"]) for t in by[d]]; b = [(t["src"], t["time_in"], t["time_out"], t["rr"], t["ret_pct"]) for t in f[d]]
    if a != b:
        print("\n", d, "RULE:"); [print("   ", x) for x in a]; print("  FOUR:"); [print("   ", x, "" if x in a else "  <-- not in the rule's day") for x in b]
h1 = lambda s: s["first18"]
print("\nH2-not-live (8 replay days of the last 18) for the rule vs four:")
from kit import _walk
nl = [d for d in K.H2 if d not in K.LIVE]
for n in keep: print(n, _walk(BY[n], nl)[0])
print("four", _walk(f, nl)[0])
