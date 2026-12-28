"""Task X steps 2-5: exit rules on the recorded paths of the real live trades.
Reads research/live23dec/exits/paths/*.npz only.  Run: py -3.13 -I research/live23dec/exits/evalx.py
"""
import collections, csv, glob, json, math, os, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TRUE_DAY = "2026-12-23"
OUT = []
def w(s=""): OUT.append(s)
def table(head, rows):
    w("| " + " | ".join(head) + " |"); w("|" + "|".join("---" for _ in head) + "|")
    for r in rows: w("| " + " | ".join(str(x) for x in r) + " |")
    w()

# ------------------------------------------------------------------ load
T = []
for p in sorted(glob.glob(os.path.join(HERE, "paths", "*.npz"))):
    z = np.load(p); a = z["a"].astype(float); m = json.loads(str(z["meta"]))
    m["a"] = a; m["ie"] = int(m["t_in"]) - m["s0"]; m["ix"] = min(int(m["t_out"]) - m["s0"], len(a) - 1)
    ist_mid = ((int(m["t_in"]) + 19800) // 86400) * 86400 - 19800
    m["i1520"] = min(ist_mid + 15 * 3600 + 20 * 60 - m["s0"], len(a) - 1)
    E = m["entry"]
    bid = np.where(a[:, 1] > 0, a[:, 1], np.nan); ltp = np.where(a[:, 0] > 0, a[:, 0], np.nan)
    m["rb"] = (bid / E - 1) * 100; m["rl"] = (ltp / E - 1) * 100
    m["ret"] = float(m["ret"])
    T.append(m)
byday = collections.defaultdict(list)
for m in T: byday[m["day"]].append(m)
for d, ts in byday.items():
    ts.sort(key=lambda m: m["t_in"])
    for i, m in enumerate(ts):
        m["inext"] = (int(ts[i + 1]["t_in"]) - m["s0"]) if i + 1 < len(ts) else None
MAIN = [m for m in T if m["day"] < TRUE_DAY]
D23 = [m for m in T if m["day"] == TRUE_DAY]
DAYS = sorted({m["day"] for m in MAIN})

# ------------------------------------------------------------------ path facts
def facts(m):
    ie, ix = m["ie"], m["ix"]
    for tag, r in (("l", m["rl"]), ("b", m["rb"])):
        seg = r[ie + 1:ix + 1]
        if len(seg) == 0 or not np.isfinite(seg).any():
            m["best_" + tag] = float("nan"); continue
        k = int(np.nanargmax(seg)); m["best_" + tag] = float(seg[k]); m["tbest_" + tag] = k + 1
        m["wbefore_" + tag] = float(np.nanmin(seg[:k + 1])); m["wafter_" + tag] = float(np.nanmin(seg[k:]))
    full = m["rb"][ie + 1:m["i1520"] + 1]
    m["best_to1520_b"] = float(np.nanmax(full)) if np.isfinite(full).any() else float("nan")
    m["maxgap"] = float(np.nanmax(m["a"][ie:ix + 1, 5])) if np.isfinite(m["a"][ie:ix + 1, 5]).any() else float("nan")
    m["bid_at_exit"] = float(m["rb"][ix]) if np.isfinite(m["rb"][ix]) else m["ret"]
for m in T: facts(m)

# ------------------------------------------------------------------ rules
def first(mask):
    k = np.flatnonzero(mask)
    return int(k[0]) if len(k) else None

def sim(m, rule, mode="b", delay=0):
    """-> (ret %, changed, exit index, clipped).  Untriggered trades keep the journal's own result."""
    r = m["rb"] if mode == "b" else m["rl"]
    ie, ix = m["ie"], m["ix"]
    kind = rule[0]
    if kind == "base":
        return m["ret"], False, ix, False
    if kind == "hold":
        end = m["i1520"]; clipped = False
        if m["inext"] is not None and m["inext"] <= end:
            end = m["inext"]; clipped = True
        fresh = np.flatnonzero(m["a"][:, 5] <= 10)          # a tape that stops early: do not hold on a frozen quote
        if len(fresh) and fresh[-1] < end:
            end = max(int(fresh[-1]), ix)
        if end <= ie + 1:
            return m["ret"], False, ix, False
        seg = r[ie + 1:end + 1]
        k = first((seg >= rule[1]) | (seg <= -rule[2]))
        j = (ie + 1 + k) if k is not None else end
        clipped = clipped and k is None
        j = min(j + delay, end)
        while j > ie and not np.isfinite(r[j]): j -= 1
        return (float(r[j]) if j > ie else m["ret"]), True, j, clipped
    seg = r[ie + 1:ix]                      # the rule must fire strictly before the real exit
    if len(seg) == 0:
        return m["ret"], False, ix, False
    k = None
    if kind == "floor":
        A, F = rule[1], rule[2]
        best = np.fmax.accumulate(np.where(np.isfinite(seg), seg, -1e9))
        k = first((best >= A) & (seg <= F))
    elif kind == "give":
        A, G = rule[1], rule[2]
        best = np.fmax.accumulate(np.where(np.isfinite(seg), seg, -1e9))
        k = first((best >= A) & (seg <= best * (1 - G / 100.0)))
    elif kind == "target":
        k = first(seg >= rule[1])
    elif kind == "stop":
        k = first(seg <= -rule[1])
    elif kind == "time":
        M, X = rule[1], rule[2]
        j = M * 60 - 1
        if j < len(seg):
            jj = j
            while jj > 0 and not np.isfinite(seg[jj]): jj -= 1
            if np.isfinite(seg[jj]) and seg[jj] <= X: k = j
    if k is None:
        return m["ret"], False, ix, False
    j = min(ie + 1 + k + delay, ix)
    while j > ie and not np.isfinite(r[j]): j -= 1
    return float(r[j]), True, j, False

RULES = [("base",)]
RULES += [("floor", A, F) for A in (5, 8, 10, 12, 15) for F in (0, 1, 3, 5) if F < A]
RULES += [("give", A, G) for A in (8, 10, 15) for G in (33, 50, 66)]
RULES += [("target", X) for X in (8, 10, 15, 20, 30)]
RULES += [("stop", S) for S in (5, 7, 10)]
RULES += [("time", M, X) for M in (5, 10, 20) for X in (0, 3)]
RULES += [("hold", 20, 10)]
def name(r):
    k = r[0]
    return {"base": "actual exits (journal)", "floor": "floor: arm +%s, floor +%s" % r[1:] if k == "floor" else "",
            "give": "giveback: after +%s, give back %s %% of gain" % r[1:] if k == "give" else "",
            "target": "target +%s" % r[1:] if k == "target" else "", "stop": "stop -%s" % r[1:] if k == "stop" else "",
            "time": "time: minute %s if not above +%s" % r[1:] if k == "time" else "", "hold": "hold to +20 / -10 / 15:20"}[k]

RES = {}     # (rule, mode, delay) -> {trade id: (ret, changed, j, clipped)}
def run(rule, mode="b", delay=0, trades=None):
    key = (rule, mode, delay)
    if key not in RES:
        RES[key] = {(m["day"], m["n"]): sim(m, rule, mode, delay) for m in T}
    return RES[key]

def dayrets(res, trades):
    d = collections.OrderedDict()
    for m in trades:
        d.setdefault(m["day"], 1.0)
        d[m["day"]] *= max(1 + res[(m["day"], m["n"])][0] / 100.0, 0.0)
    return d
BASE = run(("base",))
BIG = [m for m in MAIN if m["best_l"] >= 18.0]

def stats(rule, mode="b", delay=0, trades=MAIN):
    res = run(rule, mode, delay)
    dr = dayrets(res, trades)
    rets = [res[(m["day"], m["n"])][0] for m in trades]
    cut = [(m, res[(m["day"], m["n"])]) for m in BIG if m in trades and res[(m["day"], m["n"])][1] and res[(m["day"], m["n"])][2] < m["ix"]]
    return dict(changed=sum(1 for m in trades if res[(m["day"], m["n"])][1]), ldays=sum(1 for v in dr.values() if v < 1), days=len(dr),
                ltr=sum(1 for x in rets if x < 0), n=len(rets), s=sum(rets), comp=100000 * math.prod(dr.values()),
                cutn=len(cut), cutcost=sum(x[0] - m["ret"] for m, x in cut), clipped=sum(1 for m in trades if res[(m["day"], m["n"])][3]),
                logs={d: math.log(max(v, 1e-9)) for d, v in dr.items()})

def fm(x): return f"{x:,.0f}"
def row(rule, mode="b", delay=0, trades=MAIN):
    s = stats(rule, mode, delay, trades)
    return [name(rule), s["changed"], f"{s['ldays']} of {s['days']}", f"{s['ltr']} of {s['n']}", f"{s['s']:+.1f}", fm(s["comp"]), s["cutn"], f"{s['cutcost']:+.1f}"]

HEAD = ["exit rule", "trades changed", "LOSING DAYS", "losing trades", "sum of trade % ", "1 lakh becomes (Rs)", "of the +18 % trades cut short", "what that cost (% points)"]
# ------------------------------------------------------------------ report
w("# Tables (generated by evalx.py)")
w()
b = stats(("base",))
w(f"Trades with a recorded path: {len(MAIN)} on {len(DAYS)} days (9 Nov - 22 Dec), plus {len(D23)} on 23 Dec.")
w(f"Baseline, journal results: losing days {b['ldays']} of {b['days']}, losing trades {b['ltr']} of {b['n']}, sum {b['s']:+.1f} %, 1 lakh -> Rs {fm(b['comp'])}.")
ab = sum(m["bid_at_exit"] for m in MAIN)
drb = collections.OrderedDict()
for m in MAIN:
    drb.setdefault(m["day"], 1.0); drb[m["day"]] *= 1 + m["bid_at_exit"] / 100
w(f"Same real exits, but sold at the recorded bid of the exit second: sum {ab:+.1f} %, losing days {sum(1 for v in drb.values() if v < 1)}, 1 lakh -> Rs {fm(100000 * math.prod(drb.values()))}.")
w(f"Trades whose last price reached +18 % or more while held: {len(BIG)}.")
g = [m for m in MAIN if 10 <= m["best_l"] < 18]
w(f"Trades that peaked between +10 % and +18 % (last price): {len(g)}, losers {sum(1 for m in g if m['ret'] < 0)}, sum {sum(m['ret'] for m in g):+.1f} %.")
gb = [m for m in MAIN if 10 <= m["best_b"] < 18]
w(f"Same group measured on the bid: {len(gb)}, losers {sum(1 for m in gb if m['ret'] < 0)}, sum {sum(m['ret'] for m in gb):+.1f} %.")
w(f"Trades whose BID reached +18 % or more while held: {sum(1 for m in MAIN if m['best_b'] >= 18)}; best of either at +17.5 or more: {sum(1 for m in MAIN if max(m['best_b'], m['best_l']) >= 17.5)}.")
w(f"Trades with a quote gap over 10 s while held: {sum(1 for m in MAIN if m['maxgap'] > 10)}.")
w()
for mode, lab in (("b", "AT THE BID (rule watched and sold on the best bid of that second)"), ("l", "AT LAST PRICE (rule watched and sold on the last traded price)")):
    w(f"## All rules, {lab}")
    w()
    table(HEAD, [row(r, mode) for r in RULES])
w("## At the bid, sold 2 seconds after the rule fires")
w()
table(HEAD, [row(r, "b", 2) for r in RULES])
hs = stats(("hold", 20, 10))
w(f"Hold-longer rule: stopped by the next real entry in {hs['clipped']} trades.")
w()

# ------------------------------------------------------------------ honest check
def total(logs, days): return sum(logs[d] for d in days)
S = {r: stats(r) for r in RULES}
bl = S[("base",)]["logs"]
cands = [r for r in RULES if r[0] != "base"]
top = sorted(cands, key=lambda r: -total(S[r]["logs"], DAYS))[:5]
fam = collections.defaultdict(list)
for r in cands: fam[r[0]].append(r)
odd = DAYS[0::2]; even = DAYS[1::2]; h1 = DAYS[:len(DAYS) // 2]; h2 = DAYS[len(DAYS) // 2:]
def pc(x): return f"{(math.exp(x) - 1) * 100:+.1f} %"
def lodo(pool):
    tot = 0.0; picks = collections.Counter()
    for d in DAYS:
        rest = [x for x in DAYS if x != d]
        best = max(pool, key=lambda r: total(S[r]["logs"], rest))
        picks[best] += 1; tot += S[best]["logs"][d]
    return tot, picks
random.seed(7)
def boot(r, n=5000):
    diff = [S[r]["logs"][d] - bl[d] for d in DAYS]
    wins = 0
    for _ in range(n):
        if sum(random.choice(diff) for _ in diff) > 0: wins += 1
    return wins / n
w("## Honest check (at the bid). All figures are the whole-period result of compounding, shown as % change of the account")
w()
w(f"Baseline: all days {pc(total(bl, DAYS))}; odd days {pc(total(bl, odd))}; even days {pc(total(bl, even))}; first half {pc(total(bl, h1))}; second half {pc(total(bl, h2))}.")
w()
rows = []
for r in top + [x for x in (("floor", 10, 0), ("floor", 10, 3), ("floor", 12, 3), ("floor", 15, 5)) if x not in top]:
    L = S[r]["logs"]
    better = sum(1 for d in DAYS if L[d] > bl[d] + 1e-12); worse = sum(1 for d in DAYS if L[d] < bl[d] - 1e-12)
    rows.append([name(r), pc(total(L, DAYS)), pc(total(L, odd)), pc(total(L, even)), pc(total(L, h1)), pc(total(L, h2)),
                 "yes" if all(total(L, x) > total(bl, x) for x in (odd, even, h1, h2)) else "NO",
                 f"{better} / {worse}", f"{boot(r) * 100:.0f} %", f"{S[r]['ldays']}"])
table(["rule", "all days", "odd days", "even days", "first half", "second half", "beats baseline in all four halves", "days better / worse", "resampled days: how often it beats baseline", "losing days"], rows)
w("Leave-one-day-out (the setting is chosen on the other 29 days, then applied to the day left out; summed over all 30 days):")
w()
rows = []
for k, pool in list(fam.items()) + [("ANY rule in the whole grid", cands), ("ANY rule or no change", cands + [("base",)])]:
    tot, picks = lodo(pool)
    ins = max(pool, key=lambda r: total(S[r]["logs"], DAYS))
    rows.append([k, name(ins), pc(total(S[ins]["logs"], DAYS)), pc(tot), pc(total(bl, DAYS)), "yes" if tot > total(bl, DAYS) else "NO",
                 "; ".join(f"{name(r)} x{n}" for r, n in picks.most_common(3))])
table(["family", "best setting in hindsight", "its hindsight result", "held-out result", "baseline", "held-out beats baseline", "settings picked"], rows)
# losing-days view of the same held-out walk
def lodo_days(pool):
    n = 0
    for d in DAYS:
        rest = [x for x in DAYS if x != d]
        best = max(pool, key=lambda r: total(S[r]["logs"], rest))
        n += S[best]["logs"][d] < -1e-12
    return n
w("Held-out losing days: " + "; ".join(f"{k} {lodo_days(p)}" for k, p in fam.items()) + f"; baseline {S[('base',)]['ldays']}.")
w()
# floor family sensitivity: how many of the cells beat baseline in every half
cells = fam["floor"]
okc = [r for r in cells if all(total(S[r]["logs"], x) > total(bl, x) for x in (odd, even, h1, h2))]
w(f"Floor cells that beat baseline in all four halves: {len(okc)} of {len(cells)}: " + ", ".join(f"{r[1]}/{r[2]}" for r in okc))
w(f"Floor cells that beat baseline over all days: {sum(1 for r in cells if total(S[r]['logs'], DAYS) > total(bl, DAYS))} of {len(cells)}.")
w()

# ------------------------------------------------------------------ by book
SHOW = top[:3] + [x for x in (("floor", 15, 5), ("floor", 10, 3), ("give", 10, 33)) if x not in top[:3]]
w("## By source book (at the bid)")
w()
books = collections.Counter(m["book"] for m in MAIN)
for r in [("base",)] + SHOW:
    res = run(r)
    rows = []
    for bk, n in books.most_common():
        ts = [m for m in MAIN if m["book"] == bk]
        rets = [res[(m["day"], m["n"])][0] for m in ts]
        dr = dayrets(res, ts)
        rows.append([bk, n, sum(1 for m in ts if res[(m["day"], m["n"])][1]), f"{sum(1 for v in dr.values() if v < 1)} of {len(dr)}",
                     sum(1 for x in rets if x < 0), f"{sum(rets):+.1f}", f"{sum(rets) - sum(m['ret'] for m in ts):+.1f}", pc(sum(math.log(v) for v in dr.values()))])
    w(f"### {name(r)}"); w()
    table(["book", "trades", "changed", "losing days (this book's trades only)", "losing trades", "sum %", "vs actual (% points)", "compounded"], rows)
# split-half per book for the two live books
for bk in ("apex_edge", "spot_orb45"):
    ts = [m for m in MAIN if m["book"] == bk]
    for r in SHOW:
        res = run(r)
        dd = collections.OrderedDict()
        for m in ts:
            dd.setdefault(m["day"], 0.0); dd[m["day"]] += res[(m["day"], m["n"])][0] - m["ret"]
        ds = list(dd)
        w(f"- {bk}, {name(r)}: change in sum % by day-half: first {sum(dd[d] for d in ds[:len(ds)//2]):+.1f}, second {sum(dd[d] for d in ds[len(ds)//2:]):+.1f}; odd {sum(dd[d] for d in ds[0::2]):+.1f}, even {sum(dd[d] for d in ds[1::2]):+.1f}; days better {sum(1 for v in dd.values() if v > 0)}, worse {sum(1 for v in dd.values() if v < 0)}")
w()

# ------------------------------------------------------------------ 23 Dec
w("## 23 Dec, four trades (true fills from that day)")
w()
rows = []
for m in D23:
    fe = m.get("fill_entry") or m["entry"]
    line = [m["n"], m["time_in"], m["key"].split("|", 2)[2], m["book"], m["entry"], f"{m['ret']:+.1f}", f"{m['best_l']:+.1f}", f"{m['best_b']:+.1f}", m["reason"][:22]]
    for r in SHOW:
        x = run(r)[(m["day"], m["n"])]
        if x[1]:
            sec = m["s0"] + x[2]; hh = (sec + 19800) % 86400
            line.append(f"{x[0]:+.1f} at {hh // 3600:02d}:{hh % 3600 // 60:02d}:{hh % 60:02d}")
        else:
            line.append("no change")
    rows.append(line)
table(["#", "in", "contract", "book", "rule entry", "actual rule %", "best (last)", "best (bid)", "actual exit"] + [name(r) for r in SHOW], rows)

open(os.path.join(HERE, "tables.md"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
with open(os.path.join(HERE, "trades.csv"), "w", newline="", encoding="utf-8") as f:
    c = csv.writer(f)
    cols = ["day", "n", "time_in", "time_out", "book", "key", "entry", "exit", "ret", "reason", "best_l", "tbest_l", "wbefore_l", "wafter_l", "best_b", "tbest_b", "wbefore_b", "wafter_b", "best_to1520_b", "bid_at_exit", "maxgap"]
    c.writerow(cols + [name(r) for r in RULES[1:]])
    for m in T:
        c.writerow([round(m.get(k), 2) if isinstance(m.get(k), float) else m.get(k) for k in cols] + [round(run(r)[(m["day"], m["n"])][0], 2) for r in RULES[1:]])
g2 = [m for m in MAIN if 10 <= m["best_l"] < 18]
w("## The trades that peaked between +10 and +18 % (last price), what each floor does to that group alone (at the bid)")
w()
table(["rule", "group sum %", "group losers", "ALL OTHER trades: change in sum % (the price paid elsewhere)"],
      [[name(r), f"{sum(run(r)[(m['day'], m['n'])][0] for m in g2):+.1f}", sum(1 for m in g2 if run(r)[(m['day'], m['n'])][0] < 0),
        f"{sum(run(r)[(m['day'], m['n'])][0] - m['ret'] for m in MAIN if m not in g2):+.1f}"] for r in [("base",)] + fam["floor"]])
open(os.path.join(HERE, "tables.md"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
print("\n".join(OUT))
