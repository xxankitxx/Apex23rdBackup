"""29 Dec 2026, after the close. Two questions fixed before any result, on the 471 sessions of real option minute bars
(14 Nov 2024 to 16 Oct 2026) that research/live23dec/N uses. Cost 0.51 % a trade. Inside a minute the stop is assumed first.
BASE TRADE: break of the first 45 minutes' range (a spot minute closes outside it), first break of each side, 10:00 to 14:30,
at-the-money option bought at the next minute's open.
1 EXIT: (A) the live Opening-range plan as far as bars allow: stop -10 %, lock arms at +18 % and sells 10 % under the best
  price, else sold at 15:00 (the live Nifty stop and target are not modelled);  (B) the Pullback's plan: +20 %, -10 %, 30 minutes.
2 GO AGAIN: after a base trade that ended in profit, if within 90 minutes (and before 14:30) a spot minute closes beyond the
  furthest spot seen during that trade, buy the then at-the-money option of the same side at the next open, plan B. At most two
  more per side, each only after a winner. Judged per trade against the coin toss on the same bars (base.txt), each half apart."""
import numpy as np, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "live23dec", "N"))
exec(open("orb_grid.py", encoding="utf-8").read().split("RULES=")[0])
COST = .51
def plan_a(o, m):
    e = o[m, 0]; best = e; armed = False
    for q in range(m, 345):
        if o[q, 2] <= e * .9 and not armed: return 100 * (min(e * .9, o[q, 0]) / e - 1) if q > m else -10., q
        if armed and o[q, 2] <= best * .9: return 100 * (min(best * .9, o[q, 0]) / e - 1), q
        best = max(best, o[q, 1])
        if best >= e * 1.18: armed = True
    return 100 * (o[345, 0] / e - 1), 345
def plan_b(o, m):
    e = o[m, 0]
    for q in range(m, min(m + 30, 345)):
        if o[q, 2] <= e * .9: return -10., q
        if o[q, 1] >= e * 1.2: return 20., q
    q = min(m + 29, 345); return 100 * (o[q, 3] / e - 1), q
OUT = {}
for day in days:
    sp = arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?", (day + " 09:15", day + " 15:30")))
    if np.isfinite(sp[:, 3]).sum() < 300: continue
    ff(sp); e = EXP[day]; cache = {}
    def opt(k, r):
        if (k, r) not in cache:
            a = arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?", (e, float(k), r, day + " 09:15", day + " 15:30")))
            cache[(k, r)] = ff(a) if np.isfinite(a[:, 3]).sum() > 200 else None
        return cache[(k, r)]
    hi, lo = np.nanmax(sp[:45, 1]), np.nanmin(sp[:45, 2]); rec = {"A": [], "B": [], "againA": [], "againB": []}
    for nm, plan in (("A", plan_a), ("B", plan_b)):
        used = set(); m = 45
        while m < 315:
            c = sp[m, 3]; s = 1 if c > hi else -1 if c < lo else 0
            if s == 0 or s in used: m += 1; continue
            used.add(s); o = opt(round(c / 50) * 50, 'call' if s > 0 else 'put')
            if o is None or not o[m + 1, 0] > 5: m += 1; continue
            x, q = plan(o, m + 1); rec[nm].append(x - COST)
            prev, start, n = x, m + 1, 0
            while prev - COST > 0 and n < 2:               # go again, only after a winner
                ext = np.max(sp[start:q + 1, 1]) if s > 0 else np.min(sp[start:q + 1, 2]); t = None
                for g in range(q + 1, min(q + 91, 315)):
                    if (sp[g, 3] - ext) * s > 0: t = g; break
                if t is None: break
                o2 = opt(round(sp[t, 3] / 50) * 50, 'call' if s > 0 else 'put')
                if o2 is None or not o2[t + 1, 0] > 5: break
                prev, q2 = plan_b(o2, t + 1); rec["again" + nm].append(prev - COST); start, q, n = t + 1, q2, n + 1
            m = q + 1
    OUT[day] = (rec, e == day)
D = sorted(OUT); half = len(D) // 2; rng = np.random.default_rng(29)
def show(key, ds):
    v = [OUT[d][0][key] for d in ds]; n = sum(map(len, v))
    if not n: return "no trades"
    s = np.array([sum(t) for t in v]); c = np.array([len(t) for t in v]); i = rng.integers(0, len(v), (4000, len(v))); q = s[i].sum(1) / np.maximum(c[i].sum(1), 1)
    dd = [d for d, t in zip(ds, v) if t]
    return "trades %d lost %d (%.0f %%) | per trade %+.2f %% (%+.2f to %+.2f) | days with trades %d, losing %d | best five trades %+.0f of sum %+.0f" % (
        n, sum(x < 0 for t in v for x in t), 100 * sum(x < 0 for t in v for x in t) / n, s.sum() / n, *np.percentile(q, [2.5, 97.5]), len(dd), sum(sum(t) < 0 for t in v if t), sum(sorted(x for t in v for x in t)[-5:]), s.sum())
print("sessions", len(D), D[0], D[-1])
for key, name in (("A", "1A base trade, live lock plan"), ("B", "1B base trade, Pullback plan"), ("againA", "2 go again after a winning A"), ("againB", "2 go again after a winning B")):
    print("\n" + name); print("  all        ", show(key, D)); print("  first half ", show(key, D[:half])); print("  second half", show(key, D[half:]))
    print("  expiry days", show(key, [d for d in D if OUT[d][1]])); print("  other days ", show(key, [d for d in D if not OUT[d][1]]))
