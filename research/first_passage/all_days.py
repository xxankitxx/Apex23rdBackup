"""28 Nov: the account under TODAY's rule on every recorded day, offline from each day's recorded book trades.

Today's rule (apex/engine/conductor.regime_admit, "V3", live since 27 Nov): the account mirrors spot_orb45 and
apex_edge, one position at a time, all-in whole lots, fresh Rs 1,00,000 each day, with the rule's own vetoes.
apex/conductor/account_sim.simulate_day walks the two books' recorded trades exactly as it does for the live account.

Two versions are printed:
  A  the books' trades as they were recorded that day;
  B  the same, with today's 20 % premium hard stop applied to the opening-range trades from the per-second option
     prices (the book did not have that stop when most of those trades were made).
This is NOT an engine replay: a book's recorded trades are what that day's code made, and the rule's VWAP vetoes need
the trigger photograph, which the two books' own trades do not carry."""
import copy, glob, json, os, sys
import numpy as np
sys.path.insert(0, r"D:\ApexOptions")
from apex import config, fastlab as FL
from apex.conductor import account_sim as AS
from apex.engine import conductor as cond

cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = "2026-10-01"          # today's rule on every day (this process only)
MEMBERS = [{"book": "spot_orb45", "tier": 1}, {"book": "apex_edge", "tier": 1}]
ORDER = {"spot_orb45": 0, "apex_edge": 1}
HARD = float(config.VARIANTS["spot_orb45"]["prem_hard_stop"])


def admit(trig, m, t, closed, books, day=None):
    return cond.regime_admit(day, m, t, closed=closed, now_s=trig)


def hard_stop(day, t):
    """the opening-range trade with today's hard stop: out at the first second the option's mid is HARD % under the
    entry, sold at the bid one second later. Returns the trade (changed or not) and whether it changed."""
    D = FL.load_day(day)
    if D is None:
        return t, False
    i, io = int(round(t["t_in"] - D["t_open"])), int(round(t["t_out"] - D["t_open"]))
    k = int(np.argmin(np.abs(D["K"] - float(t["strike"])))); c = 0 if t["rr"] == "CE" else 1
    q = D["opt"][:, k, c].astype(float)
    mid = 0.5 * (q[i + 1: io, 0] + q[i + 1: io, 1])
    with np.errstate(invalid="ignore"):
        hit = np.flatnonzero(mid <= float(t["entry"]) * (1 - HARD / 100.0))
    if not len(hit):
        return t, False
    j = i + 1 + int(hit[0]) + 1
    while j < io and not np.isfinite(q[j, 0]):
        j += 1
    if not np.isfinite(q[j, 0]) or j >= io:
        return t, False
    u = dict(t); px = float(q[j, 0])
    u.update(exit=px, t_out=float(D["t_open"] + j), time_out=FL.hm(j) + f":{j % 60:02d}",
             ret_pct=round(100 * (px / t["entry"] - 1), 3), pnl_rs=round((px - t["entry"]) * t["qty"], 2),
             reason=f"STOP (premium hard stop {HARD:.0f} %, applied offline)")
    return u, True


def main():
    out = {"A": {}, "B": {}}; changed = []; live = {}; cover = {}
    for f in sorted(glob.glob(r"D:\ApexOptions\data\paper\2026-*.json")):
        day = os.path.basename(f)[:10]
        d = json.load(open(f, encoding="utf-8"))
        c = (d.get("conductor") or {}).get("trades") or []
        if c:
            live[day] = dict(n=len(c), cap=c[-1].get("capital_after"), src=sorted({t.get("src") for t in c}))
        cover[day] = [b for b in ("spot_orb45", "apex_edge") if b in d]
        if not cover[day]:
            continue
        books = {b: {"trades": copy.deepcopy(d[b].get("trades") or [])} for b in cover[day]}
        ad = lambda trig, m, t, closed, bk, day=day: admit(trig, m, t, closed, bk, day)
        out["A"][day] = AS.simulate_day(day, books, MEMBERS, ORDER, admit=ad)
        b2 = copy.deepcopy(books)
        for n, t in enumerate(b2.get("spot_orb45", {}).get("trades", [])):
            u, ch = hard_stop(day, t)
            if ch:
                changed.append((day, t["time_in"], t["ret_pct"], u["ret_pct"], t["reason"][:40]))
                b2["spot_orb45"]["trades"][n] = u
        out["B"][day] = AS.simulate_day(day, b2, MEMBERS, ORDER, admit=ad)
    json.dump(dict(out=out, changed=changed, live=live, cover=cover), open("out/all_days.json", "w"), indent=1, default=str)
    return out, changed, live, cover


if __name__ == "__main__":
    out, changed, live, cover = main()
    for v in ("A", "B"):
        r = out[v]; days = sorted(r)
        tr = [t for d in days for t in r[d]["trades"]]
        pct = [r[d]["ret_day_pct"] for d in days]
        print(v, "days", len(days), "trades", len(tr), "wins", sum(t["pnl_rs"] > 0 for t in tr), "losses", sum(t["pnl_rs"] < 0 for t in tr),
              "sum of day pct %.1f" % sum(pct), "up", sum(p > 0 for p in pct), "down", sum(p < 0 for p in pct), "flat", sum(p == 0 for p in pct),
              "best %.1f worst %.1f" % (max(pct), min(pct)), "Rs %.0f" % sum(r[d]["pnl_rs"] for d in days))
    print("hard stop changed:", changed)
    r = out["A"]["2026-11-27"]; print("27 Nov check:", r["n"], r["capital_end"], "live", live["2026-11-27"])
    for d in sorted(out["A"]):
        a, b = out["A"][d], out["B"][d]
        print(d, cover[d], "A n%d w%d l%d %+.1f%% | B n%d %+.1f%% | blocked %d occupied %d | live %s" % (a["n"], a["wins"], a["losses"], a["ret_day_pct"], b["n"], b["ret_day_pct"], a["counts"]["rule_block"], a["counts"]["occupied"], live.get(d)))
