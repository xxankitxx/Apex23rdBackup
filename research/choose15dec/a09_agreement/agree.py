"""a09 (15 Dec 2026): choose the conductor by AGREEMENT among the 120 books at the moment of a signal.
    APEX_PORT=8989 py -3.13 agree.py
Known at the second of a signal: which OTHER books hold a paper trade (their fill strictly before this second, their exit
not yet happened) and on which side; which other books signalled strictly before this second in the last 1/5/15 minutes.
Nothing about the signal's own result, and no other book's exit after that second, is used.
Families: Leader (c20_9 in the name), Pullback (apex_edge, edge_), Opening range (spot_orb), Fade (fade*, orbfade),
Forecast (p02_, p05_), t28, control (n0x_ctl, s0x_ctl), other. A family votes "same" when more of its holding books are
on the signal's side than against it. The signal's own family never counts (twins agreeing is not agreement).
"fine" families: the catch-all "other" split by strategy stem (lvl_trail, m/gap bands, spot_dc12, spot_dual, ...)."""
import json, os, re, sys, time
import numpy as np
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
C, SR = K.C, K.SR
HERE = os.path.dirname(os.path.abspath(__file__))
FOUR = K.FOUR
ADDED = ("book", "src", "_tr", "_out")


def fam(b):
    if "c20_9" in b: return "Leader"
    if b == "apex_edge" or b.startswith("edge_"): return "Pullback"
    if b.startswith("spot_orb"): return "Opening range"
    if b.startswith("fade") or b == "orbfade": return "Fade"
    if b.startswith(("p02_", "p05_")): return "Forecast"
    if b.startswith("t28_"): return "t28"
    if re.match(r"[ns]0\d_ctl", b): return "control"
    return "other"


def fam_fine(b):
    f = fam(b)
    if f != "other": return f
    if b.startswith("c20_8"): return "Leader"
    if re.match(r"(m\d|gap\d)", b) or b == "noise_brk": return "Breakout bands"
    for stem in ("lvl_trail", "spot_dc12", "spot_dual", "spot_pb45", "thr_"):
        if b.startswith(stem): return stem
    return b            # every remaining book is its own strategy


BK = K.BOOKS; BI = {b: i for i, b in enumerate(BK)}
FAMS = sorted({fam(b) for b in BK}); FI = np.array([FAMS.index(fam(b)) for b in BK])
FAMS2 = sorted({fam_fine(b) for b in BK}); FI2 = np.array([FAMS2.index(fam_fine(b)) for b in BK])
IS4 = np.array([b in FOUR for b in BK]); ISCTL = np.array([fam(b) == "control" for b in BK])
LEADFAM = FAMS.index("Leader")


def features(day):
    T = K.trades(day); n = len(T)
    tr = np.array([u["_tr"] for u in T]); tin = np.array([float(u["t_in"]) for u in T]); tout = np.array([u["_out"] for u in T])
    sd = np.array([1 if u["rr"] == "CE" else -1 for u in T]); bi = np.array([BI[u["book"]] for u in T])
    ret = np.array([float(u["ret_pct"]) for u in T])
    f1, f2 = FI[bi], FI2[bi]; four = IS4[bi]
    F = {k: np.zeros(n, dtype=np.int32) for k in ("hs_b", "ho_b", "hs_f", "ho_f", "hs_f2", "ho_f2", "four_same", "four_opp", "lead_same",
                                                  "rs1", "ro1", "rs5", "ro5", "rs15", "ro15", "rs1_2", "rs5_2", "rs15_2", "ro1_2", "ro5_2", "ro15_2",
                                                  "rb1", "rb5", "rb15")}
    for i in range(n):
        t, s = tr[i], sd[i]
        oth = bi != bi[i]
        h = (tin < t) & (tout > t) & oth
        v = sd[h] * s
        F["hs_b"][i] = int((v > 0).sum()); F["ho_b"][i] = int((v < 0).sum())
        for key, fa, nf in (("f", f1, len(FAMS)), ("f2", f2, len(FAMS2))):
            net = np.bincount(fa[h], weights=v, minlength=nf); net[fa[i]] = 0
            F["hs_" + key][i] = int((net > 0).sum()); F["ho_" + key][i] = int((net < 0).sum())
        h4 = h & four
        F["four_same"][i] = int(((sd[h4] * s) > 0).any()) if h4.any() else 0
        F["four_opp"][i] = int(((sd[h4] * s) < 0).any()) if h4.any() else 0
        hl = h & (bi == BI["ts_c20_9y"])
        F["lead_same"][i] = int(((sd[hl] * s) > 0).any()) if hl.any() else 0
        for W, lab in ((60, "1"), (300, "5"), (900, "15")):
            r = (tr < t) & (tr > t - W) & oth
            vv = sd[r] * s
            F["rb" + lab][i] = int((vv > 0).sum()) - int((vv < 0).sum())
            for suf, fa, nf in (("", f1, len(FAMS)), ("_2", f2, len(FAMS2))):
                same = np.bincount(fa[r][vv > 0], minlength=nf) > 0; opp = np.bincount(fa[r][vv < 0], minlength=nf) > 0
                same[fa[i]] = False; opp[fa[i]] = False
                F["rs" + lab + suf][i] = int(same.sum()); F["ro" + lab + suf][i] = int(opp.sum())
    F.update(ret=ret, bi=bi, four=four, ctl=ISCTL[bi], tr=tr, sd=sd)
    return F


def run_day(day, mask):
    """today's four with all their signals + the other books' signals where mask is True; the engine's account simulator,
    the live rules for the four, the engine's extra-book admission for an added book."""
    D = C.load()[day]["books"]; T = K.trades(day)
    bk = {n: {"trades": [dict(t) for t in D[n]]} for n in FOUR if n in D}
    for i in np.nonzero(mask)[0]:
        u = T[i]
        if u["book"] in FOUR: continue
        bk.setdefault(u["book"], {"trades": []})["trades"].append({k: v for k, v in u.items() if k not in ADDED})
    names = [n for n in FOUR if n in bk] + [b for b in BK if b in bk and b not in FOUR]

    def admit(tg, m, t, closed, books):
        b = m["book"]
        return K.live_rule(day, m, t, closed, tg) if b in FOUR else K.live_rule(day, m, t, closed, tg, extra=(b,))
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]


def brief(sc):
    o = {k: {x: sc[k][x] for x in ("end_rs", "trades", "lost", "deepest_fall_pct", "worst_day_pct")} for k in
         ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}
    o["days_better_than_four"] = sc["days_better_than_four"]; o["days_worse_than_four"] = sc["days_worse_than_four"]
    return o


def table(FT, key, bins, sel=None, title=""):
    """average result and win share of every signal by the value of one count, on the three sets"""
    out = {}
    for setname, dl in (("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
        v = np.concatenate([FT[d][key] if not callable(key) else key(FT[d]) for d in dl]); r = np.concatenate([FT[d]["ret"] for d in dl])
        if sel is not None:
            m = np.concatenate([sel(FT[d]) for d in dl]); v, r = v[m], r[m]
        row = {}
        for lab, lo, hi in bins:
            m = (v >= lo) & (v <= hi)
            row[lab] = {"n": int(m.sum()), "lost": int((r[m] <= 0).sum()), "win_share": round(float((r[m] > 0).mean()), 3) if m.any() else None,
                        "avg_ret": round(float(r[m].mean()), 2) if m.any() else None}
        out[setname] = row
    print("\n" + title)
    print(f"{'':10s}" + "".join(f"{s:>34s}" for s in out))
    for lab, _, _ in bins:
        print(f"{lab:10s}" + "".join(f"   n {out[s][lab]['n']:6d} lost {out[s][lab]['lost']:6d} win {str(out[s][lab]['win_share']):>5s} avg {str(out[s][lab]['avg_ret']):>6s}" for s in out))
    return out


def main():
    t0 = time.time()
    base = K.four_days(); fsc = K.evaluate(base)
    assert fsc["all36"]["end_rs"] == 339132844 and fsc["all36"]["trades"] == 257 and fsc["all36"]["lost"] == 115, fsc["all36"]
    assert fsc["live10"]["end_rs"] == 283326
    FT = {d: features(d) for d in K.DAYS}
    print("features", round(time.time() - t0), "s", flush=True)
    # the fast path must reproduce the kit's baseline exactly
    chk = {d: run_day(d, np.zeros(len(K.trades(d)), bool)) for d in K.DAYS}
    assert K.evaluate(chk)["all36"] == fsc["all36"], "fast path differs from the kit's four"
    out = {"note": __doc__, "families": {f: [b for b in BK if fam(b) == f] for f in FAMS}, "fine_families": len(FAMS2),
           "four": brief(fsc), "measure": {}, "variants": {}}

    # ---------- 1. measurement: every signal of every book ----------
    B5 = [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4+", 4, 99)]
    BN = [("<=-3", -99, -3), ("-2", -2, -2), ("-1", -1, -1), ("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3+", 3, 99)]
    BB = [("<=-20", -999, -20), ("-19..-5", -19, -5), ("-4..-1", -4, -1), ("0", 0, 0), ("1..4", 1, 4), ("5..19", 5, 19), ("20..39", 20, 39), ("40+", 40, 999)]
    M = out["measure"]
    M["families_same"] = table(FT, "hs_f", B5, title="ALL SIGNALS by other FAMILIES holding the SAME side")
    M["families_opp"] = table(FT, "ho_f", B5, title="ALL SIGNALS by other FAMILIES holding the OPPOSITE side")
    M["families_net"] = table(FT, lambda F: F["hs_f"] - F["ho_f"], BN, title="ALL SIGNALS by NET families (same - opposite)")
    M["books_same"] = table(FT, "hs_b", [("0", 0, 0), ("1..4", 1, 4), ("5..19", 5, 19), ("20..39", 20, 39), ("40+", 40, 999)], title="ALL SIGNALS by other BOOKS holding the same side")
    M["books_opp"] = table(FT, "ho_b", [("0", 0, 0), ("1..4", 1, 4), ("5..19", 5, 19), ("20..39", 20, 39), ("40+", 40, 999)], title="ALL SIGNALS by other BOOKS holding the opposite side")
    M["books_net"] = table(FT, lambda F: F["hs_b"] - F["ho_b"], BB, title="ALL SIGNALS by NET books holding (same - opposite)")
    for lab in ("1", "5", "15"):
        M["recent_fam_same_%sm" % lab] = table(FT, "rs" + lab, B5, title=f"ALL SIGNALS by other families that SIGNALLED the same side in the last {lab} min")
        M["recent_fam_net_%sm" % lab] = table(FT, lambda F, lab=lab: F["rs" + lab] - F["ro" + lab], BN, title=f"ALL SIGNALS by NET families signalling in the last {lab} min")
    nc = lambda F: ~F["ctl"]
    M["families_net_no_control_signals"] = table(FT, lambda F: F["hs_f"] - F["ho_f"], BN, sel=nc, title="NON-CONTROL SIGNALS by net families holding")
    M["four_same"] = table(FT, "four_same", [("no", 0, 0), ("yes", 1, 1)], sel=lambda F: ~F["four"], title="OTHER BOOKS' SIGNALS: one of today's four holds the same side on paper")
    M["four_opp"] = table(FT, "four_opp", [("no", 0, 0), ("yes", 1, 1)], sel=lambda F: ~F["four"], title="OTHER BOOKS' SIGNALS: one of today's four holds the OPPOSITE side on paper")
    M["fine_families_net"] = table(FT, lambda F: F["hs_f2"] - F["ho_f2"], BN + [("5+", 5, 99)], title="ALL SIGNALS by net FINE families holding")
    # per family of the signal: does agreement (net families >= 2) help that family's own signals?
    M["by_family"] = {}
    for fi, f in enumerate(FAMS):
        M["by_family"][f] = table(FT, lambda F: F["hs_f"] - F["ho_f"], [("<=0", -99, 0), ("1", 1, 1), ("2+", 2, 99)], sel=lambda F, fi=fi: FI[F["bi"]] == fi,
                                  title=f"signals of the {f} family by net families holding")

    # ---------- 2. mirror: the four's own ACCOUNT trades split by agreement (information only) ----------
    idx = {d: {(u["book"], float(u["t_in"])): i for i, u in enumerate(K.trades(d))} for d in K.DAYS}
    mir = []
    for d in K.DAYS:
        for t in base[d]:
            i = idx[d][(t["src"], float(t["t_in"]))]; F = FT[d]
            mir.append({"day": d, "book": t["src"], "ret": float(t["ret_pct"]), **{k: int(F[k][i]) for k in ("hs_f", "ho_f", "hs_b", "ho_b", "rs5", "ro5", "rs15", "ro15", "hs_f2", "ho_f2", "four_same", "four_opp")}})
    sets = {"first18": set(K.H1), "last18": set(K.H2), "live10": set(K.LIVE)}

    def mirror(name, fn, bins):
        res = {}
        print(f"\nTHE FOUR'S OWN ACCOUNT TRADES by {name}   (lost/trades, average result %)")
        for lab, lo, hi in bins:
            res[lab] = {}; s = f"{lab:10s}"
            for sn, ds in sets.items():
                x = [m["ret"] for m in mir if m["day"] in ds and lo <= fn(m) <= hi]
                res[lab][sn] = {"trades": len(x), "lost": sum(r <= 0 for r in x), "avg_ret": round(float(np.mean(x)), 2) if x else None}
                s += f"   {sn}: {res[lab][sn]['lost']:3d}/{len(x):3d} avg {str(res[lab][sn]['avg_ret']):>6s}"
            print(s)
        return res
    out["mirror"] = {"net_families": mirror("net families holding", lambda m: m["hs_f"] - m["ho_f"], BN),
                     "families_same": mirror("families holding the same side", lambda m: m["hs_f"], B5),
                     "families_opp": mirror("families holding the opposite side", lambda m: m["ho_f"], B5),
                     "net_books": mirror("net books holding", lambda m: m["hs_b"] - m["ho_b"], BB),
                     "net_recent_fam_5m": mirror("net families signalling in the last 5 min", lambda m: m["rs5"] - m["ro5"], BN),
                     "net_recent_fam_15m": mirror("net families signalling in the last 15 min", lambda m: m["rs15"] - m["ro15"], BN),
                     "four_opp": mirror("another of the four holds the opposite side on paper", lambda m: m["four_opp"], [("no", 0, 0), ("yes", 1, 1)])}
    # veto candidates: losers and winners removed, counted on each set
    vet = {}
    for nm, fn in (("net families <= -1", lambda m: m["hs_f"] - m["ho_f"] <= -1), ("net families <= -2", lambda m: m["hs_f"] - m["ho_f"] <= -2),
                   ("net families <= 0", lambda m: m["hs_f"] - m["ho_f"] <= 0), ("no family agrees", lambda m: m["hs_f"] == 0),
                   ("opp families >= 2", lambda m: m["ho_f"] >= 2), ("net books <= -5", lambda m: m["hs_b"] - m["ho_b"] <= -5),
                   ("net books <= -20", lambda m: m["hs_b"] - m["ho_b"] <= -20), ("net books <= 0", lambda m: m["hs_b"] - m["ho_b"] <= 0),
                   ("net recent fam 5m <= -1", lambda m: m["rs5"] - m["ro5"] <= -1), ("net recent fam 15m <= -1", lambda m: m["rs15"] - m["ro15"] <= -1),
                   ("net fine families <= -2", lambda m: m["hs_f2"] - m["ho_f2"] <= -2)):
        vet[nm] = {sn: {"losers_removed": sum(fn(m) and m["ret"] <= 0 for m in mir if m["day"] in ds), "winners_removed": sum(fn(m) and m["ret"] > 0 for m in mir if m["day"] in ds),
                        "sum_ret_removed": round(sum(m["ret"] for m in mir if m["day"] in ds and fn(m)), 1)} for sn, ds in sets.items()}
        print(f"veto if {nm:28s}" + "".join(f" | {sn}: losers {v['losers_removed']:3d} winners {v['winners_removed']:3d} sum% {v['sum_ret_removed']:7.1f}" for sn, v in vet[nm].items()))
    out["veto_counts"] = vet

    # ---------- 3. additive rules ----------
    V = {}          # name -> (group, how, mask function)
    def add(name, group, how, fn): V[name] = (group, how, fn)
    for sfx, hs, ho, lab in (("", "hs_f", "ho_f", "families"), ("_fine", "hs_f2", "ho_f2", "fine families")):
        for k in (1, 2, 3, 4, 5):
            add(f"A_same{sfx}_K{k}", "A" + sfx, f"a signal of any book joins when at least {k} other {lab} hold its side", lambda F, k=k, hs=hs: F[hs] >= k)
            add(f"A_net{sfx}_K{k}", "A" + sfx, f"a signal of any book joins when {lab} holding its side minus {lab} against is at least {k}", lambda F, k=k, hs=hs, ho=ho: F[hs] - F[ho] >= k)
            add(f"A_clean{sfx}_K{k}", "A" + sfx, f"joins when at least {k} other {lab} hold its side and none holds the other side", lambda F, k=k, hs=hs, ho=ho: (F[hs] >= k) & (F[ho] == 0))
    for k in (6, 8):
        add(f"A_net_fine_K{k}", "A_fine", f"joins when fine families for minus against is at least {k}", lambda F, k=k: F["hs_f2"] - F["ho_f2"] >= k)
    for n in (1, 3, 5, 10, 15, 20, 30, 40, 50):
        add(f"B_netbooks_N{n}", "B", f"joins when books holding its side minus books holding the other side is at least {n}", lambda F, n=n: F["hs_b"] - F["ho_b"] >= n)
    add("C_four_same", "C", "joins when one of today's four holds the same side on paper and the account is free", lambda F: F["four_same"] == 1)
    add("C_leader_same", "C", "joins when the Leader (ts_c20_9y) holds the same side on paper and the account is free", lambda F: F["lead_same"] == 1)
    add("C_four_same_noopp", "C", "joins when one of the four holds the same side on paper and none of the four holds the other side", lambda F: (F["four_same"] == 1) & (F["four_opp"] == 0))
    for k in (1, 2, 3):
        add(f"C_four_same_and_net_K{k}", "C", f"one of the four holds the same side on paper AND net families holding is at least {k}", lambda F, k=k: (F["four_same"] == 1) & (F["hs_f"] - F["ho_f"] >= k))
    for lab in ("1", "5", "15"):
        for k in (1, 2, 3, 4):
            add(f"D_recent{lab}m_K{k}", "D", f"joins when at least {k} other families signalled its side in the last {lab} min", lambda F, k=k, lab=lab: F["rs" + lab] >= k)
            add(f"D_recentnet{lab}m_K{k}", "D", f"joins when families signalling its side minus against in the last {lab} min is at least {k}", lambda F, k=k, lab=lab: F["rs" + lab] - F["ro" + lab] >= k)
        for k in (3, 5, 7):
            add(f"D_recentfine{lab}m_K{k}", "D", f"joins when at least {k} other fine families signalled its side in the last {lab} min", lambda F, k=k, lab=lab: F["rs" + lab + "_2"] - F["ro" + lab + "_2"] >= k)
    for k in (2, 3):
        for lab in ("5", "15"):
            add(f"E_hold_net_K{k}_and_recent{lab}m", "E", f"net families holding at least {k} AND at least 1 other family signalled its side in the last {lab} min", lambda F, k=k, lab=lab: (F["hs_f"] - F["ho_f"] >= k) & (F["rs" + lab] >= 1))
    # the same, but control books (placebo strategies) may not be added
    for nm in ("A_net_K2", "A_net_K3", "A_net_K4", "A_clean_K3", "B_netbooks_N20", "C_four_same", "D_recentnet5m_K3"):
        g, how, fn = V[nm]
        add(nm + "_noctl", g + "_noctl", how + " (control books cannot be added)", lambda F, fn=fn: fn(F) & ~F["ctl"])

    res = {}
    for name, (group, how, fn) in V.items():
        by = {d: run_day(d, fn(FT[d]) & ~FT[d]["four"]) for d in K.DAYS}
        sc = K.evaluate(by)
        ex = [(d, t) for d in K.DAYS for t in by[d] if t["src"] not in FOUR]
        kb = {(d, t["src"], t["t_in"]) for d in K.DAYS for t in base[d]}; kn = {(d, t["src"], t["t_in"]) for d in K.DAYS for t in by[d]}
        b = brief(sc); b.update(group=group, how=how, signals_qualifying=int(sum((fn(FT[d]) & ~FT[d]["four"]).sum() for d in K.DAYS)))
        for sn, ds in (("all36", set(K.DAYS)), ("first18", sets["first18"]), ("last18", sets["last18"]), ("live10", sets["live10"])):
            x = [float(t["ret_pct"]) for d, t in ex if d in ds]
            b["added_" + sn] = {"trades": len(x), "lost": sum(r <= 0 for r in x), "avg_ret": round(float(np.mean(x)), 2) if x else None}
        b["four_trades_missed"] = len(kb - kn)
        h1nb = K._walk(by, [d for d in K.H1 if d not in K.BIG])[0]; b["first18_no_27oct"] = {x: h1nb[x] for x in ("end_rs", "trades", "lost")}
        fam_ct = {}
        for d, t in ex: fam_ct[fam(t["src"])] = fam_ct.get(fam(t["src"]), 0) + 1
        b["added_by_family"] = fam_ct
        res[name] = (b, by, sc)
        out["variants"][name] = b
        print(f"{K.line(name, sc)} | H1 {C.inr(sc['first18']['end_rs']):>15s} L{sc['first18']['lost']}/{sc['first18']['trades']} | added {b['added_all36']['trades']} L{b['added_all36']['lost']} avg {b['added_all36']['avg_ret']} | four missed {b['four_trades_missed']}", flush=True)
    fh1nb = K._walk(base, [d for d in K.H1 if d not in K.BIG])[0]
    out["four"]["first18_no_27oct"] = {x: fh1nb[x] for x in ("end_rs", "trades", "lost")}
    print(K.line("TODAY'S FOUR", fsc), "| H1", C.inr(fsc["first18"]["end_rs"]), f"L{fsc['first18']['lost']}/{fsc['first18']['trades']}", "| H1 no 27 Oct", C.inr(fh1nb["end_rs"]))

    # ---------- 4. choose on the first 18 days only ----------
    groups = {}
    for name, (b, by, sc) in res.items():
        groups.setdefault(b["group"], []).append((b["first18"]["end_rs"], name))
    out["chosen_on_first18"] = {}
    print("\nCHOSEN ON THE FIRST 18 DAYS ONLY (best first-18 money in each group)")
    for g, lst in groups.items():
        lst.sort(reverse=True); name = lst[0][1]; b, by, sc = res[name]
        out["chosen_on_first18"][g] = name
        print(f"  group {g:8s} -> {K.line(name, sc)} | H1 {C.inr(b['first18']['end_rs'])}")
    ranked = sorted(res, key=lambda n: -res[n][0]["first18"]["end_rs"])
    out["rank_by_first18"] = ranked
    out["rank_by_first18_no_27oct"] = sorted(res, key=lambda n: -res[n][0]["first18_no_27oct"]["end_rs"])
    top = ranked[:3]
    for extra_pick in (out["rank_by_first18_no_27oct"][0], sorted(res, key=lambda n: -res[n][0]["all36"]["end_rs"])[0], "C_four_same"):
        if extra_pick not in top: top.append(extra_pick)
    for name in top:
        b, by, sc = res[name]
        K.save(HERE, name, by, V[name][1] + ". Today's four trade as now under the live rules; the added book is admitted by the engine's extra-book rule; a trade is taken only when the account holds none.",
               extra={k: b[k] for k in ("added_all36", "added_first18", "added_last18", "added_live10", "four_trades_missed", "added_by_family", "first18_no_27oct")})
    out["saved"] = top; out["run_seconds"] = round(time.time() - t0)
    json.dump(out, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
    print("saved", top, "| done", out["run_seconds"], "s")


if __name__ == "__main__":
    main()
