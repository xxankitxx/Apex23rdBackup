"""s04: what each extra member ADDS (its trades taken while the leader is silent) and COSTS (leader trades lost because
the account is occupied), behind three leaders, split by day type. Trade returns are simple sums of trade %, the day
effect is the account's compounded day %."""
from common import *

MEMBERS = ["c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "c20_9h", "fx_c20_9y", "fr_c20_9y", "pgb_c20_9y", "pm_c20_9y"]
for leader in ["c20_9y", "st15_c20_9y", TS]:
    L = acct([leader])
    print(f"\nLEADER {leader}:  {short(L)}")
    print(f"  {'member':11s} | {'EXPIRY days (4)':^58s} | {'NORMAL days (9)':^58s} | all 13")
    print(f"  {'':11s} | {'add n':>5s} {'W':>2s} {'sum%':>7s} {'lost n':>6s} {'sum%':>7s} {'day diff':>8s} {'b/w':>5s} | "
          f"{'add n':>5s} {'W':>2s} {'sum%':>7s} {'lost n':>6s} {'sum%':>7s} {'day diff':>8s} {'b/w':>5s} | {'diff':>7s} {'b/w':>5s}")
    for m in MEMBERS:
        P = acct([leader, m])
        cell = {}
        for typ, dd in (("exp", [d for d in DAYS if d in EXP]), ("norm", [d for d in DAYS if d not in EXP])):
            add, lost, diff, b, w = [], [], 0.0, 0, 0
            for d in dd:
                kp = {tkey(t): t for t in P[d]["trades"]}
                kl = {tkey(t): t for t in L[d]["trades"]}
                add += [t["ret_pct"] for k, t in kp.items() if t["src"] != leader]
                lost += [t["ret_pct"] for k, t in kl.items() if k not in kp or kp[k]["src"] != leader]
                x = P[d]["ret_day_pct"] - L[d]["ret_day_pct"]
                diff += x; b += x > 1e-9; w += x < -1e-9
            cell[typ] = (len(add), sum(v > 0 for v in add), sum(add), len(lost), sum(lost), diff, b, w)
        e, n = cell["exp"], cell["norm"]
        print(f"  {m:11s} | {e[0]:5d} {e[1]:2d} {e[2]:+7.1f} {e[3]:6d} {e[4]:+7.1f} {e[5]:+8.1f} {e[6]:2d}/{e[7]:<2d} | "
              f"{n[0]:5d} {n[1]:2d} {n[2]:+7.1f} {n[3]:6d} {n[4]:+7.1f} {n[5]:+8.1f} {n[6]:2d}/{n[7]:<2d} | {e[5] + n[5]:+7.1f} {e[6] + n[6]:2d}/{e[7] + n[7]:<2d}")
