"""12 Dec: (1) what the option did after each losing sale, (2) the Leader's losing entries under its other exits,
(3) what the account's rules refused and what it missed while holding, (4) the Breakout early-cut on trades the account did not take."""
import collections, os, pickle, sys
import numpy as np
sys.path.insert(0, r"D:\ApexOptions")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
T = pickle.load(open(os.path.join(OUT, "joined.pkl"), "rb")); P = pickle.load(open(os.path.join(OUT, "paths.pkl"), "rb")); A = pickle.load(open(os.path.join(OUT, "acct.pkl"), "rb"))
print("== 1. after a losing sale (bid over the next 30 minutes, % of the entry price)")
for bk in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk", None):
    rec = up5 = dn5 = n = back10 = 0; fin = []
    for i, t in enumerate(T):
        if not t["lost"] or (bk and t["src"] != bk): continue
        p = P[i]; b = p["bid"][p["n"] + 1: p["n"] + 1801].astype(float)
        if len(b) < 120: continue
        g = 100 * (b / t["entry"] - 1); n += 1
        rec += g.max() > 0; back10 += g.max() >= 10; up5 += g.max() >= t["ret"] + 5; dn5 += g.min() <= t["ret"] - 5; fin.append(g[-1] - t["ret"])
    print(f"  {bk or 'all four':10s} losers {n:3d}: back above the entry price {rec:3d}, reached +10 % {back10:3d}, fell 5 points further {dn5:3d}, 30 min later it stood {np.mean(fin):+5.1f} points from the sale on average (median {np.median(fin):+5.1f})")
print("\n== 2. the Leader's entries under its other exits (same entry second, same option)")
TW = ("c20_9y", "pgb_c20_9y", "st15_c20_9y", "rx_c20_9y", "tp_c20_9y", "lw_c20_9y", "fr_c20_9y", "pm_c20_9y")
allL = bestfix = 0; cnt = collections.Counter(); tw_sum = collections.defaultdict(float); tw_lost = collections.Counter(); nm = 0; ts_sum = 0.0
for t in T:
    if t["src"] != "ts_c20_9y": continue
    r = {}
    for b in TW:
        m = [x for x in A["books"][t["day"]].get(b, []) if x["key"] == t["key"] and abs(x["t_in"] - t["t_in"]) < 3]
        if m: r[b] = float(m[0]["ret_pct"])
    if len(r) < 5: continue
    nm += 1; ts_sum += t["ret"]
    for b, v in r.items(): tw_sum[b] += v; tw_lost[b] += v <= 0
    if t["lost"]:
        allL += 1; w = sum(v > 0 for v in r.values())
        cnt["lost under every exit" if w == 0 else "won under 1-2 other exits" if w <= 2 else "won under 3 or more other exits"] += 1
    else:
        l = sum(v <= 0 for v in r.values()); cnt["WINNER: lost under no other exit" if l == 0 else "WINNER: lost under some other exit"] += 1
print(f"  Leader account trades matched {nm}; ts result {ts_sum:+.1f}, lost {allL}")
for k, v in sorted(cnt.items()): print(f"   {k:40s} {v}")
for b in TW: print(f"   {b:12s} same entries: sum {tw_sum[b]:+8.1f} lost {tw_lost[b]}")
print("\n== 3. the account's refusals and misses (the twin's log)")
ref = collections.defaultdict(list); occ = collections.defaultdict(list)
for d, r in A["res"].items():
    for ev in r["log"]:
        bt = [x for x in A["books"][d].get(ev.get("book"), []) if x["key"] == ev.get("key") and abs((x.get("trigger_t") or x["t_in"]) - ev["t"]) < 6]
        ret = float(bt[0]["ret_pct"]) if bt else None
        if ev["event"] == "rule_block":
            w = str(ev.get("why")); w = "same side after the leader's loss" if "same side" in w else "falling knife (pullback)" if "knife" in w else "price level just rejected" if "level" in w or "rejection" in w.lower() else w[:50]
            ref[w].append(ret)
        elif ev["event"] == "occupied":
            held = [t for t in T if t["day"] == d and t["t_in"] <= ev["t"] <= t["t_out"]]
            occ[(ev["book"], "while holding a loser" if held and held[0]["lost"] else "while holding a winner")].append((ret, held[0] if held else None, ev))
for w, v in ref.items():
    k = [x for x in v if x is not None]
    print(f"  refused: {w:36s} {len(v):3d} (outcome known {len(k)}): would have lost {sum(x <= 0 for x in k)}, won {sum(x > 0 for x in k)}, sum {sum(k):+.1f}")
for w, v in sorted(occ.items()):
    k = [x[0] for x in v if x[0] is not None]
    print(f"  missed, account busy: {w[0]:10s} {w[1]:22s} {len(v):3d}: would have lost {sum(x <= 0 for x in k)}, won {sum(x > 0 for x in k)}, sum {sum(k):+.1f}")
print("  missed while holding a LOSER, the signal on the OTHER side from the held trade:")
for bk in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"):
    v = [(r, h, ev) for (b, w), vv in occ.items() if b == bk and "loser" in w for r, h, ev in vv if r is not None and h and ev["key"].split("|")[-1] != h["rr"]]
    if v: print(f"    {bk:10s} {len(v)}: would have lost {sum(r <= 0 for r, _, _ in v)}, won {sum(r > 0 for r, _, _ in v)}, sum {sum(r for r, _, _ in v):+.1f}; the held losers ended {sum(h['ret'] for _, h, _ in v):+.1f}")
pickle.dump({"occ": {k: [(r, h and (h['day'], h['t_in'], h['ret'], h['src'], h['rr'], h['key']), ev) for r, h, ev in v] for k, v in occ.items()}}, open(os.path.join(OUT, "occ.pkl"), "wb"))
