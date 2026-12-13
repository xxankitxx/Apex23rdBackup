"""a04: conductors of three and four books under the live rules, 1,00,000 start (BRIEF.md). py -3.13 run.py"""
import sys, json, time, itertools
from datetime import datetime
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec\a04_triples")
import fast as F, common as C
from apex import config
t0 = time.time()
DAYS, LIVE = F.DAYS, F.LIVE
ACC = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
def log(*a):
    print(f"[{time.time()-t0:7.0f}s]", *a, flush=True)
def slim(s):
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items() if k != "per_day_pct"}

# 1. solo
solo = {b: C.walk_book(b)[0] for b in C.books()}
solo_live = {b: C.walk_book(b, LIVE)[0] for b in C.books()}
rank = sorted(solo, key=lambda b: -solo[b]["end_rs"])
SL = rank[:30] + [b for b in ACC if b not in rank[:30]]
SL = sorted(SL, key=lambda b: -solo[b]["end_rs"])          # priority = solo result
best1 = rank[0]
log("shortlist", len(SL), "best single", best1, C.inr(solo[best1]["end_rs"]))

cache = {}
def ev(pool):
    pool = tuple(pool)
    if pool not in cache:
        tr = {d: F.day_account(d, list(pool))["trades"] for d in DAYS}
        s, _ = C.walk(tr, dlist=DAYS); sl, _ = C.walk(tr, dlist=LIVE)
        cache[pool] = (s, sl)
    return cache[pool]
acc_s, acc_l = ev(ACC)
log("account", C.inr(acc_s["end_rs"]), acc_s["trades"], acc_s["lost"])

# 2. every triple
tri = {}
for c in itertools.combinations(SL, 3):
    tri[c] = ev(c)
    if len(tri) % 500 == 0:
        log("triples", len(tri))
log("triples done", len(tri))
top50 = sorted(tri, key=lambda c: -tri[c][0]["end_rs"])[:50]
def best_sub_triple(q):
    subs = [tuple(sorted(s, key=SL.index)) for s in itertools.combinations(q, 3)]
    return max(subs, key=lambda s: tri[s][0]["end_rs"])

# 3. quads
quads = {}
for c in top50:
    for x in SL:
        if x in c:
            continue
        for where, q in (("front", (x,) + c), ("end", c + (x,))):
            if q not in quads:
                quads[q] = {"base": c, "added": x, "where": where, "res": ev(q)}
    log("quads", len(quads))
log("quads done", len(quads))

def row(pool, res, extra=None):
    s, sl = res
    r = {"books": list(pool), "end_rs": round(s["end_rs"]), "end": C.inr(s["end_rs"]), "trades": s["trades"],
         "lost": s["lost"], "won": s["won"], "down_days": s["down_days"], "up_days": s["up_days"],
         "worst_day_pct": round(s["worst_day_pct"], 1), "max_drawdown_pct": round(s["max_drawdown_pct"], 1),
         "live10_end_rs": round(sl["end_rs"]), "live10_trades": sl["trades"], "live10_lost": sl["lost"],
         "live10_down_days": sl["down_days"], "live10_up_days": sl["up_days"],
         "beats_best_single": s["end_rs"] > solo[best1]["end_rs"], "beats_account": s["end_rs"] > acc_s["end_rs"],
         "live10_beats_best_single": sl["end_rs"] > solo_live[best1]["end_rs"],
         "live10_beats_account": sl["end_rs"] > acc_l["end_rs"]}
    r.update(extra or {})
    return r

top_tri = [row(c, tri[c]) for c in sorted(tri, key=lambda c: -tri[c][0]["end_rs"])[:30]]
qsorted = sorted(quads, key=lambda q: -quads[q]["res"][0]["end_rs"])
top_quad = []
for q in qsorted[:30]:
    Q = quads[q]; bs = best_sub_triple(q)
    top_quad.append(row(q, Q["res"], {"built_from": list(Q["base"]), "added": Q["added"], "added_at": Q["where"],
                                      "base_triple_end_rs": round(tri[Q["base"]][0]["end_rs"]),
                                      "best_sub_triple": list(bs), "best_sub_triple_end_rs": round(tri[bs][0]["end_rs"])}))

# 4. does adding a book cost money?
n_all = len(quads)
worse_base = [q for q in quads if quads[q]["res"][0]["end_rs"] < tri[quads[q]["base"]][0]["end_rs"]]
worse_best = [q for q in quads if quads[q]["res"][0]["end_rs"] < tri[best_sub_triple(q)][0]["end_rs"]]
worse_base_live = [q for q in quads if quads[q]["res"][1]["end_rs"] < tri[quads[q]["base"]][1]["end_rs"]]
by_where = {w: [sum(1 for q in worse_base if quads[q]["where"] == w), sum(1 for q in quads if quads[q]["where"] == w)] for w in ("front", "end")}
log("worse than base", len(worse_base), "worse than best sub", len(worse_best))

IST = config.IST
def hm(t):
    return datetime.fromtimestamp(float(t), IST).strftime("%H:%M:%S")

def why(q):
    """day by day, the triple's trades the quad did not take, and what the quad held at that second"""
    Q = quads[q]; c, x = Q["base"], Q["added"]
    out = []
    for d in DAYS:
        a = F.day_account(d, list(q)); b = F.day_account(d, list(c))
        if abs(a["ret_day_pct"] - b["ret_day_pct"]) < 1e-9:
            continue
        ka = {(t["src"], t["t_in"]) for t in a["trades"]}
        for m in b["trades"]:
            if (m["src"], m["t_in"]) in ka:
                continue
            hold = next((t for t in a["trades"] if float(t["trigger_t"]) <= float(m["trigger_t"]) <= float(t["t_out"])), None)
            out.append({"day": d, "missed_book": m["src"], "missed_trigger": hm(m["trigger_t"]), "missed_in": hm(m["t_in"]),
                        "missed_out": hm(m["t_out"]), "missed_ret_pct": m["ret_pct"],
                        "busy_with": hold["src"] if hold else None, "busy_in": hm(hold["t_in"]) if hold else None,
                        "busy_out": hm(hold["t_out"]) if hold else None, "busy_ret_pct": hold["ret_pct"] if hold else None,
                        "busy_is_added_book": bool(hold and hold["src"] == x),
                        "quad_day_pct": a["ret_day_pct"], "triple_day_pct": b["ret_day_pct"]})
    return out

# reasons over every costly quad (vs the triple it was built from)
cause = {"busy_in_added_books_worse_trade": 0, "busy_in_added_books_better_trade": 0, "busy_other": 0, "not_busy_rule_or_lots": 0}
reasons = {}
for q in worse_base:
    rs = why(q); reasons[q] = rs
    for r in rs:
        if r["busy_is_added_book"]:
            cause["busy_in_added_books_worse_trade" if r["busy_ret_pct"] < r["missed_ret_pct"] else "busy_in_added_books_better_trade"] += 1
        elif r["busy_with"]:
            cause["busy_other"] += 1
        else:
            cause["not_busy_rule_or_lots"] += 1
log("reasons done", cause)
# cleaner: on each day the quad did worse than the triple it was built from, what was the FIRST difference?
def first_diff(q):
    Q = quads[q]; c, x = Q["base"], Q["added"]; out = []
    for d in DAYS:
        a = F.day_account(d, list(q)); b = F.day_account(d, list(c))
        if a["ret_day_pct"] >= b["ret_day_pct"] - 1e-9:
            continue
        ta, tb = a["trades"], b["trades"]
        i = 0
        while i < min(len(ta), len(tb)) and (ta[i]["src"], ta[i]["t_in"]) == (tb[i]["src"], tb[i]["t_in"]):
            i += 1
        qa = ta[i] if i < len(ta) else None; tm = tb[i] if i < len(tb) else None
        if qa is not None and qa["src"] == x and tm is not None and float(tm["trigger_t"]) <= float(qa["t_out"]):
            k = "added book's trade held the account when a triple trade fired (or beat it on the same second)"
            k += ": added trade did worse" if float(qa["ret_pct"]) < float(tm["ret_pct"]) else ": added trade did better, day lost later"
        elif qa is not None and qa["src"] == x:
            k = "added book's extra trade, nothing displaced" + (" (it lost)" if float(qa["ret_pct"]) <= 0 else " (it won, later trades changed)")
        else:
            k = "no added-book trade first: admission changed (leader place or same-side rule)"
        out.append(k)
    return out
first = {}
day_n = 0
for q in worse_base:
    for k in first_diff(q):
        first[k] = first.get(k, 0) + 1; day_n += 1
log("first differences", day_n, first)
# examples: the costliest live-day and replay-day displacement among the top-30 quads' and the costly ones
cands = []
for q, rs in reasons.items():
    cost = tri[quads[q]["base"]][0]["end_rs"] - quads[q]["res"][0]["end_rs"]
    for r in rs:
        if r["busy_is_added_book"] and r["busy_ret_pct"] < r["missed_ret_pct"]:
            cands.append((r["missed_ret_pct"] - r["busy_ret_pct"], q, r, cost))
cands.sort(key=lambda z: -z[0])
ex, seen = [], set()
for gap, q, r, cost in cands:
    key = (r["day"], r["busy_with"], r["missed_book"])
    if key in seen:
        continue
    want_live = r["day"] in LIVE
    if len(ex) == 0 or (len(ex) == 1 and want_live != (ex[0]["day"] in LIVE)):
        ex.append(dict(r, quad=list(q), base_triple=list(quads[q]["base"]), quad_end_rs=round(quads[q]["res"][0]["end_rs"]),
                       triple_end_rs=round(tri[quads[q]["base"]][0]["end_rs"]))); seen.add(key)
    if len(ex) == 2:
        break
live_ex = [dict(r, quad=list(q), base_triple=list(quads[q]["base"])) for gap, q, r, cost in cands if r["day"] in LIVE][:5]

res = {"made": "13 Dec 2026, a04_triples, rerun after both common.py fixes (lead=/extra= admission; spot_in and signal_trig restored, trades_full.pkl)", "start_rs": 100000, "shortlist": SL,
       "shortlist_solo": {b: {"end_rs": round(solo[b]["end_rs"]), "trades": solo[b]["trades"], "lost": solo[b]["lost"],
                              "live10_end_rs": round(solo_live[b]["end_rs"])} for b in SL},
       "best_single": {"book": best1, "end_rs": round(solo[best1]["end_rs"]), "live10_end_rs": round(solo_live[best1]["end_rs"])},
       "account": row(ACC, (acc_s, acc_l)),
       "n_triples": len(tri), "n_quads": n_all,
       "triples_beating_account": sum(tri[c][0]["end_rs"] > acc_s["end_rs"] for c in tri),
       "triples_beating_best_single": sum(tri[c][0]["end_rs"] > solo[best1]["end_rs"] for c in tri),
       "quads_beating_account": sum(quads[q]["res"][0]["end_rs"] > acc_s["end_rs"] for q in quads),
       "triples_live10_beating_account": sum(tri[c][1]["end_rs"] > acc_l["end_rs"] for c in tri),
       "quads_live10_beating_account": sum(quads[q]["res"][1]["end_rs"] > acc_l["end_rs"] for q in quads),
       "top30_triples": top_tri, "top30_quads": top_quad,
       "cost_of_adding": {"quads": n_all, "worse_than_triple_built_from": len(worse_base),
                          "worse_than_best_sub_triple": len(worse_best),
                          "live10_worse_than_triple_built_from": len(worse_base_live),
                          "worse_by_position": by_where, "missed_triple_trades_by_cause_ALL_knock_on_counted": cause, "worse_days_first_difference": first, "worse_days_counted": day_n,
                          "examples": ex, "more_live_examples": live_ex},
       "seconds": round(time.time() - t0)}
json.dump(res, open(r"D:\ApexOptions\research\conductors13dec\a04_triples\result.json", "w", encoding="utf-8"), indent=1, default=str)
log("written")
