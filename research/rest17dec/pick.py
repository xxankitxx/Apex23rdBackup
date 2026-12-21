"""17 Dec 2026 (owner: "Don't add the volatility rule at all. Make that conductor live which has the least number of
loss trades and least number of losing days but maximum profits. Do a thorough analysis"): every account that can be
made from the live rules WITHOUT the volatility rule, on the 40 taped days -> pick.json.
Grid: level-rejection check as live today / working for every book  x  rest (none, Breakout 60, every book but the
Leader 60, every book 60, every book on the side it lost)  x  the 13 rules all on or one of them dropped  x  the 14:00
exit on / off.   py -3.13 research/rest17dec/pick.py     Read-only on data/."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rkit as T
D = T.DAYS; B = "noise_brk"; NL = tuple(b for b in T.POOL if b != T.LEAD)
RULES13 = tuple(r for r in T.ENTRY if r != "iv_line")
REST = {"none": None, "brk60": lambda: T.rest(60, only=(B,)), "nolead60": lambda: T.rest(60, only=NL), "all60": lambda: T.rest(60), "side60": lambda: T.rest(60, same_side=True)}
if __name__ == "__main__":
    t0 = time.time(); OUT = []
    for lvl in ("live", "fixed"):
        T.AS_LIVE[0] = (lvl == "live")
        for rn, rf in REST.items():
            for drop in (None,) + RULES13:
                for take in (True, False):
                    if not take and drop is not None: continue
                    rules = tuple(r for r in RULES13 if r != drop) + (("late_take",) if take else ())
                    by, ref = T.run(rules, extra=rf() if rf else None); w = T.walk(by, D); c = T.walk(by, D, 0.005); h1 = T.walk(by, D[:20]); h2 = T.walk(by, D[20:]); lv = T.walk(by, T.LIVE_DAYS)
                    OUT.append({"level": lvl, "rest": rn, "drop": drop, "take": take, "lost": w["lost"], "won": w["won"], "trades": w["trades"], "up": w["up"], "down": w["down"], "flat": w["flat"],
                                "sum_fresh": w["sum_fresh"], "median": w["median_fresh"], "worst": w["worst"]["fresh_pct"], "end": w["end"], "x_no_top3": w["x_no_top3"], "big": w["big_wins"], "stops": w["full_stops"],
                                "costs_end": c["end"], "h1_sum": h1["sum_fresh"], "h2_sum": h2["sum_fresh"], "h1_lost": h1["lost"], "h2_lost": h2["lost"], "h1_down": h1["down"], "h2_down": h2["down"],
                                "live_sum": lv["sum_fresh"], "live_lost": lv["lost"], "live_trades": lv["trades"], "live_down": lv["down"], "live_end": lv["end"],
                                "days": [r["fresh_pct"] for r in w["days"]], "day_trades": [[r["trades"], r["lost"]] for r in w["days"]]})
        print(lvl, "done", len(OUT), round(time.time() - t0), "s", flush=True)
    json.dump({"days": D, "rows": OUT}, open(os.path.join(HERE, "pick.json"), "w"))
    print("done", len(OUT), "accounts", round(time.time() - t0), "s")
