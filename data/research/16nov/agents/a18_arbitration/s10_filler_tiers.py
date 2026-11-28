"""s10: the c20 side next to the tier-2 filler of the 17 Nov draft pool (lvl_trail_re with R-022), with the take-over
priced from the tape (the held option's BID at the trigger second; 16 Nov has no tape, a take-over there counts as
occupied, as account_sim does without a price). Question for this aspect: does it matter whether c20_9t (and the other
siblings) sit in tier 1 (they take the account over from the filler) or tier 2 (they do not, and the leader takes over
from them)?  Also: the unanimity check redone on the leader alone."""
import warnings
from common import *
import tape
from apex.conductor import account_sim as sim
from apex.engine import rules as _rules

B = books_with_ts()
REG = dict(_rules.register_rules())
print("R-021 in register:", "R-021" in REG, " R-022:", "R-022" in REG)


def price_at(day):
    def f(held, when):
        if day == "2026-11-16":
            return None
        q = tape.quote(day, held["key"], when)
        return q[0] if q else None
    return f


def run(members, takeover=True, admit=None):
    ms = [dict({"rule": None, "standing": "low", "ret_per_trade": 0.0, "from": "2026-01-01"}, **m) for m in members]
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for d in DAYS:
        books = {n: {"trades": v["trades"]} for n, v in B[d].items()}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[d] = sim.simulate_day(d, books, ms, order, reg=REG, admit=admit, price_at=price_at(d) if takeover else None)
    return out


def M(book, tier=1, rule=None, standing="low"):
    return {"book": book, "tier": tier, "rule": rule, "standing": standing}


base = acct(LIVE)
lead = M(TS, 1, None, "full")
fill = M("lvl_trail_re", 2, "R-022")
pools = {
    "P0  ts + 9t(R-021)                                   [no filler]": [lead, M("c20_9t", 1, "R-021")],
    "P1  ts + 9t(R-021, tier 1) + filler(tier 2)": [lead, M("c20_9t", 1, "R-021"), fill],
    "P2  ts + 9t(R-021, tier 2) + filler(tier 2), 9t ahead": [lead, M("c20_9t", 2, "R-021"), fill],
    "P3  ts + 9s,9v,9x,9t (R-021, tier 1) + filler           [17 Nov draft, ts leading]": [lead] + [M(b, 1, "R-021") for b in ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]] + [fill],
    "P4  st15 + 9s,9v,9x,9t (R-021, tier 1) + filler         [17 Nov draft as in pool.json]": [M("st15_c20_9y", 1, None, "full")] + [M(b, 1, "R-021") for b in ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]] + [fill],
    "P5  ts alone + filler": [lead, fill],
    "P6  ts + 9s,9v,9x,9t (R-021)                          [no filler]": [lead] + [M(b, 1, "R-021") for b in ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]],
}
res = {}
for nm, ms in pools.items():
    r = run(ms)
    res[nm] = r
    tk = sum(r[d]["counts"]["takeover"] for d in DAYS)
    own = {}
    for d in DAYS:
        for t in r[d]["trades"]:
            own[t["src"]] = own.get(t["src"], 0) + 1
    print(f"\n{nm}\n   {short(r)}   take-overs {tk}")
    print("   " + by_day_line(r))
    print("   owners:", own)
    lab.compare(r, base)
print("\nP1 against P0 (what the filler adds next to the proposed c20 side):"); lab.compare(res[list(pools)[1]], res[list(pools)[0]])
print("P2 against P1 (9t in tier 2 instead of tier 1):"); lab.compare(res[list(pools)[2]], res[list(pools)[1]])
print("P1 against P3 (9t alone against the four siblings, filler present):"); lab.compare(res[list(pools)[1]], res[list(pools)[3]])
print("P3 against P4 (ts leading instead of st15, the rest as drafted):"); lab.compare(res[list(pools)[3]], res[list(pools)[4]])

# the take-overs of P1, one by one
print("\ntake-overs in P1 (filler trade cut short by a tier-1 trigger):")
r = res[list(pools)[1]]
for d in DAYS:
    tr = r[d]["trades"]
    for i, t in enumerate(tr):
        if t.get("takeover"):
            full = [x for x in B[d][t["src"]]["trades"] if x["t_in"] == t["t_in"] and x["key"] == t["key"]]
            nxt = tr[i + 1] if i + 1 < len(tr) else None
            print(f"   {d} {t['time_in']} {t['src']} {t['key'].split('|', 3)[3]} cut at {t['ret_pct']:+.1f} % (its own exit: {full[0]['ret_pct'] if full else float('nan'):+.1f} %) "
                  f"by {t['takeover']}" + (f", whose trade made {nxt['ret_pct']:+.1f} %" if nxt else ""))

print("\n(c') unanimity on the leader ALONE: ts trades only if c20_9s fired the same second on the same contract (or is holding)")
def unanimous(trig, m, t, taken, books):
    for x in (books.get("c20_9s") or {}).get("trades") or []:
        tt = x.get("trigger_t") or x["t_in"]
        if (abs(tt - trig) < 1.5 and x["key"] == t["key"]) or (tt < trig - 1.5 and trig < x["t_out"]):
            return None
    return "c20_9s did not fire"
a0 = acct([TS]); a1 = acct([TS], admit=unanimous)
print("   ts alone            :", short(a0)); print("   ts alone + unanimity:", short(a1))
lab.compare(a1, a0)
blk = []
for d in DAYS:
    kp = {tkey(t) for t in a1[d]["trades"]}
    blk += [(d, t["time_in"], t["ret_pct"]) for t in a0[d]["trades"] if tkey(t) not in kp]
print("   leader trades refused:", len(blk), "winners", sum(b[2] > 0 for b in blk), "sum", round(sum(b[2] for b in blk), 1), blk)
