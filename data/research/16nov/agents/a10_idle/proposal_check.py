"""proposal_check: the two proposed pools re-run with lab functions only (nothing from idle_lib), so anyone can repeat it.

  A1  lab.LIVE_POOL + ["lvl_trail_re"]   filler admitted only when w["vwap_side_with"] is True and |delta| >= 0.52
  B1  lab.LIVE_POOL + ["t28_fill"]       the same admission

Also: (1) the sessions AFTER the t28 family was designed (it was built on 28 Oct from 19-27 Oct, config.py line 391),
(2) a random-thinning control: the same NUMBER of filler trades per day admitted at random instead of by the VWAP side,
400 times, to see whether the condition does more than cut the trade count.

    py -3.13 -B data/research/16nov/agents/a10_idle/proposal_check.py
"""
import random
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

POST_DESIGN = [d for d in lab.DISCOVERY if d >= "2026-10-29"]


def admit_vwap(trig, m, t, taken, books):
    if m["book"] in lab.LIVE_POOL:
        return None                                   # the five c20 books: as today, no check
    w = t.get("weather_trig") or {}
    d = w.get("delta") if w.get("delta") is not None else t.get("delta_in")
    if d is not None and abs(float(d)) < 0.52:
        return "delta floor"
    return None if w.get("vwap_side_with") is True else "futures not on the trade's side of VWAP"


def main():
    t0 = time.time()
    base = lab.account()
    B = lab.books_by_day()
    for tag, book in (("A1", "lvl_trail_re"), ("B1", "t28_fill")):
        print(f"\n===== {tag}: lab.LIVE_POOL + ['{book}'], filler admitted when vwap_side_with is True")
        new = lab.account(members=lab.LIVE_POOL + [book], admit=admit_vwap)
        s = lab.summary(new, show=True)
        c = lab.compare(new, base, n_perm=4000)
        post = {d: c["by_day"][d] for d in POST_DESIGN}
        print(f"  sessions after the family was designed (29 Oct on, {len(post)} sessions): sum {sum(post.values()):+.1f}, better {sum(v > 0 for v in post.values())}, "
              f"worse {sum(v < 0 for v in post.values())}")
        ft = [(d, t) for d in new for t in new[d]["trades"] if t["src"] == book]
        fp = [t for d, t in ft if d in POST_DESIGN]
        print(f"  filler trades: {len(ft)} on {len({d for d, _ in ft})} days, {sum(t['pnl_rs'] > 0 for _, t in ft)} winners, sum {sum(t['ret_pct'] for _, t in ft):+.1f} %; "
              f"after the design date: {len(fp)} trades, {sum(t['pnl_rs'] > 0 for t in fp)} winners, sum {sum(t['ret_pct'] for t in fp):+.1f} %")
        n = miss = yes = 0
        for d in lab.DISCOVERY:
            for t in B[d][book]["trades"]:
                n += 1
                v = (t.get("weather_trig") or {}).get("vwap_side_with")
                miss += v is None
                yes += v is True
        print(f"  the item on the book's own {n} trades: True {yes}, False {n - yes - miss}, missing {miss}")
        # random-thinning control
        ids = {d: [(round(t.get("trigger_t") or t["t_in"]), t["key"]) for t in B[d][book]["trades"]] for d in lab.DISCOVERY}
        k = {d: sum(1 for t in B[d][book]["trades"] if (t.get("weather_trig") or {}).get("vwap_side_with") is True) for d in lab.DISCOVERY}
        rnd = random.Random(11)
        sums, hits = [], 0
        for _ in range(400):
            chosen = {d: set(rnd.sample(ids[d], k[d])) for d in lab.DISCOVERY}

            def adm(trig, m, t, taken, books, chosen=chosen):
                if m["book"] in lab.LIVE_POOL:
                    return None
                import datetime as dt
                day = dt.datetime.fromtimestamp(trig, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
                return None if (round(trig), t["key"]) in chosen[day] else "not drawn"
            r = lab.account(members=lab.LIVE_POOL + [book], admit=adm)
            v = sum(r[d]["ret_day_pct"] for d in r)
            sums.append(v)
            hits += v >= s["sum_pct"] - 1e-9
        sums.sort()
        print(f"  random thinning to the same count per day, 400 draws: account sum median {sums[200]:+.1f}, 5th-95th pct {sums[20]:+.1f} .. {sums[380]:+.1f}; "
              f"draws at or above the VWAP-side pool ({s['sum_pct']:+.1f}): {hits} of 400 (p {hits / 400:.3f}); draws above the live account (+935.5): "
              f"{sum(1 for x in sums if x > 935.5)} of 400")
        print("  t", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
