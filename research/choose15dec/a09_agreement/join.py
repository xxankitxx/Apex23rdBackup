"""a09 round 2 (15 Dec 2026): the one agreement rule that held up in round 1, in many permutations.
"Join": one of today's four holds a trade on paper (its own fill strictly before this second, not yet out) but the ACCOUNT
holds nothing; the next signal of ANY other book on the same side is taken by the account (that book's own exit).
    APEX_PORT=8989 py -3.13 join.py"""
import json, os, sys, time
import numpy as np
import agree as A
K, C, SR = A.K, A.C, A.SR
HERE = A.HERE; FOUR = K.FOUR
HFAM = {b: A.fam_fine(b) for b in K.BOOKS}


def holders(day):
    """for every signal: the four's paper trades (index, book, age in seconds, same side?) open at that second"""
    T = K.trades(day); H = []
    P = [(i, u) for i, u in enumerate(T) if u["book"] in FOUR]
    for u in T:
        t = u["_tr"]
        H.append([(i, p["book"], t - float(p["t_in"]), p["rr"] == u["rr"]) for i, p in P if float(p["t_in"]) < t < p["_out"] and p["book"] != u["book"]])
    return H


def run_day(day, H, pick, cap=None, reverse=False, no_refusals=False):
    """pick(u, hs) -> True when signal u (not one of the four) may join given the four's open paper trades hs"""
    D = C.load()[day]["books"]; T = K.trades(day)
    bk = {n: {"trades": [dict(t) for t in D[n]]} for n in FOUR if n in D}; hold = {}
    for i, u in enumerate(T):
        if u["book"] in FOUR or not H[i] or not pick(u, H[i]): continue
        bk.setdefault(u["book"], {"trades": []})["trades"].append({k: v for k, v in u.items() if k not in A.ADDED})
        hold[(u["book"], float(u["t_in"]))] = [h[0] for h in H[i] if h[3]]
    ex = [b for b in K.BOOKS if b in bk and b not in FOUR]
    names = [n for n in FOUR if n in bk] + (ex[::-1] if reverse else ex)
    used = {}

    def admit(tg, m, t, closed, books):
        b = m["book"]
        if b in FOUR:
            return None if no_refusals else K.live_rule(day, m, t, closed, tg)
        hs = hold.get((b, float(t["t_in"])), [])
        if cap is not None and not any(used.get(h, 0) < cap for h in hs):
            return "this paper trade of the four was already joined"
        msg = K.live_rule(day, m, t, closed, tg, extra=(b,))
        if msg is None:
            for h in hs: used[h] = used.get(h, 0) + 1
        return msg
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]


def main():
    t0 = time.time(); base = K.four_days(); fsc = K.evaluate(base)
    HD = {d: holders(d) for d in K.DAYS}
    print("holders", round(time.time() - t0), "s", flush=True)
    same = lambda hs, books=FOUR, lo=0, hi=1e9: [h for h in hs if h[3] and h[1] in books and lo <= h[2] < hi]
    V = {}
    def add(name, how, pick, **kw): V[name] = (how, pick, kw)
    add("J_any", "one of the four holds the same side on paper, the account is free: the next same-side signal of any other book is taken", lambda u, hs: bool(same(hs)))
    add("J_any_reverse_order", "J_any, with same-second ties between added books settled in the opposite order", lambda u, hs: bool(same(hs)), reverse=True)
    for b, lab in zip(FOUR, ("Leader", "Opening range", "Pullback", "Breakout")):
        add(f"J_holder_{lab.replace(' ', '_')}", f"only when the {lab} book ({b}) is the one holding on paper", lambda u, hs, b=b: bool(same(hs, (b,))))
    add("J_holder_Leader_or_OR", "only when the Leader or the Opening range book holds on paper", lambda u, hs: bool(same(hs, FOUR[:2])))
    add("J_holder_not_Leader", "only when Opening range, Pullback or Breakout holds on paper", lambda u, hs: bool(same(hs, FOUR[1:])))
    for hi in (60, 120, 300, 900, 1800):
        add(f"J_age_under_{hi}s", f"only while the four's paper trade is younger than {hi} seconds", lambda u, hs, hi=hi: bool(same(hs, hi=hi)))
    for lo in (300, 900):
        add(f"J_age_over_{lo}s", f"only once the four's paper trade is older than {lo} seconds", lambda u, hs, lo=lo: bool(same(hs, lo=lo)))
    add("J_no_four_against", "and none of the four holds the other side on paper", lambda u, hs: bool(same(hs)) and not any(not h[3] for h in hs))
    add("J_two_of_four", "at least two of the four hold the same side on paper", lambda u, hs: len(same(hs)) >= 2)
    add("J_other_strategy", "the joining book must be a different strategy from the holder (no twins)", lambda u, hs: any(HFAM[h[1]] != HFAM[u["book"]] for h in same(hs)))
    add("J_twin_only", "the joining book must be a twin of the holder (same strategy)", lambda u, hs: any(HFAM[h[1]] == HFAM[u["book"]] for h in same(hs)))
    add("J_no_control_books", "control (placebo) books cannot be the joining book", lambda u, hs: bool(same(hs)) and A.fam(u["book"]) != "control")
    add("J_control_books_only", "only control (placebo) books can be the joining book", lambda u, hs: bool(same(hs)) and A.fam(u["book"]) == "control")
    for f in ("Leader", "Fade", "Forecast", "t28", "other", "Pullback"):
        add(f"J_joiner_{f}", f"only {f}-family books can be the joining book", lambda u, hs, f=f: bool(same(hs)) and A.fam(u["book"]) == f)
    for cap in (1, 2, 3):
        add(f"J_any_max{cap}_per_trade", f"J_any, at most {cap} joined trade(s) for each paper trade of the four", lambda u, hs: bool(same(hs)), cap=cap)
        add(f"J_holder_Leader_max{cap}", f"Leader holding only, at most {cap} joined trade(s) for each paper trade", lambda u, hs: bool(same(hs, FOUR[:1])), cap=cap)
    add("J_age_under_900s_max1", "paper trade younger than 15 min, one join per paper trade", lambda u, hs: bool(same(hs, hi=900)), cap=1)
    add("J_age_under_300s_max1", "paper trade younger than 5 min, one join per paper trade", lambda u, hs: bool(same(hs, hi=300)), cap=1)
    add("PLACEBO_four_against", "PLACEBO: join a signal when one of the four holds the OPPOSITE side on paper (and none the same)", lambda u, hs: any(not h[3] for h in hs) and not same(hs))
    add("INFO_four_no_refusals", "INFORMATION: today's four with every live refusal switched off, nothing added", lambda u, hs: False, no_refusals=True)

    out = {"note": __doc__, "variants": {}}; res = {}
    sets = {"all36": set(K.DAYS), "first18": set(K.H1), "last18": set(K.H2), "live10": set(K.LIVE)}
    kb = {(d, t["src"], t["t_in"]) for d in K.DAYS for t in base[d]}
    for name, (how, pick, kw) in V.items():
        by = {d: run_day(d, HD[d], pick, **kw) for d in K.DAYS}; sc = K.evaluate(by); b = A.brief(sc); b["how"] = how
        ex = [(d, t) for d in K.DAYS for t in by[d] if t["src"] not in FOUR]
        for sn, ds in sets.items():
            x = [float(t["ret_pct"]) for d, t in ex if d in ds]
            b["added_" + sn] = {"trades": len(x), "lost": sum(r <= 0 for r in x), "avg_ret": round(float(np.mean(x)), 2) if x else None}
        b["four_trades_missed"] = len(kb - {(d, t["src"], t["t_in"]) for d in K.DAYS for t in by[d]})
        h1 = K._walk(by, [d for d in K.H1 if d not in K.BIG])[0]; b["first18_no_27oct"] = {x: h1[x] for x in ("end_rs", "trades", "lost")}
        h2 = K._walk(by, [d for d in K.H2 if d not in K.BIG])[0]; b["last18_no_17nov"] = {x: h2[x] for x in ("end_rs", "trades", "lost")}
        rc2 = K._walk(by, K.H2, 0.005, 25e5)[0]; b["real_costs_last18"] = {x: rc2[x] for x in ("end_rs", "trades", "lost")}
        res[name] = (b, by, sc); out["variants"][name] = b
        a = b["added_all36"]
        print(f"{K.line(name, sc)} | H1 {C.inr(sc['first18']['end_rs']):>15s} L{sc['first18']['lost']}/{sc['first18']['trades']} | H1 no 27 Oct {C.inr(h1['end_rs']):>13s} | nobig {C.inr(sc['no_big_days']['end_rs']):>14s} | costs: live {C.inr(sc['real_costs_live10']['end_rs'])} last18 {C.inr(rc2['end_rs'])} "
              f"| added {a['trades']} L{a['lost']} avg {a['avg_ret']} (H1 {b['added_first18']['avg_ret']} H2 {b['added_last18']['avg_ret']} live {b['added_live10']['avg_ret']}) | four missed {b['four_trades_missed']}", flush=True)
    f2 = K._walk(base, [d for d in K.H2 if d not in K.BIG])[0]; frc2 = K._walk(base, K.H2, 0.005, 25e5)[0]
    out["four_extra"] = {"last18_no_17nov": f2["end_rs"], "real_costs_last18": frc2["end_rs"], "real_costs_live10": fsc["real_costs_live10"]["end_rs"], "no_big_days": fsc["no_big_days"]["end_rs"]}
    print(K.line("TODAY'S FOUR", fsc), "| H1", C.inr(fsc["first18"]["end_rs"]), "| nobig", C.inr(fsc["no_big_days"]["end_rs"]), "| costs: live", C.inr(fsc["real_costs_live10"]["end_rs"]), "last18", C.inr(frc2["end_rs"]), "| last18 no 17 Nov", C.inr(f2["end_rs"]))
    real = [n for n in res if n.startswith("J_")]
    rank = sorted(real, key=lambda n: -res[n][0]["first18"]["end_rs"]); rank2 = sorted(real, key=lambda n: -res[n][0]["first18_no_27oct"]["end_rs"])
    out["rank_by_first18"] = rank; out["rank_by_first18_no_27oct"] = rank2
    print("\nbest on the first 18 days:", rank[:5]); print("best on the first 18 days without 27 Oct:", rank2[:5])
    keep = []
    for n in rank[:3] + rank2[:1] + ["J_any", "J_any_max1_per_trade", "J_holder_Leader", "PLACEBO_four_against", "INFO_four_no_refusals"]:
        if n not in keep: keep.append(n)
    for n in keep:
        b, by, sc = res[n]
        K.save(HERE, n, by, V[n][0] + ". Today's four trade as now under the live rules; the joining book is admitted by the engine's extra-book rule; a trade is taken only when the account holds none.",
               extra={k: b[k] for k in b if k.startswith(("added_", "four_trades", "first18_no", "last18_no", "real_costs_last18"))})
    out["saved"] = keep; out["run_seconds"] = round(time.time() - t0)
    s = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8")); s["round2_join"] = out
    json.dump(s, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    print("saved", keep, "| done", out["run_seconds"], "s")


if __name__ == "__main__":
    main()
