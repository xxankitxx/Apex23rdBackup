"""a10 PART 2: a chooser that LEARNS. The conductor is chosen from a MENU of candidate pools by which candidate did best
over the days seen so far (walk-forward: a choice uses only earlier days, and inside a day only trades already ended).
Read-only, one process.   APEX_PORT=8990 py -3.13 learn.py"""
import sys, json, os, math, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from apex.engine import conductor as cond
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
def P(*a): print(*a, flush=True)
L, O, E, N = K.FOUR
MENU = {  # name: (books in priority order, book in the Leader's place, extra books)
    "four":        ([L, O, E, N], None, ()),
    "three_no_noise": ([L, O, E], None, ()),
    "lead_c20_9s": (["c20_9s", O, E, N], "c20_9s", ()),
    "lead_c20_9y": (["c20_9y", O, E, N], "c20_9y", ()),
    "lead_pgb_c20_9y": (["pgb_c20_9y", O, E, N], "pgb_c20_9y", ()),
    "four+fade3x": ([L, O, E, N, "fade3x"], None, ("fade3x",)),
    "four+p02_clock": ([L, O, E, N, "p02_clock"], None, ("p02_clock",)),
    "four+t28_ts": ([L, O, E, N, "t28_ts"], None, ("t28_ts",)),
    "four+c20_9s": ([L, O, E, N, "c20_9s"], None, ("c20_9s",)),
    "four+fade_switch_r002": ([L, O, E, N, "fade_switch_r002"], None, ("fade_switch_r002",)),
    "leader_only": ([L], None, ()),
    "orb+pullback": ([O, E], None, ()),
    "orb_only":    ([O], None, ()),
    "pullback_only": ([E], None, ()),
    "noise_only":  ([N], None, ()),
}
NAMES = list(MENU); DAYS = K.DAYS; RATE = 0.005

def fixed(c):
    names, lead, extra = MENU[c]
    return {d: K.account(d, names, admit=(lambda trig, m, t, closed, books, d=d: K.live_rule(d, m, t, closed, trig, lead=lead, extra=extra))) for d in DAYS}

FX = {c: fixed(c) for c in NAMES}
assert all(len(FX["four"][d]) == len(K.four_days()[d]) for d in DAYS)
P("fixed pools built", round(time.time() - T0), "s")
def fac(ts, rate=0.0):
    f = 1.0
    for t in ts: f *= (float(t["exit"]) * (1 - rate)) / (float(t["entry"]) * (1 + rate))
    return f
F = {c: [fac(FX[c][d]) for d in DAYS] for c in NAMES}; FC = {c: [fac(FX[c][d], RATE) for d in DAYS] for c in NAMES}

# ---------- scores ----------
CRIT = ("money", "sum_day_pct", "win_days", "money_drop_best", "money_costs")
def score(crit, fs, fcs):
    if not fs: return None
    if crit == "money": return math.prod(fs)
    if crit == "money_costs": return math.prod(fcs)
    if crit == "money_drop_best": return math.prod(fs) / max(fs) if len(fs) > 1 else 1.0
    if crit == "sum_day_pct": return sum(100 * (f - 1) for f in fs)
    if crit == "win_days": return sum(f > 1 for f in fs) / len(fs) + 1e-6 * sum(100 * (f - 1) for f in fs)
def leads(crit, sb, sc, m):
    if crit in ("money", "money_costs", "money_drop_best"): return sb > sc * (1 + m) + 1e-12
    if crit == "sum_day_pct": return sb > sc + 100 * m + 1e-9
    return sb > sc + m + 1e-9
def pick(crit, cur, W, m):
    """W: {c: (fs, fcs)} ; returns the pool to use (cur unless the best leads cur by the margin)"""
    S = {c: score(crit, *W[c]) for c in NAMES}
    if S[cur] is None: return cur
    best = max(NAMES, key=lambda c: (S[c], -NAMES.index(c)))
    return best if best != cur and leads(crit, S[best], S[cur], m) else cur

# ---------- version 1: chosen each morning ----------
def morning(crit, look, m):
    cur = "four"; ch = {}
    for i, d in enumerate(DAYS):
        lo = 0 if look is None else max(0, i - look)
        if i > 0: cur = pick(crit, cur, {c: (F[c][lo:i], FC[c][lo:i]) for c in NAMES}, m)
        ch[d] = cur
    return ch
def stay_unless(X, Y):
    ch = {}
    for i, d in enumerate(DAYS):
        lo = max(0, i - Y); best, bn, bs = "four", 0, 0.0
        for c in NAMES[1:]:
            n = sum(F[c][j] > F["four"][j] + 1e-12 for j in range(lo, i)); s = sum(F[c][j] - F["four"][j] for j in range(lo, i))
            if n >= X and (n, s) > (bn, bs): best, bn, bs = c, n, s
        ch[d] = best
    return ch

# ---------- version 2: chosen each time the account is free ----------
def events(d):
    bs = sorted({b for c in NAMES for b in MENU[c][0]}); ev = []
    for b in bs:
        for t in K.book_day(d, b):
            if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None: continue
            tr = float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"]); ev.append((tr, b, t))
    ev.sort(key=lambda x: (x[0], x[1])); return ev
EV = {d: events(d) for d in DAYS}
def partial(c, i, now):
    ts = [t for t in FX[c][DAYS[i]] if float(t["t_out"]) < now]
    return fac(ts), fac(ts, RATE)
def free_walk(chooser, mode):
    """chooser(i, now, cur) -> pool name. mode 'exit': asked once each time the account becomes free (and at the open);
    'signal': asked at every signal that arrives while the account is free."""
    by, log, cur, nsw = {}, {}, "four", 0
    for i, d in enumerate(DAYS):
        cap, taken, free_at, last_book = 100000.0, [], -1.0, None; ev = EV[d]; used = []
        if chooser is not None:
            new = chooser(i, (ev[0][0] - 1.0) if ev else 0.0, cur, True); nsw += new != cur; cur = new
        j = 0
        while j < len(ev):
            trig = ev[j][0]; k = j
            while k < len(ev) and ev[k][0] == trig: k += 1
            same = ev[j:k]; j = k
            if trig < free_at: continue
            if chooser is not None and mode == "signal":
                new = chooser(i, trig, cur, False); nsw += new != cur; cur = new
            names, lead, extra = MENU[cur]
            for _, b, t in sorted((e for e in same if e[1] in names), key=lambda e: names.index(e[1])):
                if trig == free_at and b == last_book: continue
                if cond.delta_block(t.get("weather_trig"), t): continue
                if K.live_rule(d, {"book": b, "tier": 1}, t, taken, trig, lead=lead, extra=extra): continue
                px = float(t["entry"]); lots = int(cap // (px * K.LOT))
                if lots < 1: continue
                pnl = round((float(t["exit"]) - px) * lots * K.LOT, 2); cap = round(cap + pnl, 2)
                taken.append({"src": b, "tier": 1, "key": t.get("key"), "strike": t.get("strike"), "rr": t.get("rr"), "trigger_t": trig, "t_in": t["t_in"], "t_out": t["t_out"],
                              "time_in": t.get("time_in"), "time_out": t.get("time_out"), "spot_in": t.get("spot_in"), "entry": px, "exit": float(t["exit"]), "lots": lots,
                              "qty": lots * K.LOT, "pnl_rs": pnl, "ret_pct": t.get("ret_pct"), "reason": t.get("reason"), "why": t.get("why"), "capital_after": cap, "pool": cur})
                free_at, last_book = float(t["t_out"]), b; used.append(cur)
                if chooser is not None and mode == "exit":
                    new = chooser(i, free_at + 1e-6, cur, False); nsw += new != cur; cur = new
                break
        by[d] = taken; log[d] = used
    return by, log, nsw
def make_chooser(crit, look, m):
    def ch(i, now, cur, opening):
        if look == 0:
            if opening: return "four"
            W = {c: tuple([x] for x in partial(c, i, now)) for c in NAMES}
        else:
            lo = 0 if look is None else max(0, i - look)
            W = {}
            for c in NAMES:
                pf, pc = partial(c, i, now); W[c] = (F[c][lo:i] + [pf], FC[c][lo:i] + [pc])
        return pick(crit, cur, W, m)
    return ch

# validation: my own free-account walk with a fixed pool must equal the engine simulator's account, every candidate, every day
bad = 0
for c in NAMES:
    orig = MENU["four"]; MENU["four"] = MENU[c]
    by, _, _ = free_walk(None, "exit"); MENU["four"] = orig
    for d in DAYS:
        a = [(t["src"], t["t_in"], t["entry"], t["exit"]) for t in by[d]]; b = [(t["src"], t["t_in"], t["entry"], t["exit"]) for t in FX[c][d]]
        bad += a != b
P("validation: my walk vs the engine simulator, day-pools that differ:", bad, "of", len(NAMES) * len(DAYS))

# ---------- run everything ----------
RES, KEEP = [], {}
def brief(sc):
    g = lambda k: {x: sc[k][x] for x in ("end_rs", "trades", "lost", "up_days", "down_days", "worst_day_pct", "deepest_fall_pct")}
    return {k: g(k) for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")} | {"days_better": sc["days_better_than_four"], "days_worse": sc["days_worse_than_four"]}
def add(name, family, by, params=None, switches=None, choices=None):
    sc = K.evaluate(by); r = {"name": name, "family": family, "params": params, "switches": switches, "choices": choices} | brief(sc)
    RES.append(r); KEEP[name] = by; return r
for c in NAMES: add("fixed:" + c, "fixed", FX[c], {"books": MENU[c][0], "lead": MENU[c][1], "extra": MENU[c][2]}, 0)
# hindsight ceiling and floor
best_day = {d: max(NAMES, key=lambda c: (F[c][i], -NAMES.index(c))) for i, d in enumerate(DAYS)}
worst_day = {d: min(NAMES, key=lambda c: (F[c][i], NAMES.index(c))) for i, d in enumerate(DAYS)}
add("HINDSIGHT ceiling (best menu pool of each day)", "hindsight", {d: FX[best_day[d]][d] for d in DAYS}, None, sum(best_day[DAYS[i]] != best_day[DAYS[i-1]] for i in range(1, 36)), best_day)
add("HINDSIGHT floor (worst menu pool of each day)", "hindsight", {d: FX[worst_day[d]][d] for d in DAYS}, None, None, worst_day)
LOOKS = (3, 5, 10, None); MARG = (0.0, 0.10, 0.25, 0.50)
for crit in CRIT:
    for look in LOOKS:
        for m in MARG:
            ch = morning(crit, look, m)
            add(f"morning|{crit}|look {look or 'all'}|margin {int(m*100)}", "morning", {d: FX[ch[d]][d] for d in DAYS}, {"crit": crit, "look": look or "all", "margin": m},
                sum(ch[DAYS[i]] != ch[DAYS[i-1]] for i in range(1, 36)), ch)
for X, Y in ((2, 3), (3, 3), (3, 5), (4, 5), (5, 5), (6, 10), (7, 10), (8, 10)):
    ch = stay_unless(X, Y)
    add(f"stay_four_unless_beaten|{X} of last {Y}", "stay_unless", {d: FX[ch[d]][d] for d in DAYS}, {"X": X, "Y": Y}, sum(ch[DAYS[i]] != ch[DAYS[i-1]] for i in range(1, 36)), ch)
P("morning families done", round(time.time() - T0), "s")
for mode in ("exit", "signal"):
    for crit in CRIT:
        for look in (0,) + LOOKS:
            if look == 0 and crit not in ("money", "money_costs"): continue
            for m in MARG:
                by, log, nsw = free_walk(make_chooser(crit, look, m), mode)
                add(f"free_{mode}|{crit}|look {'today' if look == 0 else (look or 'all')}|margin {int(m*100)}", "free_" + mode, by, {"crit": crit, "look": "today" if look == 0 else (look or "all"), "margin": m}, nsw,
                    {d: "; ".join(f"{c} x{log[d].count(c)}" for c in dict.fromkeys(log[d])) for d in DAYS})
    P("free", mode, "done", round(time.time() - T0), "s")

# ---------- diagnostics: is yesterday's best any guide to today? ----------
import statistics
rk_next = []; same_best = 0
for i in range(1, 36):
    yb = best_day[DAYS[i-1]]; order = sorted(NAMES, key=lambda c: -F[c][i]); rk_next.append(1 + order.index(yb)); same_best += best_day[DAYS[i]] == yb
def spearman(a, b):
    ra = {c: r for r, c in enumerate(sorted(NAMES, key=lambda c: a[c]))}; rb = {c: r for r, c in enumerate(sorted(NAMES, key=lambda c: b[c]))}
    n = len(NAMES); return 1 - 6 * sum((ra[c] - rb[c]) ** 2 for c in NAMES) / (n * (n * n - 1))
sp = [spearman({c: F[c][i-1] for c in NAMES}, {c: F[c][i] for c in NAMES}) for i in range(1, 36)]
sp5 = [spearman({c: math.prod(F[c][max(0, i-5):i]) for c in NAMES}, {c: F[c][i] for c in NAMES}) for i in range(1, 36)]
four_rank = [1 + sorted(NAMES, key=lambda c: -F[c][i]).index("four") for i in range(36)]
DIAG = {"days_each_pool_was_best": {c: sum(v == c for v in best_day.values()) for c in NAMES},
        "yesterdays_best_is_todays_best_days": same_best, "of": 35, "mean_rank_today_of_yesterdays_best_(1..15, 8 = chance)": round(statistics.mean(rk_next), 2),
        "mean_rank_agreement_yesterday_vs_today_(0 = none)": round(statistics.mean(sp), 3), "mean_rank_agreement_last5_vs_today": round(statistics.mean(sp5), 3),
        "four_mean_rank": round(statistics.mean(four_rank), 2), "days_four_is_best_or_tied": sum(F["four"][i] >= max(F[c][i] for c in NAMES) - 1e-12 for i in range(36)),
        "day_pct": {d: {c: round(100 * (F[c][i] - 1), 1) for c in NAMES} for i, d in enumerate(DAYS)}}
P(json.dumps({k: v for k, v in DIAG.items() if k != "day_pct"}, indent=1))

# ---------- settings chosen on the first 18 days, read on the last 18 ----------
four = RES[0]; H = {}
for fam in ("morning", "stay_unless", "free_exit", "free_signal"):
    rs = [r for r in RES if r["family"] == fam]
    b = max(rs, key=lambda r: r["first18"]["end_rs"]); H[fam] = {"chosen_on_first18": b["name"], "first18": b["first18"]["end_rs"], "last18": b["last18"]["end_rs"], "last18_lost": b["last18"]["lost"], "last18_trades": b["last18"]["trades"],
                                                                 "four_first18": four["first18"]["end_rs"], "four_last18": four["last18"]["end_rs"], "live10": b["live10"]["end_rs"], "real_costs": b["real_costs"]["end_rs"],
                                                                 "variants": len(rs), "beat_four_all36": sum(r["all36"]["end_rs"] > four["all36"]["end_rs"] for r in rs),
                                                                 "beat_four_live10": sum(r["live10"]["end_rs"] > four["live10"]["end_rs"] for r in rs), "beat_four_last18": sum(r["last18"]["end_rs"] > four["last18"]["end_rs"] for r in rs),
                                                                 "beat_four_costs": sum(r["real_costs"]["end_rs"] > four["real_costs"]["end_rs"] for r in rs),
                                                                 "beat_four_on_all_four_tests": sum(all(r[k]["end_rs"] > four[k]["end_rs"] for k in ("all36", "live10", "last18", "real_costs", "no_big_days")) for r in rs)}
    P(fam, json.dumps(H[fam]))
def row(r):
    I = K.C.inr
    return (f"{r['name'][:50]:50s} L{r['all36']['lost']:4d}/{r['all36']['trades']:4d} all {I(r['all36']['end_rs']):>18s} | live L{r['live10']['lost']:3d}/{r['live10']['trades']:3d} {I(r['live10']['end_rs']):>12s} | "
            f"last18 {I(r['last18']['end_rs']):>16s} | noBig {I(r['no_big_days']['end_rs']):>15s} | costs {I(r['real_costs']['end_rs']):>15s} | +{r['days_better']} -{r['days_worse']} | sw {r['switches']}")
P("\n-- fixed menu pools and hindsight"); [P(row(r)) for r in RES if r["family"] in ("fixed", "hindsight")]
for fam in ("morning", "stay_unless", "free_exit", "free_signal"):
    rs = sorted((r for r in RES if r["family"] == fam), key=lambda r: -r["all36"]["end_rs"])
    P(f"\n-- {fam}: top 8 of {len(rs)} by all-36 money, then the worst 2"); [P(row(r)) for r in rs[:8] + rs[-2:]]
json.dump({"menu": {c: {"books": MENU[c][0], "lead": MENU[c][1], "extra": MENU[c][2]} for c in NAMES}, "validation_day_pools_differing": bad, "diagnostics": DIAG, "first18_selection": H, "variants": RES},
          open(os.path.join(HERE, "summary.json"), "w"), indent=1, default=str)
import pickle; pickle.dump({"KEEP_names": list(KEEP)}, open(os.path.join(HERE, "names.pkl"), "wb"))
# saved ledgers: best three learning rules by a fair order (beats on most tests, then last18), + the ceiling + the first18-chosen morning rule
learn = [r for r in RES if r["family"] not in ("fixed", "hindsight")]
def tests(r): return sum(r[k]["end_rs"] > four[k]["end_rs"] for k in ("all36", "live10", "last18", "real_costs", "no_big_days"))
top = sorted(learn, key=lambda r: (-tests(r), -r["last18"]["end_rs"]))[:3]
for n, r in enumerate(top, 1):
    K.save(HERE, f"best{n}", KEEP[r["name"]], r["name"], extra={"switches": r["switches"], "choices": r["choices"], "tests_beaten_of_5": tests(r)}); P("saved best%d" % n, row(r), "tests", tests(r))
for fam in ("morning", "free_exit"):
    nm = H[fam]["chosen_on_first18"]; r = next(r for r in RES if r["name"] == nm)
    K.save(HERE, "first18_pick_" + fam, KEEP[nm], nm, extra={"switches": r["switches"], "choices": r["choices"]}); P("saved first18 pick", row(r))
r = RES[len(NAMES)]; K.save(HERE, "hindsight_ceiling", KEEP[r["name"]], r["name"], extra={"choices": r["choices"]})
K.save(HERE, "fixed_lead_c20_9s", FX["lead_c20_9s"], "c20_9s in the Leader's place, fixed")
P("done", round(time.time() - T0), "s")
