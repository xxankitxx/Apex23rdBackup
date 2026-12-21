import json, akit as A, numpy as np
rows = {json.loads(l)["name"]: json.loads(l) for f in ("r1.jsonl", "r2.jsonl") for l in open(f, encoding="utf-8")}
def show(name):
    r = rows[name]; print("==", name, r["f_refused"])
    for k in r["f_keys"]:
        d, tm, b, ret = k.split(" ")
        t = [t for t in A.BK.C.load()[d]["books"][b] if __import__("time").strftime("%H:%M", __import__("time").gmtime(float(t.get("trigger_t") or t["t_in"]) + 19800)) == tm]
        t = t[0]; g = lambda x: A.val(d, b, t, x)
        print("  %s %s %s %7s | iv %5.1f atm %5.1f dte %4.2f theta %7.4f | vs_open %5.1f d15 %5.2f d60 %5.2f skew %5.2f vs_prevclose %5.1f%s" % (d, tm, t["rr"], ret, g("iv"), g("atm"), g("dte"), g("theta_pct_min"), g("iv_vs_open"), g("d_iv_900"), g("d_iv_3600"), g("skew_iv"), g("iv_vs_prevclose"), " EXP" if d in A.BK.EXPIRY else ""))
show("lead iv<15.50"); show("lead atm_vs_prevclose>19.42 (q90) alone")
