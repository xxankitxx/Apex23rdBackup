"""15 Dec 2026: shared toolkit for the ten-agent study of rule 3 (rest after a loss). Read-only; nothing in the system changes.
    import r3kit as R
    by, refused = R.run(rule)                    # live conductor, 36 days; rule(day, trig, m, t, closed, ctx) -> reason str or None
    by, refused = R.run(rule, policy="c9s")      # a shadow account (R.ACCTS lists (name, policy))
    sc = R.K.evaluate(by); print(R.K.line("name", sc)); R.save(folder, "name", by, "how it works", refused)
    R.rest_rule(minutes=60, same_side=True)      # the 15 Dec rule 3 (check: Rs 1,48,84,34,108, 239 trades, 101 lost)
In a rule: m is a dict (m["book"]); t is the candidate trade (rr, strike, entry, exit, t_in, t_out, signal_trig, ...; its exit is
the FUTURE, use it only to score); closed = the account's finished trades so far today (src, rr, t_in, t_out, entry, exit, pnl_rs);
ctx = {"day", "info": {(book, t_in): source trade}, "all": {book: [every paper trade of that book today]}, "state": {} (yours, per day)}.
Paper trades of other books may be used only up to `trig` (t_out <= trig): anything later is the future."""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8980")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "safe15dec"))
import lab as L
K, AS, SR, cond, fam, bidpath, fl = L.K, L.AS, L.SR, L.cond, L.fam, L.bidpath, L.fl
ACCTS, POOL, TODAY = L.ACCTS, L.POOL, L.TODAY
EXPIRY = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08")


def account_day(day, rule=None, policy=None, mode=None):
    allb, _ = L.books_for(day, mode)
    order = {n: i for i, n in enumerate(allb)}
    members = sorted(cond.active_entries(POOL, day, TODAY), key=lambda e: cond.priority_key(e, order))
    if policy:
        members = cond.shadow_members(policy, members, order, day, f"policy {policy}")
    bk = {m["book"]: {"trades": [dict(t) for t in allb[m["book"]]["trades"]]} for m in members if m["book"] in allb}
    base = cond.offline_admit(policy or "regime")
    ctx = {"day": day, "info": {(b, t["t_in"]): t for b, v in bk.items() for t in v["trades"]}, "all": {b: v["trades"] for b, v in allb.items()}, "state": {}}
    refused = []

    def admit(trig, m, t, closed, books):
        msg = base(trig, m, t, closed, books)
        if not msg and rule:
            msg = rule(day, trig, m, t, closed, ctx)
            if msg:
                refused.append({"day": day, "time": time.strftime("%H:%M", time.gmtime(float(trig) + 19800)), "book": m["book"], "side": t["rr"],
                                "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "rule": str(msg)[:60]})
        return msg
    r = AS.simulate_day(day, bk, members, order, reg=SR.REG, admit=admit, price_at=lambda held, when: L.price_at(day, held, when), bench={},
                        guards=() if policy in ("v1", "normal_duo", "regime") else cond.active_guards(POOL, day, TODAY))
    return r["trades"], refused


def run(rule=None, policy=None, mode=None, days=None):
    by, ref = {}, []
    for d in (days or K.DAYS):
        by[d], r = account_day(d, rule, policy, mode); ref += r
    return by, ref


def rest_rule(minutes=60, same_side=True, family=fam):
    def rule(day, trig, m, t, closed, ctx):
        f = family(m["book"])
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * minutes:
                break
            if (x.get("pnl_rs") or 0) <= 0 and family(x["src"]) == f and (not same_side or x["rr"] == t["rr"]):
                return "rest after a loss"
        return None
    return rule


def save(folder, name, by, how, refused=None):
    sc = K.evaluate(by); sc["name"] = name; sc["how"] = how; sc["refused"] = refused or []
    os.makedirs(folder, exist_ok=True)
    json.dump(sc, open(os.path.join(folder, name + ".json"), "w", encoding="utf-8"), indent=1, default=str)
    return sc


if __name__ == "__main__":
    for nm, rl in (("today's four", None), ("rule 3, side that lost", rest_rule()), ("rule 3, either side", rest_rule(same_side=False))):
        by, ref = run(rl); print(K.line(nm, K.evaluate(by)), "| refused", len(ref), "winners", sum(r["ret_pct"] > 0 for r in ref))
