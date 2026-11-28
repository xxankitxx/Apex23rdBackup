"""s05: the four charter ideas as entry rules, twin run (fastlab.run: champion contract choice and exit ladder), on the
12 discovery fastlab sessions. For each variant: trades, sessions, winners, mean trade, day-sum, day-sum without the
best day, and the live account with the book pooled BEHIND the five c20 books (lab.account / lab.compare).

    py -3.13 -B s05_run.py [set]      set = rm | ch | st | gr | base   (default: all)
"""
import sys
import time

import numpy as np

import common as C
import rules as R
import twin as TW

SETS = {
    "base": {   # yardsticks: the momentum trigger without any option-side gate
        "plain new 10-min hi/lo": lambda c: R.plain_brk(c, 600),
        "plain new 20-min hi/lo": lambda c: R.plain_brk(c, 1200),
        "plain net 10-min 25 pts": lambda c: R.plain_net(c, 25.0),
        "plain net 10-min 40 pts": lambda c: R.plain_net(c, 40.0),
    },
    "rm": {     # idea 4: the required-move test
        "RM-net  k1.0 (+10 %,10m)": lambda c: R.rm_net(c, 0.10, 10.0, 1.0),
        "RM-net  k0.75": lambda c: R.rm_net(c, 0.10, 10.0, 0.75),
        "RM-net  k1.25": lambda c: R.rm_net(c, 0.10, 10.0, 1.25),
        "RM-brk  k1.0 range": lambda c: R.rm_brk(c, 0.10, 10.0, 1.0),
        "RM-brk  k1.5 range": lambda c: R.rm_brk(c, 0.10, 10.0, 1.5),
        "RM-brk-net k0.5": lambda c: R.rm_brk_net(c, 0.10, 10.0, 0.5),
        "RM-brk-net k1.0": lambda c: R.rm_brk_net(c, 0.10, 10.0, 1.0),
    },
    "ch": {     # idea 1: cheap against delivered movement + direction
        "CH-brk rent900>=1": lambda c: R.ch_brk(c, 900, 1.0),
        "CH-brk rent600>=1": lambda c: R.ch_brk(c, 600, 1.0),
        "CH-brk rent1800>=1": lambda c: R.ch_brk(c, 1800, 1.0),
        "CH-brk rent900>=0.75": lambda c: R.ch_brk(c, 900, 0.75),
        "CH-net15 rent900>=1": lambda c: R.ch_net(c, 900, 1.0, 15.0),
        "CH-net25 rent900>=1": lambda c: R.ch_net(c, 900, 1.0, 25.0),
        "CH-brk IV<=day median": lambda c: R.ch_brk_ivlow(c),
    },
    "st": {     # idea 2: the straddle turning up
        "ST up2% of 30m low + brk": lambda c: R.st_turn(c, 2.0, 1800),
        "ST up2% + decay5 + brk": lambda c: R.st_turn(c, 2.0, 1800, decay=-5.0),
        "ST up3% of 60m low + brk": lambda c: R.st_turn(c, 3.0, 3600),
        "ST up3% 60m + decay5 + brk": lambda c: R.st_turn(c, 3.0, 3600, decay=-5.0),
        "ST up5min under open + brk": lambda c: R.st_up5(c),
    },
    "gr": {     # idea 3: gamma-rich, leaving a range, expiry day or the day before, afternoon
        "GR 30m break pm dte<=1": lambda c: R.gr_break(c, 1800, None),
        "GR 30m break pm tight1.0": lambda c: R.gr_break(c, 1800, 1.0),
        "GR 30m break pm tight0.7": lambda c: R.gr_break(c, 1800, 0.7),
        "GR 20m break pm dte<=1": lambda c: R.gr_break(c, 1200, None),
        "GR 20m break pm tight1.0": lambda c: R.gr_break(c, 1200, 1.0),
        "GR 30m break all day dte<=1": lambda c: R.gr_break(c, 1800, None, t_from=0.0),
        "GR 30m break all day tight1.0": lambda c: R.gr_break(c, 1800, 1.0, t_from=0.0),
    },
}


def run(variants, days=None, P=None, extra=None):
    out = {k: {} for k in variants}
    nsig = {k: 0 for k in variants}
    for day in (days or C.DAYS):
        c = TW.ctx(day)
        for k, fn in variants.items():
            tr, n = TW.trade(c, fn(c), tag=k, P=P(c) if P else None, extra=extra)
            out[k][day] = tr
            nsig[k] += n
    return out, nsig


def report(out, nsig, pooled=True):
    for k, by_day in out.items():
        s = TW.stats(by_day)
        sn = TW.stats({d: t for d, t in by_day.items() if d not in C.EXPIRY})
        se = TW.stats({d: t for d, t in by_day.items() if d in C.EXPIRY})
        print(TW.line(k, s) + f"  [signals {nsig[k]}]")
        print(f"   normal: {sn['trades']} tr, day-sum {sn['day_sum']:+.1f}, w/o best {sn['wo_best']:+.1f}, up/down {sn['days_up']}/{sn['days_down']} | "
              f"expiry: {se['trades']} tr, day-sum {se['day_sum']:+.1f}, up/down {se['days_up']}/{se['days_down']} | "
              + " ".join(f"{d[5:]}{v:+.0f}" for d, v in s["by_day"].items()))
        if pooled and s["trades"]:
            ps, pc, took = TW.pooled(by_day)
            print(TW.pline(ps, pc, took))
            ps, pc, took, over = TW.pooled_filler(by_day)
            print(TW.pline(ps, pc, took, "as a FILLER with take-over  ", over))
        sys.stdout.flush()


if __name__ == "__main__":
    which = sys.argv[1:] or list(SETS)
    t0 = time.time()
    for w in which:
        print(f"\n=== {w} ===", flush=True)
        out, nsig = run(SETS[w])
        for k, by_day in out.items():
            TW.save(f"s05_{w}_{list(SETS[w]).index(k)}", by_day)
        report(out, nsig)
        print(f"   [{time.time() - t0:.0f} s]", flush=True)
