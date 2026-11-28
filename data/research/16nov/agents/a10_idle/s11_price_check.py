"""s11: is the price source of the preempt simulation sound? The cut price is the first live bid from one second after the
c20 trigger, read from the fastlab day cache. Check 1: for every recorded trade of a few books, the cache's bid / ask at
the recorded entry and exit seconds against the recorded entry / exit prices. Check 2: list every cut of one filler.

    py -3.13 -B data/research/16nov/agents/a10_idle/s11_price_check.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idle_lib as IL  # noqa: E402
from idle_lib import lab  # noqa: E402


def quote(day, strike, rr, t):
    P = IL.prices(day)
    if P is None:
        return None, None
    t_open, K, opt = P
    j = np.where(K == int(round(float(strike))))[0]
    i = int(round(t - t_open))
    if not len(j) or i < 0 or i >= opt.shape[0]:
        return None, None
    c = 0 if rr == "CE" else 1
    b, a = float(opt[i, j[0], c, 0]), float(opt[i, j[0], c, 1])
    return (b if np.isfinite(b) else None), (a if np.isfinite(a) else None)


def main():
    B = lab.books_by_day()
    for book in ("lvl_trail_re", "t28_fill", "c20_9y"):
        de, dx, n, miss, inside_e, inside_x = [], [], 0, 0, 0, 0
        for day in lab.DISCOVERY:
            if IL.prices(day) is None:
                continue
            for t in B[day][book]["trades"]:
                n += 1
                b, a = quote(day, t["strike"], t["rr"], t["t_in"])
                b2, a2 = quote(day, t["strike"], t["rr"], t["t_out"])
                if None in (b, a, b2, a2):
                    miss += 1
                    continue
                de.append(100.0 * (t["entry"] - 0.5 * (a + b)) / t["entry"])
                dx.append(100.0 * (t["exit"] - 0.5 * (a2 + b2)) / t["exit"])
                inside_e += b - 0.5 <= t["entry"] <= a + 0.5
                inside_x += b2 - 0.5 <= t["exit"] <= a2 + 0.5
        de, dx = np.array(de), np.array(dx)
        print(f"{book}: {n} trades, {miss} without a cache quote at entry or exit. recorded entry minus cache mid: median {np.median(de):+.2f} %, "
              f"median abs {np.median(np.abs(de)):.2f} %, 90th pct abs {np.percentile(np.abs(de), 90):.2f} %; inside bid-ask (+-0.5) {inside_e}/{len(de)}. "
              f"exit: median {np.median(dx):+.2f} %, median abs {np.median(np.abs(dx)):.2f} %, 90th {np.percentile(np.abs(dx), 90):.2f} %; inside {inside_x}/{len(dx)}")
    print("\nevery cut of filler lvl_trail_re under the preempt rule (own = what the book's own exit made later):")
    pre = IL.sim_preempt(["lvl_trail_re"])
    tot_c = tot_o = 0.0
    for d in sorted(pre):
        for t in pre[d]["trades"]:
            if t.get("cut"):
                tot_c += t["ret_pct"]
                tot_o += t["own_ret_pct"]
                nxt = [c for c in pre[d]["trades"] if c["src"] in lab.LIVE_POOL and abs(c["trigger_t"] - t["t_out"]) < 1.5]
                c = nxt[0] if nxt else None
                print(f"  {d} {IL.hhmm(t['trigger_t'])} {t['rr']} {int(t['strike'])} entry {t['entry']:.1f} cut at {IL.hhmm(t['t_out'])} bid {t['exit']:.1f} "
                      f"= {t['ret_pct']:+.1f} % (own exit {t['own_ret_pct']:+.1f} %)"
                      + (f"  -> c20 {c['src']} {c['rr']} {int(c['strike'])} {c['ret_pct']:+.1f} %" if c else ""))
    print(f"  cut trades: sold for {tot_c:+.1f} % in all; their own exits made {tot_o:+.1f} %")
    print("no_price cases:", {d: pre[d]["counts"]["no_price"] for d in pre if pre[d]["counts"]["no_price"]})


if __name__ == "__main__":
    main()
