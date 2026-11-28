"""s06: the idle gate. An extra book is admitted only when the ACCOUNT has been flat for at least N minutes
(since its last exit, or since 09:15 when it has not traded yet). Known at the trigger: the account's own earlier
trades and the clock. Books x thresholds, and groups of books under one gate."""
import common as C
from common import lab

BOOKS = ["thr_sis", "thr_hw", "orbfade", "fade20", "fade60", "fade3x", "fade60x", "fade_switch", "fade_switch_r002",
         "straddle_spike", "premium_momentum"]
NS = [0, 15, 30, 45, 60, 75, 90, 120, 150, 180]


def gate(n):
    return lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= n


n_var = 0
print("diff of the account sum against the live account (+935.5), by idle threshold in minutes; cells: diff / extra trades taken / better-worse days")
print(f"{'book':18s}" + "".join(f"{n:>17d}" for n in NS))
keep = {}
for b in BOOKS:
    cells = []
    for n in NS:
        o = C.acct(f"{b} idle>={n}", [b], gate(n), quiet=True)
        keep[(b, n)] = o
        n_var += 1
        cells.append(f"{o['diff']:+7.0f}/{o['extra_n']:3d}/{o['better']}-{o['worse']}")
    print(f"{b:18s}" + "".join(f"{c:>17s}" for c in cells))

print("\ngroups under ONE gate")
GROUPS = {"thr_sis+thr_hw": ["thr_sis", "thr_hw"],
          "council non-pullback (thr_sis, thr_hw, orbfade, fade3x)": ["thr_sis", "thr_hw", "orbfade", "fade3x"],
          "all council fades+thrusts (7)": ["thr_sis", "thr_hw", "orbfade", "fade3x", "fade60x", "fade20", "fade60"],
          "orbfade+fade3x": ["orbfade", "fade3x"]}
for gname, books in GROUPS.items():
    cells = []
    for n in NS:
        o = C.acct(f"{gname} idle>={n}", books, gate(n), quiet=True)
        keep[(gname, n)] = o
        n_var += 1
        cells.append(f"{o['diff']:+7.0f}/{o['extra_n']:3d}/{o['better']}-{o['worse']}")
    print(f"{gname[:40]:40s}" + "".join(f"{c:>15s}" for c in cells))
print("variants in this script:", n_var)

print("\ndetail of the interesting cells")
for key in [("thr_sis", 60), ("thr_hw", 60), ("thr_sis+thr_hw", 60), ("thr_sis+thr_hw", 45), ("thr_sis+thr_hw", 75), ("thr_sis+thr_hw", 90),
            ("council non-pullback (thr_sis, thr_hw, orbfade, fade3x)", 60), ("all council fades+thrusts (7)", 60), ("orbfade", 0), ("orbfade", 30)]:
    o = keep[key]
    print(f"\n{key}: diff {o['diff']:+.1f} (w/o best day {o['diff_wo_best']:+.1f}), better {o['better']}, worse {o['worse']}, p {o['p']:.2f}, extra {o['extra_n']} "
          f"(W {o['extra_w']}) on {o['extra_days']} days, c20 trades {o['c20']}")
    print("   by day:", {d[5:]: v for d, v in o["by_day"].items() if abs(v) > 0.05})
    for d, r in sorted(o["res"].items()):
        for t in r["trades"]:
            if t["src"] not in lab.LIVE_POOL:
                print(f"   {d[5:]} {t['src']:9s} {t['time_in']} -> {t['time_out']} {t['rr']} {int(t['strike'])} {t['ret_pct']:+6.1f} %  {t['reason']}")
