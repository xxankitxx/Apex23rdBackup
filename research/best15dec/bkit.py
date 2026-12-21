"""15 Dec 2026 (owner): toolkit for 'the best conductor, then B + G on it, then variations around B + G'. Read-only; nothing in the system changes.
    import bkit as BK
    by, refused = BK.run(BK.CONDUCTORS["four"])                         # any conductor, no extra rule
    by, refused = BK.run(BK.CONDUCTORS["clock"], BK.bg())               # with filter B + rule G
    sc = BK.K.evaluate(by); print(BK.K.line("name", sc)); BK.save(folder, "name", by, "how", refused)
A CONDUCTOR is {"lead": book | function(day, hour)->book, "others": [books that trade as members of today's four], "extra": [outside books]}.
  The lead book sits in the Leader's place (engine's own admission, conductor.regime_admit lead=); "extra" books are admitted as the
  engine admits an extra book. Check figures: four Rs 33,91,32,844 (257, 115 lost); c9s Rs 38,25,17,432; cxe Rs 95,37,45,449;
  clock Rs 2,15,84,91,061; four + B + G Rs 3,86,92,37,074 (233, 94 lost).
A RULE is rule(day, trig, m, t, closed, ctx) -> reason or None, asked only after the account's own rules said yes.
  m["book"]; t = candidate trade (its exit/ret_pct are the FUTURE: never decide with them); closed = account trades finished so far today
  (src, rr, t_in, t_out, entry, exit, pnl_rs); ctx = {"day", "lead": the lead book now, "feat": Greeks one second before the signal for
  this trade (iv, delta, theta_pct_min, dte, d_iv_60 ...; see research/greeks15dec/feat.py), "all": every book's paper trades today
  (use only those with t_out <= trig), "state": {} yours per day}.
bg(thr, lead_rest, fam2_rest, ...) builds filter B + rule G; b_rule / g_rule give the parts."""
import copy, json, os, pickle, sys, time
import numpy as np
os.environ.setdefault("APEX_PORT", "8993")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(RES, "rule3_15dec")]
import r3kit as R
K, L, cond, fam, C, SR = R.K, R.L, R.cond, R.fam, R.K.C, R.SR
FE = pickle.load(open(os.path.join(RES, "greeks15dec", "feat.pkl"), "rb"))
EXPIRY = R.EXPIRY; REST = ["spot_orb45", "apex_edge", "noise_brk"]; THR = 14.53082523953833
loss = lambda x: (x.get("pnl_rs") or 0) <= 0
tod = lambda t: (float(t) + 19800) % 86400 / 3600.0
CONDUCTORS = {
    "four": {"lead": "ts_c20_9y", "others": REST, "extra": []},
    "c9s": {"lead": "c20_9s", "others": REST, "extra": []},
    "cxe": {"lead": lambda day, hr: "ts_c20_9y" if day in EXPIRY else "c20_9s", "others": REST, "extra": []},
    "clock": {"lead": lambda day, hr: "fx_c20_9y" if hr < 11.0 else "c20_9s", "others": REST, "extra": []},
    # from search.py (15 Dec): the fixed pools that made the most on the 36 days
    "p02pool": {"lead": "c20_9s", "others": ["spot_orb45", "apex_edge"], "extra": ["p02_clock"]},     # most money, 912 trades, fails real costs
    "c9s_fade": {"lead": "c20_9s", "others": ["spot_orb45", "apex_edge"], "extra": ["fade3x"]},
    "ts_fade": {"lead": "ts_c20_9y", "others": ["spot_orb45", "apex_edge"], "extra": ["fade3x"]},
    "c9s_three": {"lead": "c20_9s", "others": ["spot_orb45", "apex_edge"], "extra": []},
    "ts_three": {"lead": "ts_c20_9y", "others": ["spot_orb45", "apex_edge"], "extra": []},
}


def leads_of(spec, day):
    ld = spec["lead"]
    if not callable(ld):
        return [ld] if ld else []
    return sorted({ld(day, h) for h in (9.5, 10.5, 11.5, 12.5, 13.5, 14.5, 15.2)})


def account_day(day, spec, rule=None, xform=None):
    D = C.load()[day]["books"]; lds = leads_of(spec, day)
    names = [n for n in lds + list(spec["others"]) + list(spec["extra"]) if n in D]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names}
    if xform:                                     # xform(day, book, trade) -> trade (an exit re-priced from the tape)
        bk = {n: {"trades": [xform(day, n, t) for t in v["trades"]]} for n, v in bk.items()}
    ctx = {"day": day, "all": D, "state": {}}; refused = []; ex = tuple(spec["extra"])

    def admit(trig, m, t, closed, books):
        b = m["book"]; now_lead = spec["lead"](day, tod(trig)) if callable(spec["lead"]) else spec["lead"]
        if b in lds and b != now_lead:
            return "not the lead book at this hour"
        if b in lds:
            msg = None if b == "ts_c20_9y" and not callable(spec["lead"]) and len(lds) == 1 and False else cond.regime_admit(day, m, t, closed=closed, now_s=trig, lead=(None if b == "ts_c20_9y" else b))
        elif b in ex:
            msg = cond.regime_admit(day, m, t, closed=closed, now_s=trig, extra=(b,))
        else:
            msg = cond.regime_admit(day, m, t, closed=closed, now_s=trig)
        if not msg and rule:
            ctx["lead"] = now_lead; ctx["feat"] = FE.get((day, b, round(float(t["t_in"]))))
            msg = rule(day, trig, m, t, closed, ctx)
            if msg:
                refused.append({"day": day, "time": time.strftime("%H:%M", time.gmtime(float(trig) + 19800)), "book": b, "side": t["rr"],
                                "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "rule": str(msg)[:70]})
        return msg
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"], refused


def run(spec, rule=None, days=None, xform=None):
    by, ref = {}, []
    for d in (days or K.DAYS):
        by[d], r = account_day(d, spec, rule, xform); ref += r
    return by, ref


def b_rule(thr=THR, reading="iv", low=True, who="lead"):
    """filter B: the lead book (who='lead'), every Leader-family book ('family') or every book ('all') is refused when the reading is under thr."""
    def rule(day, trig, m, t, closed, ctx):
        b = m["book"]
        if (who == "lead" and b != ctx["lead"]) or (who == "family" and fam(b) != "Leader"):
            return None
        f = ctx["feat"]
        if f and np.isfinite(f[reading]) and (f[reading] < thr if low else f[reading] > thr):
            return "B: %s %s %.2f" % (reading, "under" if low else "over", thr)
        return None
    return rule


def g_rule(lead_rest=60, fam2_rest=30):
    """rule G: (1) after a losing Leader-family trade the Leader family rests lead_rest minutes on that side;
    (2) one family loses twice running: every book rests fam2_rest minutes. A part is off when its minutes are 0/None."""
    def rule(day, trig, m, t, closed, ctx):
        if fam2_rest and len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) and fam(closed[-1]["src"]) == fam(closed[-2]["src"]) and trig < float(closed[-1]["t_out"]) + 60.0 * fam2_rest:
            return "G: a family lost twice running, all rest"
        if lead_rest and fam(m["book"]) == "Leader":
            for x in reversed(closed):
                if trig >= float(x["t_out"]) + 60.0 * lead_rest:
                    break
                if loss(x) and fam(x["src"]) == "Leader" and x["rr"] == t["rr"]:
                    return "G: Leader rests on the side that lost"
        return None
    return rule


def both(*rules):
    def rule(day, trig, m, t, closed, ctx):
        for r in rules:
            msg = r(day, trig, m, t, closed, ctx) if r else None
            if msg:
                return msg
        return None
    return rule


def bg(thr=THR, lead_rest=60, fam2_rest=30):
    return both(g_rule(lead_rest, fam2_rest), b_rule(thr))


def summary(by, ref, base_by=None):
    sc = K.evaluate(by)
    o = {k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}
    o["refused"] = [sum(r["ret_pct"] <= 0 for r in ref), sum(0 < r["ret_pct"] < 20 for r in ref), sum(r["ret_pct"] >= 20 for r in ref)]
    if base_by is not None:                       # only days whose trades differ are counted
        key = lambda x: (x.get("src") or x.get("book"), round(float(x["t_in"]))); b = K.evaluate(base_by)
        pct = lambda s: {r["day"]: r["day_pct"] for r in s["day_by_day"]}; p, q = pct(sc), pct(b)
        ch = [d for d in K.DAYS if {key(x) for x in by[d]} != {key(x) for x in base_by[d]}]
        o["days"] = [sum(p[d] > q[d] for d in ch), sum(p[d] < q[d] for d in ch), 36 - len(ch)]
    return o, sc


def save(folder, name, by, how, refused=None):
    sc = K.evaluate(by); sc["name"] = name; sc["how"] = how; sc["refused"] = refused or []
    os.makedirs(folder, exist_ok=True); json.dump(sc, open(os.path.join(folder, name + ".json"), "w", encoding="utf-8"), indent=1, default=str)
    return sc


if __name__ == "__main__":
    for nm, spec in CONDUCTORS.items():
        by, _ = run(spec); print(K.line(nm, K.evaluate(by)))
        by, ref = run(spec, bg()); print(K.line(nm + " + B + G", K.evaluate(by)), "| refused", len(ref))
