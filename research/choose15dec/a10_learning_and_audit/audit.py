"""a10 PART 1: audit of kit.py. Read-only. One process.  APEX_PORT=8990 py -3.13 audit.py"""
import sys, json, os, random
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
HERE = os.path.dirname(os.path.abspath(__file__)); out = {}
def P(*a): print(*a, flush=True)

# ---------- (a) standings(now) uses only trades ended before now ----------
P("== (a) standings")
res_a = {}
for day in ("2026-11-17", "2026-12-08", "2026-10-27", "2026-12-04"):
    TR = K.trades(day); bd = K.board(day)
    outs = sorted(u["_out"] for u in TR); t0 = min(u["_tr"] for u in TR)
    rnd = random.Random(7)
    moments = [t0 - 1, outs[0], outs[0] + 1e-6, outs[len(outs)//4], outs[len(outs)//2] + 0.5, outs[-1], outs[-1] + 1] + [rnd.uniform(t0, outs[-1]) for _ in range(200)] + outs[::25]
    bad = 0; leak = 0; n = 0
    for now in moments:
        st = bd.standings(now)
        # independent recount, by hand, from exit / entry prices (NOT ret_pct)
        g, c = {}, {}
        for u in TR:
            if float(u["t_out"]) < now:
                g[u["book"]] = g.get(u["book"], 1.0) * (float(u["exit"]) / float(u["entry"])); c[u["book"]] = c.get(u["book"], 0) + 1
        mine = {b: (100 * (v - 1), c[b]) for b, v in g.items()}
        got = {b: (p, k) for p, b, k in st}
        n += 1
        if set(mine) != set(got) or any(got[b][1] != mine[b][1] for b in mine): leak += 1
        elif any(abs(got[b][0] - mine[b][0]) > 0.05 * max(1, c[b]) for b in mine): bad += 1
        if [r[0] for r in st] != sorted((r[0] for r in st), reverse=True): bad += 1
    # ret_pct against prices
    worst = max(abs(float(u["ret_pct"]) - 100 * (float(u["exit"]) / float(u["entry"]) - 1)) for u in TR)
    # a trade that ends exactly at `now` must not count; an open trade must not count
    u = sorted(TR, key=lambda u: u["_out"])[len(TR)//3]
    st_at = {b: k for _, b, k in bd.standings(u["_out"])}; st_after = {b: k for _, b, k in bd.standings(u["_out"] + 1e-3)}
    same_out = sum(1 for v in TR if v["_out"] == u["_out"] and v["book"] == u["book"])
    edge_ok = st_after.get(u["book"], 0) - st_at.get(u["book"], 0) == same_out
    trig_after_out = sum(u["_tr"] > u["_out"] for u in TR); trig_gt_in = sum(u["_tr"] > float(u["t_in"]) + 1e-6 for u in TR)
    res_a[day] = {"trades": len(TR), "moments": n, "membership_or_count_mismatch": leak, "value_mismatch": bad, "max_ret_pct_vs_prices": round(worst, 4),
                  "edge_exact_now_excluded": edge_ok, "trigger_after_exit": trig_after_out, "trigger_after_fill": trig_gt_in}
    P(day, res_a[day])
# by hand, printed: two days, one moment each
for day, hhmm in (("2026-12-08", "10:30:00"), ("2026-11-17", "11:00:00")):
    TR = K.trades(day)
    ref = TR[0]; base = float(ref["t_in"]); h, m, s = (int(x) for x in ref["time_in"].split(":")); H, M, S = (int(x) for x in hhmm.split(":"))
    now = base + (H*3600 + M*60 + S) - (h*3600 + m*60 + s)
    st = K.board(day).standings(now)[:3]
    P(f"-- {day} at {hhmm}: top 3 on the board")
    for p, b, k in st:
        mine = [u for u in TR if u["book"] == b]
        P(f"   {b}: board says {p:+.2f}% from {k} finished trades")
        for u in mine:
            P(f"      {u['time_in']}->{u['time_out']} {u['entry']}->{u['exit']} {u['ret_pct']:+.2f}%  {'COUNTED' if u['_out'] < now else 'not counted (ends after ' + hhmm + ')'}")
out["a_standings"] = res_a

# ---------- (b) K.account vs the real paper account, 3-11 Dec ----------
P("== (b) account vs data/paper/<day>.json conductor")
F = K.four_days(); res_b = {}
for day in [d for d in K.DAYS if "2026-12-03" <= d <= "2026-12-11"]:
    real = json.load(open(rf"D:\ApexOptions\data\paper\{day}.json", encoding="utf-8"))["conductor"]
    rt = sorted(real["trades"], key=lambda t: t["t_in"]); kt = sorted(F[day], key=lambda t: t["t_in"])
    del real
    rk = [(t.get("src"), t["key"], t["time_in"], t.get("time_out"), float(t["entry"]), float(t.get("exit") or 0)) for t in rt]
    kk = [(t.get("src"), t["key"], t["time_in"], t.get("time_out"), float(t["entry"]), float(t["exit"])) for t in kt]
    both = [x for x in kk if x in rk]; only_k = [x for x in kk if x not in rk]; only_r = [x for x in rk if x not in kk]
    rday = 1.0
    for t in rt: rday *= float(t["exit"]) / float(t["entry"])
    kday = 1.0
    for t in kt: kday *= float(t["exit"]) / float(t["entry"])
    res_b[day] = {"real_trades": len(rk), "kit_trades": len(kk), "same": len(both), "only_kit": only_k, "only_real": only_r,
                  "real_day_pct": round(100*(rday-1), 2), "kit_day_pct": round(100*(kday-1), 2), "real_capital_end": rt[-1].get("capital_after") if rt else 100000}
    P(day, "real", len(rk), "kit", len(kk), "same", len(both), "| real day %", res_b[day]["real_day_pct"], "kit day %", res_b[day]["kit_day_pct"])
    for x in only_k: P("    ONLY KIT ", x)
    for x in only_r: P("    ONLY REAL", x)
out["b_account"] = res_b
# the earlier live days (30 Nov - 2 Dec): the real account ran other rules then; shown for information only
for day in ("2026-11-30", "2026-12-01", "2026-12-02"):
    try:
        real = json.load(open(rf"D:\ApexOptions\data\paper\{day}.json", encoding="utf-8"))["conductor"]["trades"]
        P("  info", day, "real account trades", len(real), "kit four trades", len(F[day]))
        del real
    except Exception as e: P("  info", day, "no paper file", e)

# ---------- (c) the money walk by hand ----------
P("== (c) money walk")
sc = K.evaluate(F); led = sc["ledger"]
P("check figures:", sc["all36"]["end_rs"], sc["all36"]["trades"], sc["all36"]["lost"], "| live", sc["live10"]["end_rs"], sc["live10"]["trades"], sc["live10"]["lost"])
out["check"] = {"all36": sc["all36"], "live10": sc["live10"], "ok": sc["all36"]["end_rs"] == 339132844 and sc["live10"]["end_rs"] == 283326}
# whole independent walk with exact python arithmetic
cap = 100000.0; i = 0; mism = 0; hand = []
for d in K.DAYS:
    for t in F[d]:
        e, x = float(t["entry"]), float(t["exit"])
        lots = int(cap // (e * 65)); before = cap
        if lots < 1: continue
        cap = cap + lots * 65 * (x - e)
        r = led[i]; i += 1
        ok = r["lots"] == lots and r["money_after"] == round(cap) and r["day"] == d
        mism += not ok
        if i in (1, 100, 250): hand.append((d, t["time_in"], t.get("src"), e, x, round(before), lots, lots*65, round(lots*65*(x-e)), round(cap), r["lots"], r["pnl_rs"], r["money_after"]))
P("independent walk end", round(cap), "ledger rows", len(led), "used", i, "mismatching rows", mism)
for h in hand: P("   trade by hand (day,time,book,entry,exit,money before,lots,qty,pnl,money after | kit lots,pnl,after):", h)
# one whole day by hand: 8 Dec
d = "2026-12-08"; rows = [r for r in led if r["day"] == d]; prev = [r for r in led if r["day"] < d][-1]["money_after"]
P(f"   whole day {d}: money at the start {prev}")
c2 = float(prev)
for r in rows:
    lots = int(c2 // (r["entry"] * 65)); pnl = lots * 65 * (r["exit"] - r["entry"]); c2 += pnl
    P(f"     {r['in']} {r['book']:11s} {r['entry']:8.2f}->{r['exit']:8.2f} lots {lots} (kit {r['lots']}) pnl {pnl:,.0f} (kit {r['pnl_rs']:,}) money {c2:,.0f} (kit {r['money_after']:,})")
out["c_walk"] = {"independent_end": round(cap), "mismatching_rows": mism, "rows": len(led)}
# day-simulator starts every day at 1 lakh for affordability: any trade the day-sim took that the running money cannot buy, or the other way?
out["c_walk"]["trades_skipped_by_walk"] = sum(len(F[d]) for d in K.DAYS) - len(led)
P("trades in four_days not in ledger (unaffordable in the running walk):", out["c_walk"]["trades_skipped_by_walk"])

# ---------- (d) splits start from 1 lakh; real-cost walk ----------
P("== (d) splits and real costs")
def hand_walk(dl, rate=0.0, limit=None):
    cap = 100000.0; n = lost = 0
    for d in dl:
        for t in F[d]:
            e, x = float(t["entry"]), float(t["exit"])
            lots = int(cap // (e * 65 * (1 + rate)))
            if limit is not None: lots = min(lots, int(limit // (e * 65)))
            if lots < 1: continue
            q = lots * 65; buy = q * e; sell = q * x; cost = rate * buy + rate * sell
            pnl = sell - buy - cost; cap += pnl; n += 1; lost += round(pnl) <= 0
    return round(cap), n, lost
res_d = {}
for name, dl, kw in (("first18", K.H1, {}), ("last18", K.H2, {}), ("live10", K.LIVE, {}), ("no_big_days", K.NOBIG, {}),
                     ("real_costs", K.DAYS, {"rate": 0.005, "limit": 25e5}), ("real_costs_live10", K.LIVE, {"rate": 0.005, "limit": 25e5})):
    h = hand_walk(dl, **kw); k = sc[name]
    res_d[name] = {"hand": h, "kit": (k["end_rs"], k["trades"], k["lost"]), "same": h == (k["end_rs"], k["trades"], k["lost"])}
    P(name, res_d[name])
P("H1", K.H1[0], K.H1[-1], len(K.H1), "| H2", K.H2[0], K.H2[-1], len(K.H2), "| live in H2:", all(d in K.H2 for d in K.LIVE))
# first trade of each split bought with 1 lakh?
for name, dl in (("last18", K.H2), ("live10", K.LIVE)):
    t = next(t for d in dl for t in F[d]); P("  ", name, "first trade", t["time_in"], t["entry"], "lots a 1-lakh account buys:", int(100000 // (float(t["entry"]) * 65)))
out["d_splits"] = res_d
# cost check on the largest trade: is any real-cost trade above Rs 25 lakh?
_, rows, _ = K._walk(F, K.DAYS, 0.005, 25e5); big = max(r["lots"] * 65 * r["entry"] for r in rows)
P("largest stake in the real-cost walk:", round(big)); out["d_splits"]["largest_real_cost_stake"] = round(big)
json.dump(out, open(os.path.join(HERE, "audit.json"), "w"), indent=1, default=str)
P("audit done")
