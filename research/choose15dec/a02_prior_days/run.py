"""15 Dec 2026, agent a02: the conductor chosen each morning at 9:15 from how books did on EARLIER days, kept all day.
    APEX_PORT=8982 py -3.13 research/choose15dec/a02_prior_days/run.py
Every book's record on earlier days = the book alone on paper (its own trades, entry to exit, compounded).
Look-back L = the L most recent earlier taped days (1,2,3,5,10), 'all' = every earlier day (from day 2), 'all5' = every
earlier day once five exist. Until the look-back is full the pool is today's four.
Rankings: comp (compounded profit), sumday (sum of day %), wintr (share of winning trades, at least 3 trades, 2 when
L=1; ties by comp), windays (share of days in the window that ended up; ties by sumday), dropbest (compounded profit
with the book's best day in the window left out; not defined for L=1). A book must have traded in the window.
Shapes: a = the chosen N books replace the four (K.live_rule lead = ts_c20_9y if chosen, else the best-ranked chosen
book with 'c20_9' in its name, else the first chosen; extra = the other chosen books outside the four);
b = the four + the N best OUTSIDE books after them (extra=); c = the weakest of the four over the look-back (same
ranking) gives its slot to the best outside book (extra=).  _fam = one book per family."""
import json, math, os, pickle, sys, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
FOUR, DAYS = K.FOUR, K.DAYS


def fam(b):
    if "c20_9" in b: return "Leader"
    if b == "apex_edge" or b.startswith("edge_"): return "Pullback"
    if b.startswith("spot_orb"): return "Opening range"
    if b.startswith("fade") or b == "orbfade": return "Fade"
    if b.startswith(("p02_", "p05_")): return "Forecast"
    if b.startswith("t28_"): return "t28"
    return "other"


# each book's own day: (multiplier, trades, wins)
REC = {}
for d in DAYS:
    for b in K.BOOKS:
        ts = sorted(K.book_day(d, b), key=lambda t: t["t_in"]); m = 1.0; n = w = 0
        for t in ts:
            e, x = float(t["entry"]), float(t["exit"])
            if e <= 0: continue
            m *= x / e; n += 1; w += x > e
        REC[d, b] = (m, n, w)

LOOKS = [("1", 1), ("2", 2), ("3", 3), ("5", 5), ("10", 10), ("all", None), ("all5", None)]
METRICS = ["comp", "sumday", "wintr", "windays", "dropbest"]


def window(i, lk):
    name, L = lk
    if name == "all": return DAYS[:i] if i >= 1 else None
    if name == "all5": return DAYS[:i] if i >= 5 else None
    return DAYS[i - L:i] if i >= L else None


def score(b, W, metric):
    r = [REC[d, b] for d in W]; n = sum(x[1] for x in r)
    if n == 0: return None
    comp = math.prod(x[0] for x in r) - 1.0; sumday = sum(100.0 * (x[0] - 1.0) for x in r)
    if metric == "comp": return (comp,)
    if metric == "sumday": return (sumday,)
    if metric == "wintr":
        if n < (2 if len(W) == 1 else 3): return None
        return (sum(x[2] for x in r) / n, comp)
    if metric == "windays": return (sum(x[0] > 1.0 for x in r) / len(W), sumday)
    if metric == "dropbest":
        if len(W) < 2: return None
        ms = sorted(x[0] for x in r); return (math.prod(ms[:-1]) - 1.0,)


RANK = {}


def ranking(i, lk, metric):
    k = (i, lk[0], metric)
    if k not in RANK:
        W = window(i, lk)
        if W is None: RANK[k] = None
        else:
            sc = [(score(b, W, metric), b) for b in K.BOOKS]
            RANK[k] = sorted([(s, b) for s, b in sc if s is not None], key=lambda z: (tuple(-v for v in z[0]), z[1]))
    return RANK[k]


def pick(rk, n, onefam, skip=(), taken=()):
    out, fams = [], set(taken)
    for s, b in rk:
        if b in skip: continue
        if onefam and fam(b) in fams: continue
        out.append(b); fams.add(fam(b))
        if len(out) == n: break
    return out


CACHE = os.path.join(HERE, "sims.pkl"); BUDGET = 440.0      # each run stays under 10 minutes; the finished account-days are kept and the next run resumes
SIM = pickle.load(open(CACHE, "rb")) if os.path.exists(CACHE) else {}
NEW = [0]


class OutOfTime(Exception):
    pass



def sim(d, names, lead, extra):
    k = (d, tuple(names), lead, tuple(extra))
    if k not in SIM:
        if time.time() - t0 > BUDGET: raise OutOfTime
        NEW[0] += 1
        if list(names) == FOUR and not lead and not extra: SIM[k] = K.four_days()[d]
        else: SIM[k] = K.account(d, list(names), admit=lambda trig, m, t, closed, bk: K.live_rule(d, m, t, closed, trig, lead=lead, extra=tuple(extra)))
    return SIM[k]


def pool_for(i, shape, lk, metric, n, onefam):
    """-> (names, lead, extra) for day index i, or None = today's four"""
    rk = ranking(i, lk, metric)
    if not rk: return None
    if shape == "a":
        ch = pick(rk, n, onefam)
        if not ch: return None
        lead = "ts_c20_9y" if "ts_c20_9y" in ch else next((b for b in ch if "c20_9" in b), ch[0])
        if lead == "ts_c20_9y": lead_arg = None
        else: lead_arg = lead
        extra = [b for b in ch if b not in FOUR and b != lead]
        return ch, lead_arg, extra
    if shape == "b":
        add = pick(rk, n, onefam, skip=FOUR)
        return (FOUR + add, None, add) if add else None
    if shape == "c":
        pos = {b: j for j, (s, b) in enumerate(rk)}
        weak = max(FOUR, key=lambda b: (pos.get(b, 10 ** 6), FOUR.index(b)))      # unranked (no trade) = weakest
        rest = [b for b in FOUR if b != weak]
        new = pick(rk, 1, onefam, skip=FOUR, taken=[fam(b) for b in rest] if onefam else ())
        if not new: return None
        if pos.get(new[0], 10 ** 6) > pos.get(weak, 10 ** 6): return None          # the outside book is no better
        return [new[0] if b == weak else b for b in FOUR], None, new


def run(shape, lk, metric, n, onefam):
    by, pools = {}, {}
    for i, d in enumerate(DAYS):
        p = pool_for(i, shape, lk, metric, n, onefam)
        if p is None: by[d] = K.four_days()[d]; pools[d] = "the four"
        else: by[d] = sim(d, *p); pools[d] = list(p[0])
    return by, pools


def slim(sc):
    return {k: v for k, v in sc.items() if k not in ("day_by_day", "ledger")}


base = K.evaluate(K.four_days()); print(K.line("today's four", base), flush=True)
assert base["all36"]["end_rs"] == 339132844 and base["live10"]["end_rs"] == 283326
ALL, KEEP = {}, {}
VARS = [(shape, lk, metric, n, onefam) for shape in "abc" for lk in LOOKS for metric in METRICS if not (metric == "dropbest" and lk[0] == "1")
        for n in ((1, 2, 3, 4, 5) if shape != "c" else (1,)) for onefam in (False, True) if not (n == 1 and onefam and shape != "c")]
try:
    for j, v in enumerate(VARS): run(*v)
except OutOfTime:
    pickle.dump(SIM, open(CACHE, "wb")); print("RESUME NEEDED: reached variant", j, "of", len(VARS), "|", len(SIM), "account-days kept,", NEW[0], "new,", round(time.time() - t0), "s", flush=True); sys.exit(0)
if NEW[0]: pickle.dump(SIM, open(CACHE, "wb"))
print("all account-days ready:", len(SIM), round(time.time() - t0), "s", flush=True)
for shape in "abc":
    for lk in LOOKS:
        for metric in METRICS:
            if metric == "dropbest" and lk[0] == "1": continue
            for n in ((1, 2, 3, 4, 5) if shape != "c" else (1,)):
                for onefam in (False, True):
                    if n == 1 and onefam and shape != "c": continue          # one book: the family rule changes nothing
                    name = f"{shape}_L{lk[0]}_{metric}_N{n}" + ("_fam" if onefam else "")
                    by, pools = run(shape, lk, metric, n, onefam)
                    sc = K.evaluate(by); ALL[name] = slim(sc); KEEP[name] = (by, pools)
                    ALL[name]["days_on_the_four"] = sum(v == "the four" for v in pools.values())
    print(shape, len(ALL), "variants", round(time.time() - t0), "s", len(SIM), "sims", flush=True)

# does yesterday's record say anything about today? average next-day % of the top 5 by each ranking vs all books
PRED = {}
for lk in LOOKS:
    for metric in METRICS:
        top, allb, hit = [], [], 0
        for i, d in enumerate(DAYS):
            rk = ranking(i, lk, metric)
            if not rk: continue
            t5 = [100 * (REC[d, b][0] - 1) for s, b in rk[:5]]; al = [100 * (REC[d, b][0] - 1) for b in K.BOOKS]
            top.append(sum(t5) / len(t5)); allb.append(sum(al) / len(al)); hit += top[-1] > allb[-1]
        if top: PRED[f"L{lk[0]}_{metric}"] = {"days": len(top), "top5_next_day_avg_pct": round(sum(top) / len(top), 2), "all_books_avg_pct": round(sum(allb) / len(allb), 2), "days_top5_beat_average": hit}

def row(nm):
    s = ALL[nm]; return K.line(nm, s) + f" | first18 {s['first18']['end_rs']:>12,d} | nobig {s['no_big_days']['end_rs']:>12,d} | costs live {s['real_costs_live10']['end_rs']:>9,d}"

print("\nTOP 15 on all 36 days"); top36 = sorted(ALL, key=lambda k: -ALL[k]["all36"]["end_rs"])
for nm in top36[:15]: print(row(nm))
print("\nTOP 15 on the first 18 days (the honest pick), with what they did after")
topH1 = sorted(ALL, key=lambda k: -ALL[k]["first18"]["end_rs"])
for nm in topH1[:15]: print(row(nm))
print("\nTOP 10 on the 10 live days"); topL = sorted(ALL, key=lambda k: -ALL[k]["live10"]["end_rs"])
for nm in topL[:10]: print(row(nm))
print("\nTOP 10 on the last 18"); topH2 = sorted(ALL, key=lambda k: -ALL[k]["last18"]["end_rs"])
for nm in topH2[:10]: print(row(nm))
f4 = base
cnt = lambda key, fk: sum(ALL[k][key]["end_rs"] > f4[fk]["end_rs"] for k in ALL)
tally = {"variants": len(ALL), "beat_four_all36": cnt("all36", "all36"), "beat_four_live10": cnt("live10", "live10"), "beat_four_last18": cnt("last18", "last18"),
         "beat_four_first18": cnt("first18", "first18"), "beat_four_real_costs": cnt("real_costs", "real_costs"), "beat_four_no_big_days": cnt("no_big_days", "no_big_days"),
         "beat_four_on_all_six": sum(all(ALL[k][a]["end_rs"] > f4[a]["end_rs"] for a in ("all36", "live10", "last18", "first18", "real_costs", "no_big_days")) for k in ALL)}
print("\n", tally)
for shape in "abc":
    ks = [k for k in ALL if k.startswith(shape + "_")]; h = max(ks, key=lambda k: ALL[k]["first18"]["end_rs"])
    print("shape", shape, len(ks), "variants; beat four all36", sum(ALL[k]["all36"]["end_rs"] > f4["all36"]["end_rs"] for k in ks), "live", sum(ALL[k]["live10"]["end_rs"] > f4["live10"]["end_rs"] for k in ks),
          "last18", sum(ALL[k]["last18"]["end_rs"] > f4["last18"]["end_rs"] for k in ks), "\n   first-18 pick:", row(h))
print("\nfour first18", f4["first18"], "\nfour last18", f4["last18"], "\nfour nobig", f4["no_big_days"], "\nfour costs", f4["real_costs"], "\nfour costs live", f4["real_costs_live10"])
print("\nDoes the earlier record point at tomorrow?"); [print(k, v) for k, v in PRED.items()]
how = __doc__
saved = []
for nm in dict.fromkeys(["b_L1_wintr_N1"] + top36[:3] + topH1[:3] + topL[:1] + [max([k for k in ALL if k.startswith(s + "_")], key=lambda k: ALL[k]["first18"]["end_rs"]) for s in "abc"]):
    by, pools = KEEP[nm]; K.save(HERE, nm, by, how + "\nThis file: " + nm, extra={"pool_each_day": pools}); saved.append(nm)
json.dump({"note": __doc__, "four": slim(base), "tally": tally, "top_all36": top36[:15], "top_first18": topH1[:15], "top_live10": topL[:10], "saved": saved,
           "next_day_check": PRED, "variants": ALL}, open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
print("saved", saved, round(time.time() - t0), "s")
