"""16 Dec: the 38 recorded days with the Leader's volatility rule (iv_line) OFF, beside the study's summit.
Read-only on data/.  py -3.13 research/summit16dec/ivoff.py"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import parity as P
t0 = time.time(); OUT = {}
for nm, rules in (("summit", P.SM.SUMMIT_RULES), ("summit_iv_off", tuple(r for r in P.SM.SUMMIT_RULES if r != "iv_line"))):
    by, ref = P.BK.run(P.AK.SPEC, P.rule_for(rules), days=P.DAYS, xform=P.R3.late_take())
    OUT[nm] = {"carry": P.RS.walk(by, "carry"), "refill": P.RS.walk(by, "refill"), "refill_costs": P.RS.walk(by, "refill", 0.005),
               "refused": [{k: x.get(k) for k in ("day", "t", "book", "rule", "side", "strike")} for x in ref]}
json.dump(OUT, open(os.path.join(HERE, "ivoff.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0), "s", {n: (o["refill"]["lost"], o["refill"]["trades"], o["refill"]["end_total"]) for n, o in OUT.items()})
