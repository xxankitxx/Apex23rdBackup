"""s14: checks on the one near-miss: the engine's thrust books (thr_sis, thr_hw, session before expiry only) admitted
behind the live pool only when the account has been flat >= N minutes.
 1. finer threshold scan (plateau or spike?)
 2. lab.compare / lab.summary for N = 60
 3. each book alone, in front or behind
 4. a randomisation test: the same number of thrust trades per day, picked at random among the thrust triggers that
    arrive while the LIVE account is flat (any idle time), 2,000 times. Does "idle >= 60" beat "any flat moment"?
 5. what the day looked like at the five admitted triggers (a few photograph items)"""
import random

import common as C
from common import lab

THR = ["thr_sis", "thr_hw"]
B = lab.books_by_day()


def gate(n):
    return lambda w, t, trig, taken: C.idle_min(w, trig, taken) >= n


print("1. threshold scan, pool + thr_sis + thr_hw")
nvar = 0
for n in [40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 100]:
    C.acct(f"idle>={n}", THR, gate(n), show_days=True)
    nvar += 1
print("variants:", nvar)

print("\n2. N = 60 through lab.compare (20,000 sign flips) and lab.summary")
o = C.acct("idle>=60", THR, gate(60), quiet=True)
lab.compare(o["res"], C.base())
lab.summary(o["res"], show=True)
taken_keys = {}
for d, r in sorted(o["res"].items()):
    for t in r["trades"]:
        if t["src"] in THR:
            taken_keys.setdefault(d, []).append((t["src"], t["t_in"]))
print("   admitted thrust trades per day:", {d: len(v) for d, v in taken_keys.items()})

print("\n3. each book alone and the order")
C.acct("thr_sis behind, idle>=60", ["thr_sis"], gate(60))
C.acct("thr_hw behind, idle>=60", ["thr_hw"], gate(60))
C.acct("thr_hw, thr_sis behind, idle>=60", ["thr_hw", "thr_sis"], gate(60))
C.acct("thr_sis, thr_hw IN FRONT, idle>=60", THR, gate(60), front=True)

print("\n4. randomisation: same count per day, random thrust triggers that arrive while the live account is flat")
base = C.base()
cands = {}
for d in sorted(C.D1):
    busy = [(float(t["trigger_t"]), float(t["t_out"])) for t in base[d]["trades"]]
    c = []
    for b in THR:
        for t in (B[d].get(b) or {}).get("trades") or []:
            trig = float(t.get("trigger_t") or t["t_in"])
            if not any(a <= trig < z for a, z in busy):
                c.append((b, t["t_in"]))
    cands[d] = c
    print(f"   {d}: thrust triggers in flat time {len(c)} of {sum(len((B[d].get(b) or {}).get('trades') or []) for b in THR)}; to pick {len(taken_keys.get(d, []))}")
rnd = random.Random(11)
obs = o["diff"]
n_perm, hits, sims = 2000, 0, []
for _ in range(n_perm):
    chosen = set()
    for d, c in cands.items():
        k = min(len(taken_keys.get(d, [])), len(c))
        for b, tin in rnd.sample(c, k):
            chosen.add((b, tin))

    def admit(trig, m, t, taken, books, chosen=chosen):
        if m["book"] in THR:
            return None if (m["book"], t["t_in"]) in chosen else "not picked"
        return None
    res = lab.account(members=lab.LIVE_POOL + THR, admit=admit, days=sorted(C.D1))
    diff = sum(res[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in res)
    sims.append(diff)
    hits += diff >= obs - 1e-9
sims.sort()
print(f"   observed diff {obs:+.1f}; random picks: median {sims[len(sims) // 2]:+.1f}, 5 % {sims[int(0.05 * n_perm)]:+.1f}, 95 % {sims[int(0.95 * n_perm)]:+.1f}, "
      f"share of random picks >= observed: {hits / n_perm:.3f}; share of random picks > 0: {sum(v > 0 for v in sims) / n_perm:.2f}")

print("\n5. the admitted triggers: a few photograph items")
ITEMS = ["mins_open", "er_day", "dir60", "regime", "regime_with", "vwap_side_with", "fut_buildup", "fut_buildup_with", "day_move", "pos_dir",
         "prem_chg5_pct", "iv_vs_med", "theta_pct", "range60", "fires30_same", "fires30_other", "last_fire_other_s", "bn60", "fn60", "wmove60"]
for d, keys in taken_keys.items():
    for b, tin in keys:
        t = next(x for x in B[d][b]["trades"] if x["t_in"] == tin)
        w = t.get("weather_trig") or {}
        print(f"   {d[5:]} {b} {t['time_in']} {t['rr']} {t['ret_pct']:+.1f} %: " + ", ".join(f"{k}={w.get(k)}" for k in ITEMS))
