"""s12: the candidate idle-filler pools, in full. Every line applies the engine's delta floor (|delta| >= 0.52) to fillers.

  A0  LIVE_POOL + [lvl_trail_re]                      the t28 / lvl family base, no condition
  A1  LIVE_POOL + [lvl_trail_re]  if vwap_side_with    the filler trades only with the futures on its side of VWAP
  B0  LIVE_POOL + [t28_fill]                          the base + the retest filler (more trades)
  B1  LIVE_POOL + [t28_fill]      if vwap_side_with
each under pool (the engine's first-trigger-wins, lab.account), pre (a c20 trigger sells the filler: idle_lib.sim_preempt)
and stress (pool, the filler bought at the ask and sold at the bid).

    py -3.13 -B data/research/16nov/agents/a10_idle/s12_final.py
"""
import os
import sys
import time

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 260)
OPEN_S, CLOSE_S, CLOSE_EXP = 9 * 3600 + 15 * 60, 15 * 3600 + 20 * 60, 15 * 3600


def delta_ok(w, t):
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    return d is None or abs(float(d)) >= 0.52 - 1e-9


def c_always(w, t, m, trig, taken):
    return delta_ok(w, t)


def c_vwap(w, t, m, trig, taken):
    return delta_ok(w, t) and w["vwap_side_with"] is True


def idle_pct(res):
    h = s = 0.0
    for d in res:
        end = CLOSE_EXP if d in lab.EXPIRY else CLOSE_S
        s += end - OPEN_S
        for t in res[d]["trades"]:
            a, b = IL.sod(t["trigger_t"]), IL.sod(t["t_out"])
            h += max(0.0, min(b, end) - a)
    return 100.0 * (1.0 - h / s)


def describe(tag, res, base, fillers, B):
    fs = set(fillers)
    s = lab.summary(res)
    c = IL.fast_compare(res, base)
    ft = [(d, t) for d in sorted(res) for t in res[d]["trades"] if t["src"] in fs]
    fday = {}
    for d, t in ft:
        fday[d] = fday.get(d, 0.0) + t["ret_pct"]
    trig_new = {d: {round(t["trigger_t"]) for t in res[d]["trades"] if t["src"] not in fs} for d in res}
    disp = [(d, t) for d in base for t in base[d]["trades"] if round(t["trigger_t"]) not in trig_new[d]]
    hours = {}
    for d, t in ft:
        h = int(IL.sod(t["trigger_t"]) // 3600)
        hours.setdefault(h, [0, 0.0])
        hours[h][0] += 1
        hours[h][1] += t["ret_pct"]
    print(f"\n=== {tag}")
    print(f"  account: sum {s['sum_pct']:+.1f} % (baseline +935.5), without its best day {s['sum_without_best_day']:+.1f} (baseline +403.5), days up {s['days_up']}/13, "
          f"worst day {s['worst_day']:+.1f}, trades {s['trades']} ({s['winners']} winners, {s['losers']} losers, win rate {s['win_rate']:.0%}); "
          f"idle {idle_pct(res):.0f} % of the session (baseline {idle_pct(base):.0f} %)")
    IL.fast_compare(res, base, show=True, label="  ")
    print(f"  filler trades taken {len(ft)} on {len(fday)} days, {sum(1 for _, t in ft if t['pnl_rs'] > 0)} winners, sum of their returns {sum(t['ret_pct'] for _, t in ft):+.1f} %, "
          f"positive on {sum(1 for v in fday.values() if v > 0)} of those days; c20 trades the account no longer takes {len(disp)} "
          f"(they had made {sum(t['ret_pct'] for _, t in disp):+.1f} %, {sum(1 for _, t in disp if t['pnl_rs'] > 0)} winners); occupied count {s['occupied']}")
    print("  filler trades by hour of trigger (n, sum %): " + "  ".join(f"{h}h {v[0]}, {v[1]:+.0f}" for h, v in sorted(hours.items())))
    return {"pool": tag, "sum": s["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "same": c["same"], "p_exact": c["p_signflip"],
            "wo_best": c["wo_best"], "wo_worst": c["wo_worst"], "last5": c["last5"], "first7": c["first7"], "last6": c["last6"],
            "expiry": c["expiry"], "normal": c["normal"], "trades": s["trades"], "winners": s["winners"], "losers": s["losers"],
            "days_up": s["days_up"], "worst_day": s["worst_day"], "f_n": len(ft), "f_days": len(fday),
            "f_win": sum(1 for _, t in ft if t["pnl_rs"] > 0), "f_sum": round(sum(t["ret_pct"] for _, t in ft), 1),
            "disp_n": len(disp), "disp_sum": round(sum(t["ret_pct"] for _, t in disp), 1), "idle_pct": round(idle_pct(res), 1)}


def main():
    t0 = time.time()
    base = IL.base()
    B = lab.books_by_day()
    print("baseline:")
    lab.summary(base, show=True)
    rows = []
    keep = {}
    for tag, book, cond in (("A0 lvl_trail_re, always", "lvl_trail_re", c_always), ("A1 lvl_trail_re, vwap_side_with", "lvl_trail_re", c_vwap),
                            ("B0 t28_fill, always", "t28_fill", c_always), ("B1 t28_fill, vwap_side_with", "t28_fill", c_vwap)):
        adm = IL.filler_admit(cond)
        r = lab.account(members=lab.LIVE_POOL + [book], admit=adm)
        rows.append(describe(tag + " | pool", r, base, [book], B))
        keep[tag + " | pool"] = r
        q = IL.sim_preempt([book], admit=adm)
        rows.append(describe(tag + " | pre", q, base, [book], B))
        keep[tag + " | pre"] = q
        cuts = [t for d in q for t in q[d]["trades"] if t.get("cut")]
        print(f"  preempt: {len(cuts)} filler trades were cut by a c20 trigger; sold for {sum(t['ret_pct'] for t in cuts):+.1f} % in all, their own exits "
              f"made {sum(t['own_ret_pct'] for t in cuts):+.1f} %; no price for {sum(q[d]['counts']['no_price'] for d in q)}")
        ex, cov = IL.stress_extra([book])
        st = lab.account(members=lab.LIVE_POOL + [book + "_x"], admit=adm, extra=ex)
        rows.append(describe(tag + " | stress (filler at ask/bid)", st, base, [book + "_x"], B))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "final_pools.csv"), index=False)
    print("\n" + out.to_string(index=False))

    print("\n16 Nov, the day the owner complained about, trade by trade:")
    for tag in ("A1 lvl_trail_re, vwap_side_with | pool", "B1 t28_fill, vwap_side_with | pool"):
        r = keep[tag]["2026-11-16"]
        print(f"  {tag}: day {r['ret_day_pct']:+.1f} % (live account -14.9 %)")
        for t in r["trades"]:
            print(f"     {IL.hhmm(t['trigger_t'])}-{IL.hhmm(t['t_out'])} {t['src']:13} {t['rr']} {int(t['strike'])} {t['entry']:.1f} -> {t['exit']:.1f} = {t['ret_pct']:+.1f} %  ({str(t.get('why'))[:70].encode('ascii', 'replace').decode()})")
    print("\nB1 pool, filler trades by entry type:")
    r = keep["B1 t28_fill, vwap_side_with | pool"]
    typ = {}
    for d in r:
        own = {(round(t["trigger_t"]), t["key"]): t for t in B[d]["t28_fill"]["trades"]}
        for t in r[d]["trades"]:
            if t["src"] == "t28_fill":
                e = own.get((round(t["trigger_t"]), t["key"]), {}).get("ep_type")
                typ.setdefault(e, []).append((d, t["ret_pct"]))
    for e, v in typ.items():
        print(f"   {e}: {len(v)} trades on {len({d for d, _ in v})} days, {sum(1 for _, x in v if x > 0)} winners, sum {sum(x for _, x in v):+.1f} %, mean {sum(x for _, x in v) / len(v):+.2f} %")
    print("t", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
