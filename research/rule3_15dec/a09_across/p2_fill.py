"""a09 part 2: while a family rests (rule 3), let ONE extra book trade, only during the rest. Chosen on 18 days, read on the other 18.
    set APEX_PORT=8989 ; py -3.13 p2_fill.py <stage>"""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8989")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K, L, cond, fam = R.K, R.L, R.cond, R.fam


def fill_day(day, filler, minutes=60, same_side=True, tier=2, fside="any", when="rest", policy=None, fill_minutes=None):
    """One day of the account with rule 3 on its own books and `filler` allowed only while another family rests.
    when: 'rest' (the idea), 'always' and 'notrest' (placebos). fside: any / other (not the side that lost) / same."""
    allb, _ = L.books_for(day, None)
    order = {n: i for i, n in enumerate(allb)}
    members = sorted(cond.active_entries(R.POOL, day, R.TODAY), key=lambda e: cond.priority_key(e, order))
    if policy:
        members = cond.shadow_members(policy, members, order, day, f"policy {policy}")
    own = {m["book"] for m in members}
    if filler and filler in allb and filler not in own:
        row = {"book": filler, "rule": None, "standing": "low", "ret_per_trade": 0.0, "from": day, "shadow": True, "tier": tier, "bench": False, "note": "a09 rest filler"}
        members = [m for m in members if cond.tier_of(m) == 1] + ([row] if tier == 1 else []) + [m for m in members if cond.tier_of(m) == 2] + ([row] if tier == 2 else [])
    else:
        filler = None
    bk = {m["book"]: {"trades": [dict(t) for t in allb[m["book"]]["trades"]]} for m in members if m["book"] in allb}
    base0 = cond.offline_admit(policy or "regime")
    refused = []; ff = fam(filler) if filler else None

    def base(trig, m, t, closed, books):
        if m["book"] == filler:
            return cond.regime_admit(day, m, t, closed=closed, now_s=float(trig), extra=(filler,))
        return base0(trig, m, t, closed, books)

    def rule(trig, m, t, closed):
        f = fam(m["book"]); lim = 60.0 * minutes; flim = 60.0 * (fill_minutes or minutes); rest_side = None; own_rest = False
        for x in reversed(closed):
            age = trig - float(x["t_out"])
            if age >= max(lim, flim):
                break
            if (x.get("pnl_rs") or 0) <= 0:
                fx = fam(x["src"])
                if age < lim and fx == f and (not same_side or x["rr"] == t["rr"]):
                    own_rest = True
                if age < flim and x["src"] != filler and fx != ff and rest_side is None:
                    rest_side = x["rr"]          # the latest loss of one of the account's own families inside the window
        if own_rest:
            return "rest after a loss"
        if m["book"] == filler:
            if when == "rest" and rest_side is None:
                return "filler: nobody rests"
            if when == "notrest" and rest_side is not None:
                return "filler: somebody rests (placebo)"
            if when == "rest" and fside == "other" and t["rr"] == rest_side:
                return "filler: the side that lost"
            if when == "rest" and fside == "same" and t["rr"] != rest_side:
                return "filler: not the side that lost"
        return None

    def admit(trig, m, t, closed, books):
        msg = base(trig, m, t, closed, books)
        if not msg:
            msg = rule(trig, m, t, closed)
            if msg and not msg.startswith("filler"):
                refused.append({"day": day, "time": time.strftime("%H:%M", time.gmtime(float(trig) + 19800)), "book": m["book"], "side": t["rr"],
                                "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "rule": msg})
        return msg
    r = R.AS.simulate_day(day, bk, members, order, reg=R.SR.REG, admit=admit, price_at=lambda held, when_: L.price_at(day, held, when_), bench={},
                          guards=() if policy in ("v1", "normal_duo", "regime") else cond.active_guards(R.POOL, day, R.TODAY))
    return r["trades"], refused


def fill_run(filler, days=None, **kw):
    by, ref = {}, []
    for d in (days or K.DAYS):
        by[d], r = fill_day(d, filler, **kw); ref += r
    return by, ref


def brief(by, filler=None):
    w = lambda dl, *a: K._walk(by, dl, *a)[0]
    o = {"all36": w(K.DAYS), "live10": w(K.LIVE), "first18": w(K.H1), "last18": w(K.H2), "no_big_days": w(K.NOBIG), "real_costs": w(K.DAYS, 0.005, 25e5), "real_costs_live10": w(K.LIVE, 0.005, 25e5)}
    if filler:
        for nm, dl in (("all36", K.DAYS), ("first18", K.H1), ("last18", K.H2), ("live10", K.LIVE)):
            ft = [100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0) for d in dl for t in by[d] if t["src"] == filler]
            o["fill_" + nm] = {"trades": len(ft), "lost": sum(x <= 0 for x in ft), "big_wins_20pct": sum(x >= 20 for x in ft), "big_losses_20pct": sum(x <= -20 for x in ft), "sum_pct": round(sum(ft), 1),
                               "takeovers": sum(1 for d in dl for t in by[d] if t["src"] == filler and t.get("takeover"))}
    return o


CONFIGS = [dict(same_side=s, tier=tr, fside=fs) for s in (True, False) for tr in (2, 1) for fs in ("any", "other", "same")]
ckey = lambda c: f"{'side' if c['same_side'] else 'either'}60_t{c['tier']}_{c['fside']}" + ("" if c.get("when", "rest") == "rest" else "_" + c["when"]) + ("" if c.get("minutes", 60) == 60 else f"_m{c['minutes']}")

if __name__ == "__main__":
    t0 = time.time(); stage = sys.argv[1]
    if stage == "check":
        for s in (True, False):
            by, ref = fill_run(None, same_side=s); print(K.line(f"no filler, same_side={s}", K.evaluate(by)), len(ref), sum(r["ret_pct"] > 0 for r in ref))
        by, ref = fill_run("c20_9s"); print(K.line("c20_9s filler", K.evaluate(by)), brief(by, "c20_9s")["fill_all36"], round(time.time() - t0, 1))
    if stage.startswith("scan"):                     # scan<i>: config i, every book as the filler
        i = int(stage[4:]); c = CONFIGS[i]; path = os.path.join(HERE, "p2_scan.json")
        S = json.load(open(path)) if os.path.exists(path) else {}
        four = set(K.FOUR); out = {}
        for b in K.BOOKS:
            if b in four:
                continue
            by, _ = fill_run(b, **c); out[b] = brief(by, b)
            if time.time() - t0 > 100:
                print("STOPPED EARLY at", b); break
        S[ckey(c)] = out; json.dump(S, open(path, "w"), indent=0)
        print(ckey(c), len(out), "books")
    print("done", round(time.time() - t0), "s")
