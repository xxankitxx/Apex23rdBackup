"""a02 baseline (13 Dec night). Today's account and three single books walked from 1,00,000 (common.walk rules),
the live-day check against data/paper/<day>.json "conductor", the 27 Oct / 17 Nov dependence, unaffordable trades
and lot sizes. Read-only on the repository; writes result.json here.   py -3.13 run.py"""
import json
import os
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C  # noqa: E402

t0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
LOT = C.LOT
DAYS, LIVE = C.days(), C.live_days()
# engine order: apex/engine/conductor.py REGIME_V4_BOOKS + v4_books (noise_brk last, live from 3 Dec)
POOL = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
CAP_RS = 50_00_000.0          # rough limit: premium one trade could fill
BIG_DAYS = ("2026-10-27", "2026-11-17")


def walk_x(trades_by_day, dlist=None, cap_premium=None):
    """common.walk, plus: the unaffordable trades listed, and an optional cap on the premium a trade may use."""
    cap, peak, dd = C.START, C.START, 0.0
    rows, skipped, days_tab = [], [], []
    for d in (dlist or DAYS):
        c0, n, lost = cap, 0, 0
        for t in trades_by_day.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            budget = cap if cap_premium is None else min(cap, cap_premium)
            lots = int(budget // (e * LOT)) if e > 0 else 0
            if lots < 1:
                skipped.append({"day": d, "time_in": t.get("time_in"), "book": t.get("src") or t.get("book"),
                                "side": t.get("rr"), "strike": t.get("strike"), "entry": e, "exit": x,
                                "ret_pct": float(t["ret_pct"]), "money_then": round(cap, 2),
                                "one_lot_cost": round(e * LOT, 2)})
                continue
            pnl = lots * LOT * (x - e)
            cap += pnl
            n += 1; lost += pnl <= 0
            peak = max(peak, cap); dd = min(dd, cap / peak - 1.0)
            rows.append({"day": d, "time_in": t.get("time_in"), "time_out": t.get("time_out"),
                         "book": t.get("src") or t.get("book"), "side": t.get("rr"), "strike": t.get("strike"),
                         "entry": e, "exit": x, "lots": lots, "premium_rs": round(lots * LOT * e, 2),
                         "ret_pct": round(float(t["ret_pct"]), 3), "pnl_rs": round(pnl, 2), "money_after": round(cap, 2)})
        days_tab.append({"day": d, "src": "live" if d in LIVE else "replay", "start_rs": round(c0, 2), "end_rs": round(cap, 2),
                         "day_pct": round(100.0 * (cap / c0 - 1.0), 2) if c0 > 0 else 0.0, "trades": n, "lost": lost})
    n = len(rows)
    lost = sum(r["pnl_rs"] <= 0 for r in rows)
    dp = [r["day_pct"] for r in days_tab]
    big = max(rows, key=lambda r: r["premium_rs"]) if rows else None
    summ = {"end_rs": round(cap, 2), "trades": n, "lost": lost, "won": n - lost, "unaffordable": len(skipped),
            "up_days": sum(v > 0 for v in dp), "down_days": sum(v < 0 for v in dp), "flat_days": sum(v == 0 for v in dp),
            "worst_day_pct": min(dp), "best_day_pct": max(dp), "max_drawdown_pct": round(100.0 * dd, 2),
            "largest_lots": max((r["lots"] for r in rows), default=0),
            "largest_premium_rs": big["premium_rs"] if big else 0,
            "largest_premium_trade": big,
            "trades_over_50_lakh_premium": sum(r["premium_rs"] > CAP_RS for r in rows)}
    return summ, rows, days_tab, skipped


def acct_by_day(pool, dlist=None):
    return {d: C.account_trades(d, list(pool)) for d in (dlist or DAYS)}


def book_by_day(b, dlist=None):
    return {d: [dict(t, src=t.get("src") or b) for t in C.book_trades(d, b)] for d in (dlist or DAYS)}


res = {"pool_engine_order": POOL, "rough_fill_limit_rs": CAP_RS,
       "note": "1,00,000 start, whole lots of 65, all-in, money carried trade to trade and day to day, no charges, "
               "no lot limit (common.walk). The account = the pool under the live rules (common.account_trades)."}

# ---- 1 & 2: account, c20_9y, ts_c20_9y, best single book
ACC = acct_by_day(POOL)
check, _ = C.walk_pool(POOL)
walks = {"account": walk_x(ACC)}
for b in ("c20_9y", "ts_c20_9y"):
    walks[b] = walk_x(book_by_day(b))
ends = {b: C.walk_book(b)[0]["end_rs"] for b in C.books()}
best = max(ends, key=ends.get)
walks["best_single_book"] = walk_x(book_by_day(best))
res["best_single_book_name"] = best
res["top5_books_end_rs"] = dict(sorted(ends.items(), key=lambda x: -x[1])[:5])
res["check_common_walk_pool_end_rs"] = round(check["end_rs"], 2)
res["walks"] = {k: {"summary": v[0], "ledger": v[1], "day_table": v[2], "unaffordable_trades": v[3]} for k, v in walks.items()}

# ---- 3: live days, walk vs the real paper account ("conductor" in data/paper/<day>.json)
def key(t):
    return (t.get("src") or t.get("book"), t.get("rr"), float(t.get("strike") or 0), round(float(t.get("entry")), 2))


live_cmp = []
paper_by_day = {}
for d in LIVE:
    p = json.load(open(os.path.join(C.ROOT, "data", "paper", f"{d}.json"), encoding="utf-8"))["conductor"]
    pt = sorted(p.get("trades") or [], key=lambda t: t.get("t_in") or 0)
    paper_by_day[d] = pt
    st = ACC[d]
    pk = {key(t): t for t in pt}; sk = {key(t): t for t in st}
    both = [k for k in sk if k in pk]
    # looser: same book, side, strike, time within 60 s (a different fill price)
    loose = []
    for k, t in sk.items():
        if k in pk:
            continue
        for k2, u in pk.items():
            if k2 in sk or k2[:3] != k[:3]:
                continue
            if abs(float(u.get("t_in") or 0) - float(t.get("t_in") or 0)) <= 60:
                loose.append((k, k2))
    lk_s = {a for a, _ in loose}; lk_p = {b for _, b in loose}

    def comp(ts):
        c = 1.0
        for t in ts:
            c *= 1 + float(t["ret_pct"]) / 100
        return round(100 * (c - 1), 2)
    row = {"day": d, "paper_trades": len(pt), "walk_trades": len(st), "same_trade": len(both),
           "same_but_other_price": len(loose),
           "paper_only": [{"time_in": t.get("time_in"), "book": t.get("src"), "side": t.get("rr"), "strike": t.get("strike"),
                           "entry": t.get("entry"), "exit": t.get("exit"), "ret_pct": t.get("ret_pct"), "reason": t.get("reason")}
                          for k, t in pk.items() if k not in sk and k not in lk_p],
           "walk_only": [{"time_in": t.get("time_in"), "book": t.get("src"), "side": t.get("rr"), "strike": t.get("strike"),
                          "entry": t.get("entry"), "exit": t.get("exit"), "ret_pct": t.get("ret_pct"), "reason": t.get("reason")}
                         for k, t in sk.items() if k not in pk and k not in lk_s],
           "price_diffs": [{"book": a[0], "side": a[1], "strike": a[2], "walk_entry": a[3], "paper_entry": b[3],
                            "walk_ret": sk[a]["ret_pct"], "paper_ret": pk[b]["ret_pct"]} for a, b in loose],
           "paper_day_pct_from_1L": comp(pt), "walk_day_pct_from_1L": comp(st),
           "paper_end_capital_in_file": p.get("capital")}
    live_cmp.append(row)
res["live_comparison"] = live_cmp
pw = walk_x(paper_by_day, LIVE)
ww = walk_x(ACC, LIVE)
res["live10_chained"] = {"paper_account_walked": pw[0], "offline_walk": ww[0],
                         "paper_day_table": pw[2], "walk_day_table": ww[2]}

# ---- 4: 27 Oct and 17 Nov
dep = {}
for name, drop in (("all 36 days", ()), ("without 27 Oct", ("2026-10-27",)), ("without 17 Nov", ("2026-11-17",)),
                   ("without both", BIG_DAYS)):
    dl = [d for d in DAYS if d not in drop]
    dep[name] = {"account": walk_x(ACC, dl)[0]["end_rs"], "c20_9y": walk_x(book_by_day("c20_9y"), dl)[0]["end_rs"],
                 "ts_c20_9y": walk_x(book_by_day("ts_c20_9y"), dl)[0]["end_rs"],
                 best: walk_x(book_by_day(best), dl)[0]["end_rs"]}
res["big_day_dependence"] = dep

# ---- 5: capped at Rs 50 lakh premium a trade
capd = {}
for k, src in (("account", ACC), ("c20_9y", book_by_day("c20_9y")), ("ts_c20_9y", book_by_day("ts_c20_9y")),
               (best, book_by_day(best))):
    s = walk_x(src, cap_premium=CAP_RS)[0]
    capd[k] = {"end_rs": s["end_rs"], "trades": s["trades"], "lost": s["lost"], "unaffordable": s["unaffordable"]}
res["capped_50_lakh_premium"] = capd
acc_rows = walks["account"][1]
first_over = next((r for r in acc_rows if r["premium_rs"] > CAP_RS), None)
res["account_first_trade_over_50_lakh"] = first_over
res["account_trades_over_50_lakh"] = [r for r in acc_rows if r["premium_rs"] > CAP_RS]
res["runtime_s"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(HERE, "result.json"), "w", encoding="utf-8"), indent=1, default=str)


# ---- 3b: the same 10 days with the pool that was live on each day (V3 30 Nov-1 Dec, V4 without noise_brk 2 Dec)
THEN = {"2026-11-30": ["spot_orb45", "apex_edge"], "2026-12-01": ["spot_orb45", "apex_edge"],
        "2026-12-02": ["ts_c20_9y", "spot_orb45", "apex_edge"]}
then = {d: C.account_trades(d, THEN.get(d, POOL)) for d in LIVE}
mism = 0
for d in LIVE:
    a, p = then[d], paper_by_day[d]
    if len(a) != len(p):
        mism += max(len(a), len(p))
        continue
    for x, y in zip(a, p):
        if (x["src"], x["rr"], x["strike"], x["entry"], x["exit"], x["time_in"]) != (y["src"], y["rr"], y["strike"], y["entry"], y["exit"], y["time_in"]):
            mism += 1
tw = walk_x(then, LIVE)
res["live10_with_pool_then_in_force"] = {"pool_by_day": {d: THEN.get(d, POOL) for d in LIVE}, "trade_rows_not_matching_paper": mism,
                                         "walk": tw[0], "day_table": tw[2]}
print("then-rules walk", C.inr(tw[0]["end_rs"]), tw[0]["trades"], "mismatch", mism)
ad = walks["account"][2]
res["account_top_days_by_rupees"] = sorted(({"day": r["day"], "gain_rs": round(r["end_rs"] - r["start_rs"], 2), "day_pct": r["day_pct"]} for r in ad), key=lambda r: -abs(r["gain_rs"]))[:8]
for r in res["account_top_days_by_rupees"]:
    print(r)
json.dump(res, open(os.path.join(HERE, "result.json"), "w", encoding="utf-8"), indent=1, default=str)

# ---- console summary
for k, v in walks.items():
    s = v[0]
    print(f"{k:18s} {C.inr(s['end_rs']):>20s} trades {s['trades']} lost {s['lost']} unaff {s['unaffordable']} "
          f"up {s['up_days']} down {s['down_days']} worst {s['worst_day_pct']:+.1f}% dd {s['max_drawdown_pct']:.1f}% "
          f"maxlots {s['largest_lots']} maxprem {C.inr(s['largest_premium_rs'])} >50L {s['trades_over_50_lakh_premium']}")
print("check", C.inr(check["end_rs"]), "best", best)
print("live chained: paper", C.inr(pw[0]["end_rs"]), pw[0]["trades"], "walk", C.inr(ww[0]["end_rs"]), ww[0]["trades"])
for r in live_cmp:
    print(r["day"], "paper", r["paper_trades"], f"{r['paper_day_pct_from_1L']:+.1f}%", "walk", r["walk_trades"],
          f"{r['walk_day_pct_from_1L']:+.1f}%", "same", r["same_trade"], "otherprice", r["same_but_other_price"],
          "paper_only", [(x['time_in'], x['book'], x['side'], x['ret_pct']) for x in r["paper_only"]],
          "walk_only", [(x['time_in'], x['book'], x['side'], x['ret_pct']) for x in r["walk_only"]])
for k, v in dep.items():
    print(k, {a: C.inr(b) for a, b in v.items()})
print("capped", {k: C.inr(v["end_rs"]) for k, v in capd.items()})
print("first >50L", first_over)
for k in ("account",):
    print("unaffordable", walks[k][3])
print("runtime", res["runtime_s"])
