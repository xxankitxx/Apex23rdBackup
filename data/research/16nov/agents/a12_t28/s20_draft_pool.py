"""s20: the tier-2 filler measured against the DRAFT pool of 17 Nov (apex/rules/pool.json rows dated 2026-11-17, read
at run time: st15_c20_9y leading, the other c20 books on normal days only, lvl_trail_re as tier 2 behind R-022).
The engine's own offline twin with its take-over, priced by fastlab's bid one second after the c20 trigger.
Which book and which gate serve best as the filler THERE? (The draft may change after this run: the rows are printed.)"""
import json
import sys, time
import warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, sod
import ysim
import pandas as pd

from apex.conductor import account_sim as sim

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t0 = time.time()
pool = json.load(open(r"D:\ApexOptions\apex\rules\pool.json", encoding="utf-8"))
draft = [e for e in pool["entries"] if str(e.get("from")) == "2026-11-17"]
print("draft pool rows (from 2026-11-17):")
for e in draft:
    print("   ", {k: e.get(k) for k in ("book", "rule", "standing", "tier", "ret_per_trade")})
core = [e for e in draft if int(e.get("tier") or 1) == 1]
B = lab.books_by_day()
A, Bn = 11 * 3600, 13.5 * 3600


def run(members, admit=None):
    ms = [dict({"rule": None, "standing": "low", "ret_per_trade": 0.0, "from": "2026-01-01"}, **m) for m in members]
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for day in lab.DISCOVERY:
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}

        def price_at(held, when, day=day):
            return ysim.bid_at(day, held, when)[0]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[day] = sim.simulate_day(day, books, ms, order, admit=admit, price_at=price_at)
    return out


def window_admit(book):
    def admit(trig, m, t, taken, books):
        if m["book"] != book:
            return None
        return None if A <= sod(trig) < Bn else "outside 11:00-13:30"
    return admit


live = lab.account()
base = run(core)
print("\nthe live account of 16 Nov (five c20 books):"); lab.summary(live, show=True)
print("the draft's main family alone (tier 1 rows):"); lab.summary(base, show=True)
lab.compare(base, live)

V = [("draft as written: lvl_trail_re, R-022, tier 2", [{"book": "lvl_trail_re", "rule": "R-022", "tier": 2}], None),
     ("lvl_trail_re, R-022, but HOLDING (tier 1, no take-over)", [{"book": "lvl_trail_re", "rule": "R-022", "tier": 1}], None),
     ("lvl_trail_re, no gate, tier 2", [{"book": "lvl_trail_re", "tier": 2}], None),
     ("lvl_trail_re, 11:00-13:30, tier 2", [{"book": "lvl_trail_re", "tier": 2}], window_admit("lvl_trail_re")),
     ("lvl_trail_re, R-022 and 11:00-13:30, tier 2", [{"book": "lvl_trail_re", "rule": "R-022", "tier": 2}], window_admit("lvl_trail_re")),
     ("t28_gap, R-022, tier 2", [{"book": "t28_gap", "rule": "R-022", "tier": 2}], None),
     ("t28_dur20, R-022, tier 2", [{"book": "t28_dur20", "rule": "R-022", "tier": 2}], None),
     ("t28_tt8, R-022, tier 2", [{"book": "t28_tt8", "rule": "R-022", "tier": 2}], None),
     ("t28_fill, R-022, tier 2", [{"book": "t28_fill", "rule": "R-022", "tier": 2}], None),
     ("t28_fill, 11:00-13:30, tier 2", [{"book": "t28_fill", "tier": 2}], window_admit("t28_fill")),
     ("t28_dur20, 11:00-13:30, tier 2", [{"book": "t28_dur20", "tier": 2}], window_admit("t28_dur20")),
     ("edge_breakout, no gate, tier 2", [{"book": "edge_breakout", "tier": 2}], None),
     ("random_entry (control), no gate, tier 2", [{"book": "random_entry", "tier": 2}], None)]
rows = []
for name, extra, admit in V:
    res = run(core + extra, admit)
    s = lab.summary(res); c = lab.compare(res, base, show=False, n_perm=4000)
    g = extra[0]["book"]
    gt = [t for d in res for t in res[d]["trades"] if t["src"] == g]
    byday = {}
    for d in res:
        v = sum(t["ret_pct"] for t in res[d]["trades"] if t["src"] == g)
        if any(t["src"] == g for t in res[d]["trades"]):
            byday[d] = v
    rows.append({"filler": name, "sum": s["sum_pct"], "diff_vs_main_family": c["sum_diff"], "xbest": round(c["sum_diff"] - max(c["by_day"].values()), 1), "better": c["better"],
                 "worse": c["worse"], "p": c["p_signflip"], "worst_day": s["worst_day"], "days_up": s["days_up"], "trades": s["trades"],
                 "g_n": len(gt), "g_days": len(byday), "g_win": sum(t["pnl_rs"] > 0 for t in gt), "g_sum": round(sum(t["ret_pct"] for t in gt), 1),
                 "takeovers": sum(res[d]["counts"].get("takeover", 0) for d in res), "blocked": s["blocked"],
                 "last5": round(sum(c["by_day"][d] for d in sorted(c["by_day"])[-5:]), 1)})
    print(f"   {name[:52]:52s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 1e-9))
o = pd.DataFrame(rows)
print(o.to_string(index=False))
o.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s20_draft_pool.csv", index=False)
print(f"[{time.time() - t0:.0f} s]")
