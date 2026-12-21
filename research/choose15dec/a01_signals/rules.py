"""a01, 15 Dec 2026: selection rules for the live conductor built from the facts that survived facts.py.
Every rule is scored with the engine's own account simulator (K's, without the deep copy: the simulator does not change
the books' trades when no take-over price is given; checked against K.four_days()) and K.evaluate.
A fact used at a trigger is only what was known then: earlier days' finished trades, and today's trades finished before it.
    APEX_PORT=8981 py -3.13 rules.py"""
import sys, json, os, pickle, time
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
import common as C, system_report as SR
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = pickle.load(open(os.path.join(HERE, "facts.pkl"), "rb"))
FACT = {(r["day"], r["book"], r["tr"]): r for r in ROWS}
DI = {d: i for i, d in enumerate(K.DAYS)}
# per book, per day: (wins, trades, sum of ret %) -- becomes "history" only for LATER days
PER = {}
for r in ROWS:
    x = PER.setdefault(r["book"], {}).setdefault(r["day"], [0, 0, 0.0]); x[0] += r["win"]; x[1] += 1; x[2] += r["ret"]


def hist(book, day, window=None):
    """wins, trades, sum ret over the taped days strictly before `day` (the last `window` of them)."""
    i = DI[day]; ds = K.DAYS[max(0, i - window) if window else 0:i]
    w = n = 0; s = 0.0
    for d in ds:
        x = PER.get(book, {}).get(d)
        if x: w += x[0]; n += x[1]; s += x[2]
    return w, n, s


def measure(book, day, kind, minn):
    w, n, s = hist(book, day, {"wr_all": None, "wr10": 10, "wr5": 5, "ar_all": None, "ar10": 10}[kind])
    if n < minn: return None
    if n == 0: return 0.0
    return (w / n) if kind.startswith("wr") else (s / n)


def account(day, names, admit):
    D = C.load()[day]["books"]; names = [n for n in names if n in D]
    bk = {n: {"trades": D[n]} for n in names}
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]


def fact_of(day, m, t, trig):
    return FACT.get((day, m["book"], float(t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"])))


# ---------- rule builders: each returns {day: trades} ----------
def plus(kind, thr, minn, topk=None, gate=None, base=K.FOUR):
    """today's four + every other book whose earlier-days measure is >= thr (best `topk` of them), as extra books after
    the four; gate(fact row) -> True lets an extra book's trade in (an intraday fact, known at its trigger)."""
    by = {}
    for d in K.DAYS:
        el = [(measure(b, d, kind, minn), b) for b in K.BOOKS if b not in base]
        el = sorted([(v, b) for v, b in el if v is not None and v >= thr], key=lambda x: (-x[0], x[1]))
        if topk: el = el[:topk]
        ex = [b for _, b in el]

        def admit(trig, m, t, closed, books, d=d):
            b = m["book"]
            if b in K.FOUR:
                return K.live_rule(d, m, t, closed, trig)
            if gate is not None:
                f = fact_of(d, m, t, trig)
                if f is None or not gate(f): return "fact not in the good bucket"
            return K.live_rule(d, m, t, closed, trig, extra=(b,))
        by[d] = account(d, list(base) + ex, admit)
    return by


def minus(kind, thr, minn):
    """today's four, a member left out for the day when its earlier-days measure is below thr."""
    by = {}
    for d in K.DAYS:
        keep = [b for b in K.FOUR if not ((measure(b, d, kind, minn) or 9) < thr)]
        by[d] = account(d, keep, lambda trig, m, t, closed, books, d=d: K.live_rule(d, m, t, closed, trig)) if keep else []
    return by


def skip(bad):
    """today's four, one trade refused when the member's intraday fact (known at the trigger) is in the bad bucket."""
    by = {}
    for d in K.DAYS:
        def admit(trig, m, t, closed, books, d=d):
            f = fact_of(d, m, t, trig)
            if f is not None and bad(f): return "fact in the bad bucket"
            return K.live_rule(d, m, t, closed, trig)
        by[d] = account(d, K.FOUR, admit)
    return by


def reorder(kind, minn):
    """today's four, priority order = earlier-days measure, best first (ties and unknown keep today's order)."""
    by = {}
    for d in K.DAYS:
        o = sorted(K.FOUR, key=lambda b: (-(measure(b, d, kind, minn) or 0), K.FOUR.index(b)))
        by[d] = account(d, o, lambda trig, m, t, closed, books, d=d: K.live_rule(d, m, t, closed, trig))
    return by


def pool_only(kind, k, minn):
    """no fixed four: the k books with the best earlier-days measure are the day's conductor (the four until any book has a history)."""
    by = {}
    for d in K.DAYS:
        el = sorted([(v, b) for b in K.BOOKS for v in [measure(b, d, kind, minn)] if v is not None], key=lambda x: (-x[0], x[1]))[:k]
        names = [b for _, b in el] or list(K.FOUR)
        lead = names[0]
        def admit(trig, m, t, closed, books, d=d, names=names):
            b = m["book"]
            if b in K.FOUR: return K.live_rule(d, m, t, closed, trig)
            return K.live_rule(d, m, t, closed, trig, extra=(b,))
        by[d] = account(d, names, admit)
    return by


def main():
    t0 = time.time()
    chk = {d: account(d, K.FOUR, lambda trig, m, t, closed, books, d=d: K.live_rule(d, m, t, closed, trig)) for d in K.DAYS}
    f = K.four_days()
    same = all([(x["src"], x["t_in"], x["exit"]) for x in chk[d]] == [(x["src"], x["t_in"], x["exit"]) for x in f[d]] for d in K.DAYS)
    sc4 = K.evaluate(f); print("my account == kit account for the four:", same); print(K.line("TODAY'S FOUR", sc4), flush=True)
    assert same and sc4["all36"]["end_rs"] == 339132844 and sc4["live10"]["end_rs"] == 283326
    V = {}                                           # name -> (family, how, builder)
    for kind in ("wr_all", "wr10", "wr5"):
        for thr in (0.50, 0.52, 0.54, 0.56, 0.58, 0.60, 0.65):
            for minn in (10, 30):
                for topk in (1, 3, None):
                    V[f"plus_{kind}_{thr}_n{minn}_top{topk or 'all'}"] = ("plus_" + kind, f"four + books with {kind}>={thr} over earlier days (min {minn} trades), best {topk or 'all'}", lambda a=(kind, thr, minn, topk): plus(*a))
    for kind in ("ar_all", "ar10"):
        for thr in (0.5, 1.0, 2.0, 3.0, 5.0):
            for topk in (1, 3, None):
                V[f"plus_{kind}_{thr}_n10_top{topk or 'all'}"] = ("plus_" + kind, f"four + books with average return per trade {kind}>={thr}% over earlier days, best {topk or 'all'}", lambda a=(kind, thr, 10, topk): plus(*a))
    gates = {"first_trade_today": lambda r: r["n_fin"] == 0, "market_losing_today": lambda r: r["all_wr_today"] is None or r["all_wr_today"] < 0.4243,
             "few_other_side": lambda r: r["opp"] < 2, "last_not_won": lambda r: r["last"] is not True}
    for g, fn in gates.items():
        for thr in (0.50, 0.54, 0.58):
            for topk in (3, None):
                V[f"plusgate_{g}_wr_all_{thr}_top{topk or 'all'}"] = ("plusgate_" + g, f"four + books with wr_all>={thr}, an extra book's trade taken only when: {g}", lambda a=(thr, topk, fn): plus("wr_all", a[0], 10, a[1], gate=a[2]))
        V[f"plusgate_{g}_anybook"] = ("plusgate_" + g, f"four + ANY of the 120 books, an extra book's trade taken only when: {g}", lambda fn=fn: plus("wr_all", -1.0, 0, None, gate=fn))
    for kind in ("wr_all", "wr10"):
        for thr in (0.40, 0.43, 0.45, 0.47, 0.50, 0.53):
            V[f"minus_{kind}_{thr}"] = ("minus_" + kind, f"four, a member dropped for the day when its {kind}<{thr} over earlier days (min 10 trades)", lambda a=(kind, thr, 10): minus(*a))
    bads = {"last_lost": lambda r: r["last"] is False, "last_won": lambda r: r["last"] is True, "two_losses_running": lambda r: r["streak"] <= -2,
            "book_down_13.6pct_today": lambda r: r["pnl_today"] is not None and r["pnl_today"] < -13.57,
            "book_up_33.9pct_today": lambda r: r["pnl_today"] is not None and r["pnl_today"] >= 33.92,
            "7_or_more_books_other_side": lambda r: r["opp"] >= 7, "4_or_more_books_other_side": lambda r: r["opp"] >= 4, "2_or_more_books_other_side": lambda r: r["opp"] >= 2,
            "market_winning_today_0.4762": lambda r: r["all_wr_today"] is not None and r["all_wr_today"] >= 0.4762,
            "market_not_losing_today_0.4243": lambda r: r["all_wr_today"] is not None and r["all_wr_today"] >= 0.4243,
            "book_in_days_top5": lambda r: r["top5"] is True, "book_in_bottom_fifth_today": lambda r: r["rank_share"] is not None and r["rank_share"] >= 0.7978}
    for g, fn in bads.items():
        V[f"skip_{g}"] = ("skip", f"four, a member's trade refused when: {g}", lambda fn=fn: skip(fn))
    for kind in ("wr_all", "wr10", "ar_all"):
        V[f"reorder_{kind}"] = ("reorder", f"four, priority by {kind} over earlier days", lambda a=(kind, 10): reorder(*a))
        for k in (1, 2, 4, 6):
            V[f"poolonly_{kind}_top{k}"] = ("poolonly_" + kind, f"no fixed four: the {k} best books by {kind} over earlier days", lambda a=(kind, k, 30): pool_only(*a))
    keys = ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10", "days_better_than_four", "days_worse_than_four")
    summ = {"TODAYS_FOUR": {"family": "baseline", "how": "today's four under the live rules", **{k: sc4[k] for k in keys}}}
    BY = {}
    for i, (name, (fam, how, fn)) in enumerate(V.items()):
        by = fn(); sc = K.evaluate(by); BY[name] = by
        summ[name] = {"family": fam, "how": how, **{k: sc[k] for k in keys}}
        print(f"{i+1:3d}/{len(V)} {time.time()-t0:5.0f}s  H1 {sc['first18']['end_rs']:>13,d} | " + K.line(name, sc), flush=True)
    # choice on the FIRST 18 DAYS ONLY: per family, the setting with the most money at the end of the first 18 days
    fams = {}
    for n, s in summ.items():
        if n != "TODAYS_FOUR": fams.setdefault(s["family"], []).append(n)
    chosen = {fam: max(ns, key=lambda n: summ[n]["first18"]["end_rs"]) for fam, ns in fams.items()}
    for fam, n in chosen.items(): summ[n]["chosen_on_first18_for_family"] = fam
    json.dump({"note": __doc__, "variants_tried": len(V), "chosen_on_first18": chosen, "variants": summ}, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
    pickle.dump({n: BY[n] for n in set(chosen.values())}, open(os.path.join(HERE, "chosen_by_day.pkl"), "wb"))
    print("\n=== chosen on the first 18 days only (per family), shown on last 18 and live ===")
    f4 = summ["TODAYS_FOUR"]
    def row(n, s):
        return (f"{n[:46]:46s} H1 {s['first18']['end_rs']:>13,d} ({s['first18']['lost']}/{s['first18']['trades']}) | H2 {s['last18']['end_rs']:>12,d} ({s['last18']['lost']}/{s['last18']['trades']}) | live {s['live10']['end_rs']:>9,d} ({s['live10']['lost']}/{s['live10']['trades']}) | "
                f"all36 {s['all36']['end_rs']:>14,d} ({s['all36']['lost']}/{s['all36']['trades']}) | nobig {s['no_big_days']['end_rs']:>11,d} | costs {s['real_costs']['end_rs']:>12,d} | costs live {s['real_costs_live10']['end_rs']:>8,d} | +{s['days_better_than_four']} -{s['days_worse_than_four']}")
    print(row("TODAY'S FOUR", f4))
    for fam, n in sorted(chosen.items()): print(row(n, summ[n]))
    # the three best of the chosen by last-18 money (out of sample for the setting) are saved in full
    best = sorted(set(chosen.values()), key=lambda n: -summ[n]["last18"]["end_rs"])[:3]
    for n in best:
        K.save(HERE, "best_" + n, BY[n], summ[n]["how"] + " | setting chosen on the first 18 days only")
    print("saved:", best)
    print("\n=== hindsight view (NOT a recommendation): variants beating the four on last18 AND live10 AND all36 ===")
    for n, s in summ.items():
        if n != "TODAYS_FOUR" and s["last18"]["end_rs"] > f4["last18"]["end_rs"] and s["live10"]["end_rs"] > f4["live10"]["end_rs"] and s["all36"]["end_rs"] > f4["all36"]["end_rs"]:
            print(row(n, s))
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
