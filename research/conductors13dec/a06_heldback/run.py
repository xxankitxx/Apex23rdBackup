"""a06 held-back test, 13 Dec 2026 night.
Would choosing "the most profitable books so far" have made money on the days that followed?
Walk-forward choosers a-e, then a split test. Money: common.walk (1,00,000, all-in, whole lots, carried)."""
import sys, os, json, time, pickle, itertools
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "acct_cache.pkl")
T0 = time.time()
DAYS = C.days(); LIVE = C.live_days(); B = C.books()
FOUR = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk")
C9Y = ("c20_9y",)
TOPN = 40
GREEDY_EVERY = int(os.environ.get("GREEDY_EVERY", "1"))
PAIR_EVERY = int(os.environ.get("PAIR_EVERY", "1"))


def slim(t):
    return {"entry": t["entry"], "exit": t["exit"], "ret_pct": t["ret_pct"], "time_in": t.get("time_in"),
            "time_out": t.get("time_out"), "src": t.get("src") or t.get("book"), "rr": t.get("rr"), "strike": t.get("strike")}


BOOKT = {d: {b: [slim(t) for t in C.book_trades(d, b)] for b in B} for d in DAYS}
cache = pickle.load(open(CACHE, "rb")) if os.path.exists(CACHE) else {}
n_new = [0]


def pool_trades(d, pool):
    pool = tuple(pool)
    if len(pool) == 1:
        return BOOKT[d][pool[0]]
    k = (d, pool)
    if k not in cache:
        cache[k] = [slim(t) for t in C.account_trades(d, list(pool))]
        n_new[0] += 1
        if n_new[0] % 2000 == 0:
            save_cache()
            print(f"  {n_new[0]} new pool-days, {time.time()-T0:.0f}s", flush=True)
    return cache[k]


def save_cache():
    tmp = CACHE + ".tmp"
    pickle.dump(cache, open(tmp, "wb")); os.replace(tmp, CACHE)


def end_rs(pool, dl):
    if not dl:
        return C.START
    return C.walk({d: pool_trades(d, pool) for d in dl}, dlist=dl)[0]["end_rs"]


def solo_rank(dl):
    return sorted(B, key=lambda b: (-end_rs((b,), dl), b))


def choose_a(dl):
    return (solo_rank(dl)[0],)


def choose_b(dl):
    top = solo_rank(dl)[:TOPN]
    best, bv = None, -1
    for i, j in itertools.combinations(range(len(top)), 2):   # priority = better solo book first
        p = (top[i], top[j]); v = end_rs(p, dl)
        if v > bv:
            best, bv = p, v
    return best


def choose_c(dl):
    top = solo_rank(dl)[:TOPN]
    pool = (top[0],); cur = end_rs(pool, dl)
    while len(pool) < 4:
        best, bv = None, cur
        for c in top:
            if c in pool:
                continue
            p = pool + (c,); v = end_rs(p, dl)
            if v > bv:
                best, bv = p, v
        if best is None:
            break
        pool, cur = best, bv
    return pool


CHOOSERS = {"a_best_book": (choose_a, 1), "b_best_pair": (choose_b, PAIR_EVERY), "c_greedy4": (choose_c, GREEDY_EVERY),
            "d_todays_four": (lambda dl: FOUR, 1), "e_c20_9y": (lambda dl: C9Y, 1)}


def summ(s, rows):
    return {"end_rs": round(s["end_rs"]), "trades": s["trades"], "lost": s["lost"], "won": s["won"],
            "unaffordable": s["unaffordable"], "up_days": s["up_days"], "down_days": s["down_days"],
            "worst_day_pct": round(s["worst_day_pct"], 2), "max_drawdown_pct": round(s["max_drawdown_pct"], 2)}


def run_walk(choice, dl):
    s, rows = C.walk({d: pool_trades(d, choice[d]) for d in dl}, dlist=dl)
    return s, rows


# ---------- 1-2. walk-forward ----------
TEST = DAYS[10:]
res = {"meta": {}, "walk_forward": {}, "split": {}}
choices, perday = {}, {}
for name, (fn, every) in CHOOSERS.items():
    t = time.time(); ch = {}; last = None
    for k, d in enumerate(TEST):
        if last is None or k % every == 0:
            last = fn(DAYS[:DAYS.index(d)])
        ch[d] = last
    choices[name] = ch
    changes = sum(1 for a, b in zip(TEST, TEST[1:]) if ch[a] != ch[b])
    s1, _ = run_walk(ch, TEST); s2, _ = run_walk(ch, LIVE)
    perday[name] = (s1["per_day_pct"], s2["per_day_pct"])
    res["walk_forward"][name] = {"rechoose_every_days": every, "days_11_36": summ(s1, None), "live_10": summ(s2, None),
                                 "changes": changes, "distinct_choices": len({ch[d] for d in TEST}),
                                 "choice_by_day": {d: list(ch[d]) for d in TEST},
                                 "per_day_pct_11_36": {d: round(v, 2) for d, v in s1["per_day_pct"].items()}}
    print(f"{name}: {time.time()-t:.0f}s  11-36 {C.inr(s1['end_rs'])} ({s1['trades']} tr, {s1['lost']} lost)  "
          f"live {C.inr(s2['end_rs'])}  changes {changes}", flush=True)
    save_cache()

# day-by-day against today's four
for name in CHOOSERS:
    if name == "d_todays_four":
        continue
    out = {}
    for lab, i, dl in (("days_11_36", 0, TEST), ("live_10", 1, LIVE)):
        a, f = perday[name][i], perday["d_todays_four"][i]
        out[lab] = {"days_worse": sum(a[d] < f[d] - 1e-9 for d in dl), "days_better": sum(a[d] > f[d] + 1e-9 for d in dl),
                    "days_same": sum(abs(a[d] - f[d]) <= 1e-9 for d in dl)}
    res["walk_forward"][name]["vs_todays_four"] = out

# ---------- 3. split test ----------
H1, H2 = DAYS[:18], DAYS[18:]
for lab, tr, te in (("choose_1_18_test_19_36", H1, H2), ("choose_19_36_test_1_18", H2, H1)):
    r = {}
    for name in CHOOSERS:
        p = CHOOSERS[name][0](tr)
        s_tr, _ = C.walk({d: pool_trades(d, p) for d in tr}, dlist=tr)
        s_te, _ = C.walk({d: pool_trades(d, p) for d in te}, dlist=te)
        r[name] = {"pool": list(p), "on_choosing_days": summ(s_tr, None), "on_test_days": summ(s_te, None),
                   "test_per_day_pct": {d: round(v, 2) for d, v in s_te["per_day_pct"].items()}}
        print(f"{lab} {name}: {p} train {C.inr(s_tr['end_rs'])} test {C.inr(s_te['end_rs'])} ({s_te['trades']}/{s_te['lost']})", flush=True)
    f = r["d_todays_four"]["test_per_day_pct"]
    for name in r:
        if name != "d_todays_four":
            a = r[name]["test_per_day_pct"]
            r[name]["test_days_worse_than_four"] = sum(a[d] < f[d] - 1e-9 for d in te)
            r[name]["test_days_better_than_four"] = sum(a[d] > f[d] + 1e-9 for d in te)
    res["split"][lab] = r
save_cache()

res["meta"] = {"days": len(DAYS), "test_days": [TEST[0], TEST[-1]], "live_days": [LIVE[0], LIVE[-1]],
               "top_n": TOPN, "greedy_every": GREEDY_EVERY, "pair_every": PAIR_EVERY, "four_order": list(FOUR),
               "new_pool_days_computed": n_new[0], "seconds": round(time.time() - T0)}
json.dump(res, open(os.path.join(HERE, "result.json"), "w"), indent=1)
print("done", round(time.time() - T0), "s")
