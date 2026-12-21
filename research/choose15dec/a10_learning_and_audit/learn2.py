"""a10 PART 2b: stress tests of the one family that held up in learn.py: "start the day as today's four; whenever the
account is free, use the menu pool whose own paper account is ahead so far TODAY (finished trades only), if it leads the
pool in use by a margin". Leave-one-pool-out, finer margins, days carrying the gain, worked days. One process.
    APEX_PORT=8990 py -3.13 -u learn2.py > learn2.txt"""
import sys, json, os, math, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from apex.engine import conductor as cond
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
def P(*a): print(*a, flush=True)
L, O, E, N = K.FOUR
MENU = {"four": ([L, O, E, N], None, ()), "three_no_noise": ([L, O, E], None, ()), "lead_c20_9s": (["c20_9s", O, E, N], "c20_9s", ()), "lead_c20_9y": (["c20_9y", O, E, N], "c20_9y", ()),
        "lead_pgb_c20_9y": (["pgb_c20_9y", O, E, N], "pgb_c20_9y", ()), "four+fade3x": ([L, O, E, N, "fade3x"], None, ("fade3x",)), "four+p02_clock": ([L, O, E, N, "p02_clock"], None, ("p02_clock",)),
        "four+t28_ts": ([L, O, E, N, "t28_ts"], None, ("t28_ts",)), "four+c20_9s": ([L, O, E, N, "c20_9s"], None, ("c20_9s",)), "four+fade_switch_r002": ([L, O, E, N, "fade_switch_r002"], None, ("fade_switch_r002",)),
        "leader_only": ([L], None, ()), "orb+pullback": ([O, E], None, ()), "orb_only": ([O], None, ()), "pullback_only": ([E], None, ()), "noise_only": ([N], None, ())}
ALL = list(MENU); DAYS = K.DAYS; RATE = 0.005
FX = {c: {d: K.account(d, MENU[c][0], admit=(lambda trig, m, t, closed, books, d=d, c=c: K.live_rule(d, m, t, closed, trig, lead=MENU[c][1], extra=MENU[c][2]))) for d in DAYS} for c in ALL}
P("fixed pools", round(time.time() - T0), "s")
def events(d):
    ev = []
    for b in sorted({b for c in ALL for b in MENU[c][0]}):
        for t in K.book_day(d, b):
            if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None: continue
            ev.append((float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"]), b, t))
    ev.sort(key=lambda x: (x[0], x[1])); return ev
EV = {d: events(d) for d in DAYS}
# each pool's own paper account as (exit second, running factor) so "so far today" is a quick look-up
RUN = {}
for c in ALL:
    for d in DAYS:
        f = fc = 1.0; rows = []
        for t in sorted(FX[c][d], key=lambda t: float(t["t_out"])):
            f *= float(t["exit"]) / float(t["entry"]); fc *= float(t["exit"]) * (1 - RATE) / (float(t["entry"]) * (1 + RATE)); rows.append((float(t["t_out"]), f, fc))
        RUN[c, d] = rows
def sofar(c, d, now, costs):
    v = 1.0
    for o, f, fc in RUN[c, d]:
        if o >= now: break                       # only trades that ENDED strictly before now
        v = fc if costs else f
    return v
def walk(names, costs, m, mode):
    by, used_all, nsw = {}, {}, 0
    for d in DAYS:
        cap, taken, free_at, last_book, cur, used = 100000.0, [], -1.0, None, "four", []; ev = EV[d]; j = 0
        def choose(now, cur):
            S = {c: sofar(c, d, now, costs) for c in names}; best = max(names, key=lambda c: (S[c], -names.index(c)))
            return best if best != cur and S[best] > S[cur] * (1 + m) + 1e-12 else cur
        while j < len(ev):
            trig = ev[j][0]; k = j
            while k < len(ev) and ev[k][0] == trig: k += 1
            same = ev[j:k]; j = k
            if trig < free_at: continue
            if mode == "signal":
                new = choose(trig, cur); nsw += new != cur; cur = new
            bk, lead, extra = MENU[cur]
            for _, b, t in sorted((e for e in same if e[1] in bk), key=lambda e: bk.index(e[1])):
                if trig == free_at and b == last_book: continue
                if cond.delta_block(t.get("weather_trig"), t): continue
                if K.live_rule(d, {"book": b, "tier": 1}, t, taken, trig, lead=lead, extra=extra): continue
                px = float(t["entry"]); lots = int(cap // (px * K.LOT))
                if lots < 1: continue
                pnl = round((float(t["exit"]) - px) * lots * K.LOT, 2); cap = round(cap + pnl, 2)
                taken.append({"src": b, "tier": 1, "key": t.get("key"), "strike": t.get("strike"), "rr": t.get("rr"), "trigger_t": trig, "t_in": t["t_in"], "t_out": t["t_out"], "time_in": t.get("time_in"),
                              "time_out": t.get("time_out"), "spot_in": t.get("spot_in"), "entry": px, "exit": float(t["exit"]), "pnl_rs": pnl, "ret_pct": t.get("ret_pct"), "why": t.get("why"), "capital_after": cap, "pool": cur})
                free_at, last_book = float(t["t_out"]), b; used.append(cur)
                if mode == "exit":
                    new = choose(free_at + 1e-6, cur); nsw += new != cur; cur = new
                break
        by[d] = taken; used_all[d] = used
    return by, used_all, nsw
OUT = []; four = K.evaluate(K.four_days())
def rec(name, by, nsw, sc=None):
    sc = sc or K.evaluate(by); g = lambda k: sc[k]["end_rs"]
    r = {"name": name, "switches": nsw, "lost": sc["all36"]["lost"], "trades": sc["all36"]["trades"], "all36": g("all36"), "live10_lost": sc["live10"]["lost"], "live10_trades": sc["live10"]["trades"], "live10": g("live10"),
         "first18": g("first18"), "last18": g("last18"), "no_big_days": g("no_big_days"), "real_costs": g("real_costs"), "real_costs_live10": g("real_costs_live10"), "better": sc["days_better_than_four"], "worse": sc["days_worse_than_four"],
         "tests_beaten_of_6": sum(sc[k]["end_rs"] > four[k]["end_rs"] for k in ("all36", "live10", "last18", "no_big_days", "real_costs", "real_costs_live10"))}
    OUT.append(r)
    P(f"{name[:58]:58s} L{r['lost']:4d}/{r['trades']:4d} all {r['all36']:>14,d} | live L{r['live10_lost']:3d}/{r['live10_trades']:3d} {r['live10']:>9,d} | f18 {r['first18']:>10,d} l18 {r['last18']:>11,d} | noBig {r['no_big_days']:>11,d} | cost {r['real_costs']:>10,d} cl {r['real_costs_live10']:>7,d} | +{r['better']} -{r['worse']} sw {nsw} | tests {r['tests_beaten_of_6']}/6")
    return sc
rec("today's four", K.four_days(), 0, four)
P("\n-- finer margins (all 15 pools on the menu)")
for mode in ("signal", "exit"):
    for costs in (True, False):
        for m in (0, .05, .10, .15, .25, .35, .50, .75, 1.0):
            by, _, nsw = walk(ALL, costs, m, mode); rec(f"today|{mode}|{'with costs' if costs else 'plain'}|margin {int(m*100)}", by, nsw)
P("\n-- the rule signal|with costs|margin 25 with ONE pool taken off the menu")
for c in ALL[1:]:
    by, _, nsw = walk([x for x in ALL if x != c], True, .25, "signal"); rec("without " + c, by, nsw)
P("\n-- smaller menus")
ADD = [c for c in ALL if c.startswith("four+")]; NOADD = [c for c in ALL if not c.startswith("four+")]
for nm, names in (("only the four and its sub-pools / other Leaders (no added book)", NOADD), ("only the four and four+one book", ["four"] + ADD), ("no p02_clock, no fade_switch_r002", [c for c in ALL if c not in ("four+p02_clock", "four+fade_switch_r002")]),
                  ("only four and four+p02_clock", ["four", "four+p02_clock"]), ("only four, three, leader, orb+pullback, singles", ["four", "three_no_noise", "leader_only", "orb+pullback", "orb_only", "pullback_only", "noise_only"])):
    for m in (.10, .25, .50):
        by, _, nsw = walk(names, True, m, "signal"); rec(f"{nm[:44]}|m{int(m*100)}", by, nsw)
P("\n-- the main rule, day by day")
by, used, nsw = walk(ALL, True, .25, "signal"); sc = K.save(HERE, "rule_today_leader_signal_costs_m25", by, "start each day as today's four; at every signal while the account is free, use the menu pool whose own paper account (with costs) is ahead so far today by 25 % over the pool in use", extra={"pools_used": {d: used[d] for d in DAYS}})
ratio = []
for x in sc["day_by_day"]:
    u = used[x["day"]]; r = (1 + x["day_pct"] / 100) / (1 + x["four_day_pct"] / 100); ratio.append((r, x["day"]))
    P(f"  {x['day']} {x['kind']:6s} rule {x['day_pct']:8.2f}% ({x['lost']}/{x['trades']} lost)  four {x['four_day_pct']:8.2f}% ({x['four_trades']} tr)  pools: " + "; ".join(f"{c} x{u.count(c)}" for c in dict.fromkeys(u)))
tot = math.prod(r for r, _ in ratio); srt = sorted(ratio, reverse=True)
P("  rule / four over 36 days: x%.2f ; without its best day (%s) x%.2f ; without best two x%.2f ; without best three x%.2f ; days above four %d, below %d, same %d" % (
    tot, srt[0][1], tot / srt[0][0], tot / srt[0][0] / srt[1][0], tot / srt[0][0] / srt[1][0] / srt[2][0], sum(r > 1 + 1e-9 for r, _ in ratio), sum(r < 1 - 1e-9 for r, _ in ratio), sum(abs(r - 1) <= 1e-9 for r, _ in ratio)))
P("  best 3 days for the rule:", [(d, round(r, 2)) for r, d in srt[:3]], "worst 3:", [(d, round(r, 2)) for r, d in srt[-3:]])
# by pool in use: trades, lost, compounded
agg = {}
for d in DAYS:
    for t in by[d]:
        a = agg.setdefault(t["pool"], [0, 0, 1.0]); a[0] += 1; a[1] += t["exit"] <= t["entry"]; a[2] *= t["exit"] / t["entry"]
P("  by pool in use (trades, lost, product of returns):", {k: (v[0], v[1], round(v[2], 2)) for k, v in agg.items()})
for d in ("2026-12-01", "2026-12-11", "2026-12-04", "2026-12-08", "2026-12-10"):
    P(f"\n  worked day {d}: rule")
    for t in by[d]: P(f"     {t['time_in']}->{t['time_out']} {t['src']:17s} {t['rr']} {t['entry']:7.2f}->{t['exit']:7.2f} {100*(t['exit']/t['entry']-1):+6.1f}%  pool in use: {t['pool']}") if len(by[d]) <= 30 else None
    if len(by[d]) > 30:
        for t in by[d][:8]: P(f"     {t['time_in']}->{t['time_out']} {t['src']:17s} {t['rr']} {t['entry']:7.2f}->{t['exit']:7.2f} {100*(t['exit']/t['entry']-1):+6.1f}%  pool in use: {t['pool']}")
        rest = by[d][8:]; P(f"     ... and {len(rest)} more trades, {sum(t['exit'] <= t['entry'] for t in rest)} lost, together x{math.prod(t['exit']/t['entry'] for t in rest):.3f}; by book: " + str({b: sum(t['src'] == b for t in rest) for b in dict.fromkeys(t['src'] for t in rest)}))
    P("   the four that day:")
    for t in K.four_days()[d]: P(f"     {t['time_in']}->{t['time_out']} {t['src']:17s} {t['rr']} {t['entry']:7.2f}->{t['exit']:7.2f} {100*(t['exit']/t['entry']-1):+6.1f}%")
json.dump(OUT, open(os.path.join(HERE, "summary2.json"), "w"), indent=1); P("done", round(time.time() - T0), "s")
