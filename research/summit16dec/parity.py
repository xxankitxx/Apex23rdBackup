"""15 Dec 2026: does the ENGINE's summit module (apex/engine/summit.py) decide the 38 recorded days exactly as the study
did (research/best15dec/summit38.json)?  Read-only on data/.  py -3.13 research/summit16dec/parity.py
The study's own walk (bkit.account_day + account_sim) is kept; only the rules are swapped for summit.refuse."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "best15dec"))
import numpy as np
import akit as AK, rebuild3 as R3
import summit as RS                                  # the study's walk (research/best15dec/summit.py)
from apex.engine import summit as SM                 # the engine's rules
BK = AK.BK; DAYS = RS.DAYS; RDIR = os.path.join(HERE, "ranges")

SM._grid = lambda day: AK.tape(day)                  # the same recorded grids the study read (14, 15 Dec included)

def ranges():
    os.makedirs(RDIR, exist_ok=True); rows = {}
    for d in DAYS:
        tp = SM.offline_tape(d)
        rows[d] = {"range": tp.day_range(), "first30": tp.first_range(1800), "upto": int(tp.k), "from_open": tp.from_open()}
    json.dump(rows, open(os.path.join(RDIR, "ranges.json"), "w"), indent=0, sort_keys=True)
    return rows

STAT = {"iv_n": 0, "iv_diff": 0.0, "iv_none_mismatch": 0, "missing": {}}
def rule_for(rules):
    def rule(day, trig, m, t, closed, ctx):
        env = SM.OfflineEnv(day, t, ctx["all"], folder_=RDIR); facts = {}
        no = SM.refuse(m["book"], t["rr"], t["strike"], trig, closed, env, rules, facts)
        for k in facts.get("missing") or []: STAT["missing"][k] = STAT["missing"].get(k, 0) + 1
        if "iv" in facts:                             # against the study's saved reading
            f = ctx["feat"]; a = facts["iv"]; b = f["iv"] if f and np.isfinite(f["iv"]) else None
            if (a is None) != (b is None): STAT["iv_none_mismatch"] += 1
            elif a is not None: STAT["iv_n"] += 1; STAT["iv_diff"] = max(STAT["iv_diff"], abs(a - b))
        return no
    return rule

def key(r): return (r["day"], round(float(r["t_in"])), r["book"], r["side"], float(r["strike"]), round(r["entry"], 2), round(r["exit"], 2))

if __name__ == "__main__":
    t0 = time.time(); rg = ranges(); short = [d for d in DAYS if rg[d]["upto"] < SM.FULL_DAY_I]
    print("ranges written for", len(rg), "days; tapes ending before 15:15:", short, "| not from the open:", [d for d in DAYS if not rg[d]["from_open"]], flush=True)
    REF = json.load(open(os.path.join(ROOT, "research", "best15dec", "summit38.json"))); OUT = {}; ok = True
    for nm, rules, xf in (("conductor_summit", SM.SUMMIT_RULES, R3.late_take()), ("conductor_alpha", SM.ALPHA_RULES, None)):
        by, ref = BK.run(AK.SPEC, rule_for(rules), days=DAYS, xform=xf)
        o = {m: RS.walk(by, m) for m in ("carry", "refill")}; o["refill_costs"] = RS.walk(by, "refill", 0.005); r = REF[nm]
        same = [key(x) for x in o["carry"]["rows"]] == [key(x) for x in r["carry"]["rows"]]
        line = {m: (o[m]["lost"], o[m]["trades"], o[m]["end_total"], r[m]["lost"], r[m]["trades"], r[m]["end_total"]) for m in ("carry", "refill", "refill_costs")}
        good = same and all(v[:3] == v[3:] for v in line.values()); ok &= good
        print(f"{nm}: {'MATCH' if good else 'DIFFERENT'} | trades identical: {same} | engine/study (lost, trades, Rs): {line}", flush=True)
        if not same:
            a, b = {key(x) for x in o["carry"]["rows"]}, {key(x) for x in r["carry"]["rows"]}
            print("  only engine:", sorted(a - b)[:12]); print("  only study:", sorted(b - a)[:12])
        OUT[nm] = {"match": good, "line": line, "refused": len([x for x in ref if "filler" not in x["rule"]])}
    OUT["stat"] = STAT; OUT["all_match"] = bool(ok); OUT["secs"] = round(time.time() - t0)
    json.dump(OUT, open(os.path.join(HERE, "parity.json"), "w"), indent=1, default=str)
    print("volatility readings compared:", STAT["iv_n"], "largest difference", round(STAT["iv_diff"], 6), "| one side missing:", STAT["iv_none_mismatch"], "| rules skipped for want of a reading:", STAT["missing"])
    print("ALL MATCH" if ok else "NOT MATCHING", OUT["secs"], "s")
