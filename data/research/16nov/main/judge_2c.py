"""The checks of docs/65 section 2c (written 16 Nov 19:00, before any sealed result), on the sealed sessions.

    A. what a pass is CALLED: "shown" or "direction only, unproven" (the red-team agent's rule)
    B. the leader's own line: does the stall-exit leader hold up against the plain exits; if not, the candidate is
       judged with c20_9y leading
    C. the placebo: every other shadow book in the filler's slot, no rule; where does lvl_trail_re behind R-022 rank
    D. the shadow fillers again with their trades priced at the ask going in and the bid coming out

usage: judge_2c.py [prefix]            the sealed sessions (needs build_sealed.py first)
       judge_2c.py --dry               the DISCOVERY sessions with twins in place of the engine's accounts: only to
                                       prove the code runs; its numbers are in-sample and decide nothing"""
import copy
import os
import pickle
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
DRY = "--dry" in sys.argv
sys.argv = [a for a in sys.argv if a != "--dry"]
import lab  # noqa: E402
import sim2  # noqa: E402
import judge_sealed as J  # noqa: E402
from apex import config  # noqa: E402
from apex.conductor import account_sim as sim  # noqa: E402
from apex.engine import conductor as cond  # noqa: E402

warnings.filterwarnings("ignore")
ORDER = {n: i for i, n in enumerate(config.VARIANTS)}
POOL = J.tested_pool()
YN = lambda x: "yes" if x else "no"  # noqa: E731


def run(B, members_fn, admit=None, books_fn=None):
    """{day: record} by the offline twin; members_fn(day) -> the pool's members in priority order."""
    out = {}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        if books_fn:
            books = books_fn(day, books)
        out[day] = sim.simulate_day(day, books, members_fn(day), ORDER, admit=admit,
                                    price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0))
    return out


def live_members(day):
    return sorted(cond.active_entries(POOL, day, "2026-11-17"), key=lambda e: cond.priority_key(e, ORDER))


def filler_row(book, rule=None):
    return {"book": book, "rule": rule, "standing": "low", "tier": 2, "ret_per_trade": 0.0, "from": "2026-01-01"}


def day_pct(res):
    return {d: r["ret_day_pct"] for d, r in res.items()}


def counts(res):
    return (sum(r["n"] for r in res.values()), sum(r["wins"] for r in res.values()), sum(r["losses"] for r in res.values()))


def strict(new, old, n_new, l_new, n_old, l_old):
    """the red-team agent's rule: (label, lines)."""
    days = sorted(set(new) & set(old))
    d = {x: new[x] - old[x] for x in days}
    diff = {x: v for x, v in d.items() if abs(v) > 0.005}
    better = [x for x, v in diff.items() if v > 0]
    worse = [x for x, v in diff.items() if v < 0]
    sizes = sorted(abs(v) for v in d.values())
    c1 = len(better) >= 5 and len(worse) <= 1 and all(abs(d[x]) <= sizes[1] + 1e-9 for x in worse)
    tot = sum(d.values())
    c2 = tot >= 30.0
    c3 = tot - max(d.values()) > 0
    c4 = min(new[x] for x in days) >= min(old[x] for x in days)
    c5 = n_new >= n_old
    c6 = (l_new / max(n_new, 1)) <= (l_old / max(n_old, 1)) + 1e-9
    lines = [f"better on {len(better)} of the {len(diff)} days that differ, worse on {len(worse)}"
             + (f" (the worse day's size {abs(d[worse[0]]):.1f}; the two smallest sizes {sizes[0]:.1f}, {sizes[1]:.1f})" if worse else "") + f" [{YN(c1)}]",
             f"differences sum to {tot:+.1f}, at least +30 [{YN(c2)}]", f"without the best day {tot - max(d.values()):+.1f}, above zero [{YN(c3)}]",
             f"worst day {min(new[x] for x in days):+.1f} against {min(old[x] for x in days):+.1f} [{YN(c4)}]",
             f"trades {n_new} against {n_old} [{YN(c5)}]", f"share of losing trades {100.0 * l_new / max(n_new, 1):.0f} % against {100.0 * l_old / max(n_old, 1):.0f} % [{YN(c6)}]"]
    sec2 = tot > 0 and len(better) >= len(worse)
    label = "SHOWN" if all((c1, c2, c3, c4, c5, c6)) else ("DIRECTION ONLY, UNPROVEN" if sec2 else "NOT MET")
    return label, lines, sec2


def c20_leader_members(day):
    """the candidate with c20_9y in the leader's row (the plain exits) instead of st15_c20_9y."""
    return [dict(m, book="c20_9y") if m.get("book") == "st15_c20_9y" else m for m in live_members(day)]


def reprice(names):
    """books_fn: the named books' trades at the ask going in and the bid coming out (where both quotes were recorded)."""
    def f(day, books):
        out = dict(books)
        for b in names:
            tr = []
            for t in (books.get(b) or {}).get("trades") or []:
                t = dict(t)
                a, bd = t.get("entry_ask"), t.get("exit_bid")
                if a and bd and float(a) > 0 and float(bd) > 0:
                    t["entry"], t["exit"] = float(a), float(bd)
                    t["ret_pct"] = round(100.0 * (float(bd) / float(a) - 1.0), 3)
                tr.append(t)
            out[b] = {"trades": tr}
        return out
    return f


def filler_bar(r, base, names):
    d = {x: r[x]["ret_day_pct"] - base[x]["ret_day_pct"] for x in r}
    better, worse = sum(v > 0.005 for v in d.values()), sum(v < -0.005 for v in d.values())
    add = [(x, t) for x in r for t in r[x]["trades"] if t.get("src") in names]
    nd = len({x for x, _t in add}); w = sum(1 for _x, t in add if t["pnl_rs"] > 0); lo = sum(1 for _x, t in add if t["pnl_rs"] < 0)
    cs = (sum(d.values()) > 0, better >= 2 * worse and better > 0, len(add) >= 10 and nd >= 3, w > lo)
    return all(cs), (f"diff {sum(d.values()):+7.1f} [{YN(cs[0])}], better {better} worse {worse} [{YN(cs[1])}], its trades {len(add)} on {nd} days [{YN(cs[2])}], "
                     f"winners {w} losers {lo} [{YN(cs[3])}]")


def main():
    if DRY:
        B = lab.books_by_day()
        new_r, old_r = J.offline(B, "2026-11-17"), J.offline(B, "2026-11-16")
        main_r = run(B, lambda day: [m for m in live_members(day) if cond.tier_of(m) == 1])
        new, old, mainf = day_pct(new_r), day_pct(old_r), day_pct(main_r)
        (n_new, _w, l_new), (n_old, _w2, l_old) = counts(new_r), counts(old_r)
        print("DRY RUN on the discovery sessions (in-sample; decides nothing)")
    else:
        acc, tr = J.engine_accounts()
        if len(acc) < len(lab.SEALED):
            print(f"only {len(acc)} of {len(lab.SEALED)} sealed sessions have finished: no verdict before all six")
            return 1
        B = {d: v for d, v in pickle.load(open(os.path.join(HERE, "sealed_books_by_day.pkl"), "rb")).items() if d in acc}
        new = {d: acc[d]["conductor"] for d in acc}; old = {d: acc[d]["conductor_v1"] for d in acc}; mainf = {d: acc[d]["conductor_m"] for d in acc}
        cnt = lambda k: (sum(len(tr[d].get(k, [])) for d in tr), sum(1 for d in tr for t in tr[d].get(k, []) if (t.get("pnl_rs") or 0) < 0))  # noqa: E731
        (n_new, l_new), (n_old, l_old) = cnt("conductor"), cnt("conductor_v1")
        new_r = J.offline(B, "2026-11-17")
    label, lines, sec2 = strict(new, old, n_new, l_new, n_old, l_old)
    print(f"\nA. the new pool against the old one is: {label}   (section 2 met: {YN(sec2)})")
    for x in lines:
        print("     " + x)

    print("\nB. the leader's own line: the main family under the stall-exit leader against the old pool")
    dm = {x: mainf[x] - old[x] for x in mainf}
    bm, wm = sum(v > 0.005 for v in dm.values()), sum(v < -0.005 for v in dm.values())
    keep = sum(dm.values()) >= 0 and bm >= wm
    print(f"     sum {sum(mainf.values()):+.1f} against {sum(old.values()):+.1f} (diff {sum(dm.values()):+.1f}), better on {bm}, worse on {wm} -> "
          + ("st15_c20_9y leads" if keep else "THE LEADER STAYS c20_9y") + f"   by day {dict((k[5:], round(v, 1)) for k, v in dm.items() if abs(v) > 0.005)}")
    c20_r = run(B, c20_leader_members)
    old_tw = J.offline(B, "2026-11-16")
    c20, old_t = day_pct(c20_r), day_pct(old_tw)
    (n_c, _w3, l_c), (n_o, _w4, l_o) = counts(c20_r), counts(old_tw)
    lab2, lines2, sec2b = strict(c20, old_t, n_c, l_c, n_o, l_o)
    print(f"     the candidate with c20_9y leading, by the twin: {sum(c20.values()):+.1f} against the old pool's twin {sum(old_t.values()):+.1f}: {lab2} (section 2 met: {YN(sec2b)})")
    for x in lines2:
        print("       " + x)

    print("\nC. the placebo: every other shadow book in the filler's slot, no rule, take-over on; gain over the main family alone")
    tier1 = lambda day: [m for m in live_members(day) if cond.tier_of(m) == 1]  # noqa: E731
    main_tw = run(B, tier1)
    base = day_pct(main_tw)
    skip = {m["book"] for m in live_members(sorted(B)[0])} | {n for n, v in config.VARIANTS.items() if v.get("conductor")} | {"RAW"}
    names = sorted({b for d in B for b in B[d] if b in config.VARIANTS and b not in skip and (B[d][b].get("trades"))})
    gains = {}
    for b in names:
        r = run(B, lambda day, b=b: tier1(day) + [filler_row(b)])
        gains[b] = {x: r[x]["ret_day_pct"] - base[x] for x in r}
    live_f = run(B, lambda day: tier1(day) + [filler_row("lvl_trail_re", "R-022")])
    g_live = {x: live_f[x]["ret_day_pct"] - base[x] for x in live_f}
    norule = run(B, lambda day: tier1(day) + [filler_row("lvl_trail_re")])
    g_norule = sum(norule[x]["ret_day_pct"] - base[x] for x in norule)
    tot = sorted(sum(v.values()) for v in gains.values())
    mine = sum(g_live.values())
    rank = 1 + sum(1 for v in tot if v > mine)
    q3 = tot[int(0.75 * (len(tot) - 1))] if tot else 0.0
    med = tot[len(tot) // 2] if tot else 0.0
    late = [d for d in sorted(B) if d in ("2026-10-28", "2026-10-30", "2026-11-02", "2026-11-05")] if not DRY else sorted(B)[-4:]
    late_med = sorted(sum(v[d] for d in late) for v in gains.values())[len(gains) // 2] if gains else 0.0
    a_, b_, c_ = mine >= q3, sum(g_live[d] for d in late) > late_med, mine >= g_norule - 1e-9
    print(f"     {len(names)} placebo books: median gain {med:+.1f}, top-quarter line {q3:+.1f}, best {tot[-1]:+.1f}, share above zero {100.0 * sum(v > 0 for v in tot) / max(len(tot), 1):.0f} %")
    print(f"     lvl_trail_re behind R-022: {mine:+.1f}, rank {rank} of {len(tot) + 1} [top quarter: {YN(a_)}]; on the four sessions it was not chosen on "
          f"{sum(g_live[d] for d in late):+.1f} against a placebo median of {late_med:+.1f} [{YN(b_)}]; without R-022 {g_norule:+.1f} [the rule does not lower it: {YN(c_)}]")
    print("     the filler counts as a finding:", YN(a_ and b_ and c_))
    top = sorted(gains, key=lambda b: -sum(gains[b].values()))[:8]
    print("     best placebo books:", [(b, round(sum(gains[b].values()), 1)) for b in top])

    print("\nD. the shadow fillers, at the last price and at the ask and the bid (bar of section 2b; both must hold)")
    for pol, (fnames, rid) in cond.SHADOW_FILLERS.items():
        mf = lambda day, pol=pol: cond.shadow_members(pol, live_members(day), ORDER, day, "conductor_" + pol)  # noqa: E731
        ok1, t1 = filler_bar(run(B, mf), new_r, fnames)
        base_q = run(B, live_members, books_fn=reprice(fnames))
        ok2, t2 = filler_bar(run(B, mf, books_fn=reprice(fnames)), base_q, fnames)
        print(f"     {pol} {'+'.join(fnames):14} rule {str(rid):6} last price: {t1} -> {'pass' if ok1 else 'no'}")
        print(f"     {'':24}        ask and bid: {t2} -> {'pass' if ok2 else 'no'}     => {'GOES LIVE (if section 2 lets a filler tier trade)' if ok1 and ok2 else 'stays a shadow'}")
    lq = run(B, live_members, books_fn=reprice(["lvl_trail_re"]))
    print(f"     for the record, the new pool with the live filler's trades at the ask and the bid: {sum(r['ret_day_pct'] for r in lq.values()):+.1f} against {sum(r['ret_day_pct'] for r in new_r.values()):+.1f} at the last price")
    return 0


if __name__ == "__main__":
    sys.exit(main())
