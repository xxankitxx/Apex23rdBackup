"""Follow-up checks to wf.py (same data, same simulation).  py -3.13 -I research/live23dec/wf2.py"""
import os, sys, statistics, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf
from wf import *
OUT2 = []
def w2(s=""): OUT2.append(s)
def table2(head, rows):
    w2("| " + " | ".join(head) + " |"); w2("|" + "|".join("---" for _ in head) + "|")
    for r in rows: w2("| " + " | ".join(str(x) for x in r) + " |")
    w2()

def simk(day, pool, k=None, exempt=(), skip=None):
    """rest after k-th own loss (k None = no rest); exempt books never rested."""
    ev = []
    for rk, b in enumerate(pool):
        for t in B[b].get(day, ()):
            ev.append((t.ti, rk, t))
    ev.sort(key=lambda e: (e[0], e[1]))
    taken, cur = [], None
    for ti, rk, t in ev:
        if k is not None and t.book not in exempt and t.lossb >= k: continue
        if skip and t.win in skip.get(t.book, ()): continue
        if cur is not None and cur.to > ti: continue
        taken.append([t.book, t.tis, t.tos, t.ret, t.net, t.key, ""]); cur = t
    return taken

def runk(pool, idx, **kw):
    return {DAYS[i]: dayrec(simk(DAYS[i], pool(i) if callable(pool) else pool, **({**kw, "skip": {b: param("skip", b, i) for b in (pool(i) if callable(pool) else pool)}} if kw.get("skip") == "wf" else kw))) for i in idx}

H1 = [i for i in EVAL if DAYS[i] < "2026-12-02"]; H2 = [i for i in EVAL if DAYS[i] >= "2026-12-02"]
SH = ["design", "period", "days", "LOSING days", "winning days", "trades", "won", "sum % (rule price)", "1 lakh compounded (rule price)", "sum % (ask/bid where recorded)", "1 lakh (ask/bid mix)",
      "sum % (cost stand-in)", "1 lakh compounded (cost stand-in)", "losing days (cost stand-in)", "worst day %", "better / worse / same as live", "1 lakh without best 2 days"]
def srow(nm, per, recs):
    o = summarize(recs, LIVE)
    return [nm, per, o["days"], f"**{o['lose']}**", o["win"], o["n"], o["w"], p1(o["s"]), rs(o["comp"]), p1(o["sa"]), rs(o["compa"]), p1(o["sc"]), rs(o["compc"]), o["lose_c"], p1(o["worst"]),
            f"{o['better']} / {o['worse']} / {o['same']}", rs(o["comp_x2"])]
PER = (("all 30 days", EVAL), ("9 Nov-1 Dec (15 days)", H1), ("2 Dec-22 Dec (15 days)", H2))

w2("## 7. Follow-up: the candidates for tomorrow, and whether they hold in both halves of the period")
w2()
w2("These designs were put together AFTER seeing sections 1-5, so the 30-day rows are in-sample. Two things make some rows more honest than that: "
   "(i) the rest rule has no setting fitted to the data, and (ii) today's pool was fixed on 1-2 Dec, so its rows for 2-22 Dec are days it was not chosen on.")
w2()
TP = TODAY
CAND = [("LIVE ACCOUNT (as it traded)", None, {}),
        ("today's pool, no rules", TP, {}),
        ("R1: today's pool + every book rests after its own 2nd loss of the day", TP, {"k": 2}),
        ("R2: as R1 but apex_edge never rested", TP, {"k": 2, "exempt": ("apex_edge",)}),
        ("R3: as R1 + skip a book's losing time windows (set on prior days)", TP, {"k": 2, "skip": "wf"}),
        ("apex_edge > spot_orb45, no rules", ["apex_edge", "spot_orb45"], {}),
        ("apex_edge > spot_orb45 + rest after 2nd loss", ["apex_edge", "spot_orb45"], {"k": 2}),
        ("apex_edge alone", ["apex_edge"], {}),
        ("ts_c20_9y alone", ["ts_c20_9y"], {}), ("ts_c20_9y alone + rest after 2nd loss", ["ts_c20_9y"], {"k": 2}),
        ("c20_9y alone", ["c20_9y"], {}), ("c20_9y alone + rest after 2nd loss", ["c20_9y"], {"k": 2}),
        ("R4: apex_edge > spot_orb45 > c20_9y > noise_brk + rest after 2nd loss", ["apex_edge", "spot_orb45", "c20_9y", "noise_brk"], {"k": 2}),
        ("R5: apex_edge > spot_orb45 > t28_fill > ts_c20_9y > noise_brk + rest after 2nd loss", ["apex_edge", "spot_orb45", "t28_fill", "ts_c20_9y", "noise_brk"], {"k": 2}),
        ("as R5, no rules", ["apex_edge", "spot_orb45", "t28_fill", "ts_c20_9y", "noise_brk"], {})]
rws = []; CR = {}
for nm, pool, kw in CAND:
    for per, idx in PER:
        recs = {DAYS[i]: LIVE[DAYS[i]] for i in idx} if pool is None else runk(pool, idx, **kw)
        CR[(nm, per)] = recs
        rws.append(srow(nm, per, recs))
table2(SH, rws)

w2("### 7a. How many losses before a book rests? (sensitivity; today's pool and the Leader alone, 30 days)")
w2()
rws = []
for nm, pool in (("today's pool", TP), ("c20_9y alone", ["c20_9y"]), ("ts_c20_9y alone", ["ts_c20_9y"]), ("apex_edge alone", ["apex_edge"])):
    for k in (None, 1, 2, 3, 4):
        for per, idx in PER:
            rws.append(srow(f"{nm}: " + ("no rest" if k is None else f"rest after loss number {k}"), per, runk(pool, idx, k=k)))
table2(SH, rws)

w2("### 7b. The rest rule on all 72 walk-forward recipes, by half of the period")
w2()
rws = []
for k in (1, 2, 3):
    for per, idx in PER:
        impc = impl = wl = imps = impcc = 0; ab = abc = 0; dn = []
        for r in RECIPES:
            pf = poolfn_of(r)
            base = summarize(runk(pf, idx)); o = summarize(runk(pf, idx, k=k))
            impc += o["comp"] > base["comp"] * 1.0001; impcc += o["compc"] > base["compc"] * 1.0001
            impl += o["lose"] < base["lose"]; wl += o["lose"] > base["lose"]; imps += o["s"] > base["s"] + 0.01
            ab += o["comp"] > START; abc += o["compc"] > START; dn.append(o["n"] - base["n"])
        rws.append([f"rest after loss number {k}", per, len(RECIPES), impl, wl, impc, impcc, imps, ab, abc, f"{statistics.mean(dn):+.0f}"])
table2(["rule", "period", "recipes", "fewer losing days", "more losing days", "compounding higher (rule price)", "compounding higher (cost stand-in)", "higher sum %",
        "recipes ending above 1 lakh (rule price)", "above 1 lakh (cost stand-in)", "average change in trades"], rws)

w2("### 7c. R1 day by day beside today's pool without the rule and the live account (rule prices)")
w2()
a = CR[("today's pool, no rules", "all 30 days")]; b = CR[("R1: today's pool + every book rests after its own 2nd loss of the day", "all 30 days")]
rws = []
for i in EVAL:
    d = DAYS[i]
    rws.append([d, "yes" if EXP[d] else "", LIVE[d]["n"], f"{(LIVE[d]['f']-1)*100:+.1f}", a[d]["n"], f"{(a[d]['f']-1)*100:+.1f}", b[d]["n"], f"{(b[d]['f']-1)*100:+.1f}", f"{(b[d]['fc']-1)*100:+.1f}",
                "better" if b[d]["f"] > a[d]["f"] + 1e-9 else "worse" if b[d]["f"] < a[d]["f"] - 1e-9 else "same"])
table2(["day", "expiry day", "LIVE trades", "LIVE day %", "today's pool trades", "day %", "R1 trades", "R1 day %", "R1 day % with cost stand-in", "R1 against the pool without the rule"], rws)
bt = sum(1 for r in rws if r[-1] == "better"); wt = sum(1 for r in rws if r[-1] == "worse")
w2(f"The rule changed the day on {bt + wt} of 30 days: better on {bt}, worse on {wt}.")
w2()
for lab, sel in (("expiry days", lambda d: EXP[d]), ("other days", lambda d: not EXP[d])):
    ds = [DAYS[i] for i in EVAL if sel(DAYS[i])]
    for nm, rc in (("LIVE", LIVE), ("today's pool, no rules", a), ("R1", b)):
        o = summarize({d: rc[d] for d in ds})
        w2(f"- {lab}, {nm}: {o['days']} days, {o['lose']} losing, {o['n']} trades, sum {p1(o['s'])} %, 1 lakh over those days alone -> {rs(o['comp'])} (rule price), {rs(o['compc'])} (cost stand-in).")
w2()
# which books' trades R1 took
tk = collections.defaultdict(lambda: [0, 0, 0.0])
for i in EVAL:
    for x in simk(DAYS[i], TP, k=2):
        o = tk[x[0]]; o[0] += 1; o[1] += x[3] > 0; o[2] += x[3]
table2(["book inside R1", "trades", "won", "sum ret % (rule price)"], [[k, v[0], v[1], p1(v[2])] for k, v in tk.items()])
# trades R1 rested
rested = collections.defaultdict(lambda: [0, 0, 0.0])
for i in EVAL:
    for bk in TP:
        for t in B[bk].get(DAYS[i], ()):
            if t.lossb >= 2:
                o = rested[bk]; o[0] += 1; o[1] += t.ret > 0; o[2] += t.ret
table2(["book", "its own trades that came after its 2nd loss of the day (30 days)", "won", "sum ret % (rule price)"], [[k, v[0], v[1], p1(v[2])] for k, v in rested.items()])
w2("### 7d. Days on file for the pool's books in the 30 days")
w2()
table2(["book", "days on file of the 30", "first day on file"], [[bk, sum(1 for i in EVAL if DAYS[i] in B[bk]), min(B[bk])] for bk in TP + ["c20_9y", "t28_fill"]])
open(os.path.join(H, "wf_tables2.md"), "w", encoding="utf-8").write("\n".join(OUT2) + "\n")
print("\n".join(OUT2))

# ---------------------------------------------------------------- 7e placebo, 7f fillers, 7g post-decision
import random as _r
OUT2.clear()
def simf(day, pool, pred):
    ev = []
    for rk, b in enumerate(pool):
        for t in B[b].get(day, ()):
            ev.append((t.ti, rk, t))
    ev.sort(key=lambda e: (e[0], e[1]))
    taken, cur = [], None
    for ti, rk, t in ev:
        if pred(t, rk): continue
        if cur is not None and cur.to > ti: continue
        taken.append([t.book, t.tis, t.tos, t.ret, t.net, t.key, ""]); cur = t
    return taken
WINB = {}
for b in B:
    for d in B[b]:
        c = 0
        for t in B[b][d]:
            WINB[id(t)] = c; c += t.ret > 0
def runf(pf, idx, pred):
    return {DAYS[i]: dayrec(simf(DAYS[i], pf(i), pred)) for i in idx}
w2("### 7e. Is the rest rule clever, or does any cut in trading help? (placebo test on the 72 recipes, 30 days)")
w2()
w2("If cutting trades at random helps as much as resting after losses, then the gain comes from simply trading less with books that have no edge "
   "(all-in, every extra coin-toss trade drags the compounded figure down), not from the losses telling us anything.")
w2()
base = {r: summarize(runf(poolfn_of(r), EVAL, lambda t, rk: False)) for r in RECIPES}
def tally(lab, fn, seeds=1):
    impc = impcc = impl = wl = imps = ab = abc = 0; dn = []; ds = []
    for r in RECIPES:
        for s in range(seeds):
            rng = _r.Random(1000 + s)
            o = summarize(runf(poolfn_of(r), EVAL, fn(rng)))
            b0 = base[r]
            impc += o["comp"] > b0["comp"] * 1.0001; impcc += o["compc"] > b0["compc"] * 1.0001
            impl += o["lose"] < b0["lose"]; wl += o["lose"] > b0["lose"]; imps += o["s"] > b0["s"] + 0.01
            ab += o["comp"] > START; abc += o["compc"] > START; dn.append(o["n"] - b0["n"]); ds.append(o["s"] - b0["s"])
    q = 72 * seeds
    f = lambda x: f"{100 * x / q:.0f} %"
    return [lab, q, f(impl), f(wl), f(impc), f(impcc), f(imps), f(ab), f(abc), f"{statistics.mean(dn):+.0f}", p1(statistics.mean(ds))]
rws = [tally("rest after the book's 2nd LOSS of the day", lambda rng: (lambda t, rk: t.lossb >= 2)),
       tally("placebo: rest after the book's 2nd WIN of the day", lambda rng: (lambda t, rk: WINB[id(t)] >= 2)),
       tally("placebo: only the book's first 2 trades of the day", lambda rng: (lambda t, rk: t.idx >= 2)),
       tally("placebo: only the book's first 3 trades of the day", lambda rng: (lambda t, rk: t.idx >= 3)),
       tally("placebo: only the book's first 4 trades of the day", lambda rng: (lambda t, rk: t.idx >= 4)),
       tally("placebo: skip half of all trades at random (10 draws each)", lambda rng: (lambda t, rk: rng.random() < 0.5), seeds=10)]
table2(["what is cut", "runs", "fewer losing days", "more losing days", "compounding higher (rule price)", "compounding higher (cost stand-in)", "higher sum %",
        "runs ending above 1 lakh (rule price)", "above 1 lakh (cost stand-in)", "average change in trades", "average change in sum %"], rws)
nb0 = sum(1 for r in RECIPES if base[r]["comp"] > START); nb1 = sum(1 for r in RECIPES if base[r]["compc"] > START)
w2(f"(With nothing cut, {nb0} of 72 recipes end above 1 lakh at rule prices and {nb1} with the cost stand-in.)")
w2()

w2("### 7f. More trades on top of the core: apex_edge > spot_orb45 plus fillers chosen walk-forward")
w2()
w2("The core is kept first; below it come the top 1, 2 or 3 books of each walk-forward ranking (36 rankings on pattern books), chosen on prior days only. "
   "`rested` = the fillers (not the core) rest after their own 2nd loss of the day.")
w2()
CORE = ["apex_edge", "spot_orb45"]
rws = []
for per, idx in PER:
    c0 = summarize(runf(lambda i: CORE, idx, lambda t, rk: False), LIVE)
    rws.append(["core alone", per, 1, "", "", "", "", c0["n"], c0["lose"], p1(c0["s"]), rs(c0["comp"]), rs(c0["compc"])])
    for lab, pred in (("core + fillers, no rest", lambda t, rk: False), ("core + fillers, fillers rested", lambda t, rk: rk >= 2 and t.lossb >= 2),
                      ("core + fillers, fillers rested after 1st loss", lambda t, rk: rk >= 2 and t.lossb >= 1)):
        res = []
        for r in RECIPES:
            if r[0] != "books" or r[3] == 5: continue
            pf = lambda i, r=r: CORE + [b for b in ranking(r[1], r[2], i, r[0]) if b not in CORE][:r[3]]
            res.append(summarize(runf(pf, idx, pred), LIVE))
        rws.append([lab, per, len(res), sum(1 for o in res if o["comp"] > c0["comp"]), sum(1 for o in res if o["compc"] > c0["compc"]),
                    sum(1 for o in res if o["lose"] < c0["lose"]), sum(1 for o in res if o["lose"] > c0["lose"]),
                    f"{statistics.mean(o['n'] for o in res):.0f}", f"{statistics.mean(o['lose'] for o in res):.1f}", p1(statistics.mean(o["s"] for o in res)),
                    rs(statistics.median(o["comp"] for o in res)), rs(statistics.median(o["compc"] for o in res))])
table2(["design", "period", "variants", "variants compounding ABOVE core alone (rule price)", "above core alone (cost stand-in)", "with fewer losing days than core", "with more losing days",
        "trades (average)", "losing days (average)", "sum % (average, rule price)", "1 lakh compounded (middle variant, rule price)", "1 lakh compounded (middle variant, cost stand-in)"], rws)

w2("### 7g. The core on the days after it was first chosen (28 Nov)")
w2()
w2("apex_edge + spot_orb45 was named as the live pool on 28 Nov. The days from 30 Nov on are therefore days that choice had not seen.")
w2()
P3 = [i for i in EVAL if DAYS[i] >= "2026-11-30"]
rws = []
for nm, pool in (("LIVE ACCOUNT (as it traded)", None), ("apex_edge > spot_orb45", CORE), ("apex_edge alone", ["apex_edge"]), ("spot_orb45 alone", ["spot_orb45"]),
                 ("today's pool, no rules", TP), ("R2: today's pool, Leader/others rest after 2nd loss, apex_edge never rested", "R2")):
    if pool is None: recs = {DAYS[i]: LIVE[DAYS[i]] for i in P3}
    elif pool == "R2": recs = runf(lambda i: TP, P3, lambda t, rk: t.book != "apex_edge" and t.lossb >= 2)
    else: recs = runf(lambda i, p=pool: p, P3, lambda t, rk: False)
    rws.append(srow(nm, f"30 Nov-22 Dec ({len(P3)} days)", recs))
table2(SH, rws)
c = runf(lambda i: CORE, EVAL, lambda t, rk: False)
rws = []
for i in EVAL:
    d = DAYS[i]
    tk = simf(d, CORE, lambda t, rk: False)
    rws.append([d, "yes" if EXP[d] else "", LIVE[d]["n"], f"{(LIVE[d]['f']-1)*100:+.1f}", c[d]["n"], f"{(c[d]['f']-1)*100:+.1f}", f"{(c[d]['fc']-1)*100:+.1f}",
                "; ".join(f"{x[0].replace('apex_edge','apex').replace('spot_orb45','orb')} {x[1][:5]} {x[3]:+.1f}" for x in tk)])
table2(["day", "expiry day", "LIVE trades", "LIVE day % (rule price)", "core trades", "core day % (rule price)", "core day % (cost stand-in)", "core's trades (book, time in, ret %)"], rws)
ap = [t for i in EVAL for t in B["apex_edge"].get(DAYS[i], ())]; ob = [t for i in EVAL for t in B["spot_orb45"].get(DAYS[i], ())]
for nm, ts in (("apex_edge", ap), ("spot_orb45", ob)):
    hs = sorted((t.to - t.ti) / 60 for t in ts); rr = [t.ret for t in ts]; nn = [(t.ret - t.net) for t in ts if t.net is not None]
    w2(f"- {nm}: {len(ts)} own trades in the 30 days, average {statistics.mean(rr):+.2f} % a trade at rule prices, typical hold {statistics.median(hs):.1f} min, "
       f"average gap between rule price and ask/bid {statistics.mean(nn):.2f} % a trade on the {len(nn)} trades that have it; first trade of the day typically at "
       f"{sorted(t.tis for t in ts if t.idx == 0)[len([t for t in ts if t.idx == 0]) // 2]}.")
w2()
open(os.path.join(H, "wf_tables3.md"), "w", encoding="utf-8").write("\n".join(OUT2) + "\n")
print("\n".join(OUT2))
print("cpu", time.process_time())
