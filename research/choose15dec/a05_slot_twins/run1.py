"""run 1: (1) every fixed combination, (2) chosen each morning, (4) by day type. One process."""
import time, itertools
from lib import *
t0 = time.time()
base = record("FOUR today", "baseline", K.four_days(), "today's four")
print(row("FOUR today"), flush=True)
print("expiry days", sorted(EXPIRY), flush=True)

# ---------- (1) fixed combinations
COMB = list(itertools.product(SL["L"], SL["O"], SL["P"]))
M = {}                                             # per-day multiple of each fixed combination
for c in COMB:
    by = static(*c); M[c] = {d: mult(by[d]) for d in DAYS}
    record("fixed " + "+".join(c), "fixed", by, "one book per slot, all days: " + " / ".join(c) + " / noise_brk")
print("fixed done", len(COMB), round(time.time() - t0), "s", flush=True)
chk = SUM["fixed c20_9s+spot_orb45+apex_edge"]
print("CHECK c20_9s leader:", chk["all36"], chk["live10"], flush=True)
dump("run1")

# ---------- (2) chosen each morning
ALONE = {b: {d: [float(t["ret_pct"]) for t in K.book_day(d, b)] for d in DAYS} for s in "LOP" for b in SL[s]}
def swap(s, b):
    c = [DEF["L"], DEF["O"], DEF["P"]]; c["LOP".index(s)] = b; return tuple(c)
ACCT = {b: {d: [float(t["ret_pct"]) for t in static_day(d, *swap(s, b))] for d in DAYS} for s in "LOP" for b in SL[s]}

def score(metric, src, b, hist):
    per = [src[b][d] for d in hist]; flat = [r for x in per for r in x]
    if metric == "profit":
        return math.prod(1 + r / 100 for r in flat)
    if metric == "winshare":
        return (sum(r > 0 for r in flat) / len(flat)) if flat else -1.0
    dm = sorted(math.prod(1 + r / 100 for r in x) for x in per)      # profit without the best day
    return math.prod(dm[:-1]) if len(dm) > 1 else 1.0

def choose(s, metric, src, hist):
    if not hist:
        return DEF[s]
    sc = {b: score(metric, src, b, hist) for b in SL[s]}; top = max(sc.values())
    if sc[DEF[s]] >= top - 1e-12:
        return DEF[s]
    return next(b for b in SL[s] if sc[b] >= top - 1e-12)

def morning(name, fam, slots, metric, src, histfn, how):
    by, pick = {}, {}
    for i, d in enumerate(DAYS):
        hist = histfn(i, d)
        c = tuple(choose(s, metric, src, hist) if s in slots else DEF[s] for s in "LOP")
        by[d] = static_day(d, *c); pick[d] = "+".join(c)
    record(name, fam, by, how, pick)

for basis, src in (("alone", ALONE), ("acct", ACCT)):
    for metric in ("profit", "winshare", "profit_xbest"):
        for n in (1, 3, 5, 10, 99):
            for slots in ("LOP", "L", "O", "P"):
                morning(f"morning {basis} {metric} last{n if n < 99 else 'All'} slots={slots}", "morning", slots, metric, src,
                        lambda i, d, n=n: DAYS[max(0, i - n):i],
                        f"each morning the slot(s) {slots} go to the twin with the best {metric} over the previous {n if n<99 else 'all'} days ({'each book alone on paper' if basis=='alone' else 'the account with that twin in the slot'}); ties keep today's book")
print("morning done", round(time.time() - t0), "s", flush=True)

# ---------- (4) by day type known at 9:15
# walk-forward: best twin on earlier days of the SAME type
for basis, src in (("alone", ALONE), ("acct", ACCT)):
    for metric in ("profit", "winshare"):
        for slots in ("LOP", "L"):
            morning(f"daytype-wf expiry {basis} {metric} slots={slots}", "daytype", slots, metric, src,
                    lambda i, d: [x for x in DAYS[:i] if (x in EXPIRY) == (d in EXPIRY)], "each morning: best twin on all earlier days of the same kind (expiry day or not)")
            morning(f"daytype-wf weekday {basis} {metric} slots={slots}", "daytype", slots, metric, src,
                    lambda i, d: [x for x in DAYS[:i] if WD[x] == WD[d]], "each morning: best twin on all earlier days with the same weekday")
# fixed table by type: chosen on the first 18 days (and, as hindsight, on all 36)
def best(cands, dl):
    if not dl:
        return (DEF["L"], DEF["O"], DEF["P"])
    return max(cands, key=lambda c: math.prod(M[c][d] for d in dl))
LONLY = [c for c in COMB if c[1] == DEF["O"] and c[2] == DEF["P"]]
for scope, cands in (("leader-only", LONLY), ("all-slots", COMB)):
    for sel, pool in (("chosen-first18", H1), ("hindsight-all36", DAYS)):
        tab = {e: best(cands, [d for d in pool if (d in EXPIRY) == e]) for e in (True, False)}
        by = {d: static_day(d, *tab[d in EXPIRY]) for d in DAYS}
        record(f"daytype-table expiry {scope} {sel}", "daytype", by, f"expiry days: {tab[True]}; other days: {tab[False]}", {d: "+".join(tab[d in EXPIRY]) for d in DAYS})
        tab = {w: best(cands, [d for d in pool if WD[d] == w]) for w in set(WD.values())}
        by = {d: static_day(d, *tab[WD[d]]) for d in DAYS}
        record(f"daytype-table weekday {scope} {sel}", "daytype", by, f"by weekday: {tab}", {d: "+".join(tab[WD[d]]) for d in DAYS})
print("daytype done", round(time.time() - t0), "s", flush=True)
dump("run1")

def show(fam, key, n=12, title=""):
    print(f"\n== {fam}: top {n} by {title}")
    for nm in sorted([k for k, v in SUM.items() if v["family"] == fam], key=key, reverse=True)[:n]:
        print(row(nm))
print(row("FOUR today"))
show("fixed", lambda k: SUM[k]["all36"]["end_rs"], 12, "all 36 (hindsight)")
show("fixed", lambda k: SUM[k]["first18"]["end_rs"], 12, "first 18 (the honest choice)")
show("fixed", lambda k: SUM[k]["live10"]["end_rs"], 8, "live 10 (hindsight)")
print("\n== fixed: one slot changed, the others today's")
for s in "LOP":
    for b in SL[s]:
        print(row("fixed " + "+".join(swap(s, b))))
show("morning", lambda k: SUM[k]["first18"]["end_rs"], 12, "first 18")
show("morning", lambda k: SUM[k]["all36"]["end_rs"], 12, "all 36")
show("morning", lambda k: SUM[k]["live10"]["end_rs"], 8, "live")
show("daytype", lambda k: SUM[k]["all36"]["end_rs"], 30, "all 36")
import statistics
mm = [SUM[k] for k in SUM if SUM[k]["family"] == "morning"]
print("morning variants", len(mm), "beat four all36:", sum(v["all36"]["end_rs"] > base["all36"]["end_rs"] for v in mm), "live:", sum(v["live10"]["end_rs"] > base["live10"]["end_rs"] for v in mm),
      "last18:", sum(v["last18"]["end_rs"] > base["last18"]["end_rs"] for v in mm))
ff = [SUM[k] for k in SUM if SUM[k]["family"] == "fixed"]
print("fixed variants", len(ff), "beat four all36:", sum(v["all36"]["end_rs"] > base["all36"]["end_rs"] for v in ff), "live:", sum(v["live10"]["end_rs"] > base["live10"]["end_rs"] for v in ff),
      "last18:", sum(v["last18"]["end_rs"] > base["last18"]["end_rs"] for v in ff), "first18:", sum(v["first18"]["end_rs"] > base["first18"]["end_rs"] for v in ff))
print("total", round(time.time() - t0), "s")
