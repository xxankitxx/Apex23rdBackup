"""15 Dec 2026, agent a02: rule G's two parts taken apart, filter B kept as it is. Read-only study.
part1(...) = the Leader's rest on the side that lost; part2(...) = the rest after one family loses twice running."""
import json, os, sys
import numpy as np
os.environ.setdefault("APEX_PORT", "9002")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import bkit as BK
fam, loss, tod, R = BK.fam, BK.loss, BK.tod, BK.R
_gb = {}


def fut(day, t):
    D = R.fl(day); a = D["fmid"]; i = int(min(max(round(float(t) - D["t_open"]), 0), len(a) - 1))
    while i > 0 and not np.isfinite(a[i]):
        i -= 1
    return float(a[i])


def gave_back(day, x, pct=1.0):
    """the losing trade was pct % in profit (on the bid) at some second before it closed. Uses only the past of a closed trade."""
    k = (day, x["src"], round(float(x["t_in"])), pct)
    if k not in _gb:
        b = R.bidpath(day, x)
        if b is None:
            _gb[k] = True
        else:
            n = int(round(float(x["t_out"]) - float(x["t_in"])))
            _gb[k] = bool(float(np.nanmax(b[:max(n, 1)])) >= float(x["entry"]) * (1 + pct / 100.0))
    return _gb[k]


def part1(mins=60, lift=None, giveback=False, until=None, side="same", shift=0):
    """Leader family rests `mins` minutes on the side that lost after a losing Leader trade.
    lift: points the future must move the candidate's way since the loss to end the rest early; giveback: only give-back losses count;
    until: hour of day from which the part is off; side='opp' and shift (minutes the window is moved later) are placebos."""
    def rule(day, trig, m, t, closed, ctx):
        if not mins or fam(m["book"]) != "Leader" or (until and tod(trig) >= until):
            return None
        for x in reversed(closed):
            if trig >= float(x["t_out"]) + 60.0 * (mins + shift):
                break
            if trig < float(x["t_out"]) + 60.0 * shift:
                continue
            if loss(x) and fam(x["src"]) == "Leader" and ((x["rr"] == t["rr"]) == (side == "same")):
                if giveback and not gave_back(day, x):
                    continue
                if lift and (fut(day, trig) - fut(day, x["t_out"])) * (1 if t["rr"] == "CE" else -1) >= lift:
                    continue
                return "G1: Leader rests on the side that lost"
        return None
    return rule


def part2(mins=30, fams=None, who="all", same_side=False, mode="adjacent", side_only=False, wins=False):
    """one family loses twice running -> rest `mins` minutes from the second loss.
    fams: families whose double loss counts (None = any); who: 'all' books rest or only the 'family' that lost;
    same_side: the two losses must be on the same side; side_only: the rest covers only that side (needs same_side);
    mode: 'adjacent' = the account's last two trades (as rule G); 'nowin' = the family's own last two trades, other families'
    losses may sit between, a win between resets; 'any' = the family's own last two trades whatever sits between.
    wins=True is a placebo: two WINS running by one family."""
    bad = (lambda x: not loss(x)) if wins else loss
    def pairs(closed):
        if mode == "adjacent":
            if len(closed) >= 2 and fam(closed[-1]["src"]) == fam(closed[-2]["src"]):
                yield closed[-2], closed[-1]
            return
        seen = {}
        for i in range(len(closed) - 1, -1, -1):
            f = fam(closed[i]["src"])
            if f in seen:
                if seen[f] is not None:
                    j = seen[f]
                    if mode == "any" or all(loss(y) for y in closed[i + 1:j]):
                        yield closed[i], closed[j]
                    seen[f] = None
            else:
                seen[f] = i
    def rule(day, trig, m, t, closed, ctx):
        if not mins:
            return None
        for a, b in pairs(closed):
            f = fam(b["src"])
            if not (bad(a) and bad(b)) or trig >= float(b["t_out"]) + 60.0 * mins:
                continue
            if (fams and f not in fams) or (same_side and a["rr"] != b["rr"]):
                continue
            if who == "family" and fam(m["book"]) != f:
                continue
            if side_only and t["rr"] != b["rr"]:
                continue
            return "G2: a family lost twice running"
        return None
    return rule


def rule_of(p1=None, p2=None, b=True):
    return BK.both(part2(**p2) if p2 is not None else None, part1(**p1) if p1 is not None else None, BK.b_rule() if b else None)


_base = {}


def base(cname="four"):
    if cname not in _base:
        _base[cname] = BK.run(BK.CONDUCTORS[cname])[0]
    return _base[cname]


def row(name, p1, p2, cname="four", b=True, keep=False):
    by, ref = BK.run(BK.CONDUCTORS[cname], rule_of(p1, p2, b))
    o, sc = BK.summary(by, ref, base(cname))
    r = {"name": name, "conductor": cname, "p1": p1, "p2": p2, "B": b,
         "lost": o["all36"]["lost"], "trades": o["all36"]["trades"], "money": o["all36"]["end_rs"], "fall": o["all36"]["deepest_fall_pct"],
         "live": [o["live10"]["lost"], o["live10"]["trades"], o["live10"]["end_rs"]],
         "first18": [o["first18"]["lost"], o["first18"]["trades"], o["first18"]["end_rs"]],
         "last18": [o["last18"]["lost"], o["last18"]["trades"], o["last18"]["end_rs"]],
         "no_big": o["no_big_days"]["end_rs"], "real": o["real_costs"]["end_rs"], "refused": o["refused"], "days": o["days"]}
    return (r, by, ref) if keep else r


def cr(v):
    return "%.2f cr" % (v / 1e7) if v >= 1e7 else "%.2f L" % (v / 1e5)


def show(r):
    print("%-34s %3d/%3d %12s fall %5.1f | live %2d/%2d %8s | f18 %9s l18 %9s | nobig %9s real %9s | ref %s days %s" % (
        r["name"][:34], r["lost"], r["trades"], cr(r["money"]), r["fall"], r["live"][0], r["live"][1], cr(r["live"][2]),
        cr(r["first18"][2]), cr(r["last18"][2]), cr(r["no_big"]), cr(r["real"]), r["refused"], r["days"]))


def batch(tag, items, cname="four", b=True):
    """items: [(name, p1, p2)]; results appended to results_<tag>.json"""
    out = []
    for name, p1, p2 in items:
        r = row(name, p1, p2, cname, b); out.append(r); show(r)
    json.dump(out, open(os.path.join(HERE, "results_%s.json" % tag), "w"), indent=0)
    return out
