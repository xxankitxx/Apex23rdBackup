"""s07: the failed-break class as it would be handed over (rev_fbreak.Strategy and StrategyLoose), through
lab.play_class on the normal fast days (the class returns None on an expiry day before it reads anything, so the four
expiry fast days add no trade), then pooled BEHIND and AHEAD of the live pool with lab.account / lab.compare.
Also: the previous-day levels file against the recorded spot (a check for idea C), and the older-sessions result of the
failed break by quarter."""
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_fbreak as FB  # noqa: E402
from apex import fastlab as FL  # noqa: E402

lab = R.lab

if __name__ == "__main__":
    days = R.days(normal_only=True)
    res = R.run({"fbreak": FB.Strategy, "fbreak_loose": FB.StrategyLoose}, days)
    pickle.dump(res, open(os.path.join(R.HERE, "out_s07.pkl"), "wb"))
    for n, r in res.items():
        print(R.line(n, r))
        for d in sorted(r):
            for t in r[d]:
                print(f"    {d} {t['t_in']}-{t['t_out']} {t['side']} {int(t['K'])} in {t['e']:.1f} out {t['x']:.1f} "
                      f"{t['ret']:+6.1f}% peak {t['peak']:+5.1f}% {t['why']:5s} | {t['tag']}")
    print("\nthe live account today:")
    lab.summary(R.baseline(), show=True)
    for n, r in res.items():
        for first in (False, True):
            print(f"\n{n} pooled {'AHEAD of' if first else 'BEHIND'} the five c20 books:")
            P = R.pooled(r, n, show=True, first=first)
            print(f"  took {P['taken']} of its {sum(len(v) for v in r.values())} trades on {P['taken_days']} days, {P['taken_win']} winners, "
                  f"their sum {P['taken_sum']:+.1f} %; account without its best day {P['ex_best_new']:+.1f} "
                  f"(baseline {lab.summary(R.baseline())['sum_without_best_day']:+.1f})")
            for d in sorted(P["new"]):
                for t in P["new"][d]["trades"]:
                    if t["src"] == n:
                        print(f"     {d} {t.get('time_in', '')} {t['rr']} {t['ret_pct']:+.1f}%")

    # idea C's levels: the engine's day_levels.json against the recorded spot of the SAME discovery day
    import json
    J = json.load(open(R.LEVELS_PATH, encoding="utf-8"))
    print("\nprevious-day levels file vs the recorded spot (same day; discovery days only):")
    for d in R.days():
        if d not in J:
            print(f"  {d}: not in day_levels.json")
            continue
        sp = FL.load_day(d)["sis"][:, 2].astype(float)
        sp = sp[np.isfinite(sp)]
        print(f"  {d}: file hi/lo/close {J[d]['hi']:.0f}/{J[d]['lo']:.0f}/{J[d]['close']:.0f}   spot panel {sp.max():.0f}/{sp.min():.0f}/{sp[-1]:.0f}")

    # the older sessions by quarter (s05, batch 1 and 2)
    for fn, names in (("out_s05_hist.pkl", ["A0_day_extreme"]), ("out_s05_hist2.pkl", ["A_m10", "A_loose"])):
        st = pickle.load(open(os.path.join(R.HERE, fn), "rb"))
        S = {d: v for d, v in st["done"].items() if v is not None}
        for n in names:
            print(f"\nolder sessions, {n}, by quarter: n, sessions with an event, points after 30 min, model first-touch %, % of trades > 0")
            q = {}
            for d in sorted(S):
                k = f"{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}"
                for x in S[d]["ev"].get(n, []):
                    if x["ft"] is not None:
                        q.setdefault(k, []).append((d, x))
            for k in sorted(q):
                ev = q[k]
                print(f"  {k}: n {len(ev):3d} days {len({d for d, _ in ev}):3d}  pts30 {np.mean([x['pts30'] for _, x in ev]):+6.1f}  "
                      f"ft {np.mean([x['ft'] for _, x in ev]):+6.2f}  {100 * np.mean([x['ft'] > 0 for _, x in ev]):3.0f}%")
            bl = [x for d in S for x in S[d]["blind"] if x["ft"] is not None]
            print(f"  blind buy: ft {np.mean([x['ft'] for x in bl]):+.2f} %, {100 * np.mean([x['ft'] > 0 for x in bl]):.0f}% of trades > 0, "
                  f"pts30 > 0 on {100 * np.mean([x['pts30'] > 0 for x in bl]):.0f}%")
