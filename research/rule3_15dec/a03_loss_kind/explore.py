import os, sys, json, collections
os.environ["APEX_PORT"] = "8983"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import r3kit as R
seen = {}
def rule(day, trig, m, t, closed, ctx):
    if closed and "c" not in seen:
        seen["c"] = closed[-1]; seen["i"] = ctx["info"].get((closed[-1]["src"], closed[-1]["t_in"]))
    return None
by, ref = R.run(rule)
print(json.dumps(seen["c"], default=str)[:1500])
print(json.dumps(seen["i"], default=str)[:2500])
d = R.K.DAYS[0]
print(json.dumps(by[d][0], default=str)[:1500])
rs = collections.Counter()
for d in by:
    for x in by[d]:
        rs[(x["src"], str(x.get("reason")))] += 1
print(rs)
sc = R.K.evaluate(by); print(list(sc.keys())); print(sc["all36"]); print(sc["ledger"][:2] if isinstance(sc["ledger"], list) else list(sc["ledger"].items())[:2])
