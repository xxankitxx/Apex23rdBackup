"""a09 part 1: rule 3 (side that lost / either side; 30, 60, 90, 120 min) on all 33 conductor accounts and all 120 books alone.
    set APEX_PORT=8989 ; py -3.13 p1_across.py   -> p1_accounts.json, p1_books.json"""
import json, os, sys, time
os.environ.setdefault("APEX_PORT", "8989")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import r3kit as R
K = R.K
VARS = [(s, mnt) for s in (True, False) for mnt in (30, 60, 90, 120)]


def vname(s, mnt):
    return f"{'side' if s else 'either'}_{mnt}"


def card(by):
    w = lambda dl, *a: K._walk(by, dl, *a)
    a, rows, per = w(K.DAYS)
    return {"all36": a, "live10": w(K.LIVE)[0], "first18": w(K.H1)[0], "last18": w(K.H2)[0], "no_big_days": w(K.NOBIG)[0],
            "real_costs": w(K.DAYS, 0.005, 25e5)[0], "real_costs_live10": w(K.LIVE, 0.005, 25e5)[0],
            "day_pct": {d: round(100.0 * (_mult(by.get(d) or []) - 1.0), 4) for d in K.DAYS}}


def _mult(ts):
    """the day's result with no lot rounding: the product of exit / entry (so a day with the same trades reads the same)."""
    x = 1.0
    for t in ts:
        x *= float(t["exit"]) / float(t["entry"])
    return x


def versus(c, b):
    """c against its own base b: day counts and the four yes/no answers."""
    bet = [d for d in K.DAYS if c["day_pct"][d] > b["day_pct"][d] + 1e-9]; wor = [d for d in K.DAYS if c["day_pct"][d] < b["day_pct"][d] - 1e-9]
    return {"days_better": len(bet), "days_worse": len(wor), "live_days_better": sum(d in K.LIVE for d in bet), "live_days_worse": sum(d in K.LIVE for d in wor),
            "fewer_losers": c["all36"]["lost"] < b["all36"]["lost"], "lower_loss_share": (c["all36"]["lost"] / max(1, c["all36"]["trades"])) < (b["all36"]["lost"] / max(1, b["all36"]["trades"])),
            "more_money": c["all36"]["end_rs"] > b["all36"]["end_rs"], "more_costs": c["real_costs"]["end_rs"] > b["real_costs"]["end_rs"],
            "more_live": c["live10"]["end_rs"] > b["live10"]["end_rs"], "more_live_costs": c["real_costs_live10"]["end_rs"] > b["real_costs_live10"]["end_rs"],
            "more_first18": c["first18"]["end_rs"] > b["first18"]["end_rs"], "more_last18": c["last18"]["end_rs"] > b["last18"]["end_rs"],
            "more_no_big": c["no_big_days"]["end_rs"] > b["no_big_days"]["end_rs"], "shallower_fall": c["all36"]["deepest_fall_pct"] > b["all36"]["deepest_fall_pct"],
            "same": c["all36"]["end_rs"] == b["all36"]["end_rs"] and c["all36"]["trades"] == b["all36"]["trades"]}


def book_alone(day, book, minutes=None, same_side=True):
    tr = sorted(K.C.load()[day]["books"].get(book) or [], key=lambda t: t["t_in"])
    if minutes is None:
        return tr, []
    closed, ref = [], []
    for t in tr:
        trig = float(t.get("trigger_t") or t["t_in"]); hit = False
        for x in reversed(closed):
            if float(x["t_out"]) > trig:          # still open at this second: its result is the future
                continue
            if trig >= float(x["t_out"]) + 60.0 * minutes:
                break
            if float(x["exit"]) <= float(x["entry"]) and (not same_side or x["rr"] == t["rr"]):
                hit = True; break
        if hit:
            ref.append(round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1))
        else:
            closed.append(t)
    return closed, ref


def accounts():
    out = {}; t0 = time.time()
    for name, policy in R.ACCTS:
        try:
            by, _ = R.run(None, policy=policy); b = card(by); row = {"policy": policy, "base": b, "rules": {}}
            for s, mnt in VARS:
                by, ref = R.run(R.rest_rule(mnt, s), policy=policy); c = card(by)
                c["refused_losers"] = sum(r["ret_pct"] <= 0 for r in ref); c["refused_winners"] = sum(r["ret_pct"] > 0 for r in ref)
                c["vs"] = versus(c, b); row["rules"][vname(s, mnt)] = c
            out[name] = row
        except Exception as ex:
            out[name] = {"policy": policy, "error": repr(ex)[:200]}
        print(name, round(time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(HERE, "p1_accounts.json"), "w"), indent=1)


def books():
    out = {}
    for bk in K.BOOKS:
        by = {d: book_alone(d, bk)[0] for d in K.DAYS}; b = card(by); row = {"family": R.fam(bk), "base": b, "rules": {}}
        for s, mnt in VARS:
            by, ref = {}, []
            for d in K.DAYS:
                by[d], r = book_alone(d, bk, mnt, s); ref += r
            c = card(by); c["refused_losers"] = sum(r <= 0 for r in ref); c["refused_winners"] = sum(r > 0 for r in ref); c["vs"] = versus(c, b); row["rules"][vname(s, mnt)] = c
        out[bk] = row
    json.dump(out, open(os.path.join(HERE, "p1_books.json"), "w"), indent=1)


if __name__ == "__main__":
    t0 = time.time()
    if "books" in sys.argv: books()
    else: accounts()
    print("done", round(time.time() - t0), "s")
