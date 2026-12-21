"""a08, 15 Dec 2026: "who gets the money" - the same books, a different way of handing the account to a signal.
One-position walker of my own (proved first against K.four_days(), trade for trade), then:
  0 count of signals lost because the account was busy (today's four, and the four + c20_9s, fade3x, p02_clock, t28_ts)
  1 priority orders (24 fixed, re-ranked each morning by the previous 3/5/10 days, re-ranked in the day by paper profit so far)
  2 WAIT 10/30/60/120 s   3 SWITCH to an opposite higher-priority signal   4 no re-entry for 0/30/60/300 s after an exit
PRICING: the trade table has entries and exits only, no price path, no bid/ask. A late entry (WAIT) or an early sale
(SWITCH) is priced ONLY from another recorded fill of the SAME contract by any of the 120 books close to that second
("strict": the same kind of fill, buy for buy / sell for sell, within 2 s; "loose": any fill within 5 s). Where there
is none the trade is NOT priced: it is counted, and shown from its own entry as an optimistic figure only.
    APEX_PORT=8988 py -3.13 run.py"""
import sys, os, json, itertools, bisect, time
from datetime import datetime
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
from apex import config
cond = K.cond
HERE = os.path.dirname(os.path.abspath(__file__))
FOUR = list(K.FOUR); EXTRA = ["c20_9s", "fade3x", "p02_clock", "t28_ts"]
LOT = int(config.LOT_SIZE); T0 = time.time()
NICE = {"ts_c20_9y": "Leader", "spot_orb45": "Opening range", "apex_edge": "Pullback", "noise_brk": "Breakout"}

# ---------------------------------------------------------------- recorded fills of every contract (for pricing)
FILLS = {}
def fills(day):
    if day not in FILLS:
        g = {}
        for t in K.trades(day):
            g.setdefault(t["key"], []).append((float(t["t_in"]), float(t["entry"]), "B"))
            g.setdefault(t["key"], []).append((float(t["t_out"]), float(t["exit"]), "S"))
        for k in g:
            g[k].sort()
        FILLS[day] = g
    return FILLS[day]

def price(day, key, when, kind):
    """(price, 'strict'|'loose') or (None, None)"""
    rows = fills(day).get(key) or []
    i = bisect.bisect_left(rows, (when - 5.0,)); best_s = best_l = None
    while i < len(rows) and rows[i][0] <= when + 5.0:
        tt, px, kd = rows[i]; gap = abs(tt - when)
        if kd == kind and gap <= 2.0 and (best_s is None or gap < best_s[0]):
            best_s = (gap, px)
        if best_l is None or gap < best_l[0]:
            best_l = (gap, px)
        i += 1
    if best_s:
        return best_s[1], "strict"
    if best_l:
        return best_l[1], "loose"
    return None, None

def hhmmss(ts):
    return datetime.fromtimestamp(ts, config.IST).strftime("%H:%M:%S")

# ---------------------------------------------------------------- the walker
def walk(day, names, extra=(), prio=None, wait=0, wait_mode="own", switch=None, cool=0, log=None):
    """names: books in fixed priority order. prio(day, now) -> list of names in priority order at that moment (None = fixed).
    wait: seconds a signal met while busy is remembered; wait_mode 'own' (its own entry price: optimistic, NOT achievable)
    or 'priced' (only when a recorded fill prices the late entry). switch: None | 'higher' | 'any' (priced sales only).
    cool: seconds after an exit with no new entry. log: list for events."""
    D = K.C.load()[day]["books"]; names = [n for n in names if n in D]
    ev = []
    for n in names:
        for t in D[n]:
            if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                continue
            ev.append((float(t["trigger_t"]) if t.get("trigger_t") is not None else float(t["t_in"]), n, t))
    fixed = {n: i for i, n in enumerate(names)}
    def order_at(now):
        return fixed if prio is None else {n: i for i, n in enumerate(prio(day, now))}
    ev.sort(key=lambda e: (e[0], fixed[e[1]]))
    if prio is not None:                       # a same-second tie is settled by the priority of that moment
        out, i = [], 0
        while i < len(ev):
            j = i
            while j < len(ev) and ev[j][0] == ev[i][0]:
                j += 1
            o = order_at(ev[i][0]) if j - i > 1 else fixed
            out += sorted(ev[i:j], key=lambda e: o.get(e[1], 99)); i = j
        ev = out
    cap = float(config.START_CAPITAL); taken = []; held = None; closed_at = None; queue = []; free_from = None
    L = log if log is not None else []

    def refusal(trig, n, t, closed):
        msg = cond.delta_block(t.get("weather_trig"), t)
        return msg or K.live_rule(day, {"book": n, "tier": 1}, t, closed, trig, extra=extra)

    def take(trig, n, t, px=None, t_in=None, note=None):
        nonlocal cap, held
        e = float(t["entry"]) if px is None else float(px)
        lots = int(cap // (e * LOT))
        if lots < 1:
            L.append({"day": day, "ev": "unaffordable", "book": n, "t": trig}); return False
        qty = lots * LOT; pnl = round((float(t["exit"]) - e) * qty, 2); cap = round(cap + pnl, 2)
        ti = float(t["t_in"]) if t_in is None else float(t_in)
        held = {"trig": trig, "out": float(t["t_out"]), "book": n, "t": t}
        taken.append({"src": n, "rule": None, "standing": None, "tier": 1, "key": t.get("key"), "strike": t.get("strike"), "rr": t.get("rr"),
                      "trigger_t": trig, "t_in": ti, "t_out": t["t_out"], "time_in": t.get("time_in") if t_in is None else hhmmss(ti),
                      "time_out": t.get("time_out"), "spot_in": t.get("spot_in"), "entry": e, "exit": float(t["exit"]), "lots": lots, "qty": qty,
                      "pnl_rs": pnl, "ret_pct": t.get("ret_pct") if px is None else round(100.0 * (float(t["exit"]) / e - 1.0), 3),
                      "reason": t.get("reason"), "why": t.get("why"), "capital_after": cap, "note": note})
        return True

    def release():
        """the held trade has ended: the account is free from its exit second; a remembered signal may take it"""
        nonlocal held, closed_at, queue, free_from
        F = held["out"]; closed_at = (F, held["book"]); held = None; free_from = F
        if wait and queue:
            o = order_at(F)
            for trig, n, t in sorted(queue, key=lambda q: (o.get(q[1], 99), -q[0])):
                if F - trig > wait or float(t["t_out"]) <= F + 1.0:
                    continue
                if refusal(F, n, t, taken):
                    continue
                late = F > float(t["t_in"])
                px, q = (None, "own") if not late else price(day, t["key"], F, "B")
                if late and wait_mode == "priced" and px is None:
                    L.append({"day": day, "ev": "wait_unpriced", "book": n, "t": trig, "F": F, "ret": float(t["ret_pct"])}); continue
                use = px if (late and wait_mode == "priced") else None
                if take(F, n, t, px=use, t_in=max(F, float(t["t_in"])) if late else None, note=f"waited {F - trig:.0f}s"):
                    L.append({"day": day, "ev": "wait_taken", "book": n, "t": trig, "F": F, "waited": round(F - trig, 1), "ret_own": float(t["ret_pct"]),
                              "priced": q if late else "own entry (not yet filled)", "px": px, "own_entry": float(t["entry"]),
                              "ret_late": None if px is None else round(100.0 * (float(t["exit"]) / px - 1.0), 3)})
                    break
        queue = []

    for trig, n, t in ev:
        while held is not None and not (trig <= held["trig"]) and not (trig < held["out"] or (trig == held["out"] and n == held["book"])):
            release()                          # (a remembered signal taken here may itself have ended before this one: loop)
        if held is None and closed_at == (trig, n):
            L.append({"day": day, "ev": "occupied", "book": n, "t": trig, "ret": float(t["ret_pct"]), "by": n, "same_second_refire": True}); continue
        if held is not None:
            what = "lost_priority" if trig <= held["trig"] else "occupied"
            h = taken[-1]
            ok = refusal(trig, n, t, taken[:-1]) is None
            if what == "occupied" and switch and ok and t.get("rr") != h.get("rr") and trig > float(h["t_in"]) and n != held["book"]:
                o = order_at(trig)
                if switch == "any" or o.get(n, 99) < o.get(held["book"], 99):
                    px, q = price(day, h["key"], trig, "S")
                    rec = {"day": day, "ev": "switch_seen", "book": n, "t": trig, "from": held["book"], "priced": q, "new_ret": float(t["ret_pct"]),
                           "held_final_ret": float(h["ret_pct"]), "held_ret_at_switch": None if px is None else round(100.0 * (px / h["entry"] - 1.0), 3)}
                    L.append(rec)
                    if px is not None:
                        cap = round(cap - h["pnl_rs"], 2); pnl = round((px - h["entry"]) * h["qty"], 2); cap = round(cap + pnl, 2)
                        h.update(exit=float(px), pnl_rs=pnl, ret_pct=rec["held_ret_at_switch"], t_out=trig, time_out=hhmmss(trig),
                                 reason=f"SWITCH to {n}", capital_after=cap)
                        held = None; queue = []; closed_at = None; free_from = None
                        take(trig, n, t, note=f"switch from {h['src']}")
                        continue
            L.append({"day": day, "ev": what, "book": n, "t": trig, "ret": float(t["ret_pct"]), "by": held["book"], "admissible": ok,
                      "to_free": round(held["out"] - trig, 1), "rr": t.get("rr"), "held_rr": h.get("rr")})
            if what == "occupied":
                queue.append((trig, n, t))
            continue
        if cool and free_from is not None and trig < free_from + cool:
            L.append({"day": day, "ev": "cooldown", "book": n, "t": trig, "ret": float(t["ret_pct"]), "admissible": refusal(trig, n, t, taken) is None})
            continue
        msg = refusal(trig, n, t, taken)
        if msg:
            L.append({"day": day, "ev": "rule_block", "book": n, "t": trig, "ret": float(t["ret_pct"])}); continue
        take(trig, n, t)
    while held is not None:
        release()
    return taken

def run(names=FOUR, **kw):
    log = []
    return {d: walk(d, names, log=log, **kw) for d in K.DAYS}, log

# ---------------------------------------------------------------- proof
base, base_log = run()
f = K.four_days(); bad = 0
SIG = ("src", "trigger_t", "t_in", "t_out", "entry", "exit", "lots", "pnl_rs", "rr", "key")
for d in K.DAYS:
    a, b = base[d], f[d]
    if len(a) != len(b) or any(any(x[k] != y[k] for k in SIG) for x, y in zip(a, b)):
        bad += 1; print("MISMATCH", d, len(a), len(b))
sc0 = K.evaluate(base)
print(f"PROOF: days that differ from K.four_days(): {bad} of {len(K.DAYS)}; my walker all36 {sc0['all36']['end_rs']} trades {sc0['all36']['trades']} lost {sc0['all36']['lost']}; live {sc0['live10']['end_rs']}")
assert bad == 0 and sc0["all36"]["end_rs"] == 339132844 and sc0["live10"]["end_rs"] == 283326
# the wider pool against the engine's own simulator as well
wide = FOUR + EXTRA
wb, wide_log = run(wide, extra=tuple(EXTRA))
bad8 = 0
for d in K.DAYS:
    b = K.account(d, wide, admit=lambda trig, m, t, closed, books, d=d: K.live_rule(d, m, t, closed, trig, extra=tuple(EXTRA)))
    a = wb[d]
    if len(a) != len(b) or any(any(x[k] != y[k] for k in SIG) for x, y in zip(a, b)):
        bad8 += 1
print("PROOF wider pool vs engine simulator: days that differ:", bad8)

SUMMARY = {}; BYDAY = {}
def rec(name, by, how, extra=None):
    sc = K.evaluate(by); BYDAY[name] = (by, how, extra)
    SUMMARY[name] = {"how": how, **{k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")},
                     "days_better_than_four": sc["days_better_than_four"], "days_worse_than_four": sc["days_worse_than_four"], "extra": extra}
    print(K.line(name, sc), "| first18", K.C.inr(sc["first18"]["end_rs"]), flush=True)
    return sc
rec("today_four", base, "today's four, first signal wins, fixed order (my walker = the kit's baseline)")
rec("wide8_today_behaviour", wb, "the four + c20_9s, fade3x, p02_clock, t28_ts as extra books, today's behaviour")

# ---------------------------------------------------------------- 0 lost signals
def lost_table(log, books, tag):
    rows = [e for e in log if e["ev"] in ("occupied", "lost_priority")]
    out = {}
    for scope, dl in (("all36", K.DAYS), ("live10", K.LIVE), ("first18", K.H1), ("last18", K.H2)):
        r = [e for e in rows if e["day"] in dl]
        def st(x):
            return {"signals": len(x), "lost_money": sum(e["ret"] <= 0 for e in x), "made_money": sum(e["ret"] > 0 for e in x),
                    "sum_ret_pct": round(sum(e["ret"] for e in x), 1), "avg_ret_pct": round(sum(e["ret"] for e in x) / len(x), 2) if x else None}
        out[scope] = {"all": st(r), "rules_would_admit": st([e for e in r if e.get("admissible")]),
                      "same_second_tie": st([e for e in r if e["ev"] == "lost_priority"]),
                      "by_book": {b: st([e for e in r if e["book"] == b]) for b in books},
                      "by_book_admit": {b: st([e for e in r if e["book"] == b and e.get("admissible")]) for b in books},
                      "within_s_of_free": {str(x): st([e for e in r if e.get("to_free") is not None and e["to_free"] <= x and e["ev"] == "occupied"]) for x in (10, 30, 60, 120)},
                      "opposite_side_to_held": st([e for e in r if e.get("rr") and e.get("held_rr") and e["rr"] != e["held_rr"]]),
                      "opposite_side_admit": st([e for e in r if e.get("rr") and e.get("held_rr") and e["rr"] != e["held_rr"] and e.get("admissible")])}
    print(f"\nLOST SIGNALS ({tag})")
    for scope in out:
        a = out[scope]; print(f" {scope}: all {a['all']} | rules would admit {a['rules_would_admit']} | same-second ties {a['same_second_tie']['signals']}")
        for b in books:
            print(f"    {b:12s} {a['by_book'][b]}   admit: {a['by_book_admit'][b]}")
        print("    within s of becoming free:", {k: (v["signals"], v["lost_money"], v["sum_ret_pct"]) for k, v in a["within_s_of_free"].items()},
              "| opposite side:", a["opposite_side_to_held"], "admit:", a["opposite_side_admit"])
    return out
LOST = {"four": lost_table(base_log, FOUR, "today's four"), "wide8": lost_table(wide_log, wide, "the four + 4 extra books, 8-book account")}
# extra books' signals against TODAY's account (the four): busy or free at that second
busy = {d: [(float(t["trigger_t"]), float(t["t_out"])) for t in base[d]] for d in K.DAYS}
xa = {}
for b in EXTRA:
    r = {"signals": 0, "while_four_busy": 0, "busy_lost_money": 0, "busy_sum_ret": 0.0, "while_four_free": 0, "free_lost_money": 0, "free_sum_ret": 0.0}
    for d in K.DAYS:
        for t in K.book_day(d, b):
            tr = float(t.get("trigger_t") or t["t_in"]); isb = any(a <= tr < o for a, o in busy[d]); r["signals"] += 1
            k = "busy" if isb else "free"; r["while_four_busy" if isb else "while_four_free"] += 1
            r[k + "_lost_money"] += float(t["ret_pct"]) <= 0; r[k + "_sum_ret"] = round(r[k + "_sum_ret"] + float(t["ret_pct"]), 1)
    xa[b] = r; print("extra book vs today's account:", b, r)
LOST["extra_books_vs_todays_account"] = xa

# ---------------------------------------------------------------- 1 priority orders
print("\n1 PRIORITY ORDERS"); fam = {}
for p in itertools.permutations(FOUR):
    nm = "order_" + "-".join(NICE[x][:4] for x in p); by, _ = run(list(p)); rec(nm, by, "fixed priority order " + " > ".join(NICE[x] for x in p)); fam.setdefault("order", []).append(nm)
ALONE = {d: {b: 1.0 for b in FOUR} for d in K.DAYS}
for d in K.DAYS:
    for b in FOUR:
        for t in K.book_day(d, b):
            ALONE[d][b] *= 1.0 + float(t["ret_pct"]) / 100.0
def morning(n):
    cache = {}
    def pr(day, now):
        if day not in cache:
            i = K.DAYS.index(day); prev = K.DAYS[max(0, i - n):i]; g = {b: 1.0 for b in FOUR}
            for d in prev:
                for b in FOUR:
                    g[b] *= ALONE[d][b]
            cache[day] = sorted(FOUR, key=lambda b: (-g[b], FOUR.index(b)))
        return cache[day]
    return pr
def walk_morning(n):
    pr = morning(n); log = []
    return {d: walk(d, pr(d, 0), log=log) for d in K.DAYS}, log     # the day's order is fixed at the open: it is also the list order
for n in (1, 2, 3, 5, 10):
    by, _ = walk_morning(n); nm = f"morning_rank_prev{n}"; rec(nm, by, f"priority re-ranked each morning by each book's own paper result over the previous {n} taped days"); fam.setdefault("morning", []).append(nm)
def intraday(day, now):
    st = {b: p for p, b, _ in K.board(day).standings(now)}
    return sorted(FOUR, key=lambda b: (-st.get(b, 0.0), FOUR.index(b)))
by, _ = run(prio=intraday); rec("intraday_rank_paper_profit", by, "priority re-ranked at every signal by each book's own paper profit so far that day (finished trades only)"); fam["intraday"] = ["intraday_rank_paper_profit"]

# ---------------------------------------------------------------- 2 WAIT
print("\n2 WAIT"); WAITX = {}
for x in (10, 30, 60, 120, 300):
    for mode in ("own", "priced"):
        by, lg = run(wait=x, wait_mode=mode); tk = [e for e in lg if e["ev"] == "wait_taken"]; un = [e for e in lg if e["ev"] == "wait_unpriced"]
        late = [e for e in tk if e["priced"] != "own entry (not yet filled)"]
        ex = {"waiting_signals_taken": len(tk), "of_them_lost_money_from_own_entry": sum(e["ret_own"] <= 0 for e in tk), "sum_ret_own_entry_pct": round(sum(e["ret_own"] for e in tk), 1),
              "priced_strict": sum(e["priced"] == "strict" for e in tk), "priced_loose": sum(e["priced"] == "loose" for e in tk),
              "not_priced": sum(e["priced"] is None for e in tk) + len(un), "entered_before_own_fill": len(tk) - len(late),
              "priced_ones_sum_ret_own_pct": round(sum(e["ret_own"] for e in late if e["ret_late"] is not None), 1),
              "priced_ones_sum_ret_late_pct": round(sum(e["ret_late"] for e in late if e["ret_late"] is not None), 1),
              "priced_ones_lost_money_late": sum(e["ret_late"] <= 0 for e in late if e["ret_late"] is not None),
              "live10_taken": sum(e["day"] in K.LIVE for e in tk), "events": tk + un}
        nm = f"wait{x}s_" + ("OPTIMISTIC_own_entry_price" if mode == "own" else "priced_only")
        rec(nm, by, f"a signal met while busy is remembered and taken when the account is free, if no more than {x} s have passed; " +
            ("entry at the signal's OWN recorded entry price: NOT achievable, optimistic figure only" if mode == "own" else
             "taken ONLY when another recorded fill of the same contract prices the late entry (within 5 s); unpriced ones are skipped"), ex)
        fam.setdefault("wait_" + mode, []).append(nm)
        print("      ", {k: v for k, v in ex.items() if k != "events"})

# ---------------------------------------------------------------- 3 SWITCH
print("\n3 SWITCH")
def sw_extra(lg):
    s = [e for e in lg if e["ev"] == "switch_seen"]; p = [e for e in s if e["priced"]]
    return {"switch_signals": len(s), "new_trade_lost_money": sum(e["new_ret"] <= 0 for e in s), "new_trades_sum_ret_pct": round(sum(e["new_ret"] for e in s), 1),
            "held_trade_would_have_lost": sum(e["held_final_ret"] <= 0 for e in s), "held_trades_final_sum_ret_pct": round(sum(e["held_final_ret"] for e in s), 1),
            "sale_priced_strict": sum(e["priced"] == "strict" for e in s), "sale_priced_loose": sum(e["priced"] == "loose" for e in s), "sale_not_priced": len(s) - len(p),
            "priced_held_sum_ret_at_switch_pct": round(sum(e["held_ret_at_switch"] for e in p), 1), "priced_held_sum_final_ret_pct": round(sum(e["held_final_ret"] for e in p), 1),
            "live10": sum(e["day"] in K.LIVE for e in s), "events": s}
for kind in ("higher", "any"):
    orders = list(itertools.permutations(FOUR)) if kind == "higher" else [tuple(FOUR)]
    for p in orders:
        by, lg = run(list(p), switch=kind); ex = sw_extra(lg)
        nm = f"switch_{kind}_" + "-".join(NICE[x][:4] for x in p)
        rec(nm, by, f"order {' > '.join(NICE[x] for x in p)}; when {'a higher-priority' if kind == 'higher' else 'any other'} book signals the opposite side while a trade is held, "
            "the held trade is sold and the new one taken, ONLY where another recorded fill of the held contract prices the sale (within 5 s); unpriced switches are not made", ex)
        fam.setdefault("switch_" + kind, []).append(nm)
        if p == tuple(FOUR):
            print("      ", {k: v for k, v in ex.items() if k != "events"})

# ---------------------------------------------------------------- 4 no immediate re-entry
print("\n4 NO IMMEDIATE RE-ENTRY")
for x in (0, 10, 30, 60, 120, 300, 600, 900):
    by, lg = run(cool=x); c = [e for e in lg if e["ev"] == "cooldown"]
    bt = {(d, t["src"], t["trigger_t"]): t for d in K.DAYS for t in base[d]}; nt = {(d, t["src"], t["trigger_t"]) for d in K.DAYS for t in by[d]}
    gone = [t for k, t in bt.items() if k not in nt]; new = [t for d in K.DAYS for t in by[d] if (d, t["src"], t["trigger_t"]) not in bt]
    ex = {"signals_refused_in_the_pause": len(c), "base_trades_removed": len(gone), "removed_losers": sum(float(t["ret_pct"]) <= 0 for t in gone),
          "removed_winners": sum(float(t["ret_pct"]) > 0 for t in gone), "removed_sum_ret_pct": round(sum(float(t["ret_pct"]) for t in gone), 1),
          "new_trades_let_in": len(new), "new_losers": sum(float(t["ret_pct"]) <= 0 for t in new), "new_sum_ret_pct": round(sum(float(t["ret_pct"]) for t in new), 1)}
    nm = f"pause{x}s_after_exit"; rec(nm, by, f"after every exit the account takes no new trade for {x} seconds (signals in the pause are lost)", ex); fam.setdefault("pause", []).append(nm)
    print("      ", ex)

# ---------------------------------------------------------------- choose on the first 18 days, save
print("\nCHOSEN ON THE FIRST 18 DAYS (best first-18 money in each family) -> last 18, live 10")
CH = {}
for k, names in fam.items():
    best = max(names, key=lambda n: SUMMARY[n]["first18"]["end_rs"]); s = SUMMARY[best]; b0 = SUMMARY["today_four"]
    CH[k] = {"chosen": best, "first18": s["first18"]["end_rs"], "last18": s["last18"], "live10": s["live10"], "all36": s["all36"], "real_costs": s["real_costs"],
             "four_first18": b0["first18"]["end_rs"], "four_last18": b0["last18"]["end_rs"], "four_live10": b0["live10"]["end_rs"]}
    print(f" {k:14s} {best:48s} first18 {K.C.inr(s['first18']['end_rs']):>18s} (four {K.C.inr(b0['first18']['end_rs'])}) | last18 {K.C.inr(s['last18']['end_rs']):>16s} L{s['last18']['lost']}/{s['last18']['trades']} (four {K.C.inr(b0['last18']['end_rs'])}) | live {K.C.inr(s['live10']['end_rs'])} L{s['live10']['lost']}/{s['live10']['trades']}")
json.dump({"proof": {"days_differ_four": bad, "days_differ_wide8": bad8}, "lost_signals": LOST, "chosen_on_first18": CH,
           "variants": {k: {kk: (vv if kk != "extra" or vv is None else {a: b for a, b in vv.items() if a != "events"}) for kk, vv in v.items()} for k, v in SUMMARY.items()}},
          open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1, default=str)
json.dump({k: v[2]["events"] for k, v in BYDAY.items() if v[2] and "events" in v[2]}, open(os.path.join(HERE, "events.json"), "w", encoding="utf-8"), indent=1, default=str)
save = set(sys.argv[1:]) | {CH[k]["chosen"] for k in CH}
for nm in save:
    if nm in BYDAY:
        by, how, ex = BYDAY[nm]; K.save(HERE, nm, by, how, ex)
print("saved", sorted(save), f"{time.time() - T0:.0f}s")
