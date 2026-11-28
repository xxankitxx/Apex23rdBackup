"""s12: the final tables. The proposal written as ONE lab.account call that uses only books that are in the dataset
(ts_c20_9y is tp_c20_9y on expiry days and st15_c20_9y on normal days), and the day-by-day comparison."""
from common import *

NORM = [d for d in DAYS if d not in EXP]; EXPD = [d for d in DAYS if d in EXP]
SIB = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]


def typed(norm_members, exp_members):
    a = acct(norm_members, days=NORM); a.update(acct(exp_members, days=EXPD)); return a


# the proposal, re-runnable from lab alone
def admit(trig, m, t, taken, books):
    exp = bool((t.get("weather_trig") or {}).get("expiry_day"))
    if exp:
        return None if m["book"] == "tp_c20_9y" else "expiry day: the leader alone (tp exits)"
    return "normal day: st15 leads" if m["book"] == "tp_c20_9y" else None


one_call = lab.account(members=["tp_c20_9y", "st15_c20_9y", "c20_9t"], admit=admit)
prop = typed([TS, "c20_9t"], [TS])
assert all(abs(one_call[d]["ret_day_pct"] - prop[d]["ret_day_pct"]) < 1e-9 for d in DAYS), "the one-call form differs"
print("one-call form == day-typed form:", round(tot(one_call), 1))

base = acct(LIVE)
rows = {
    "live pool today (baseline)": base,
    "c20_9y alone": acct(["c20_9y"]),
    "c20_9t first, then the other four": acct(["c20_9t", "c20_9y", "c20_9s", "c20_9v", "c20_9x"]),
    "live pool + R-021 (siblings normal days only)": typed(LIVE, ["c20_9y"]),
    "ts_c20_9y alone": acct([TS]),
    "ts + four siblings, no day rule": acct([TS] + SIB),
    "ts + four siblings (R-021)": typed([TS] + SIB, [TS]),
    "st15 + four siblings (R-021) [pool.json 17 Nov rows]": typed(["st15_c20_9y"] + SIB, ["st15_c20_9y"]),
    "PROPOSAL: ts, then c20_9t on normal days": prop,
}
print(f"\n{'pool (c20 side only, no filler)':52s} " + " ".join(f"{d[5:]:>6s}" for d in DAYS) + f" | {'sum':>7s} {'noBest':>7s} {'up':>2s} {'n':>3s} {'W':>2s} {'L':>2s} | {'vs base':>7s} {'b':>2s} {'w':>2s} {'p':>5s}")
out = {}
for nm, r in rows.items():
    s = lab.summary(r); c = lab.compare(r, base, show=False)
    print(f"{nm:52s} " + " ".join(f"{r[d]['ret_day_pct']:+6.0f}" for d in DAYS) + f" | {s['sum_pct']:+7.1f} {s['sum_without_best_day']:+7.1f} {s['days_up']:2d} {s['trades']:3d} {s['winners']:2d} {s['losers']:2d} | "
          f"{c['sum_diff']:+7.1f} {c['better']:2d} {c['worse']:2d} {c['p_signflip']:5.3f}")
    out[nm] = {"by_day": s["by_day"], "sum": s["sum_pct"], "no_best": s["sum_without_best_day"], "up": s["days_up"], "n": s["trades"], "W": s["winners"], "L": s["losers"],
               "vs_base": c}
json.dump(out, open(os.path.join(HERE, "s12_final.json"), "w"), indent=1)

print("\nts alone against c20_9y alone (the exits that own the shared entries):")
lab.compare(rows["ts_c20_9y alone"], rows["c20_9y alone"])
print("c20_9t first against the baseline:")
lab.compare(rows["c20_9t first, then the other four"], base)
print("ts + 9t on normal days only, against ts + 9t on both day types:")
lab.compare(prop, acct([TS, "c20_9t"]))
print("proposal against the 17 Nov rows of pool.json (c20 side):")
lab.compare(prop, rows["st15 + four siblings (R-021) [pool.json 17 Nov rows]"])

print("\nthe proposal's trades copied from c20_9t:")
for d in DAYS:
    for t in prop[d]["trades"]:
        if t["src"] == "c20_9t":
            print(f"   {d} {t['time_in']} -> {t['time_out']} {t['key'].split('|', 3)[3]} {t['ret_pct']:+.1f} %  [{t['why']}] -> [{t['reason']}]")
