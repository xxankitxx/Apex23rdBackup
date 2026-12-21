"""run 3: the recommended rule and its checks, the saved files, the worked days, summary.json."""
import time, glob
from lib import *
t0 = time.time()
four = K.four_days()
base = record("FOUR today", "baseline", four, "today's four")
TS, S9, TP = "ts_c20_9y", "c20_9s", "tp_c20_9y"
def by_type(exp_lead, norm_lead):
    return {d: static_day(d, exp_lead if d in EXPIRY else norm_lead, DEF["O"], DEF["P"]) for d in DAYS}
R = {}
R["hybrid_expiry_ts_else_c20_9s"] = (by_type(TS, S9), "Leader slot: on an expiry day today's Leader ts_c20_9y; on every other day its twin c20_9s. Opening range, Pullback, Breakout slots unchanged (spot_orb45, apex_edge, noise_brk). Known at 9:15 from the calendar.")
R["fixed_c20_9s_leader"] = (static(S9, DEF["O"], DEF["P"]), "c20_9s in the Leader's place on every day (the earlier study's candidate; the check figure).")
R["reverse_expiry_c20_9s_else_ts"] = (by_type(S9, TS), "CONTROL, the reverse: c20_9s on expiry days, ts_c20_9y on the other days.")
R["hybrid_expiry_tp_else_c20_9s"] = (by_type(TP, S9), "the table chosen on the first 18 days: tp_c20_9y on expiry days, c20_9s on other days")
def clock(a, b, cut, exp=None):
    """Leader slot: twin a for entries before the clock time (minutes), twin b after; exp = one Leader all day on expiry days"""
    by = {}
    for d in DAYS:
        if exp and d in EXPIRY:
            by[d] = static_day(d, exp, DEF["O"], DEF["P"]); continue
        by[d] = dyn_day(d, {"L": [a, b], "O": [DEF["O"]], "P": [DEF["P"]], "N": [DEF["N"]]}, lambda sl, trig, closed: (a if tod(trig) < cut else b) if sl == "L" else DEF[sl])
    return by
FX = "fx_c20_9y"
R["clock_fx_before_11_then_c20_9s"] = (clock(FX, S9, 660), "Leader slot: fx_c20_9y (the Leader's entries with the early forecast exit) for entries before 11:00, c20_9s for entries from 11:00. Other three slots unchanged. Best of 244 clock variants on the FIRST 18 days.")
for cut in (585, 600, 630, 645, 675, 690, 720, 780, 840):
    R[f"clock_fx_before_{cut//60}{cut%60:02d}_then_c20_9s"] = (clock(FX, S9, cut), f"sensitivity: the same rule with the clock time {cut//60}:{cut%60:02d}")
R["clock_fx_before_11_then_c20_9s_expiry_ts"] = (clock(FX, S9, 660, exp=TS), "EXPLORATORY (built after seeing the results): the clock rule on ordinary days, ts_c20_9y all day on expiry days")
R["clock_fx_before_11_then_ts"] = (clock(FX, TS, 660), "half of the rule: fx_c20_9y before 11:00, today's Leader after")
R["clock_ts_before_11_then_c20_9s"] = (clock(TS, S9, 660), "the other half: today's Leader before 11:00, c20_9s after")
R["fixed_fx_leader"] = (static(FX, DEF["O"], DEF["P"]), "fx_c20_9y in the Leader's place all day")
# walk-forward: each morning the Leader twin with the best account profit on all earlier days of the same kind
import math
ACC = {b: {d: mult(static_day(d, b, DEF["O"], DEF["P"])) for d in DAYS} for b in SL["L"]}
wf, pick = {}, {}
for i, d in enumerate(DAYS):
    hist = [x for x in DAYS[:i] if (x in EXPIRY) == (d in EXPIRY)]
    sc = {b: math.prod(ACC[b][x] for x in hist) for b in SL["L"]}; top = max(sc.values())
    L = DEF["L"] if (not hist or sc[DEF["L"]] >= top - 1e-12) else next(b for b in SL["L"] if sc[b] >= top - 1e-12)
    wf[d] = static_day(d, L, DEF["O"], DEF["P"]); pick[d] = L
R["walkforward_leader_by_day_kind"] = (wf, "each morning the Leader slot goes to the twin whose account made the most on all EARLIER days of the same kind (expiry day or not); ties and the first day keep ts_c20_9y. Nothing chosen with hindsight.")
for nm, (by, how) in R.items():
    keep = nm in ("hybrid_expiry_ts_else_c20_9s", "fixed_c20_9s_leader", "walkforward_leader_by_day_kind", "clock_fx_before_11_then_c20_9s", "clock_fx_before_11_then_c20_9s_expiry_ts")
    sc = K.save(HERE, nm, by, how, extra={"leader_by_day": pick} if nm.startswith("walk") else None) if keep else K.evaluate(by)
    SUM[nm] = dict(slim(sc), family="final", how=how)
    print(row(nm)); 
    for k in ("real_costs_live10", "no_big_days", "first18"):
        print("      ", k, sc[k])
print(row("FOUR today")); print("       four real_costs_live10", base["real_costs_live10"], "\n       four no_big", base["no_big_days"])
print("walk-forward picks:", {d[5:]: pick[d] for d in DAYS})

# expiry days and other days separately, as multiples of the money
print("\nper-day multiple of the account, Leader = ts_c20_9y | c20_9s | tp_c20_9y")
for kind, dl in (("EXPIRY", [d for d in DAYS if d in EXPIRY]), ("OTHER", [d for d in DAYS if d not in EXPIRY])):
    for part, pl in (("first18", H1), ("last18", H2), ("live", LIVE), ("all", DAYS)):
        ds = [d for d in dl if d in pl]
        print(f"  {kind:6s} {part:7s} days {len(ds):2d}  ts x{math.prod(ACC[TS][d] for d in ds):9.2f}  c20_9s x{math.prod(ACC[S9][d] for d in ds):9.2f}  tp x{math.prod(ACC[TP][d] for d in ds):9.2f}"
              f" | days c20_9s better {sum(ACC[S9][d] > ACC[TS][d] + 1e-9 for d in ds)} worse {sum(ACC[S9][d] < ACC[TS][d] - 1e-9 for d in ds)} same {sum(abs(ACC[S9][d] - ACC[TS][d]) <= 1e-9 for d in ds)}")
print("\nday by day (multiple): day kind ts c20_9s")
for d in DAYS:
    print(f"  {d} {WD[d]} {'EXP' if d in EXPIRY else '   '} {K.KIND[d]:6s} ts {100*(ACC[TS][d]-1):7.1f}%  c20_9s {100*(ACC[S9][d]-1):7.1f}%")
# leave-one-day-out on the ordinary days: is c20_9s's lead one day?
od = [d for d in DAYS if d not in EXPIRY]
r = sorted(((ACC[S9][d] / ACC[TS][d], d) for d in od), reverse=True)
print("\nordinary days, c20_9s over ts ratio: best", [(round(a, 2), b[5:]) for a, b in r[:4]], "worst", [(round(a, 2), b[5:]) for a, b in r[-4:]])
print("ratio all ordinary days", round(math.prod(a for a, _ in r), 3), "without its best day", round(math.prod(a for a, _ in r[1:]), 3), "without best two", round(math.prod(a for a, _ in r[2:]), 3))
# worked days
def worked(hy):
    dif = sorted(((mult(hy[d]) / mult(four[d]), d) for d in LIVE), reverse=True)
    print("\nlive days rule/four:", [(round(a, 3), b[5:]) for a, b in dif])
    globals()["hy"] = hy; show(dif[0][1]); show(dif[-1][1])
    rr = sorted(((mult(hy[d]) / mult(four[d]), d) for d in DAYS), reverse=True)
    print("all days rule/four: best", [(round(a, 2), b[5:]) for a, b in rr[:5]], "worst", [(round(a, 2), b[5:]) for a, b in rr[-5:]])
    print("ratio all days", round(math.prod(a for a, _ in rr), 2), "without best day", round(math.prod(a for a, _ in rr[1:]), 2), "without best three", round(math.prod(a for a, _ in rr[3:]), 2),
          "| first18", round(math.prod(a for a, d in rr if d in H1), 2), "last18", round(math.prod(a for a, d in rr if d in H2), 2), "live", round(math.prod(a for a, d in rr if d in LIVE), 2),
          "| expiry days", round(math.prod(a for a, d in rr if d in EXPIRY), 2), "ordinary days", round(math.prod(a for a, d in rr if d not in EXPIRY), 2))
    bk = {}
    for d in DAYS:
        for t in hy[d]:
            k = t.get("src"); x = bk.setdefault(k, [0, 0, 1.0]); x[0] += 1; x[1] += float(t["ret_pct"]) <= 0; x[2] *= 1 + float(t["ret_pct"]) / 100
    print("books used (trades, lost, multiple):", {k: (v[0], v[1], round(v[2], 2)) for k, v in bk.items()})
hy = R["hybrid_expiry_ts_else_c20_9s"][0]
def show(d):
    for nm, by in (("rule", hy), ("four", four)):
        print(f"  {d} {nm}: day {100*(mult(by[d])-1):+.1f}%")
        for t in by[d]:
            print(f"      {t.get('time_in')} -> {t.get('time_out')}  {t.get('src') or t.get('book'):12s} {t.get('rr')} {t.get('strike')}  {float(t['entry']):7.2f} -> {float(t['exit']):7.2f}  {float(t['ret_pct']):+6.1f}%  {t.get('reason')}")
print("\n#### worked: hybrid"); worked(R["hybrid_expiry_ts_else_c20_9s"][0])
print("\n#### worked: clock"); worked(R["clock_fx_before_11_then_c20_9s"][0])
for f in sorted(glob.glob(os.path.join(HERE, "summary_run*.json"))):
    for k, v in json.load(open(f, encoding="utf-8")).items():
        SUM.setdefault(k, v)
json.dump({"note": "every variant tried by agent a05 (slot twins); scorecards without the ledgers", "variants": len(SUM), "by_name": SUM}, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
print("variants in summary.json", len(SUM), "| total", round(time.time() - t0), "s")
