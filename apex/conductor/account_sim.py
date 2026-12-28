"""
The Conductor's account, computed OFFLINE from a run's saved trades (docs/28 §7; apex/engine/conductor.py is the
live path). Because the Conductor only mirrors its pool books — their trigger, their fill, their exit — its day is a
function of the pool books' recorded trades: walk every pool book's trades by trigger time (same tick: the pool
priority), take the first whose rule passes while the account is flat, hold it to its own exit, compound the
Conductor's own capital. Triggers while occupied, lost on priority, blocked by a rule, or unaffordable are counted.

Known difference from the engine: an owner's entry that LAPSED (no print within ENTRY_FILL_MAX_S) occupies the
engine's account for those seconds and leaves no trade behind, so it is invisible here. Everything else agrees to the
trade (tests/test_conductor.py drives both paths on the same synthetic day).
16 Nov (docs/65): pool members have a tier (1 = main family, 2 = filler) and a main-family trigger takes the account
over from a filler. The saved trades do not hold the option's price at that second, so the take-over is priced only
when the caller gives price_at(held_trade, when) -> price | None; without it such a trigger counts as "occupied".

    py -3.13 -m apex.conductor.account_sim OUT_DIR RUN_DIR [RUN_DIR ...] [--pool apex/rules/pool.json] [--asof all|day]
                                           [--vs c20_9x]
"""
import argparse
import json
import os
import sys
import heapq
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import config  # noqa: E402
from apex.conductor import diary  # noqa: E402
from apex.engine import conductor as cond, rules  # noqa: E402


def _trades(books, members, order):
    """Every pool book's trades on one day as (trigger_t, priority, entry, trade). Priority is the member's PLACE in
    the list: the engine walks its members by position (Conductor._fired), so a same-tick tie goes to the earlier
    member there. 16 Nov (review): sorting by priority_key here put a shadow account's rows in another order than the
    engine's list (the "first on a tie" account, the extra books). Callers pass members in the engine's order."""
    out = []
    for i, m in enumerate(members):
        b = books.get(m["book"])
        if not b:
            continue
        for t in b.get("trades") or []:
            if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                continue
            trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
            out.append((float(trig), i, m, t))
    out.sort(key=lambda x: (x[0], x[1]))
    return out


def _exit_in_flight(src, when):
    """True when the held book's own exit was already requested at `when` and was waiting for its print. The engine
    does not take the account over in that state (Conductor._takeover); it leaves with the book's own exit. Known only
    for trades that carry exit_fill_delay_s (the engine's saved trades do)."""
    try:
        # the delay is saved rounded to 0.01 s and the engine's steps are 0.1 s apart: without the margin a trigger
        # on the very step the exit was requested could read as "before it" (16 Nov, the randomized comparison)
        return float(when) >= float(src["t_out"]) - float(src["exit_fill_delay_s"]) - 0.006
    except (KeyError, TypeError, ValueError):
        return False


def simulate_day(day, books, members, order, reg=None, admit=None, price_at=None, bench=None, guards=(), no_delta=False):
    """One day of the Conductor from the pool books' saved trades. Returns the day's record.
    price_at (16 Nov): price_at(held_trade, when) -> the held option's price at epoch second `when`, or None; with it
    a tier-1 trigger takes the account over from a tier-2 trade, as the engine does.
    bench (16 Nov): a dict (use {}) switches on the fillers' bench, read from the seed and the live record as the
    engine reads them; None leaves it off (research on days the record does not cover).
    guards (16 Nov): the pool's live guards, [(rule id, tier)] as conductor.active_guards gives them: one more rule
    for every member of that tier, as the engine applies them.
    admit (13 Nov): an account-level yes/no for a shadow Conductor, admit(trig, m, t, taken, books) -> None or a text
    (conductor.offline_admit gives the engine's AdaptiveConductor policies)."""
    reg = rules.register_rules() if reg is None else reg
    cap = float(config.START_CAPITAL)
    held = None                     # (trigger_t, t_out, book)
    closed_at = None                # (t_out, book) of the trade the account last left at the book's own exit
    taken, log = [], []
    counts = {"occupied": 0, "lost_priority": 0, "rule_block": 0, "unaffordable": 0, "pending": 0, "takeover": 0,
              "handover": 0}
    occupied_s = 0.0

    def refusal(trig, m, t, closed=None):
        """closed: the account's trades already CLOSED at this second (default: all taken so far; at a take-over the
        held trade is still open and is left out, as the engine's own list of closed trades leaves it out)."""
        closed = taken if closed is None else closed
        # 16 Nov: the owner's at-or-in-the-money rule, as the engine. 23 Dec: not for a pair account (no_delta), which
        # refuses nothing (conductor.PairConductor._check).
        msg = None if no_delta else cond.delta_block(t.get("weather_trig"), t)
        if not msg and cond.benched_member(m) and bench is not None:
            k = (day, m["book"], cond._expiry_of(t) == day)     # the day is in the key: one dict may serve many days
            if k not in bench:
                bench[k] = cond.bench_verdict(m["book"], day, k[2])
            msg = None if bench[k][0] else bench[k][1]
        mine = ([m["rule"]] if m.get("rule") else []) + [rid for rid, tier in guards if tier == cond.tier_of(m)]
        if not msg and mine:
            ctx = {"now_dt": datetime.fromtimestamp(trig, config.IST), "episode": None}
            pattern = diary.entry_pattern(m["book"], t.get("ep_type"), t.get("why"))
            w = dict(t.get("weather_trig") or {}, **rules.derived(t.get("weather_trig")),
                     **cond.acct_items(closed, trig, cond._rr_of(t)))   # 16 Nov: as the engine
            for rid in mine:
                msg = rules.check_rule(rid, w, ctx, pattern, reg)
                if msg:
                    break
        if not msg and admit is not None:
            msg = admit(trig, m, t, closed, books)
        return msg

    events = [(trig, priority, n, m, t) for n, (trig, priority, m, t) in enumerate(_trades(books, members, order))]
    heapq.heapify(events)
    next_event = len(events)
    while events:
        trig, _prio, _seq, m, t = heapq.heappop(events)
        promised = False                       # this trigger was checked before a filler was let go for it
        if held is None and closed_at == (trig, m["book"]):
            # the book whose trade the account left on this second cannot re-fire on it (Conductor._step drops it),
            # also when an earlier member's trigger on that second was looked at first and refused
            counts["occupied"] += 1
            log.append({"t": trig, "event": "occupied", "book": m["book"], "rule": m.get("rule"), "key": t.get("key"),
                        "by": m["book"]})
            continue
        if held is not None:
            h_trig, h_out, h_book = held[:3]
            if trig <= h_trig:                 # the same tick as the taken trigger: lost on priority
                what = "lost_priority"
            elif trig < h_out or (trig == h_out and m["book"] == h_book):
                what = "occupied"
            else:
                closed_at = (h_out, h_book)
                held = None
            if held is not None:
                if what == "occupied" and trig < (taken[-1]["t_in"] if taken else h_out):
                    what = "pending"
                px = None
                h = taken[-1] if taken else None
                # 16 Nov: the main family against a filler that has the account, as the engine decides it. The
                # trigger is checked with the account's CLOSED trades (the filler's is still open or not yet bought).
                can = (h is not None and what in ("occupied", "pending") and held[3] >= 2 and cond.may_take_over(m)
                       and refusal(trig, m, t, taken[:-1]) is None)
                promised = can
                if can and day >= "2026-11-18" and trig > float(h["t_in"]) and _exit_in_flight(held[4], trig):
                    can = promised = False
                if can and day >= "2026-11-18" and trig > float(h["t_in"]):
                    if h.get("key") == t.get("key"):
                        can = promised = False
                    elif float(t["t_in"]) > trig:
                        heapq.heappush(events, (float(t["t_in"]), _prio, next_event, m, t))
                        next_event += 1
                        counts[what] += 1
                        log.append({"t": trig, "event": "takeover_wait", "book": m["book"]})
                        continue
                if can and trig <= float(h["t_in"]):
                    # Conductor._handover: the filler's entry had not filled, or fills on this very step. Nothing was
                    # bought, so nothing is sold: the filler's trade is not the account's at all.
                    taken.pop()
                    cap = round(cap - h["pnl_rs"], 2)
                    occupied_s -= float(h["t_out"]) - h_trig
                    counts["handover"] += 1
                    log.append({"t": trig, "event": "handover", "book": h_book, "to": m["book"], "key": h.get("key")})
                    held = None
                elif can and price_at is not None and not _exit_in_flight(held[4], trig):
                    px = price_at(h, trig)                     # Conductor._takeover: the filler's trade is sold now
                    if px and day >= "2026-11-18":
                        available = cap - h["pnl_rs"] + (float(px) - h["entry"]) * h["qty"]
                        if available < float(t["entry"]) * config.LOT_SIZE:
                            px = None
                if held is None:
                    pass
                elif px:
                    cap = round(cap - h["pnl_rs"], 2)
                    pnl = round((float(px) - h["entry"]) * h["qty"], 2)
                    cap = round(cap + pnl, 2)
                    occupied_s -= float(h["t_out"]) - trig
                    h.update(exit=float(px), pnl_rs=pnl, ret_pct=round(100.0 * (float(px) / h["entry"] - 1.0), 3), t_out=trig,
                             reason=f"TAKEOVER by {m['book']}", takeover=m["book"], capital_after=cap)
                    counts["takeover"] += 1
                    log.append({"t": trig, "event": "takeover", "book": h_book, "to": m["book"], "key": h.get("key"), "exit": float(px)})
                    held = None
                else:
                    counts[what] += 1
                    log.append({"t": trig, "event": what, "book": m["book"], "rule": m.get("rule"), "key": t.get("key"),
                                "by": h_book})
                    continue
        # a trigger a filler was let go for is not asked a second time (the engine does not either): a rule on the
        # account's own day could say yes before the filler's trade was closed and no after it
        msg = None if (promised and held is None) else refusal(trig, m, t)
        if msg:
            counts["rule_block"] += 1
            log.append({"t": trig, "event": "rule_block", "book": m["book"], "rule": m.get("rule"), "key": t.get("key"), "why": msg})
            continue
        px = float(t["entry"])
        lots = int(cap // (px * config.LOT_SIZE))
        if lots < 1:
            counts["unaffordable"] += 1
            log.append({"t": trig, "event": "unaffordable", "book": m["book"], "key": t.get("key"), "capital": cap})
            continue
        qty = lots * config.LOT_SIZE
        pnl = round((float(t["exit"]) - px) * qty, 2)
        cap = round(cap + pnl, 2)
        held = (trig, float(t["t_out"]), m["book"], cond.tier_of(m), t)
        occupied_s += float(t["t_out"]) - trig
        taken.append({"src": m["book"], "rule": m.get("rule"), "standing": m.get("standing"), "tier": cond.tier_of(m), "key": t.get("key"),
                      "strike": t.get("strike"), "rr": t.get("rr"), "trigger_t": trig, "t_in": t["t_in"], "t_out": t["t_out"],
                      "time_in": t.get("time_in"), "time_out": t.get("time_out"), "spot_in": t.get("spot_in"), "entry": px, "exit": float(t["exit"]),
                      "entry_bid": t.get("entry_bid"), "entry_ask": t.get("entry_ask"),
                      "exit_bid": t.get("exit_bid"), "exit_ask": t.get("exit_ask"),
                      "exit_quote_age": t.get("exit_quote_age"),
                      "lots": lots, "qty": qty, "pnl_rs": pnl, "ret_pct": t.get("ret_pct"), "reason": t.get("reason"),
                      "why": t.get("why"), "capital_after": cap})
    wins = sum(1 for x in taken if x["pnl_rs"] > 0)
    return {"day": day, "trades": taken, "n": len(taken), "wins": wins, "losses": sum(1 for x in taken if x["pnl_rs"] < 0),
            "pnl_rs": round(sum(x["pnl_rs"] for x in taken), 2), "capital_end": cap,
            "ret_day_pct": round(100.0 * (cap / float(config.START_CAPITAL) - 1.0), 3),
            "occupied_min": round(occupied_s / 60.0, 1), "counts": counts, "log": log}


def live_policy(day):
    """The live account's policy on `day` when the caller names none: the pair from config.PAIR_FROM (24 Dec), else
    None = the pool and the "regime" admission as before. 16 to 23 Dec stay an approximation (the Summit account's
    own entry rules need the research grid: policy="summit")."""
    return "pair" if config.pair_on(day) else None


def simulate(days_books, pool, asof="", order=None, policy=None, price_at=None, bench=None):
    """{day: record} over several days; the pool as of each day (asof='all': every entry on every day).
    policy: a shadow Conductor's policy (conductor_sl "sidelock", conductor_xs "xswitch", ...): its admit rule AND
    its own pool (the extra or replacement books), so the result is that shadow account's, not the live one's.
    None: the live account of each day (live_policy). Prices are the source books' own, before charges."""
    out, asked = {}, policy
    for day in sorted(days_books):
        books = days_books[day]
        policy = asked or live_policy(day)
        order_ = order or {n: i for i, n in enumerate(books)}
        members = sorted(cond.active_entries(pool, day, asof), key=lambda e: cond.priority_key(e, order_))
        if policy:                             # 15 Nov (review): the shadow account's own pool, as the engine builds it
            members = cond.shadow_members(policy, members, order_, day, f"policy {policy}")
        # price_at(day, held_trade, when) prices a take-over; bench: a dict switches the fillers' bench on. Without
        # them a day with a take-over or a benched filler is NOT the engine's day (see simulate_day).
        admit_cb = cond.offline_admit(policy) if policy else None
        if not admit_cb and day >= "2026-11-21":
            admit_cb = cond.offline_admit("regime")
        out[day] = simulate_day(day, books, members, order_,
                                admit=admit_cb,
                                price_at=(lambda held, when, day=day: price_at(day, held, when)) if price_at else None,
                                bench=bench,
                                guards=() if policy in ("v1", "normal_duo", "regime") or policy in cond.PAIR_POLICIES
                                else cond.active_guards(pool, day, asof),
                                no_delta=policy in cond.PAIR_POLICIES)
        out[day]["pool_n"] = len(members)
    return out


def _book_day(books, name):
    b = books.get(name) or {}
    tr = b.get("trades") or []
    return {"n": len(tr), "wins": sum(1 for t in tr if (t.get("pnl_rs") or 0) > 0),
            "pnl_rs": round(sum(float(t.get("pnl_rs") or 0) for t in tr), 2)}


def report(res, days_books, vs="c20_9x", asof="", pool_entries=()):
    bases = sorted({str(e.get("ret_basis") or "unstated") for e in pool_entries}) if pool_entries else []
    lines = ["# The Conductor's account, offline from the run's saved trades", "",
             f"Priority basis of the pool's `ret_per_trade`: {', '.join(bases) or 'no entries'} — forward figures replace "
             "the discovery-day ones as test days are scored.", "",
             f"Pool as of each day{' — EVERY entry on every day (in-sample study)' if asof == 'all' else ''}; "
             f"compared with `{vs}` alone on the same run. Rupees are gross paper results, all-in, ₹{config.START_CAPITAL:,.0f} a day.", "",
             f"| day | pool | trades | wins | losses | P&L ₹ | day % | occupied min | occupied/pending/lost/blocked/unaffordable | {vs} trades | {vs} P&L ₹ |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    if any(cond.tier_of(e) == 2 for e in pool_entries or ()):
        # 16 Nov (review): the saved trades do not hold the option's price at a take-over, and the bench is off here
        lines[2:2] = ["**Not the engine's account on every day.** This pool has a filler. The run's saved trades do not hold "
                      "the option's price at the second of a take-over, so a main-family trigger during a filler's trade is "
                      "counted as occupied here, and the fillers' bench is off. On a day with a take-over or a benched "
                      "filler, read the engine's own account in the run's paper file.", ""]
    tot = {"n": 0, "w": 0, "l": 0, "pnl": 0.0, "vs_n": 0, "vs_pnl": 0.0, "ldays": 0, "vs_ldays": 0}
    for day, r in sorted(res.items()):
        v = _book_day(days_books[day], vs)
        c = r["counts"]
        lines.append(f"| {day} | {r['pool_n']} | {r['n']} | {r['wins']} | {r['losses']} | {r['pnl_rs']:+,.0f} | {r['ret_day_pct']:+.1f} | "
                     f"{r['occupied_min']} | {c['occupied']}/{c['pending']}/{c['lost_priority']}/{c['rule_block']}/{c['unaffordable']} | "
                     f"{v['n']} | {v['pnl_rs']:+,.0f} |")
        tot["n"] += r["n"]; tot["w"] += r["wins"]; tot["l"] += r["losses"]; tot["pnl"] += r["pnl_rs"]
        tot["vs_n"] += v["n"]; tot["vs_pnl"] += v["pnl_rs"]
        tot["ldays"] += 1 if r["pnl_rs"] < 0 else 0; tot["vs_ldays"] += 1 if v["pnl_rs"] < 0 else 0
    lines += ["", f"**Total** Conductor: {tot['n']} trades, {tot['w']} wins, {tot['l']} losses, ₹{tot['pnl']:+,.0f}, "
                  f"{tot['ldays']} losing day(s) of {len(res)}. `{vs}`: {tot['vs_n']} trades, ₹{tot['vs_pnl']:+,.0f}, "
                  f"{tot['vs_ldays']} losing day(s).", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--pool", default=cond.POOL)
    ap.add_argument("--asof", default="", help="'all' = every pool entry on every day (in-sample); default: as of each day")
    ap.add_argument("--vs", default="c20_9x")
    a = ap.parse_args(argv)
    days_books = {}
    for rd in a.run_dirs:
        b, _m = diary.load_days(rd)
        days_books.update(b)
    pool = cond.load_pool(a.pool)
    res = simulate(days_books, pool, a.asof)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "conductor_sim.json"), "w", encoding="utf-8") as fh:
        json.dump({"pool": pool, "asof": a.asof, "days": res}, fh, indent=1, default=str)
    md = report(res, days_books, a.vs, a.asof, pool.get("entries") or [])
    with open(os.path.join(a.out_dir, "conductor_sim.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    try:                                           # 13 Nov: a cp1252 console cannot print the rupee sign
        print(md)
    except UnicodeEncodeError:
        print(md.encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
