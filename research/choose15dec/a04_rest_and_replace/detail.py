import json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import kit as K
S = json.load(open(os.path.join(HERE, "summary.json"))); V = S["variants"]
BY = pickle.load(open(os.path.join(HERE, "by.pkl"), "rb")); f = K.four_days()
print([n for n in V if n.startswith("twin_all_pgb") and V[n]["live10"]["end_rs"] in (507628, 310740, 345050)])
key = lambda t: (t.get("src"), float(t["t_in"]))
SAVE = ["rest_ts_c20_9y_none_streak2_60", "rest_ts_c20_9y_none_streak2_30", "rest_all_none_streak2_60", "rest_all_none_streak1_30", "any2_all_streak2_60"] + sys.argv[1:]
for n in SAVE:
    sc = K.save(HERE, "rule_" + n.replace(">", "_to_").replace("+", "_"), BY[n], json.dumps(V[n]["cfg"]) + " | see rest.py docstring", extra=V[n]["diff"])
    print("saved", K.line(n, sc))
for n in SAVE[:2]:
    print("\n#####", n)
    for part, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
        rem = [t for d in dl for t in f[d] if key(t) not in {key(x) for x in BY[n][d]}]
        add = [t for d in dl for t in BY[n][d] if key(t) not in {key(x) for x in f[d]}]
        print(part, "removed", len(rem), "lost", sum(float(t["exit"]) <= float(t["entry"]) for t in rem), "sum ret %", round(sum(float(t["ret_pct"]) for t in rem), 1),
              "| added", len(add), "lost", sum(float(t["exit"]) <= float(t["entry"]) for t in add), "sum ret %", round(sum(float(t["ret_pct"]) for t in add), 1))
    sc = K.evaluate(BY[n])
    for x in sc["day_by_day"]:
        if x["day_pct"] != x["four_day_pct"]:
            print(x["day"], x["kind"], "rule", x["trades"], "L", x["lost"], x["day_pct"], "| four", x["four_trades"], x["four_day_pct"])
    for d in K.LIVE:
        a = {key(t) for t in f[d]}; b = {key(t) for t in BY[n][d]}
        if a != b:
            print("  --", d, "four:")
            for t in f[d]:
                print("     ", t["time_in"], t["time_out"], t["src"], t["rr"], round(float(t["ret_pct"]), 1), "" if key(t) in b else "<- NOT TAKEN by the rule")
            for t in BY[n][d]:
                if key(t) not in a:
                    print("    +", t["time_in"], t["time_out"], t["src"], t["rr"], round(float(t["ret_pct"]), 1), "<- taken only by the rule")
