import sys, json, time, math
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C
from scipy.stats import spearmanr
t0 = time.time()
DAYS = C.days(); LIVE = C.live_days(); REP = [d for d in DAYS if d not in LIVE]
H1, H2 = DAYS[:18], DAYS[18:]
B = C.books()
ACC = ["ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk"]
def fam(b):
    if "c20_9" in b: return "Leader family"
    if b.startswith(("apex_edge", "edge_")): return "Pullback family"
    if b.startswith("spot_orb"): return "Opening-range family"
    if b == "noise_brk": return "Breakout book"
    if b.startswith("fade") or b == "orbfade": return "Fade family"
    if b.startswith(("p02_", "p05_")): return "Forecast family"
    if b.startswith("t28_"): return "t28 family"
    return "other shadow book"
def slim(s):
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items() if k != "per_day_pct"}
table = {}
for b in B:
    s_all, _ = C.walk_book(b)
    s_rep, _ = C.walk_book(b, REP); s_live, _ = C.walk_book(b, LIVE)
    s_h1, _ = C.walk_book(b, H1); s_h2, _ = C.walk_book(b, H2)
    table[b] = {"family": fam(b), "all36": slim(s_all), "replay26": slim(s_rep), "live10": slim(s_live),
                "first18": slim(s_h1), "last18": slim(s_h2)}
# per-day: each book from 1,00,000 on that day alone
day_ret = {d: {} for d in DAYS}; day_tr = {d: {} for d in DAYS}
for d in DAYS:
    for b in B:
        s, _ = C.walk_book(b, [d]); day_ret[d][b] = s["end_rs"] / 1000.0 - 100.0; day_tr[d][b] = s["trades"]
per_day = []; lead_n = {b: 0 for b in B}; top3_n = {b: 0 for b in B}; lead_fam = {}
for d in DAYS:
    r = day_ret[d]; order = sorted(B, key=lambda b: -r[b])
    rank = {b: 1 + sum(1 for o in B if r[o] > r[b]) for b in B}
    top = r[order[0]]; tied = [b for b in B if abs(r[b] - top) < 1e-9]
    for b in tied: lead_n[b] += 1.0 / len(tied)
    for b in B:
        if rank[b] <= 3: top3_n[b] += 1
    f = fam(order[0]) if len({fam(b) for b in tied}) == 1 else "/".join(sorted({fam(b) for b in tied}))
    lead_fam[f] = lead_fam.get(f, 0) + 1
    per_day.append({"day": d, "src": "live" if d in LIVE else "replay",
        "leader": order[0], "leader_ret_pct": round(top, 2), "leader_tied_with": [b for b in tied if b != order[0]],
        "second": order[1], "second_ret_pct": round(r[order[1]], 2), "third": order[2], "third_ret_pct": round(r[order[2]], 2),
        "books_up": sum(r[b] > 0 for b in B), "books_down": sum(r[b] < 0 for b in B), "books_flat_or_no_trade": sum(r[b] == 0 for b in B),
        "account_books": {b: {"rank": rank[b], "ret_pct": round(r[b], 2), "trades": day_tr[d][b]} for b in ACC}})
# rank correlations (end rupees, Spearman)
def rc(k1, k2):
    a = [table[b][k1]["end_rs"] for b in B]; c = [table[b][k2]["end_rs"] for b in B]
    rho, p = spearmanr(a, c); return {"rho": round(float(rho), 3), "p": float(f"{p:.3g}")}
corr = {"first18_vs_last18": rc("first18", "last18"), "replay26_vs_live10": rc("replay26", "live10")}
# top-20 overlap between halves
def topn(k, n=20): return [b for b in sorted(B, key=lambda b: -table[b][k]["end_rs"])][:n]
overlap = {"top20_first18_also_top20_last18": len(set(topn("first18")) & set(topn("last18"))),
           "top20_replay_also_top20_live": len(set(topn("replay26")) & set(topn("live10"))),
           "top10_first18": topn("first18", 10), "top10_last18": topn("last18", 10),
           "top10_replay26": topn("replay26", 10), "top10_live10": topn("live10", 10)}
# leaders in each half
def leads(ds): 
    c = {}
    for p in per_day:
        if p["day"] in ds: c[p["leader"]] = c.get(p["leader"], 0) + 1
    return dict(sorted(c.items(), key=lambda x: -x[1]))
# exit-twin check: share of each top book's entries matching c20_9y's (day, minute in, side, strike)
def keys(b):
    return {(d, (t.get("time_in") or "")[:5], t.get("rr"), t.get("strike")) for d in DAYS for t in C.book_trades(d, b)}
ref = keys("c20_9y")
overall = sorted(B, key=lambda b: -table[b]["all36"]["end_rs"])
twin = {}
for b in overall[:15]:
    k = keys(b); twin[b] = {"trades_keys": len(k), "share_same_entry_as_c20_9y": round(len(k & ref) / max(1, len(k)), 3)}
fam_count = {}
for b in B: fam_count[fam(b)] = fam_count.get(fam(b), 0) + 1
res = {"note": "1,00,000 start, whole lots, all-in, carried day to day (common.walk). Day leader = highest return when every book starts that day from 1,00,000. Ties share the lead count.",
       "days": DAYS, "live_days": LIVE, "first18": H1, "last18": H2,
       "per_book": {b: table[b] for b in overall},
       "overall_order": overall,
       "per_day": per_day,
       "lead_count": {b: round(v, 2) for b, v in sorted(lead_n.items(), key=lambda x: -x[1]) if v > 0},
       "top3_count": {b: v for b, v in sorted(top3_n.items(), key=lambda x: -x[1]) if v > 0},
       "leader_family_count": lead_fam, "books_per_family": fam_count,
       "leaders_first18": leads(H1), "leaders_last18": leads(H2), "leaders_replay": leads(REP), "leaders_live": leads(LIVE),
       "rank_correlation": corr, "overlap": overlap, "exit_twin_check_top15": twin,
       "runtime_s": round(time.time() - t0, 1)}
json.dump(res, open("result.json", "w"), indent=1, default=str)
print("done", res["runtime_s"])
