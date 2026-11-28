"""s07: SQ2 (tight 15-minute box broken with the day) looked at from every side that could sink it.
 1. its trades with the day-state at the signal        2. against random-minute controls (also idle minutes only)
 3. what the day's direction adds (with / against / any)   4. the account: behind the pool, and as a tier-2 filler
 5. three day-state conditions written before looking (S1 trend efficiency, S2 sisters agree, S3 outer third of the range)
 6. two other exit ladders                             7. by hour, by day type, by sessions to expiry
Fast path (vec.py), checked equal to the class in s06."""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import numpy as np
import runlib as R
import slim
import vec
import ctl
import tbase
from runlib import lab

PS = {d: vec.prep(d) for d in slim.days()}
for d, P in PS.items():
    R.EXPIRY_OF[d] = P["L"].expiry
DTE = {"2026-10-19": 0, "2026-10-21": 4, "2026-10-26": 1, "2026-10-27": 0, "2026-10-29": 3, "2026-11-03": 0, "2026-11-04": 3,
       "2026-11-06": 1, "2026-11-09": 0, "2026-11-11": 4, "2026-11-12": 3, "2026-11-13": 2}


def run(keep=None, p_by=None, rearm=900, **kw):
    out = {}
    for d, P in PS.items():
        ev, _ = vec.sq2_events(P, **kw)
        k = (lambda i, side, P=P: keep(P, i, side)) if keep else None
        p = (p_by or {}).get("expiry" if P["dte0"] else "normal")
        out[d] = vec.seq(P, ev, rearm=rearm, keep=k, p=p)
    return out


def brief(name, tr, pool=True):
    s = R.stats(tr)
    txt = (f"{name:<26} trades {s['n']:3d} days {s['days']:2d} up {s['days_up']:2d} win {100 * s['wins'] / max(s['n'], 1):3.0f} % mean {s['mean']:+5.2f} "
           f"tsum {s['tsum']:+7.1f} day-sum {s['dsum']:+7.1f} w/o best {s['dsum_xbest']:+7.1f} normal {s['norm']:+7.1f} expiry {s['exp']:+7.1f}")
    if pool:
        a, c, _ = R.pooled(tr, "a15_sq2", show=False)
        b, c2, _ = R.pooled_tier2(tr, "a15_sq2", show=False)
        txt += (f" | behind {c['sum_diff']:+7.1f} ({c['better']}/{c['worse']}) took {a['mine_n']:2d} | tier-2 {c2['sum_diff']:+7.1f} "
                f"({c2['better']}/{c2['worse']}) took {b['mine_n']:2d}, {b['takeovers']} t/o")
    print(txt, flush=True)
    return s


base = run()
print("1. the default SQ2's trades and the day-state at the signal second")
for d in sorted(base):
    P = PS[d]
    for t in base[d]:
        i = t["i_sig"]
        sg = 1 if t["side"] == "CE" else -1
        print(f"   {d} dte{DTE[d]} {t['t_in']}-{t['t_out']} {t['side']} {int(t['K'])} {t['ret']:+6.1f} % peak {t['peak']:+5.1f} {t['why']:<10} "
              f"day {P['fs'][i] - P['open']:+5.0f} er_day {P['er_day'][i]:.2f} pos {P['pos'][i]:.2f} sisters {'agree' if P['sis'][i] == sg else 'no'}")

print("\n2. against random-minute controls on the same sessions (4,000 draws)")
ctl.show("sq2", base, 45 * 60, 315 * 60, 300 * 60)
for mode in ("dir", "blind"):
    c = ctl.control(base, 45 * 60, 315 * 60, 300 * 60, mode, idle_only=True)
    print(f"   idle minutes only, {mode}: control {c['ctl_mean']:+.1f} +/- {c['ctl_sd']:.1f}, z {c['z']:+.2f}, p {c['p']:.3f}")
nrm = {d: v for d, v in base.items() if d not in lab.EXPIRY}
exp = {d: v for d, v in base.items() if d in lab.EXPIRY}
ctl.show("sq2 normal", nrm, 45 * 60, 315 * 60, 300 * 60)
ctl.show("sq2 expiry", exp, 45 * 60, 315 * 60, 300 * 60)

print("\n3. what the day's direction adds: the same tight-box break with the day, against it, either way")
for mode in ("with", "against", "any"):
    brief(f"C=0.6 {mode}", run(mode=mode))
for mode in ("with", "against", "any"):
    brief(f"no tightness, {mode}", run(mode=mode, C=9.9))

print("\n4. the account (13 sessions, live alone +935.5): pooled behind the live pool, and as a tier-2 filler")
R.pooled(base, "a15_sq2")
R.pooled_tier2(base, "a15_sq2")
for kw in (dict(W=600), dict(W=600, C=0.5), dict(W=600, C=0.7), dict(C=0.5), dict(C=0.7), dict(C=0.8), dict(W=1200), dict(G=30), dict(G=120),
           dict(BUF=2.0), dict(M0=0.0), dict(M0=0.003)):
    brief(" ".join(f"{k}={v}" for k, v in kw.items()), run(**kw))
print("   normal days only / expiry days only (default):")
brief("default, normal days", nrm)
brief("default, expiry days", exp)

print("\n5. three day-state conditions, written before looking (a signal is taken only if the condition holds)")
S = {"S1 er_day >= 0.30": lambda P, i, side: P["er_day"][i] >= 0.30,
     "S2 sisters agree": lambda P, i, side: P["sis"][i] == (1 if side == "CE" else -1),
     "S3 outer third of range": lambda P, i, side: (P["pos"][i] >= 2 / 3) if side == "CE" else (P["pos"][i] <= 1 / 3)}
for name, f in S.items():
    brief(name, run(keep=f))
    flag = {d: [not f(PS[d], t["i_sig"], t["side"]) for t in base[d]] for d in base}
    blk = [t["ret"] for d in base for t, b in zip(base[d], flag[d]) if b]
    obs = sum(blk)
    rnd = random.Random(7)
    hits = 0
    for _ in range(5000):
        s = 0.0
        for d in base:
            k = sum(flag[d])
            if k:
                s += sum(rnd.sample([t["ret"] for t in base[d]], k))
        hits += s <= obs + 1e-12
    print(f"      refuses {len(blk)} of the default's trades ({sum(v <= 0 for v in blk)} losers, {sum(v > 0 for v in blk)} winners, sum {obs:+.1f}); "
          f"shuffle p {hits / 5000:.3f}")

print("\n6. other exit ladders (default entry)")
tight = {"normal": dict(tbase.PN, sl=0.12, trail=30.0, hold=3600), "expiry": dict(tbase.PX, sl=0.12, trail=20.0, hold=900)}
loose = {"normal": dict(tbase.PN, sl=0.15, trail=60.0, hold=5400), "expiry": dict(tbase.PX, sl=0.15, trail=35.0, hold=1800)}
nolock = {"normal": dict(tbase.PN, be=9.9, gb=9.9), "expiry": dict(tbase.PX, be=9.9, gb=9.9)}
brief("default ladder", base)
brief("tight: sl 12, trail 30/20", run(p_by=tight))
brief("loose: trail 60/35, 30 min", run(p_by=loose))
brief("no BE / give-back lock", run(p_by=nolock))

print("\n7. the default by hour, by day type, by sessions to expiry")
allt = [t for d in base for t in base[d]]
for h0 in (45, 105, 165, 225, 285):
    v = [t["ret"] for t in allt if h0 * 60 <= t["i_sig"] < (h0 + 60) * 60]
    if v:
        print(f"   {vec.hm(h0 * 60)}-{vec.hm((h0 + 60) * 60)}  {len(v):2d} trades, {sum(x > 0 for x in v)} winners, sum {sum(v):+7.1f}, mean {np.mean(v):+5.1f}")
for k in (0, 1, 2, 3, 4):
    v = [t["ret"] for t in allt if DTE[t["day"]] == k]
    ds = sorted({t["day"][5:] for t in allt if DTE[t["day"]] == k})
    if v:
        print(f"   {k} sessions to expiry ({', '.join(ds)}): {len(v):2d} trades, {sum(x > 0 for x in v)} winners, sum {sum(v):+7.1f}, mean {np.mean(v):+5.1f}")
for side in ("CE", "PE"):
    v = [t["ret"] for t in allt if t["side"] == side]
    print(f"   {side}: {len(v):2d} trades, {sum(x > 0 for x in v)} winners, sum {sum(v):+7.1f}")
v = sorted((t["ret"] for t in allt), reverse=True)
print(f"   trade-sum {sum(v):+.1f}; without the best trade {sum(v[1:]):+.1f}; without the best two {sum(v[2:]):+.1f}; without the best three {sum(v[3:]):+.1f}")
R.save(base, "out_s07_sq2_default.pkl")
