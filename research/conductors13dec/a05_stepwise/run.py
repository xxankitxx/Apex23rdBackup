"""a05: build the best pool one step at a time under the live rules (C.walk_pool), from 1,00,000.
Cached: a day's account trades depend only on the pool members that have trades that day, in order."""
import sys, json, time, itertools, random, os
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "result.json")
LOG = os.path.join(HERE, "progress.log")
T0 = time.time()
DAYS = C.days(); H1, H2 = DAYS[:18], DAYS[18:]; LIVE = C.live_days()
B = C.books()
D = C.load()
ACTIVE = {d: {b for b, tr in D[d]["books"].items() if tr} for d in DAYS}
TODAY = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
CACHE = {}
NEVAL = [0]


def log(*a):
    msg = f"[{time.time() - T0:7.0f}s] " + " ".join(str(x) for x in a)
    print(msg, flush=True)
    open(LOG, "a", encoding="utf-8").write(msg + "\n")


from apex.engine import conductor as COND
V4 = set(COND.REGIME_V4_BOOKS) | {COND.REGIME_NOISE_BOOK}


def lead_of(d, pool):
    """the leader's place exactly as common.account_trades picks it (13 Dec fix)"""
    names = [n for n in pool if n in D[d]["books"]]
    if COND.REGIME_V4_LEAD in names:
        return "<ts>"
    out4 = [n for n in names if n not in V4]
    return next((n for n in out4 if "c20_9" in n), out4[0] if out4 else None)


def day_trades(d, pool):
    key = tuple(b for b in pool if b in ACTIVE[d])
    if not key:
        return []
    k = (d, key, lead_of(d, pool))
    if k not in CACHE:
        CACHE[k] = C.account_trades(d, list(pool))
    return CACHE[k]


def ev(pool, dlist=DAYS):
    NEVAL[0] += 1
    s, _ = C.walk({d: day_trades(d, pool) for d in dlist}, dlist=dlist)
    return s


def slim(s):
    return {"end_rs": round(s["end_rs"]), "trades": s["trades"], "lost": s["lost"], "won": s["won"],
            "unaffordable": s["unaffordable"], "down_days": s["down_days"], "up_days": s["up_days"],
            "worst_day_pct": round(s["worst_day_pct"], 1), "max_drawdown_pct": round(s["max_drawdown_pct"], 1)}


def stepwise(start, dlist, label, cand=None):
    cand = cand or B
    pool = list(start)
    cur = ev(pool, dlist) if pool else {"end_rs": C.START, "trades": 0, "lost": 0, "won": 0, "unaffordable": 0,
                                        "down_days": 0, "up_days": 0, "worst_day_pct": 0.0, "max_drawdown_pct": 0.0}
    steps = [{"step": 0, "pool": list(pool), "change": "start", **slim(cur)}]
    log(label, "start", pool, C.inr(cur["end_rs"]))
    seen = {tuple(pool)}
    while True:
        t = time.time()
        moves = []
        for b in cand:
            if b in pool:
                continue
            moves.append((f"add {b} at end", pool + [b]))
            if pool:
                moves.append((f"add {b} at front", [b] + pool))
        for b in pool:
            moves.append((f"remove {b}", [x for x in pool if x != b]))
        best = None
        for name, p in moves:
            if tuple(p) in seen or not p:
                continue
            s = ev(p, dlist)
            if best is None or s["end_rs"] > best[2]["end_rs"]:
                best = (name, p, s)
        if best is None or best[2]["end_rs"] <= cur["end_rs"] + 1.0:
            log(label, "stop: nothing raises end rupees;", f"{len(moves)} moves in {time.time() - t:.0f}s")
            break
        pool, cur = best[1], best[2]
        seen.add(tuple(pool))
        steps.append({"step": len(steps), "pool": list(pool), "change": best[0], **slim(cur)})
        log(label, "step", len(steps) - 1, best[0], "->", C.inr(cur["end_rs"]), cur["trades"], cur["lost"],
            f"({len(moves)} moves, {time.time() - t:.0f}s)")
    return steps


def perms(pool, dlist=DAYS):
    rows = []
    if len(pool) <= 6:
        orders = list(itertools.permutations(pool))
        note = "all orders"
    else:
        rnd = random.Random(13)
        orders = {tuple(pool)}
        while len(orders) < 720:
            p = list(pool); rnd.shuffle(p); orders.add(tuple(p))
        orders = list(orders); note = "720 random orders (more than 6 books)"
    for o in orders:
        s = ev(list(o), dlist)
        rows.append({"order": list(o), "end_rs": round(s["end_rs"]), "trades": s["trades"], "lost": s["lost"]})
    rows.sort(key=lambda r: -r["end_rs"])
    vals = sorted(r["end_rs"] for r in rows)
    given = next(r for r in rows if r["order"] == list(pool))
    return {"pool": list(pool), "orders_tried": len(rows), "note": note,
            "best": rows[0], "worst": rows[-1], "median_end_rs": vals[len(vals) // 2],
            "found_order_rank": 1 + sum(1 for r in rows if r["end_rs"] > given["end_rs"]),
            "found_order_end_rs": given["end_rs"],
            "distinct_end_values": len(set(vals)), "top5": rows[:5], "bottom5": rows[-5:]}


def save(R):
    R["runtime_s"] = round(time.time() - T0); R["evaluations"] = NEVAL[0]
    json.dump(R, open(OUT, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    open(LOG, "w").close()
    R = {"rerun": "rerun on 13 Dec night after both coordinator fixes to common.py (admission of books outside the live four; spot_in and signal_trig restored via trades_full.pkl); earlier runs were stopped and thrown away",
         "what": "a05 stepwise pool search under the live rules (C.walk_pool), 1,00,000 start, all-in, carried",
         "moves": "each step: add each other book at the end or the front of the priority, or remove a member; take the change that raises end rupees most; stop when none does",
         "pruning": "none: all 120 books tried at every step", "days": [DAYS[0], DAYS[-1]],
         "first18": [H1[0], H1[-1]], "last18": [H2[0], H2[-1]]}
    # check the cache reproduces C.walk_pool
    s_ref, _ = C.walk_pool(TODAY); s_me = ev(TODAY)
    R["check_today_four"] = {"walk_pool": round(s_ref["end_rs"]), "cached": round(s_me["end_rs"])}
    assert abs(s_ref["end_rs"] - s_me["end_rs"]) < 1, R["check_today_four"]
    rnd = random.Random(7); chk = []
    tests = [["pgb_c20_9y", "spot_orb45", "apex_edge"], ["spot_orb45", "c20_9y", "apex_edge"]]
    for _ in range(4):
        tests.append(rnd.sample(B, rnd.randint(2, 6)))
    for p in tests:
        a, _ = C.walk_pool(p); b = ev(p); chk.append({"pool": p, "walk_pool": round(a["end_rs"]), "cached": round(b["end_rs"])})
        assert abs(a["end_rs"] - b["end_rs"]) < 1, chk[-1]
        b2 = ev(p)  # second call, from the cache
        assert abs(a["end_rs"] - b2["end_rs"]) < 1
    R["check_cache_random_pools"] = chk
    log("check ok", R["check_today_four"], chk)
    # solo under the live rules, for reference
    solo = {b: slim(ev([b])) for b in B}
    R["solo_live_rules"] = dict(sorted(solo.items(), key=lambda kv: -kv[1]["end_rs"]))
    save(R)
    R["forward_from_today_four"] = stepwise(TODAY, DAYS, "A(today4)"); save(R)
    R["forward_from_empty"] = stepwise([], DAYS, "B(empty)"); save(R)
    R["forward_from_c20_9y"] = stepwise(["c20_9y"], DAYS, "C(c20_9y)"); save(R)
    finals = {}
    for k in ("forward_from_today_four", "forward_from_empty", "forward_from_c20_9y"):
        p = R[k][-1]["pool"]
        if tuple(p) not in finals:
            finals[tuple(p)] = k
    R["orders"] = []
    for p, k in finals.items():
        t = time.time(); r = perms(list(p)); r["from"] = k
        R["orders"].append(r); save(R)
        log("orders", k, len(p), "books", r["orders_tried"], "orders", C.inr(r["worst"]["end_rs"]), "..", C.inr(r["best"]["end_rs"]), f"{time.time() - t:.0f}s")
    # hindsight check: choose on the first 18 days only, then judge on the last 18 (each from 1,00,000)
    hs = stepwise(TODAY, H1, "H(first18)")
    chosen = hs[-1]["pool"]
    R["holdout"] = {"steps_on_first18": hs, "chosen_pool": chosen,
                    "chosen_last18": slim(ev(chosen, H2)), "today_four_last18": slim(ev(TODAY, H2)),
                    "chosen_first18": slim(ev(chosen, H1)), "today_four_first18": slim(ev(TODAY, H1)),
                    "chosen_live10": slim(ev(chosen, LIVE)), "today_four_live10": slim(ev(TODAY, LIVE))}
    for k in ("forward_from_today_four", "forward_from_empty", "forward_from_c20_9y"):
        p = R[k][-1]["pool"]
        R["holdout"][f"{k}_final_live10"] = slim(ev(p, LIVE))
    save(R)
    hs2 = stepwise([], H1, "H2(first18,empty)")
    R["holdout"]["from_empty_on_first18"] = hs2
    R["holdout"]["from_empty_chosen_last18"] = slim(ev(hs2[-1]["pool"], H2))
    save(R)
    log("done", NEVAL[0], "evaluations")
