"""Walk-forward account design from LIVE book records only (23 Dec 2026).
Reads research/live23dec/wf_cache.json (slim copy of data/learning/days.jsonl made by wf_cache.py) and the live
account journals data/paper/conductor_YYYY-MM-DD.jsonl (for 'occupied' skips).  Writes only inside research/live23dec/.
No apex imports, no pickles, no ticks.   Run:  py -3.13 -I research/live23dec/wf.py
"""
import bisect, collections, csv, ctypes, glob, json, os, random, re, statistics, sys, time

try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
T0 = time.process_time()
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H))
COST = 0.35           # % of premium per round trip: a STAND-IN for charges and slippage, not a measured figure
START = 100000.0
FIRST = 15            # index of the 16th session
WINS = ((9 * 3600 + 45 * 60, "09:15-09:45"), (11 * 3600, "09:45-11:00"), (13 * 3600, "11:00-13:00"),
        (15 * 3600, "13:00-15:00"), (99 * 3600, "after 15:00"))
TODAY = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
OUT = []


def w(s=""):
    OUT.append(s)


def table(head, rows):
    w("| " + " | ".join(head) + " |")
    w("|" + "|".join("---" for _ in head) + "|")
    for r in rows:
        w("| " + " | ".join(str(x) for x in r) + " |")
    w()


def sec(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + int(float(x))


def win_of(s):
    for i, (lim, _) in enumerate(WINS):
        if s < lim:
            return i
    return len(WINS) - 1


def rs(x):
    return f"{x:,.0f}"


def p1(x):
    return f"{x:+.1f}"


class Tr:
    __slots__ = ("book", "ti", "to", "ret", "net", "key", "entry", "exit", "tis", "tos", "idx", "lossb", "win", "reason")


rows = json.load(open(os.path.join(H, "wf_cache.json")))
B = collections.defaultdict(dict)
OBS = collections.defaultdict(lambda: collections.defaultdict(list))
BF = set()
for r in rows:
    lst = []
    for t in sorted(r["tr"], key=lambda t: t[0]):
        x = Tr()
        x.book = r["book"]; x.tis, x.tos = t[0], t[1]; x.ti, x.to = sec(t[0]), sec(t[1])
        x.ret, x.net, x.key, x.entry, x.exit, x.reason = t[2], t[3], t[4], t[5], t[6], t[7]
        x.idx = len(lst); x.lossb = sum(1 for y in lst if y.ret < 0); x.win = win_of(x.ti)
        lst.append(x)
        if x.entry:
            OBS[r["day"]][x.key].append((x.ti, x.entry))
        if x.exit:
            OBS[r["day"]][x.key].append((x.to, x.exit))
    B[r["book"]][r["day"]] = lst
    if r["bf"]:
        BF.add((r["book"], r["day"]))
for d in OBS:
    for k in OBS[d]:
        OBS[d][k].sort()
DAYS = sorted({r["day"] for r in rows})
NDAY = len(DAYS)
EXP = {d: any(t.key and t.key.split("|")[2] == d for b in B for t in B[b].get(d, ())) for d in DAYS}
is_acct = lambda n: n.startswith("conductor") or n.startswith("trial_")
UNI = {"books": sorted(b for b in B if not is_acct(b)), "all": sorted(B)}
EVAL = [i for i in range(FIRST, NDAY) if DAYS[i] in B["conductor"]]     # days the live account exists on


def price_at(day, key, s, tol=15):
    o = OBS[day].get(key)
    if not o:
        return None
    j = bisect.bisect_left(o, (s, -1))
    best = None
    for q in (j - 1, j):
        if 0 <= q < len(o) and abs(o[q][0] - s) <= tol and (best is None or abs(o[q][0] - s) < abs(best[0] - s)):
            best = o[q]
    return best[1] if best else None


# ------------------------------------------------------------------ the account simulation
def sim(day, pool, rest=None, skip=None, cap=None, switch=False):
    """All-in, one position.  pool = books in priority order.  Returns (taken, missed, info).
    taken items: [book, tis, tos, ret, net, key, note]."""
    ev = []
    for rk, b in enumerate(pool):
        for t in B[b].get(day, ()):
            ev.append((t.ti, rk, t))
    ev.sort(key=lambda e: (e[0], e[1]))
    taken, missed, info = [], [], collections.Counter()
    cur, cur_rk = None, None
    for ti, rk, t in ev:
        b = t.book
        if rest is not None and (rest == "all" or b in rest) and t.lossb >= 2:
            info["ruled"] += 1
            continue
        if skip and t.win in skip.get(b, ()):
            info["ruled"] += 1
            continue
        if cap and cap.get(b) is not None and t.idx >= cap[b]:
            info["ruled"] += 1
            continue
        if cur is not None and cur.to > ti:
            if switch and rk < cur_rk:
                px = t.entry if t.key == cur.key else price_at(day, cur.key, ti)
                if px is None or not cur.entry:
                    info["switch_unknown"] += 1
                    missed.append(t)
                    continue
                part = (px / cur.entry - 1.0) * 100.0
                last = taken[-1]
                info["switch"] += 1
                info["switch_gain_x100"] += int(round((part - last[3]) * 100))
                last[4] = None if last[4] is None else part - (last[3] - last[4])
                last[3] = part
                last[2] = t.tis
                last[6] = "closed to switch"
            else:
                missed.append(t)
                continue
        taken.append([b, t.tis, t.tos, t.ret, t.net, t.key, ""])
        cur, cur_rk = t, rk
    return taken, missed, info


def dayrec(taken):
    r = {"n": len(taken), "w": sum(1 for x in taken if x[3] > 0), "l": sum(1 for x in taken if x[3] < 0),
         "s": 0.0, "f": 1.0, "sa": 0.0, "fa": 1.0, "sc": 0.0, "fc": 1.0, "na": 0}
    for x in taken:
        v = x[3]; a = x[4] if x[4] is not None else v; c = v - COST
        r["na"] += x[4] is not None
        r["s"] += v; r["f"] *= 1 + v / 100
        r["sa"] += a; r["fa"] *= 1 + a / 100
        r["sc"] += c; r["fc"] *= 1 + c / 100
    return r


def summarize(recs, ref=None):
    """recs: {day: dayrec}.  ref: {day: dayrec} to compare day by day (rule prices)."""
    ds = sorted(recs)
    f = [recs[d]["f"] for d in ds]
    comp = lambda k: START * eval_prod([recs[d][k] for d in ds])
    srt = sorted(ds, key=lambda d: -recs[d]["f"])
    rest = [d for d in ds if d not in srt[:2]]
    o = {"days": len(ds), "tdays": sum(1 for d in ds if recs[d]["n"]),
         "lose": sum(1 for x in f if x < 1 - 1e-12), "win": sum(1 for x in f if x > 1 + 1e-12),
         "lose_c": sum(1 for d in ds if recs[d]["fc"] < 1 - 1e-12),
         "n": sum(recs[d]["n"] for d in ds), "w": sum(recs[d]["w"] for d in ds), "l": sum(recs[d]["l"] for d in ds),
         "s": sum(recs[d]["s"] for d in ds), "sa": sum(recs[d]["sa"] for d in ds), "sc": sum(recs[d]["sc"] for d in ds),
         "na": sum(recs[d]["na"] for d in ds),
         "comp": comp("f"), "compa": comp("fa"), "compc": comp("fc"),
         "worst": (min(f) - 1) * 100 if f else 0.0, "best": (max(f) - 1) * 100 if f else 0.0,
         "comp_x2": START * eval_prod([recs[d]["f"] for d in rest]), "s_x2": sum(recs[d]["s"] for d in rest),
         "median": (statistics.median(f) - 1) * 100 if f else 0.0}
    if ref is not None:
        o["better"] = sum(1 for d in ds if d in ref and recs[d]["f"] > ref[d]["f"] + 1e-9)
        o["worse"] = sum(1 for d in ds if d in ref and recs[d]["f"] < ref[d]["f"] - 1e-9)
        o["same"] = sum(1 for d in ds if d in ref and abs(recs[d]["f"] - ref[d]["f"]) <= 1e-9)
    return o


def eval_prod(xs):
    c = 1.0
    for x in xs:
        c *= x
    return c


# ------------------------------------------------------------------ standalone day stats and rankings
SD = {b: {d: dayrec([[b, t.tis, t.tos, t.ret, t.net, t.key, ""] for t in B[b][d]]) for d in B[b]} for b in B}
MED_HOLD = {}


def wstats(b, wd):
    n = s = lose = win = pres = 0
    for d in wd:
        r = SD[b].get(d)
        if r is None:
            continue
        pres += 1; n += r["n"]; s += r["s"]
        lose += r["f"] < 1 - 1e-12; win += r["f"] > 1 + 1e-12
    return pres, n, s, lose, win


RANK_MEMO = {}


def ranking(kind, N, i, uni, split=False):
    key = (kind, N, i, uni, split)
    if key in RANK_MEMO:
        return RANK_MEMO[key]
    wd = DAYS[:i] if N == "all" else DAYS[max(0, i - N):i]
    mind = 8
    if split:
        wd = [d for d in wd if EXP[d] == EXP[DAYS[i]]] if i < NDAY else wd
        mind = 3
    out = []
    for b in UNI[uni]:
        pres, n, s, lose, win = wstats(b, wd)
        if pres < min(mind, len(wd)) or n < 5:
            continue
        if kind == "a":
            out.append((-s, 0, b))
        elif kind == "b":
            if s > 0:
                out.append((lose / pres, -s, b))
        elif kind == "c":
            if n >= 10 and win + lose >= 5:
                out.append((-win / (win + lose), -s, b))
    out.sort()
    res = [x[2] for x in out]
    RANK_MEMO[key] = res
    return res


def med_hold(b, i):
    k = (b, i)
    if k not in MED_HOLD:
        hs = [t.to - t.ti for d in DAYS[:i] for t in B[b].get(d, ())]
        MED_HOLD[k] = statistics.median(hs) if hs else 1e9
    return MED_HOLD[k]


PARAM = {}


def param(kind, b, i):
    k = (kind, b, i)
    if k in PARAM:
        return PARAM[k]
    trs_by_day = [B[b][d] for d in DAYS[:i] if d in B[b]]
    if kind == "skip":
        acc = collections.defaultdict(lambda: [0, 0.0])
        for tl in trs_by_day:
            for t in tl:
                acc[t.win][0] += 1; acc[t.win][1] += t.ret
        v = {wn for wn, (n, s) in acc.items() if n >= 5 and s < 0}
    elif kind == "cap":
        best, bs = None, sum(t.ret for tl in trs_by_day for t in tl)
        for c in (5, 3, 2, 1):
            s = sum(t.ret for tl in trs_by_day for t in tl if t.idx < c)
            if s > bs + 1e-9:
                best, bs = c, s
        v = best
    elif kind == "rest":
        x = [t.ret for tl in trs_by_day for t in tl if t.lossb >= 2]
        v = len(x) >= 3 and sum(x) < 0
    PARAM[k] = v
    return v


def run(poolfn, days_idx=EVAL, rule=None, switch=False, prio=None, collect=None):
    recs = {}
    tot = collections.Counter()
    for i in days_idx:
        d = DAYS[i]
        pool = poolfn(i)
        if prio == "short":
            pool = sorted(pool, key=lambda b: med_hold(b, i))
        kw = {}
        if rule == "rest2":
            kw["rest"] = "all"
        elif rule == "rest2_adaptive":
            kw["rest"] = {b for b in pool if param("rest", b, i)}
        elif rule == "skipwin":
            kw["skip"] = {b: param("skip", b, i) for b in pool}
        elif rule == "cap":
            kw["cap"] = {b: param("cap", b, i) for b in pool}
        tk, ms, info = sim(d, pool, switch=switch, **kw)
        recs[d] = dayrec(tk)
        recs[d]["pool"] = pool
        tot.update(info)
        tot["missed"] += len(ms)
        tot["missed_sum_x100"] += int(round(sum(t.ret for t in ms) * 100))
        tot["missed_won"] += sum(1 for t in ms if t.ret > 0)
        if collect is not None:
            collect[d] = (tk, ms)
    return recs, tot


LIVE = {DAYS[i]: SD["conductor"][DAYS[i]] for i in EVAL}
edays = [DAYS[i] for i in EVAL]

# ================================================================== 1. every book alone
book_rows = []
for b in sorted(B):
    ds = sorted(B[b])
    o = summarize({d: SD[b][d] for d in ds})
    oe = summarize({d: SD[b][d] for d in ds if d in LIVE}) if any(d in LIVE for d in ds) else None
    book_rows.append((b, o, oe, sum(1 for d in ds if (b, d) in BF)))
with open(os.path.join(H, "wf_books.csv"), "w", newline="", encoding="utf-8") as f:
    cw = csv.writer(f)
    cw.writerow(["book", "kind", "days_on_file", "days_traded", "losing_days", "winning_days", "losing_day_share", "trades", "won", "lost",
                 "sum_ret_rule", "compounded_1lakh_rule", "sum_askbid_where_recorded", "trades_with_askbid", "compounded_1lakh_askbid_mix",
                 "sum_ret_cost_standin", "compounded_1lakh_cost_standin", "losing_days_cost_standin", "worst_day_pct", "best_day_pct",
                 "backfilled_days"])
    for b, o, oe, bf in book_rows:
        cw.writerow([b, "account" if is_acct(b) else "book", o["days"], o["tdays"], o["lose"], o["win"], round(o["lose"] / o["days"], 3),
                     o["n"], o["w"], o["l"], round(o["s"], 2), round(o["comp"]), round(o["sa"], 2), o["na"], round(o["compa"]),
                     round(o["sc"], 2), round(o["compc"]), o["lose_c"], round(o["worst"], 2), round(o["best"], 2), bf])

BH = ["book", "days on file", "days traded", "LOSING days", "winning days", "trades", "won", "lost", "sum ret % (rule price)",
      "1 lakh compounded (rule price)", "sum % (ask/bid where recorded; trades covered)", "sum % (with cost stand-in)",
      "1 lakh compounded (with cost stand-in)", "losing days (with cost stand-in)", "worst day % (rule price)"]


def brow(b, o):
    return [b + (" [account]" if is_acct(b) else ""), o["days"], o["tdays"], f"**{o['lose']}** ({100 * o['lose'] / o['days']:.0f} %)", o["win"], o["n"], o["w"], o["l"],
            p1(o["s"]), rs(o["comp"]), f"{p1(o['sa'])} ({o['na']})", p1(o["sc"]), rs(o["compc"]), o["lose_c"], p1(o["worst"])]


elig = [(b, o) for b, o, oe, bf in book_rows if o["days"] >= 15]
w("## 1. Every book as the whole account")
w()
w(f"{len(book_rows)} names are on file; {len(elig)} have at least 15 live days. Each book is treated as the entire account: all-in, its own "
  "trades one after another, compounding inside the day. All 167 are in `wf_books.csv`. `[account]` marks a shadow account (a conductor "
  "variant), which is itself a pool of books. The ask/bid column uses the engine's at-ask/at-bid figure for the trades that have one "
  "(count in brackets) and the rule price for the rest. The cost stand-in takes 0.35 % off every trade; it is a guess standing in for charges and slippage, not a measurement.")
w()
e10 = [x for x in elig if x[1]["n"] >= 10]
w(f"### 1a. Ranked by smallest share of losing days ({len(e10)} books with 15+ days and 10+ trades; top 30)")
w()
table(BH, [brow(b, o) for b, o in sorted(e10, key=lambda x: (x[1]["lose"] / x[1]["days"], -x[1]["s"]))[:30]])
w("### 1b. Ranked by 1 lakh compounded at rule prices (top 30)")
w()
table(BH, [brow(b, o) for b, o in sorted(e10, key=lambda x: -x[1]["comp"])[:30]])
w("### 1c. The same ranking with the cost stand-in (top 15)")
w()
table(BH, [brow(b, o) for b, o in sorted(e10, key=lambda x: -x[1]["compc"])[:15]])
ab = sum(1 for b, o in e10 if o["comp"] > START); abc = sum(1 for b, o in e10 if o["compc"] > START)
w(f"Of those {len(e10)} books, {ab} end above 1 lakh at rule prices and {abc} with the cost stand-in. "
  f"{sum(1 for b, o in e10 if o['lose'] < o['win'])} have fewer losing days than winning days.")
w()
w("### 1d. The books named in the brief, on the 30 days the live account traded (9 Nov-22 Dec)")
w()
rws = []
for b in ["conductor", "c20_9y", "ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk", "spot_pb45", "c20_9s"]:
    oe = dict((x[0], x[2]) for x in book_rows)[b]
    if oe:
        rws.append(brow(b if b != "conductor" else "LIVE ACCOUNT (conductor)", oe))
table(BH, rws)

# ================================================================== 2. walk-forward
RECIPES = []
for uni in ("books", "all"):
    for kind in "abc":
        for N in (10, 15, "all"):
            for k in (1, 2, 3, 5):
                RECIPES.append((uni, kind, N, k))
KN = {"a": "top by sum of ret %", "b": "fewest losing days (sum > 0)", "c": "best win-day ratio (10+ trades)"}


def rname(r):
    return f"{KN[r[1]]}, prior {r[2]} days, top {r[3]}, {'pattern books only' if r[0] == 'books' else 'books + shadow accounts'}"


def poolfn_of(r, split=False):
    uni, kind, N, k = r
    def fn(i):
        if split:
            x = ranking(kind, N, i, uni, True)
            if len(x) >= k:
                return x[:k]
        return ranking(kind, N, i, uni)[:k]
    return fn


RES = {}
for r in RECIPES:
    recs, tot = run(poolfn_of(r))
    RES[r] = (recs, tot, summarize(recs, LIVE))
FIXED = {"LIVE ACCOUNT (as it traded)": None,
         "c20_9y alone": ["c20_9y"], "apex_edge alone": ["apex_edge"],
         "today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk)": TODAY,
         "HINDSIGHT: apex_edge > spot_orb45": ["apex_edge", "spot_orb45"],
         "HINDSIGHT: apex_edge > spot_orb45 > c20_9y": ["apex_edge", "spot_orb45", "c20_9y"],
         "HINDSIGHT: apex_edge > spot_orb45 > ts_c20_9y > noise_brk (today's pool, apex first)": ["apex_edge", "spot_orb45", "ts_c20_9y", "noise_brk"]}
FRES = {}
COLLECT = {}
for nm, pool in FIXED.items():
    if pool is None:
        FRES[nm] = (LIVE, collections.Counter(), summarize(LIVE, LIVE))
    else:
        col = {}
        recs, tot = run(lambda i, p=pool: p, collect=col)
        FRES[nm] = (recs, tot, summarize(recs, LIVE))
        COLLECT[nm] = col

WH = ["design", "days", "days traded", "LOSING days (rule price)", "winning days", "trades", "won", "lost", "sum ret % (rule price)",
      "1 lakh compounded (rule price)", "sum % (ask/bid where recorded; trades covered)", "1 lakh compounded (ask/bid mix)",
      "sum % (with cost stand-in)", "1 lakh compounded (with cost stand-in)", "losing days (with cost stand-in)", "worst day %",
      "days better / worse / same as live", "sum % without its best 2 days", "1 lakh without its best 2 days"]


def wrow(nm, o):
    return [nm, o["days"], o["tdays"], f"**{o['lose']}**", o["win"], o["n"], o["w"], o["l"], p1(o["s"]), rs(o["comp"]),
            f"{p1(o['sa'])} ({o['na']})", rs(o["compa"]), p1(o["sc"]), rs(o["compc"]), o["lose_c"], p1(o["worst"]),
            f"{o.get('better', '')} / {o.get('worse', '')} / {o.get('same', '')}", p1(o["s_x2"]), rs(o["comp_x2"])]


w("## 2. The honest walk-forward")
w()
w(f"For each of the {len(EVAL)} days from {edays[0]} to {edays[-1]} (every day from the 16th session on which the live account also traded), "
  "the pool is chosen from days BEFORE that day only, traded on that day, and rolled forward. A book needs at least 8 days on file and 5 trades in the look-back "
  "to be eligible. Priority inside the pool = its rank. Nothing in a recipe's row was chosen with knowledge of the day it trades. "
  f"**{len(RECIPES)} recipes were fixed before looking** (3 ranking methods x 3 look-backs x 4 pool sizes x 2 lists of candidates).")
w()
w("### 2a. Benchmarks on the same days")
w()
table(WH, [wrow(nm, FRES[nm][2]) for nm in FIXED])
w("The three HINDSIGHT rows are pools suggested by the earlier findings on these same days; they are in-sample and are shown only for scale.")
w()
lo = FRES["LIVE ACCOUNT (as it traded)"][2]
order = sorted(RECIPES, key=lambda r: -RES[r][2]["comp"])
w(f"### 2b. All {len(RECIPES)} recipes, out of sample, ranked by 1 lakh compounded at rule prices")
w()
table(WH, [wrow(rname(r), RES[r][2]) for r in order])
nb = lambda f: sum(1 for r in RECIPES if f(RES[r][2]))
w(f"Against the live account (losing days {lo['lose']} of {lo['days']}, sum {p1(lo['s'])} %, 1 lakh -> {rs(lo['comp'])}, with cost stand-in {rs(lo['compc'])}):")
w()
w(f"- recipes with FEWER losing days than live: {nb(lambda o: o['lose'] < lo['lose'])} of {len(RECIPES)}; the same or more: {nb(lambda o: o['lose'] >= lo['lose'])}.")
w(f"- recipes with a higher sum of ret % than live: {nb(lambda o: o['s'] > lo['s'])} of {len(RECIPES)}.")
w(f"- recipes that compound to more than live (rule price): {nb(lambda o: o['comp'] > lo['comp'])}; to more than 1 lakh: {nb(lambda o: o['comp'] > START)}; "
  f"to more than 1 lakh with the cost stand-in: {nb(lambda o: o['compc'] > START)}.")
w(f"- recipes better than live on MORE days than worse: {nb(lambda o: o['better'] > o['worse'])}; better on at least 18 of the {lo['days']} days: {nb(lambda o: o['better'] >= 18)}.")
w(f"- recipes still above 1 lakh after removing their own two best days: {nb(lambda o: o['comp_x2'] > START)}.")
med = sorted(RES[r][2]["comp"] for r in RECIPES)
w(f"- the middle recipe ends at {rs(statistics.median(med))}; the worst at {rs(med[0])}; the best at {rs(med[-1])}.")
w()
# by factor
w("### 2c. Which part of a recipe matters (average over the recipes that share it)")
w()
rws = []
for lab, f in (("ranking: top by sum", lambda r: r[1] == "a"), ("ranking: fewest losing days", lambda r: r[1] == "b"), ("ranking: win-day ratio", lambda r: r[1] == "c"),
               ("look-back 10 days", lambda r: r[2] == 10), ("look-back 15 days", lambda r: r[2] == 15), ("look-back all days", lambda r: r[2] == "all"),
               ("pool of 1", lambda r: r[3] == 1), ("pool of 2", lambda r: r[3] == 2), ("pool of 3", lambda r: r[3] == 3), ("pool of 5", lambda r: r[3] == 5),
               ("pattern books only", lambda r: r[0] == "books"), ("books + shadow accounts", lambda r: r[0] == "all")):
    g = [RES[r][2] for r in RECIPES if f(r)]
    rws.append([lab, len(g), f"{statistics.mean(o['lose'] for o in g):.1f}", f"{statistics.mean(o['n'] for o in g):.0f}", p1(statistics.mean(o["s"] for o in g)),
                rs(statistics.median(o["comp"] for o in g)), p1(statistics.mean(o["sc"] for o in g)), rs(statistics.median(o["compc"] for o in g)),
                sum(1 for o in g if o["comp"] > lo["comp"]), sum(1 for o in g if o["compc"] > START)])
table(["shared part", "recipes", "average losing days of 30", "average trades", "average sum % (rule price)", "middle 1 lakh compounded (rule price)",
       "average sum % (cost stand-in)", "middle 1 lakh compounded (cost stand-in)", "recipes that beat live", "recipes above 1 lakh with cost stand-in"], rws)

# random null
random.seed(23122026)
null = {}
for k in (1, 3):
    res = []
    for _ in range(300):
        recs = {}
        for i in EVAL:
            wd = DAYS[:i]
            el = [b for b in UNI["books"] if wstats(b, wd)[0] >= 8 and wstats(b, wd)[1] >= 5] if False else ELCACHE[i] if "ELCACHE" in globals() and i in ELCACHE else None
            if el is None:
                globals().setdefault("ELCACHE", {})
                el = [b for b in UNI["books"] if (lambda s: s[0] >= 8 and s[1] >= 5)(wstats(b, wd))]
                ELCACHE[i] = el
            pool = random.sample(el, k)
            recs[DAYS[i]] = dayrec(sim(DAYS[i], pool)[0])
        res.append(summarize(recs, LIVE))
    null[k] = res
w("### 2d. Is choosing on the past better than choosing blindly?")
w()
w("300 accounts were run that pick their pool at RANDOM each morning from the eligible pattern books (same days, same simulation). If the recipes' ranking has skill, they should sit well above these.")
w()
rws = []
for k in (1, 3):
    res = null[k]
    cs = sorted(o["comp"] for o in res); ss = sorted(o["s"] for o in res); ls = sorted(o["lose"] for o in res)
    q = lambda a, p: a[min(len(a) - 1, int(p * len(a)))]
    mine = [RES[r][2] for r in RECIPES if r[0] == "books" and r[3] == k]
    rws.append([f"random pool of {k}", 300, f"{q(ls, 0.5)}", p1(q(ss, 0.5)), rs(q(cs, 0.5)), rs(q(cs, 0.9)), f"{sum(1 for o in res if o['comp'] > lo['comp'])} of 300",
                f"{sum(1 for o in mine if o['comp'] > q(cs, 0.5))} of {len(mine)}", f"{sum(1 for o in mine if o['comp'] > q(cs, 0.9))} of {len(mine)}",
                f"{sum(1 for o in mine if o['s'] > q(ss, 0.5))} of {len(mine)}"])
table(["blind account", "runs", "middle losing days of 30", "middle sum % (rule price)", "middle 1 lakh compounded (rule price)", "best-tenth mark",
       "blind runs that beat the live account", "recipes of that size above the blind middle (compounded)", "recipes above the blind best-tenth mark", "recipes above the blind middle (sum %)"], rws)

# ================================================================== 3. rules on top
w("## 3. Simple rules on top, tested the same walk-forward way")
w()
w("Each rule's settings for a day come from days before it only. `rest after 2nd loss` = a book is rested for the session once its own record shows two losing trades that day. "
  "`adaptive` = the same, but applied only to books whose trades after a second loss lost money on prior days. `skip losing time window` = skip a book inside any of five fixed windows "
  "(09:15-09:45, 09:45-11:00, 11:00-13:00, 13:00-15:00, after 15:00) where its prior trades (5+) summed to a loss. `daily cap` = keep only the book's first 1, 2, 3 or 5 trades of the day, "
  "whichever did best on prior days (no cap if none beat taking everything). `expiry split` = rank the books on prior expiry days for an expiry day and on prior other days otherwise "
  "(falls back to the plain ranking when under 3 such days are on file). Rule prices unless stated.")
w()
RULES = [("rest after 2nd loss (always)", {"rule": "rest2"}), ("rest after 2nd loss (adaptive)", {"rule": "rest2_adaptive"}),
         ("skip losing time window", {"rule": "skipwin"}), ("daily cap", {"rule": "cap"}), ("expiry split", {"split": True})]
RRES = {}
rws = []
for lab, kw in RULES:
    dl, dsum, dn, impc, impl, imps, impboth, impcost = [], [], [], 0, 0, 0, 0, 0
    for r in RECIPES:
        recs, tot = run(poolfn_of(r, kw.get("split", False)), rule=kw.get("rule"))
        o = summarize(recs, LIVE)
        RRES[(lab, r)] = (recs, tot, o)
        base = RES[r][2]
        dl.append(o["lose"] - base["lose"]); dsum.append(o["s"] - base["s"]); dn.append(o["n"] - base["n"])
        impc += o["comp"] > base["comp"] * 1.0001; impl += o["lose"] < base["lose"]; imps += o["s"] > base["s"] + 0.01
        impcost += o["compc"] > base["compc"] * 1.0001
    fx = []
    for nm in ("today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk)", "c20_9y alone", "apex_edge alone"):
        if kw.get("split"):
            fx.append("n/a")
            continue
        recs, tot = run(lambda i, p=FIXED[nm]: p, rule=kw.get("rule"))
        o = summarize(recs, LIVE); base = FRES[nm][2]
        RRES[(lab, nm)] = (recs, tot, o)
        fx.append(f"{base['lose']}->{o['lose']} losing days; {base['n']}->{o['n']} trades; {p1(base['s'])}->{p1(o['s'])} %; {rs(base['comp'])}->{rs(o['comp'])}")
    rws.append([lab, len(RECIPES), impl, sum(1 for x in dl if x > 0), impc, impcost, imps, p1(statistics.mean(dsum)), p1(statistics.median(dsum)),
                f"{statistics.mean(dn):+.1f}"] + fx)
table(["rule", "recipes tested", "recipes with FEWER losing days", "recipes with MORE losing days", "recipes compounding higher (rule price)",
       "recipes compounding higher (cost stand-in)", "recipes with higher sum %", "average change in sum %", "middle change in sum %", "average change in trades",
       "on today's pool", "on c20_9y alone", "on apex_edge alone"], rws)
allr = [(lab, r) for lab, _ in RULES for r in RECIPES]
bestr = max(allr, key=lambda k: RRES[k][2]["comp"])
w(f"Best single (recipe + rule) of the {len(allr)} tried: {rname(bestr[1])} + {bestr[0]}: ")
w()
table(WH, [wrow(rname(bestr[1]) + " + " + bestr[0], RRES[bestr][2]), wrow("the same recipe without the rule", RES[bestr[1]][2])])

# ================================================================== 4. more trades
w("## 4. More trades: what the account could not take while it was holding")
w()
# 4a live journal occupied
occ_rows = collections.defaultdict(lambda: [0, 0, 0, 0.0, 0, 0.0])
occ_tot = [0, 0, 0, 0.0]
for path in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "conductor_2026-*.jsonl"))):
    m = re.search(r"conductor_(\d{4}-\d\d-\d\d)\.jsonl$", path)
    if not m or m.group(1) not in LIVE:
        continue
    dy = m.group(1)
    seen = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"occupied"' not in line:
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("event") != "occupied":
                continue
            ts = sec(d["time"]); k = (d.get("book"), d.get("key"))
            if k in seen and ts - seen[k] < 120:
                seen[k] = ts
                continue
            seen[k] = ts
            best = None
            for t in B.get(d.get("book"), {}).get(dy, ()):
                if t.key == d.get("key") and -20 <= t.ti - ts <= 90 and (best is None or abs(t.ti - ts) < abs(best.ti - ts)):
                    best = t
            o = occ_rows[(d.get("book"), d.get("by"))]
            o[0] += 1
            if best:
                o[1] += 1; o[2] += best.ret > 0; o[3] += best.ret
                occ_tot[0] += 1; occ_tot[1] += best.ret > 0; occ_tot[3] += best.ret
w("### 4a. The live account's own `occupied` skips (from its journal), judged by what the skipped book did with the same signal in its own record")
w()
table(["skipped book", "account was holding a trade from", "signals skipped", "found in the book's own record", "of those won", "their sum ret % (rule price)"],
      [[k[0], k[1], v[0], v[1], v[2], p1(v[3])] for k, v in sorted(occ_rows.items(), key=lambda kv: -kv[1][0])])
w(f"All together: {sum(v[0] for v in occ_rows.values())} skipped signals, {occ_tot[0]} found: {occ_tot[1]} won, sum {p1(occ_tot[3])} % at rule prices. "
  "A second all-in account is not allowed, so this is only the size of what was passed up, not something that could have been added.")
w()
# 4b missed in sims + switching + short-hold priority
w("### 4b. Switching to a higher-ranked book's fresh signal, and putting the shorter-holding book first")
w()
w("`switch` = when a higher-ranked book of the pool signals while the account holds a lower-ranked book's trade, the held trade is closed at that moment and the new one taken. "
  "The held contract's price at that moment is known from the record only when some book bought or sold that same contract within 15 seconds (or the new signal is in the same contract); "
  "where it is not known the switch is skipped and counted. `shorter first` = the pool's priority is re-ordered each morning so the book with the shortest typical holding time on prior days goes first "
  "(holding time cannot be known at entry, so the prior typical time is used). Rule prices; every extra trade also pays the cost stand-in in the last columns.")
w()
multi = [r for r in RECIPES if r[3] >= 2]
rws = []
SWRES = {}
for lab, kw in (("switch", {"switch": True}), ("shorter first", {"prio": "short"}), ("shorter first + switch", {"prio": "short", "switch": True})):
    dn, ds, impc, impl, impcost, sw, unk, worse_l = [], [], 0, 0, 0, 0, 0, 0
    for r in multi:
        recs, tot = run(poolfn_of(r), **kw)
        o = summarize(recs, LIVE); base = RES[r][2]
        SWRES[(lab, r)] = (recs, tot, o)
        dn.append(o["n"] - base["n"]); ds.append(o["s"] - base["s"])
        impc += o["comp"] > base["comp"] * 1.0001; impl += o["lose"] < base["lose"]; worse_l += o["lose"] > base["lose"]
        impcost += o["compc"] > base["compc"] * 1.0001
        sw += tot["switch"]; unk += tot["switch_unknown"]
    nm = "today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk)"
    recs, tot = run(lambda i, p=FIXED[nm]: p, **kw)
    o = summarize(recs, LIVE); base = FRES[nm][2]
    SWRES[(lab, nm)] = (recs, tot, o)
    nm2 = "HINDSIGHT: apex_edge > spot_orb45 > ts_c20_9y > noise_brk (today's pool, apex first)"
    recs2, tot2 = run(lambda i, p=FIXED[nm2]: p, **kw)
    o2 = summarize(recs2, LIVE); base2 = FRES[nm2][2]
    rws.append([lab, len(multi), f"{statistics.mean(dn):+.1f}", p1(statistics.mean(ds)), p1(statistics.median(ds)), impl, worse_l, impc, impcost,
                f"{sw} done, {unk} skipped (price not on record)",
                f"{base['n']}->{o['n']} trades; {base['lose']}->{o['lose']} losing days; {p1(base['s'])}->{p1(o['s'])} %; {rs(base['comp'])}->{rs(o['comp'])}; switches {tot['switch']}, unknown {tot['switch_unknown']}",
                f"{base2['n']}->{o2['n']} trades; {base2['lose']}->{o2['lose']} losing days; {p1(base2['s'])}->{p1(o2['s'])} %; {rs(base2['comp'])}->{rs(o2['comp'])}; switches {tot2['switch']}, unknown {tot2['switch_unknown']}"])
table(["variant", "recipes with 2+ books", "average change in trades", "average change in sum %", "middle change in sum %", "recipes with fewer losing days",
       "recipes with more losing days", "recipes compounding higher (rule price)", "recipes compounding higher (cost stand-in)", "switches over all recipes",
       "on today's pool", "on today's pool with apex_edge first (hindsight order)"], rws)
rws = []
for nm in list(FIXED)[3:]:
    tot = FRES[nm][1]; o = FRES[nm][2]
    rws.append([nm, o["n"], tot["missed"], tot["missed_won"], p1(tot["missed_sum_x100"] / 100)])
for r in order[:5]:
    tot = RES[r][1]; o = RES[r][2]
    rws.append([rname(r), o["n"], tot["missed"], tot["missed_won"], p1(tot["missed_sum_x100"] / 100)])
w("Trades of the pool's own books that the one-position account could not take because it was holding (30 days):")
w()
table(["pool", "trades taken", "trades it could not take", "of those won", "their sum ret % (rule price)"], rws)

# ================================================================== 5. stability
w("## 5. Does a book's record in one half of the days tell you its record in the other half?")
w()


def spearman(xs, ys):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for q in range(i, j + 1):
                r[o[q]] = (i + j) / 2.0
            i = j + 1
        return r
    a, b = rk(xs), rk(ys)
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den if den else 0.0


rws = []
STAB = {}
for lab, split in (("odd days against even days", lambda i, n: i % 2), ("first half against second half (by date)", lambda i, n: int(i >= n / 2))):
    for ulab, names in (("pattern books", [b for b, o in elig if not is_acct(b) and o["n"] >= 10]), ("all names", [b for b, o in elig if o["n"] >= 10])):
        h = {0: {}, 1: {}}
        for b in names:
            ds = sorted(B[b])
            for q in (0, 1):
                sub = {d: SD[b][d] for j, d in enumerate(ds) if split(j, len(ds)) == q}
                h[q][b] = summarize(sub)
        s_sum = spearman([h[0][b]["s"] for b in names], [h[1][b]["s"] for b in names])
        s_mean = spearman([h[0][b]["s"] / max(1, h[0][b]["days"]) for b in names], [h[1][b]["s"] / max(1, h[1][b]["days"]) for b in names])
        s_lose = spearman([h[0][b]["lose"] / max(1, h[0][b]["days"]) for b in names], [h[1][b]["lose"] / max(1, h[1][b]["days"]) for b in names])
        top0 = sorted(names, key=lambda b: -h[0][b]["s"])[:10]; top1 = sorted(names, key=lambda b: -h[1][b]["s"])[:10]
        t0 = [h[1][b]["s"] for b in top0]
        allm = statistics.mean(h[1][b]["s"] for b in names)
        rws.append([lab, ulab, len(names), f"{s_sum:+.2f}", f"{s_mean:+.2f}", f"{s_lose:+.2f}", len(set(top0) & set(top1)),
                    f"{sum(1 for x in t0 if x > 0)} of 10", p1(statistics.mean(t0)), p1(allm)])
        STAB[(lab, ulab)] = (top0, top1, h)
table(["split", "names (15+ days, 10+ trades)", "count", "rank correlation: sum ret %", "rank correlation: ret % per day", "rank correlation: losing-day share",
       "books in the top 10 of BOTH halves", "top 10 of half A that also made money in half B", "their average sum % in half B", "average sum % of ALL books in half B"], rws)
w("Rank correlation runs from -1 (the order reverses) through 0 (no relation) to +1 (the same order). Books are near-copies of one another in families, so even these figures overstate the agreement.")
w()
t0, t1, h = STAB[("odd days against even days", "pattern books")]
table(["top 10 on ODD days (sum ret %)", "odd-days sum %", "losing days", "the same book on EVEN days: sum %", "losing days", "its rank on even days"],
      [[b, p1(h[0][b]["s"]), f"{h[0][b]['lose']} of {h[0][b]['days']}", p1(h[1][b]["s"]), f"{h[1][b]['lose']} of {h[1][b]['days']}",
        1 + sorted(h[1], key=lambda x: -h[1][x]["s"]).index(b)] for b in t0])

# ================================================================== day-by-day and tomorrow
w("## 6. Day by day: live account, today's pool, and the recipes worth naming")
w()
best = order[0]
# 'robust' pick = best average rank across compounded(rule), compounded(cost), losing days, comp_x2
def avg_rank(r):
    o = RES[r][2]
    return (sorted(RECIPES, key=lambda x: -RES[x][2]["comp"]).index(r) + sorted(RECIPES, key=lambda x: -RES[x][2]["compc"]).index(r)
            + sorted(RECIPES, key=lambda x: RES[x][2]["lose"]).index(r) + sorted(RECIPES, key=lambda x: -RES[x][2]["comp_x2"]).index(r))
rob = min(RECIPES, key=avg_rank)
fewest = min(RECIPES, key=lambda r: (RES[r][2]["lose"], -RES[r][2]["s"]))
cols = [("LIVE", LIVE), ("today's pool", FRES["today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk)"][0]), ("apex_edge alone", FRES["apex_edge alone"][0]),
        ("c20_9y alone", FRES["c20_9y alone"][0]), ("A: " + rname(best), RES[best][0]), ("B: " + rname(rob), RES[rob][0]), ("C: " + rname(fewest), RES[fewest][0])]
hd = ["day", "expiry day"]
for nm, _ in cols:
    hd += [nm + " trades", "day %"]
hd += ["A's pool that day", "B's pool that day"]
rws = []
for d in edays:
    row = [d, "yes" if EXP[d] else ""]
    for nm, rc in cols:
        row += [rc[d]["n"], f"{(rc[d]['f'] - 1) * 100:+.1f}"]
    row += [" > ".join(RES[best][0][d]["pool"]), " > ".join(RES[rob][0][d]["pool"])]
    rws.append(row)
table(hd, rws)
w("(Day % at rule prices, all-in, compounding inside the day. A = the recipe that ended highest; B = the recipe with the best combined rank on four counts "
  "(compounded at rule price, compounded with the cost stand-in, losing days, compounded without its two best days); C = the recipe with the fewest losing days.)")
w()
w("### What each recipe would hold tomorrow (chosen on all 46 sessions to 22 Dec)")
w()
rws = []
for nm, r in (("A", best), ("B", rob), ("C", fewest)):
    rws.append([nm, rname(r), " > ".join(ranking(r[1], r[2], NDAY, r[0])[:r[3]])])
for kind in "abc":
    for N in (15, "all"):
        rws.append(["", f"{KN[kind]}, prior {N} days, top 5, pattern books only", " > ".join(ranking(kind, N, NDAY, "books")[:5])])
table(["", "recipe", "pool for the next session, in priority order"], rws)

# ================================================================== hand-check dump
hc = []
nm = "today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk)"
for d in ("2026-12-22", "2026-12-08"):
    tk, ms = COLLECT[nm][d]
    hc.append(f"=== {d}  today's pool: simulated account ===")
    f = 1.0
    for x in tk:
        f *= 1 + x[3] / 100
        hc.append(f"TAKE {x[0]:<11} {x[1]} -> {x[2]}  {x[5]}  ret {x[3]:+.3f}  net {x[4]}  running {((f - 1) * 100):+.3f} %")
    for t in ms:
        hc.append(f"MISS {t.book:<11} {t.tis} -> {t.tos}  {t.key}  ret {t.ret:+.3f}")
    hc.append("--- raw rows (wf_cache.json = days.jsonl) ---")
    for b in TODAY:
        for t in B[b].get(d, ()):
            hc.append(f"RAW  {b:<11} {t.tis} -> {t.tos}  {t.key}  entry {t.entry} exit {t.exit} ret {t.ret:+.3f}")
        if d not in B[b]:
            hc.append(f"RAW  {b:<11} no row that day")
open(os.path.join(H, "wf_handcheck.txt"), "w", encoding="utf-8").write("\n".join(hc) + "\n")

json.dump({"recipes": [{"name": rname(r), **{k: v for k, v in RES[r][2].items()}} for r in order],
           "fixed": {nm: FRES[nm][2] for nm in FIXED}, "A": rname(best), "B": rname(rob), "C": rname(fewest)},
          open(os.path.join(H, "wf_results.json"), "w"), indent=1)
open(os.path.join(H, "wf_tables.md"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
print("ok", len(OUT), "lines; cpu", round(time.process_time() - T0, 1), "s; eval days", len(EVAL), edays[0], edays[-1])
print("LIVE", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in lo.items()})
for nm in FIXED:
    o = FRES[nm][2]; print(nm, "| lose", o["lose"], "n", o["n"], "s", round(o["s"], 1), "comp", round(o["comp"]), "compc", round(o["compc"]), "bw", o["better"], o["worse"])
for r in order[:6] + [rob, fewest]:
    o = RES[r][2]; print(rname(r), "| lose", o["lose"], "n", o["n"], "s", round(o["s"], 1), "comp", round(o["comp"]), "compc", round(o["compc"]), "bw", o["better"], o["worse"], "x2", round(o["comp_x2"]))
