"""s16: last checks on the two candidates before they are handed over.
P1  w["delta"] < 0 and w["vix_chg5"] <= -0.02      (a put bought after VIX fell two ticks or more in five minutes)
P2  w["dte"] == 0 and w["vix_chg15"] < -0.05       (expiry day, VIX down more than 0.05 in fifteen minutes)
(a) the whole search as ONE family: all-trades scan + expiry scan + other-days scan + side scan (2,051 conditions);
    how often does the best of them beat each candidate under within-day shuffling?
(b) is P1 only 'a put against the day's direction'? 2 x 2 with the day's move;  (c) placebo sides;
(d) halves and expiry / other days for P1;  (e) the novel c20-family entries;  (f) overlap of P1 and P2;
(g) the account with P1, with P2 and with both, exactly as defined."""
import numpy as np
import pandas as pd
from common import lab, slim, book, conditions, perm_returns, describe
from acct import run, base

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 80)
c = book("c20_9y")
r = c.ret_pct.to_numpy()
pe = (c.rr == "PE").to_numpy()
exp = (c.dte_in == 0).to_numpy()
v5 = c.w_vix_chg5.astype(float).to_numpy()
v15 = c.w_vix_chg15.astype(float).to_numpy()
P1 = pe & (v5 <= -0.02)
P2 = exp & (v15 < -0.05)
print("P1 on c20_9y:", describe(P1, c), " P2:", describe(P2, c))

# (a) one family
M, lab_ = [], []
conds = conditions(c)
for label, it, op, th, mask in conds:
    M.append(mask); lab_.append("all | " + label)
    M.append(mask & pe); lab_.append("PE | " + label)
    M.append(mask & ~pe); lab_.append("CE | " + label)
for nm, sub in (("expiry", exp), ("other days", ~exp)):
    cs = c[sub].reset_index(drop=True)
    idx = np.where(sub)[0]
    for label, it, op, th, mask in conditions(cs):
        full = np.zeros(len(c), bool)
        full[idx] = mask
        M.append(full); lab_.append(f"{nm} | {label}")
M = np.array(M, dtype=float)
P = perm_returns(c, 3000, 11)
sums = P @ M.T
obs = M @ r
mu, sd = sums.mean(axis=0), sums.std(axis=0)
n = M.sum(axis=1)
days = np.array([c.day[m.astype(bool)].nunique() for m in M])
elig = (n >= 8) & (days >= 4) & (sd > 1e-9)
Z = (sums[:, elig] - mu[elig]) / sd[elig]
minz = Z.min(axis=1)
zo = (obs[elig] - mu[elig]) / sd[elig]
print(f"\n(a) the search as one family: {len(M)} conditions, {int(elig.sum())} of them block >= 8 trades on >= 4 days")
print("    best z in the real data:", round(float(zo.min()), 2), "=", np.array(lab_)[elig][int(zo.argmin())], "; 5 % critical value of the best z:", round(float(np.quantile(minz, 0.05)), 2),
      "; median best z under shuffling:", round(float(np.median(minz)), 2))
for nm, m in (("P1", P1), ("P2", P2)):
    s = P[:, m].sum(axis=1)
    z = (r[m].sum() - s.mean()) / s.std()
    print(f"    {nm}: z {z:+.2f}; single-test shuffle p {(s <= r[m].sum() + 1e-12).mean():.4f}; share of shuffles whose BEST condition is at least this good: {(minz <= z + 1e-12).mean():.3f}")

# (b) a put against the day's direction?
dm = c.w_day_move_vs_strad.astype(float).to_numpy()
print("\n(b) puts only: VIX fell (<= -0.02) x the day's net move is against the put (day_move_vs_strad < 0)")
for a_nm, a in (("VIX fell", v5 <= -0.02), ("VIX not", v5 > -0.02)):
    for b_nm, b in (("day against the put", dm < 0), ("day with the put", dm >= 0)):
        g = c[pe & a & b]
        print(f"    {a_nm:8s} & {b_nm:19s}: n {len(g):2d}  {int((g.ret_pct > 0).sum()):2d}W  mean {g.ret_pct.mean():+6.1f}  sum {g.ret_pct.sum():+7.1f}")
m300 = c.w_mv300.astype(float).to_numpy()
print("    puts, VIX fell: spot over the same five minutes rose (a bounce):", int((pe & (v5 <= -0.02) & (m300 > 0)).sum()), "trades,",
      int((c[pe & (v5 <= -0.02) & (m300 > 0)].ret_pct > 0).sum()), "W; fell:", int((pe & (v5 <= -0.02) & (m300 <= 0)).sum()), "trades,",
      int((c[pe & (v5 <= -0.02) & (m300 <= 0)].ret_pct > 0).sum()), "W")

# (c) placebo sides and mirror
print("\n(c) the same VIX condition on the other side, and the mirror image")
for nm, m in (("CE and vix_chg5 <= -0.02", ~pe & (v5 <= -0.02)), ("CE and vix_chg5 >= 0.02", ~pe & (v5 >= 0.02)), ("PE and vix_chg5 >= 0.02", pe & (v5 >= 0.02)),
              ("PE and vix_chg5 <= -0.02 (P1)", P1)):
    s = P[:, m].sum(axis=1)
    d = describe(m, c)
    print(f"    {nm:30s}: n {d['n']:2d} on {d['days']:2d} days  {d['win']}W/{d['lose']}L  sum {d['sum']:+7.1f}  mean {d['mean']:+6.2f}  shuffle p {(s <= r[m].sum() + 1e-12).mean():.4f}")

# (d) halves
dl = sorted(c.day.unique())
print("\n(d) P1 by part of the sample")
for nm, sub in (("first 6 sessions", c.day.isin(dl[:6]).to_numpy()), ("last 7 sessions", c.day.isin(dl[6:]).to_numpy()), ("expiry days", exp), ("other days", ~exp)):
    m = P1 & sub
    s = P[:, m].sum(axis=1)
    b, k = c[m], c[sub & ~P1]
    print(f"    {nm:17s}: blocked {len(b):2d} ({int((b.ret_pct > 0).sum())}W) sum {b.ret_pct.sum():+7.1f} | kept {len(k):2d} ({int((k.ret_pct > 0).sum())}W) mean {k.ret_pct.mean():+6.1f} | shuffle p {(s <= r[m].sum() + 1e-12).mean():.4f}")
print("    P1 by day:", "  ".join(f"{d[5:]} {int(P1[g.index].sum())}:{g.ret_pct[P1[g.index]].sum():+.0f}" for d, g in c.groupby("day")))

# (e) novel entries of the family
df = slim()
fam = df[df.family.isin(["c20", "c20_twin"]) & (df.book != "c20_9y")].copy()
ctrig = {(d, s): g.trigger_t.to_numpy() for (d, s), g in c.groupby(["day", "rr"])}
fam["novel"] = [ctrig.get((d, s)) is None or np.abs(ctrig[(d, s)] - t).min() > 180 for d, s, t in zip(fam.day, fam.rr, fam.trigger_t)]
nv = fam[fam.novel].copy()
nv["slot"] = (nv.trigger_t // 120).astype(int)
ent = nv.groupby(["day", "rr", "slot"]).agg(ret=("ret_pct", "mean"), v5=("w_vix_chg5", "mean"), v15=("w_vix_chg15", "mean"), dte=("dte_in", "first")).reset_index()
e1 = ((ent.rr == "PE") & (ent.v5 <= -0.02)).to_numpy()
e2 = ((ent.dte == 0) & (ent.v15 < -0.05)).to_numpy()
print(f"\n(e) {len(ent)} distinct entries that other c20-family books took and c20_9y did not (mean {ent.ret.mean():+.2f}, {int((ent.ret > 0).sum())}W)")
for nm, e in (("P1", e1), ("P2", e2)):
    b, k = ent[e], ent[~e]
    print(f"    {nm}: n {len(b)} on {b.day.nunique()} days, {int((b.ret > 0).sum())}W/{int((b.ret <= 0).sum())}L, mean {b.ret.mean():+.2f} | the rest: n {len(k)}, {int((k.ret > 0).sum())}W, mean {k.ret.mean():+.2f}")

# (f) overlap
print("\n(f) overlap on c20_9y: P1", int(P1.sum()), " P2", int(P2.sum()), " both", int((P1 & P2).sum()), " either", int((P1 | P2).sum()),
      "; either: ", describe(P1 | P2, c))

# (g) the account
print("\n(g) the live account"); lab.summary(base(), show=True)
E1 = 'w["delta"] < 0 and w["vix_chg5"] <= -0.02'
E2 = 'w["dte"] == 0 and w["vix_chg15"] < -0.05'
for nm, e in (("P1", E1), ("P2", E2), ("P1 or P2", f"({E1}) or ({E2})")):
    print(f"\n  --- {nm}: block if {e}")
    x = run(e, show=True)
    b = x["blk"]
    print(f"  account {x['sum_new']:+.1f} (baseline {x['sum_old']:+.1f}), trades {x['trades']}, {x['winners']}W/{x['losers']}L, days up {x['days_up']}, worst day {x['worst']:+.1f}, "
          f"without best day {x['wo_best']:+.1f}; removes {b['n']} of the baseline account's trades ({b['win']}W/{b['lose']}L, {b['sum']:+.0f} %, {b['days']} days)")
    d = x["by_day_diff"]
    print("  last five sessions (9-16 Nov) change:", round(sum(v for k, v in d.items() if k >= "2026-11-09"), 1), "; without 27 Oct:", round(sum(v for k, v in d.items() if k != "2026-10-27"), 1))
