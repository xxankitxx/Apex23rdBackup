"""a07 run 3 (short, the machine is loaded): the best rule's checks, the hindsight builds, the saved files."""
import sys, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sched import *
t0 = time.time(); K.four_days(); rows = []; keep = {}
def add(name, kind, wset, tn, edges, lists, plain=False):
    lists = [l or list(FOUR) for l in lists]
    r, by, sc = card(name, kind, wset, tn, edges, lists, plain); rows.append(r); keep[name] = (by, r); print(short(r), flush=True); print("      ", r["lists"], flush=True)
def astats(train, edges):
    g = {}
    for d in train:
        for t in K.four_days()[d]:
            g.setdefault((t["src"], widx(edges, tod(t["trigger_t"]))), []).append(float(t["ret_pct"]))
    return g
def wstats(train, edges):
    g = {}
    for d in train:
        for t in K.trades(d):
            g.setdefault((t["book"], widx(edges, tod(t["_tr"]))), []).append(float(t["ret_pct"]))
    return g
def inout(train, edges, thr=0.0, mn=3, G=None):
    g = (G or astats)(train, edges); nW = len(edges) - 1
    return [[b for b in FOUR if not (len(g.get((b, w), [])) >= mn and sum(g[(b, w)]) / len(g[(b, w)]) <= thr)] for w in range(nW)]
E4 = WINSETS["4w"]
add("today's four (no clock)", "baseline", "-", "-", E4, [list(FOUR)] * 4)
for thr in (-1.0, 0.0, 1.0):
    add(f"A acct avg>{thr} 4w built first18", "A four in/out by the account's own record", "4w", "first18", E4, inout(K.H1, E4, thr))
L0 = inout(K.H1, E4)
for w in range(4):
    for b in FOUR:
        if b not in L0[w]:
            T = [list(FOUR) for _ in range(4)]; T[w] = [x for x in FOUR if x != b]
            add(f"A only drop {b} {wlabels(E4)[w]}", "A one single drop of the rule", "4w", "first18", E4, T)
            T = [list(l) for l in L0]; T[w] = [x for x in FOUR if x in L0[w] or x == b]
            add(f"A rule without the drop of {b} {wlabels(E4)[w]}", "A the rule minus one drop", "4w", "first18", E4, T)
for nm, ed in (("09:45/11:30/13:00", ["09:15", "09:45", "11:30", "13:00", "15:30"]), ("10:15/12:30/14:00", ["09:15", "10:15", "12:30", "14:00", "15:30"]),
               ("10:30/12:00/13:30", ["09:15", "10:30", "12:00", "13:30", "15:30"]), ("10:00/11:30/13:30", ["09:15", "10:00", "11:30", "13:30", "15:30"])):
    ed = [hm(x) for x in ed]
    add(f"A acct avg>0 edges {nm} built first18", "A same rule, clock edges moved", "4w moved", "first18", ed, inout(K.H1, ed))
for wn in ("2w@12:00", "4w", "6w"):
    ed = WINSETS[wn]
    for tn, tr in (("all36 (hindsight)", K.DAYS), ("last18 (reverse)", K.H2)):
        add(f"A acct avg>0 {wn} built {tn}", "A four in/out by the account's own record", wn, tn, ed, inout(tr, ed))
        if wn == "4w": add(f"A alone avg>0 {wn} built {tn}", "A four in/out by each book's own paper record", wn, tn, ed, inout(tr, ed, G=wstats))
ed = E4; g = wstats(K.DAYS, ed); f_ = lambda b, w: (sum(g[(b, w)]) / len(g[(b, w)])) if len(g.get((b, w), [])) >= 15 else -1e9
out = [b for b in K.BOOKS if b not in V4]
add("B four+1 last [avg,n>=15] 4w built all36 (hindsight)", "B four + one outside book per window", "4w", "all36 (hindsight)", ed, [FOUR + [max(out, key=lambda b: f_(b, w))] for w in range(4)])
add("C best3 [avg,n>=15] 4w built all36 (hindsight)", "C best three books per window", "4w", "all36 (hindsight)", ed, [sorted(K.BOOKS, key=lambda b: f_(b, w), reverse=True)[:3] for w in range(4)])
for mn_days in (10, 18):
    by = {}
    for i, d in enumerate(K.DAYS):
        L = inout(K.DAYS[:i], E4) if i >= mn_days else [list(FOUR)] * 4
        L = [l or list(FOUR) for l in L]; by[d] = run_day(d, E4, L)
    sc = K.evaluate(by)
    r = {"name": f"A acct avg>0 4w rebuilt every morning from all earlier days (after {mn_days})", "kind": "A walk-forward", "windows": "4w", "built_on": "earlier days only"}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"): r[k] = sc[k]
    r["real_costs_last18"] = K._walk(by, K.H2, 0.005, 25e5)[0]
    dd = sc["day_by_day"]; bw = lambda dl: [sum(x["day_pct"] > x["four_day_pct"] + 1e-9 for x in dd if x["day"] in dl), sum(x["day_pct"] < x["four_day_pct"] - 1e-9 for x in dd if x["day"] in dl)]
    r["better_worse_all36"] = bw(K.DAYS); r["better_worse_last18"] = bw(K.H2); r["better_worse_live10"] = bw(K.LIVE); r["better_worse_first18"] = bw(K.H1)
    for nm, dl in (("all36", K.DAYS), ("last18", K.H2), ("live10", K.LIVE)): r["vs_four_" + nm] = versus_four(by, dl)
    rows.append(r); keep[r["name"]] = (by, r); print(short(r), flush=True)
json.dump(rows, open(os.path.join(HERE, "summary_run3.json"), "w"), indent=1, default=str)
best = "A acct avg>0.0 4w built first18"
K.save(HERE, "best1_four_in_out_4windows_built_first18", keep[best][0], "Today's four; per clock window a member is left off the list when the account's own trades from that member in that window averaged a loss on the first 18 days. Lists: " + json.dumps(keep[best][1]["lists"]), extra=keep[best][1])
n2 = "A acct avg>0 4w rebuilt every morning from all earlier days (after 18)"
K.save(HERE, "best2_four_in_out_4windows_rebuilt_every_morning", keep[n2][0], "Same rule, lists rebuilt every morning from the four's account record of all earlier days (from the 19th day).", extra=keep[n2][1])
n3 = "A acct avg>0 6w built first18"
r6, by6, _ = card(n3, "A", "6w", "first18", WINSETS["6w"], [l or list(FOUR) for l in inout(K.H1, WINSETS["6w"])])
K.save(HERE, "best3_four_in_out_6windows_built_first18", by6, "Same rule on six windows, built on the first 18 days. Lists: " + json.dumps(r6["lists"]), extra=r6)
n4 = "A acct avg>0 4w built all36 (hindsight)"
K.save(HERE, "hindsight_four_in_out_4windows_built_all36", keep[n4][0], "HINDSIGHT: same rule built on all 36 days. Lists: " + json.dumps(keep[n4][1]["lists"]), extra=keep[n4][1])
print(r6["lists"]); print("no big days: rule", keep[best][1]["no_big_days"], "four", K.evaluate(K.four_days())["no_big_days"])
print("costs last18: rule", keep[best][1]["real_costs_last18"]["end_rs"], "live", keep[best][1]["real_costs_live10"]["end_rs"], "| four", rows[0]["real_costs_last18"]["end_rs"], rows[0]["real_costs_live10"]["end_rs"])
print("vs four", {k: v for k, v in keep[best][1].items() if k.startswith(("vs_four", "clock_ref", "better"))})
sc = K.evaluate(keep[best][0])
for d in K.LIVE:
    x = next(x for x in sc["day_by_day"] if x["day"] == d); print("==", d, "rule", x["day_pct"], "four", x["four_day_pct"])
    for nm, by in (("rule", keep[best][0]), ("four", K.four_days())):
        print("  ", nm, [(t["src"], t["time_in"][:5], t["time_out"][:5], t["rr"], round(float(t["ret_pct"]), 1)) for t in by[d]])
print("done", round(time.time() - t0), "s")
