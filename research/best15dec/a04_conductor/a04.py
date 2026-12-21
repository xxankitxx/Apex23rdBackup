"""15 Dec, agent a04: which conductor is best once filter B + rule G is on. Read-only study; writes only in this folder.
    py -3.13 a04.py <set>     sets: L (every Leader-family book as lead, with / without Breakout), X (day-kind switch pairs),
    C (clock switch pairs and cut hours), E (three books + one extra book, three ways of part 2), F (four + one extra)
Resumable: each call works for ~95 s, adds to rows_<set>.json, and says how many are left."""
import json, os, sys, time
T00 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import bkit as BK
K = BK.K; fam, loss = BK.fam, BK.loss
LEADS = [b for b in K.BOOKS if "c20_9" in b]; OUT = [b for b in K.BOOKS if "c20_9" not in b and b not in BK.REST]
THREE = ["spot_orb45", "apex_edge"]; HOURS = [10.0, 10.5, 11.0, 11.5, 12.0, 12.5, 13.0, 13.5]
key = lambda x: (x.get("src") or x.get("book"), round(float(x["t_in"])))


def g2x(extra, rest_extra, fam2_rest=30):
    """rule G part 2 that does not count the extra book's trades (and, when rest_extra is False, never rests the extra book)."""
    ex = set(extra)
    def rule(day, trig, m, t, closed, ctx):
        if m["book"] in ex and not rest_extra:
            return None
        c = [x for x in closed if x["src"] not in ex]
        if len(c) >= 2 and loss(c[-1]) and loss(c[-2]) and fam(c[-1]["src"]) == fam(c[-2]["src"]) and trig < float(c[-1]["t_out"]) + 60.0 * fam2_rest:
            return "G: a family lost twice running (extra book not counted), all rest"
        return None
    return rule


def rule_for(mode, extra=()):
    if mode == "bg":
        return BK.bg()
    if mode == "x1":      # extra book's losses not counted in part 2; the extra book still rests with the others
        return BK.both(g2x(extra, True), BK.g_rule(60, 0), BK.b_rule())
    if mode == "x2":      # not counted and never rested by part 2
        return BK.both(g2x(extra, False), BK.g_rule(60, 0), BK.b_rule())
    if mode == "plain":
        return None
    raise ValueError(mode)


def spec_of(name):
    p = name.split("|"); kind = p[0]
    if kind == "L":
        return {"lead": p[1], "others": BK.REST if p[2] == "B1" else THREE, "extra": []}, p[3]
    if kind == "X":
        a, b = p[1], p[2]
        return {"lead": (lambda day, hr, a=a, b=b: a if day in BK.EXPIRY else b), "others": BK.REST if p[3] == "B1" else THREE, "extra": []}, p[4]
    if kind == "C":
        a, b, h = p[1], p[2], float(p[3])
        return {"lead": (lambda day, hr, a=a, b=b, h=h: a if hr < h else b), "others": BK.REST if p[4] == "B1" else THREE, "extra": []}, p[5]
    if kind == "E":
        return {"lead": p[1], "others": THREE, "extra": [p[2]]}, p[3]
    if kind == "F":
        return {"lead": "ts_c20_9y", "others": BK.REST, "extra": [p[1]]}, p[2]
    if kind == "XE":     # day-kind switch, three books, one extra
        a, b = p[1], p[2]
        return {"lead": (lambda day, hr, a=a, b=b: a if day in BK.EXPIRY else b), "others": THREE, "extra": [p[3]]}, p[4]
    raise ValueError(name)


_ref = {}
def ref():
    if not _ref:
        _ref["four"] = BK.run(BK.CONDUCTORS["four"])[0]; _ref["bg"] = BK.run(BK.CONDUCTORS["four"], BK.bg())[0]
        _ref["kbg"] = {d: {key(x): x for x in _ref["bg"][d]} for d in K.DAYS}
    return _ref


def one(name):
    spec, mode = spec_of(name); by, refd = BK.run(spec, rule_for(mode, spec["extra"])); R = ref()
    o, sc = BK.summary(by, refd, R["four"])
    r = {"name": name}
    for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10"):
        r[k] = [o[k]["lost"], o[k]["trades"], o[k]["end_rs"], o[k]["deepest_fall_pct"]]
    r["refused"] = o["refused"]; r["days_vs_four"] = o["days"]
    # the difference from four + B + G, counted in trades
    add = drop = 0; dd = 0; pct = {x["day"]: x["day_pct"] for x in sc["day_by_day"]}
    if "bgpct" not in R:
        R["bgpct"] = {x["day"]: x["day_pct"] for x in K.evaluate(R["bg"])["day_by_day"]}
    bet = wor = 0
    for d in K.DAYS:
        a = {key(x) for x in by[d]}; b = set(R["kbg"][d]); add += len(a - b); drop += len(b - a)
        if a != b:
            dd += 1; bet += pct[d] > R["bgpct"][d]; wor += pct[d] < R["bgpct"][d]
    r["vs_bg"] = {"added": add, "dropped": drop, "days_differ": dd, "better": bet, "worse": wor}
    ex = set(spec["extra"])
    if ex:
        xt = [x for x in sc["ledger"] if x["book"] in ex]
        r["extra_trades"] = [sum(x["ret_pct"] <= 0 for x in xt), len(xt), sum(x["ret_pct"] >= 20 for x in xt)]
    return r, by, refd


def names(setname):
    if setname == "L":
        return [f"L|{l}|{b}|{m}" for l in LEADS for b in ("B1", "B0") for m in ("bg", "plain")]
    if setname == "X":
        return [f"X|{a}|{b}|B1|bg" for a in LEADS for b in LEADS if a != b]
    if setname == "X0":
        return [f"X|{a}|{b}|B0|bg" for a in LEADS for b in LEADS if a != b]
    if setname == "C":
        PM = ("c20_9s", "ts_c20_9y", "tp_c20_9y")      # cut 11:00: every morning book with three afternoon books, and fx in the morning with every afternoon book
        return [f"C|{a}|{b}|11.0|B1|bg" for a in LEADS for b in LEADS if a != b and (b in PM or a == "fx_c20_9y")]
    if setname == "E":
        xs = OUT + ["noise_brk"] + LEADS
        return [f"E|{l}|{x}|{m}" for l in ("ts_c20_9y", "c20_9s") for m in ("bg", "x2") for x in xs if x != l]
    if setname == "F":
        return [f"F|{x}|{m}" for m in ("bg", "x2") for x in OUT]
    return json.load(open(os.path.join(HERE, "names_%s.json" % setname)))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        fp = os.path.join(HERE, "rows_%s.json" % s); rows = json.load(open(fp)) if os.path.exists(fp) else {}
        todo = [n for n in names(s) if n not in rows]; n0 = len(todo)
        while todo and time.time() - T00 < 95:
            n = todo.pop(0); rows[n] = one(n)[0]
        if n0:
            json.dump(rows, open(fp, "w"))
        print(s, "done", len(rows), "left", len(todo), "this call", n0 - len(todo), round(time.time() - T00), "s")
