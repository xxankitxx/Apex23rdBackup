"""s10: the candidate 'a PUT bought while VIX fell over the last five minutes' (t['rr'] == 'PE' and w['vix_chg5'] < 0).
(a) the trades; (b) dose-response of the VIX change signed for the option bought; (c) leave-one-day-out, halves,
expiry / other days; (d) NOVEL entries: trades of the other c20-family books (older siblings, twins with another entry
rule) that c20_9y did NOT take, which is the nearest thing to fresh data inside the 13 sessions."""
import numpy as np
import pandas as pd
from common import slim, book, perm_returns

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
df = slim()
c = book("c20_9y")
P = perm_returns(c, 5000, 7)
r = c.ret_pct.to_numpy()
pe = (c.rr == "PE").to_numpy()
v5 = c.w_vix_chg5.astype(float).to_numpy()
m = pe & (v5 < 0)

x = c[m].copy()
x["hm"] = x.sod_in.apply(lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}")
print("(a) the 23 trades:")
print(x[["day", "hm", "dte_in", "ret_pct", "reason", "w_vix_chg5", "w_vix_chg15", "w_vix_chg30", "w_mv300", "w_mv60", "w_strad_state", "w_opt_iv_chg5"]].round(2).to_string(index=False))

print("\n(b) dose-response. x = VIX change over 5 min signed FOR the option bought (put: +chg, call: -chg); quintiles of x:")
sx = np.where(pe, v5, -v5)
q = pd.qcut(pd.Series(sx), 5, labels=False, duplicates="drop")
for k, g in c.groupby(q.to_numpy()):
    print(f"   q{int(k) + 1}: x {sx[g.index].min():+.2f}..{sx[g.index].max():+.2f}  n {len(g)}  {int((g.ret_pct > 0).sum())}W  mean {g.ret_pct.mean():+.1f}  sum {g.ret_pct.sum():+.1f}")
print("   puts only, by vix_chg5 bucket:")
for lo, hi in ((-9, -0.05), (-0.05, -0.02), (-0.02, 0), (0, 0.0001), (0.0001, 0.03), (0.03, 9)):
    g = c[pe & (v5 >= lo) & (v5 < hi)]
    if len(g):
        print(f"     [{lo:+.2f}, {hi:+.2f}): n {len(g):2d}  {int((g.ret_pct > 0).sum())}W  mean {g.ret_pct.mean():+6.1f}  sum {g.ret_pct.sum():+7.1f}")
print("   calls only, by vix_chg5 bucket:")
for lo, hi in ((-9, -0.05), (-0.05, -0.02), (-0.02, 0), (0, 0.0001), (0.0001, 0.03), (0.03, 9)):
    g = c[~pe & (v5 >= lo) & (v5 < hi)]
    if len(g):
        print(f"     [{lo:+.2f}, {hi:+.2f}): n {len(g):2d}  {int((g.ret_pct > 0).sum())}W  mean {g.ret_pct.mean():+6.1f}  sum {g.ret_pct.sum():+7.1f}")

print("\n(c) robustness of 'PE and vix_chg5 < 0' on c20_9y")
days = sorted(c.day.unique())
for d in days:
    mm = m & (c.day != d).to_numpy()
    b = c[mm]
    print(f"   without {d}: n {len(b)}, {int((b.ret_pct > 0).sum())}W, sum {b.ret_pct.sum():+.1f}")
for nm, sub in (("first 6 sessions", c.day.isin(days[:6]).to_numpy()), ("last 7 sessions", c.day.isin(days[6:]).to_numpy()),
                ("expiry days", (c.dte_in == 0).to_numpy()), ("other days", (c.dte_in > 0).to_numpy()),
                ("before 11:30", (c.sod_in < 11.5 * 3600).to_numpy()), ("after 11:30", (c.sod_in >= 11.5 * 3600).to_numpy())):
    b, k = c[m & sub], c[~m & sub]
    mm = m & sub
    idx = np.where(sub)[0]
    p = float((P[:, mm].sum(axis=1) <= r[mm].sum() + 1e-12).mean())
    print(f"   {nm:17s}: blocked {len(b):2d} ({int((b.ret_pct > 0).sum())}W) sum {b.ret_pct.sum():+7.1f} mean {b.ret_pct.mean():+6.1f} | kept {len(k):2d} ({int((k.ret_pct > 0).sum())}W) mean {k.ret_pct.mean():+6.1f} | shuffle p {p:.4f}")

print("\n(d) NOVEL entries of the c20 family (not taken by c20_9y within 3 minutes, same side)")
fam = df[df.family.isin(["c20", "c20_twin"]) & (df.book != "c20_9y")].copy()
ctrig = {(d, s): g.trigger_t.to_numpy() for (d, s), g in c.groupby(["day", "rr"])}


def novel(row):
    a = ctrig.get((row["day"], row["rr"]))
    return a is None or np.abs(a - row["trigger_t"]).min() > 180


fam["novel"] = fam.apply(novel, axis=1)
nv = fam[fam.novel].copy()
nv["slot"] = (nv.trigger_t // 120).astype(int)
print("   trades of other c20-family books:", len(fam), " novel:", len(nv), " in", nv.book.nunique(), "books")
# one row per distinct entry (day, side, 2-minute slot): the mean result of the books that took it
ent = nv.groupby(["day", "rr", "slot"]).agg(ret=("ret_pct", "mean"), n_books=("book", "nunique"), vix5=("w_vix_chg5", "mean"), dte=("dte_in", "first"),
                                             books=("book", lambda s: ",".join(sorted(set(s))[:3]))).reset_index()
print("   distinct novel entries:", len(ent), "on", ent.day.nunique(), "days; mean", round(ent.ret.mean(), 2), "winners", int((ent.ret > 0).sum()))
em = ((ent.rr == "PE") & (ent.vix5 < 0)).to_numpy()
b, k = ent[em], ent[~em]
print(f"   PE and vix_chg5 < 0: n {len(b)} on {b.day.nunique()} days, {int((b.ret > 0).sum())}W/{int((b.ret <= 0).sum())}L, mean {b.ret.mean():+.2f}, sum {b.ret.sum():+.1f}"
      f" | the rest: n {len(k)}, {int((k.ret > 0).sum())}W, mean {k.ret.mean():+.2f}")
# within-day shuffle on the novel entries
rng = np.random.default_rng(7)
obs = b.ret.sum()
hits = 0
groups = [(g.ret.to_numpy(), int(em[g.index].sum())) for _, g in ent.groupby("day")]
for _ in range(5000):
    s = 0.0
    for vals, kk in groups:
        if kk:
            s += rng.choice(vals, kk, replace=False).sum()
    hits += s <= obs + 1e-12
print("   within-day shuffle p on the novel entries:", hits / 5000)
for side in ("PE", "CE"):
    for nm, mm in (("VIX falling", ent.vix5 < 0), ("VIX flat/rising", ent.vix5 >= 0)):
        g = ent[(ent.rr == side) & mm]
        print(f"      novel {side} {nm:16s}: n {len(g):3d}  {int((g.ret > 0).sum())}W  mean {g.ret.mean():+.2f}")
print("   novel PE entries with VIX falling, by day:", {d: (len(g), round(g.ret.sum(), 1)) for d, g in b.groupby("day")})
# the same for the other near-miss
em2 = (nv.groupby(["day", "rr", "slot"]).w_vix_chg15.mean().reset_index().w_vix_chg15 < -0.05).to_numpy()
b2, k2 = ent[em2], ent[~em2]
print(f"   vix_chg15 < -0.05 on novel entries: n {len(b2)} on {b2.day.nunique()} days, {int((b2.ret > 0).sum())}W/{int((b2.ret <= 0).sum())}L, mean {b2.ret.mean():+.2f}"
      f" | the rest: n {len(k2)}, {int((k2.ret > 0).sum())}W, mean {k2.ret.mean():+.2f}")
