"""The sealed sessions, judged by the bar written in docs/65 section 2 BEFORE any of them was run.

    1. the engine's own three accounts in each run: conductor (new pool), conductor_m (main family alone),
       conductor_v1 (the account as it traded until 16 Nov)
    2. the bar: sum(new) > sum(old) and days better >= days worse; the same test for conductor_m as the fallback
    3. cross-check: the offline twin of the new pool against the engine's own account (they should agree closely;
       the engine sells a take-over at the last traded price, the twin at the bid one second later)
    4. shadows, offline, on the sealed trades: the five guards, and the second-filler ideas
    5. the combined leader ts_c20_9y against st15_c20_9y (all six sealed days are normal days: they must be equal)

usage: judge_sealed.py [prefix]      (default hold17; reads only runs whose manifest says ok)"""
import json
import os
import pickle
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lab  # noqa: E402
import sim2  # noqa: E402
from apex import config  # noqa: E402
from apex.conductor import account_sim as sim  # noqa: E402
from apex.engine import conductor as cond  # noqa: E402

warnings.filterwarnings("ignore")
PREFIX = next((a for a in sys.argv[1:] if not a.startswith("--")), "hold17")
START = float(config.START_CAPITAL)


def tested_pool():
    """Frozen proposal: later acceptance decisions must not rewrite this experiment."""
    return cond.load_pool(os.path.join(HERE, "pool_tested_16nov.json"))


def engine_accounts():
    """{day: {account: day result %}} from each finished run's own books file."""
    out, trades = {}, {}
    for day in lab.SEALED:
        run = os.path.join(ROOT, "data", "replay", "batch", f"{PREFIX}_{day}")
        try:
            if json.load(open(os.path.join(run, "manifest.json"), encoding="utf-8")).get("status") != "ok":
                continue
            books = json.load(open(os.path.join(run, "paper", f"{day}.json"), encoding="utf-8"))
        except (OSError, ValueError):
            continue
        out[day], trades[day] = {}, {}
        for a in ("conductor", "conductor_m", "conductor_v1", "st15_c20_9y", "ts_c20_9y", "c20_9y", "lvl_trail_re"):
            b = books.get(a)
            if isinstance(b, dict) and b.get("capital") is not None:
                out[day][a] = round(100.0 * (float(b["capital"]) / START - 1.0), 2)
                trades[day][a] = [t for t in b.get("trades") or [] if t.get("exit") is not None and not t.get("adjustment")]
    return out, trades


def bar(new, old):
    days = sorted(set(new) & set(old))
    d = [new[x] - old[x] for x in days]
    better, worse = sum(1 for x in d if x > 0.005), sum(1 for x in d if x < -0.005)
    return {"sum_new": round(sum(new[x] for x in days), 1), "sum_old": round(sum(old[x] for x in days), 1), "better": better,
            "worse": worse, "passes": sum(d) > 0 and better >= worse, "days": len(days)}


def offline(B, asof, guard=None, extra_members=(), admit=None, bench=None):
    pool = tested_pool()
    order = {n: i for i, n in enumerate(config.VARIANTS)}
    out = {}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        ms = sorted(cond.active_entries(pool, day, asof), key=lambda e: cond.priority_key(e, order)) + list(extra_members)
        adm = cond.offline_admit(guard) if guard else admit
        out[day] = sim.simulate_day(day, books, ms, order, admit=adm, bench=bench,
                                    price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0))
    return out


def main():
    acc, tr = engine_accounts()
    n = len(acc)
    print(f"sealed sessions finished: {n} of {len(lab.SEALED)}: {sorted(acc)}")
    if not n:
        return 1
    print("\n1. the engine's own accounts, day result %")
    print(f"{'day':12}{'new pool':>10}{'main only':>11}{'old pool':>10}{'new-old':>9}   trades new/main/old   W-L new   W-L old")
    for day in sorted(acc):
        a = acc[day]
        wl = lambda k: f"{sum(1 for t in tr[day].get(k, []) if (t.get('pnl_rs') or 0) > 0)}-{sum(1 for t in tr[day].get(k, []) if (t.get('pnl_rs') or 0) < 0)}"  # noqa: E731
        print(f"{day:12}{a.get('conductor', float('nan')):>+10.2f}{a.get('conductor_m', float('nan')):>+11.2f}{a.get('conductor_v1', float('nan')):>+10.2f}"
              f"{a.get('conductor', 0) - a.get('conductor_v1', 0):>+9.2f}   {len(tr[day].get('conductor', [])):>3}/{len(tr[day].get('conductor_m', [])):>3}/{len(tr[day].get('conductor_v1', [])):>3}"
              f"          {wl('conductor'):>7}   {wl('conductor_v1'):>7}")
    new = {d: acc[d]["conductor"] for d in acc if "conductor" in acc[d]}
    mainf = {d: acc[d]["conductor_m"] for d in acc if "conductor_m" in acc[d]}
    old = {d: acc[d]["conductor_v1"] for d in acc if "conductor_v1" in acc[d]}
    b1, b2 = bar(new, old), bar(mainf, old)
    print(f"\n2. THE BAR ({b1['days']} sessions): new pool {b1['sum_new']:+.1f} against old {b1['sum_old']:+.1f}, better on {b1['better']}, worse on {b1['worse']}"
          f" -> {'PASSES' if b1['passes'] else 'FAILS'}")
    print(f"   fallback, main family alone: {b2['sum_new']:+.1f} against {b2['sum_old']:+.1f}, better on {b2['better']}, worse on {b2['worse']}"
          f" -> {'PASSES' if b2['passes'] else 'FAILS'}")
    allt = lambda k: [t for d in tr for t in tr[d].get(k, [])]  # noqa: E731
    for k, lab_ in (("conductor", "new pool"), ("conductor_m", "main family alone"), ("conductor_v1", "old pool")):
        ts = allt(k)
        print(f"   {lab_:18} trades {len(ts):3}, winners {sum(1 for t in ts if (t.get('pnl_rs') or 0) > 0):3}, losers {sum(1 for t in ts if (t.get('pnl_rs') or 0) < 0):3}, "
              f"worst day {min(acc[d].get(k, 0) for d in acc):+.1f}, take-overs {sum(1 for t in ts if str(t.get('reason') or '').startswith('TAKEOVER'))}")
    src = {}
    for t in allt("conductor"):
        s = src.setdefault(t.get("src"), [0, 0, 0.0]); s[0] += 1; s[1] += (t.get("pnl_rs") or 0) > 0; s[2] += float(t.get("ret_pct") or 0.0)
    print("   new pool's trades by source book:", {k: (v[0], v[1], round(v[2], 1)) for k, v in src.items()}, "(trades, winners, sum of trade %)")
    print("\n5. the combined leader against the stall twin (normal days: equal):",
          {d[5:]: (acc[d].get("ts_c20_9y"), acc[d].get("st15_c20_9y")) for d in sorted(acc)})

    # the offline twin needs the sealed set in the bench's format
    p = os.path.join(HERE, "sealed_books_by_day.pkl")
    if not os.path.exists(p):
        print("\n(no sealed_books_by_day.pkl yet: run build_sealed.py for sections 3 and 4)")
        return 0
    B = {d: v for d, v in pickle.load(open(p, "rb")).items() if d in acc}
    tw_new, tw_old = offline(B, "2026-11-17"), offline(B, "2026-11-16")
    print("\n3. offline twin against the engine's own account (day %):")
    for d in sorted(B):
        print(f"   {d}  new: twin {tw_new[d]['ret_day_pct']:+7.2f} engine {acc[d].get('conductor', float('nan')):+7.2f}   old: twin {tw_old[d]['ret_day_pct']:+7.2f} engine {acc[d].get('conductor_v1', float('nan')):+7.2f}")
    print("\n4. the extra fillers and the guards, by the bar of docs/65 section 2b (offline twin, bench off, against the new pool's twin)")
    pool = tested_pool()
    order = {n: i for i, n in enumerate(config.VARIANTS)}

    def run(policy, admit):
        out = {}
        for day in sorted(B):
            books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
            ms = sorted(cond.active_entries(pool, day, "2026-11-17"), key=lambda e: cond.priority_key(e, order))
            ms = cond.shadow_members(policy, ms, order, day, "conductor_" + policy)
            out[day] = sim.simulate_day(day, books, ms, order, admit=(lambda trig, m, t, taken, books, day=day: admit(day, trig, m, t, taken, books)),
                                        price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0))
        return out

    verdicts = {}
    for pol, (names, rid) in cond.SHADOW_FILLERS.items():
        r = run(pol, lambda day, trig, m, t, taken, books: None)
        d = {x: r[x]["ret_day_pct"] - tw_new[x]["ret_day_pct"] for x in r}
        better, worse = sum(v > 0.005 for v in d.values()), sum(v < -0.005 for v in d.values())
        add = [(x, t) for x in r for t in r[x]["trades"] if t.get("src") in names]
        nd = len({x for x, _t in add}); w = sum(1 for _x, t in add if t["pnl_rs"] > 0); lo = sum(1 for _x, t in add if t["pnl_rs"] < 0)
        c1, c2, c3, c4 = sum(d.values()) > 0, better >= 2 * worse and better > 0, len(add) >= 10 and nd >= 3, w > lo
        verdicts["conductor_" + pol] = c1 and c2 and c3 and c4
        print(f"   filler {pol} {'+'.join(names):14} rule {str(rid):6}: diff {sum(d.values()):+7.1f} [{'yes' if c1 else 'no'}], better {better} worse {worse} [{'yes' if c2 else 'no'}], "
              f"its trades {len(add)} on {nd} days [{'yes' if c3 else 'no'}], winners {w} losers {lo} [{'yes' if c4 else 'no'}] -> {'PASSES' if verdicts['conductor_' + pol] else 'stays a shadow'}"
              f"   by day {dict((k[5:], round(v, 1)) for k, v in d.items() if abs(v) > 0.005)}")
    for g, rid in cond.GUARDS.items():
        blocked = {}
        ga = cond.offline_admit(g)

        def adm(day, trig, m, t, taken, books, ga=ga, blocked=blocked):
            msg = ga(trig, m, t, taken, books)
            if msg:
                blocked.setdefault((day, round(float(trig)), t.get("key")), t)
            return msg
        r = run(g, adm)
        d = {x: r[x]["ret_day_pct"] - tw_new[x]["ret_day_pct"] for x in r}
        better, worse = sum(v > 0.005 for v in d.values()), sum(v < -0.005 for v in d.values())
        bl = list(blocked.values()); lo = sum(1 for t in bl if float(t.get("ret_pct") or 0.0) < 0)
        c1, c2, c3, c4 = sum(d.values()) > 0, better >= 2 * worse and better >= 2, len(bl) >= 6, bool(bl) and lo >= 0.75 * len(bl)
        verdicts["conductor_" + g] = c1 and c2 and c3 and c4
        print(f"   guard {g} {rid}: diff {sum(d.values()):+7.1f} [{'yes' if c1 else 'no'}], better {better} worse {worse} [{'yes' if c2 else 'no'}], refused {len(bl)} [{'yes' if c3 else 'no'}], "
              f"of them losers {lo} [{'yes' if c4 else 'no'}] -> {'PASSES' if verdicts['conductor_' + g] else 'stays a shadow'}   sum of the refused trades {sum(float(t.get('ret_pct') or 0) for t in bl):+.1f} %")
    print("\n   passes:", [k for k, v in verdicts.items() if v] or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
