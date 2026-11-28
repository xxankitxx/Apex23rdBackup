"""s12: the single-item near-miss with the largest account effect, looked at hard:
    BLOCK when ep_n_cross < 8
(an impulse episode is on, and fewer than 8 of the 14 heavyweights have made a 2-sigma 15-second move in the episode's
direction since it began; no episode = item missing = no veto).
Line sensitivity, by day, the blocked trades, with/against the episode, siblings, other families, and an ACCOUNT-level
shuffle test: the same number of account-relevant triggers refused at random inside each day."""
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats, lab
import conds as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 600)

c = book("c20_9y")
pool = C.pool_trades()
base = lab.account()
sib = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\sib_disjoint.pkl")
df = lab.trades()
days = sorted(base)

print("== ep_n_cross on c20_9y: value by value ==")
t = c.assign(k=c.w_ep_n_cross.fillna(-1)).groupby("k").agg(n=("ret_pct", "size"), win=("win", "sum"), mean=("ret_pct", "mean"),
                                                         s=("ret_pct", "sum"), days=("day", "nunique")).round(1)
print(t.T.to_string())

print("\n== line sensitivity: own trades and the account ==")
rows = []
for line in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
    cond = (("ep_n_cross", "<", line),)
    m = C.mask(c, cond)
    s = stats(c, m)
    r = C.account_with(pool, C.mask(pool, cond))
    diff = [r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days]
    rows.append({"block if ep_n_cross <": line, "n": s["n"], "days": s.get("days"), "los": s.get("los"), "win": s.get("win"), "sum": s.get("sum"),
                 "mean": s.get("mean"), "p": round(shuffle_p(c.ret_pct, c.day, m, n_perm=3000), 4), "acct_diff": round(sum(diff), 1),
                 "better": sum(v > 1e-9 for v in diff), "worse": sum(v < -1e-9 for v in diff), "diff_wo_best": round(sum(diff) - max(diff), 1),
                 "diff_last5": round(sum(diff[-5:]), 1), "acct_trades": sum(r[d]["n"] for d in r), "acct_losers": sum(r[d]["losses"] for d in r)})
print(pd.DataFrame(rows).to_string())

cond = (("ep_n_cross", "<", 8),)
m = C.mask(c, cond)
print("\n== the blocked c20_9y trades (ep_n_cross < 8) ==")
print(c.loc[m, ["day", "time_in", "rr", "strike", "ret_pct", "reason", "w_ep_n_cross", "w_ep_with", "w_ep_type", "w_ep_age_s", "w_ep_first",
                "w_flip_n15", "w_fires30_other", "w_mins_open"]].to_string())
print("official lab.veto_test:")
lab.veto_test(lambda r: r["w_ep_n_cross"] < 8, books=["c20_9y"])
print("with the episode / against it:")
for val in (True, False):
    sub = (c.w_ep_with == val).fillna(False).to_numpy(bool)
    print(f"  ep_with {val}: blocked", stats(c[sub], m[sub]))
print("expiry days / other days:")
ex = c.day.isin(lab.EXPIRY).to_numpy()
print("  expiry:", stats(c[ex], m[ex]), "p", shuffle_p(c.ret_pct[ex], c.day[ex], m[ex]))
print("  normal:", stats(c[~ex], m[~ex]), "p", shuffle_p(c.ret_pct[~ex], c.day[~ex], m[~ex]))
print("first seven sessions / last six:")
early = (c.day <= "2026-11-04").to_numpy()
print("  19 Oct - 4 Nov:", stats(c[early], m[early]), "p", shuffle_p(c.ret_pct[early], c.day[early], m[early]))
print("  6 - 16 Nov    :", stats(c[~early], m[~early]), "p", shuffle_p(c.ret_pct[~early], c.day[~early], m[~early]))

r = C.account_with(pool, C.mask(pool, cond))
print("\naccount with the veto on every pool book:")
lab.summary(r, show=True)
lab.compare(r, base)
print("what the account did on the two days that carry the gain:")
for d in ("2026-10-19", "2026-10-27"):
    print(" ", d, "baseline:", [(x["time_in"], x["src"], round(x["ret_pct"], 1)) for x in base[d]["trades"]])
    print(" ", d, "with veto:", [(x["time_in"], x["src"], round(x["ret_pct"], 1)) for x in r[d]["trades"]])

print("\n== each c20 book / twin, own trades ==")
rows = []
for b in ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h", "c20_8x", "tp_c20_9y", "st15_c20_9y", "fx_c20_9y"]:
    d = book(b)
    mm = C.mask(d, cond)
    s = stats(d, mm)
    s.update(book=b, trades=len(d), p=round(shuffle_p(d.ret_pct, d.day, mm, n_perm=3000), 4))
    rows.append(s)
print(pd.DataFrame(rows)[["book", "trades", "n", "days", "los", "win", "sum", "mean", "win_share", "kept_mean", "kept_wr", "p"]].to_string())
ms = C.mask(sib, cond)
print("disjoint sibling triggers (s05):", stats(sib, ms), "p", shuffle_p(sib.ret_pct, sib.day, ms))

print("\n== other families (all their books pooled; direction only) ==")
rows = []
for fam, g in df[~df.family.isin(["account", "c20", "c20_twin", "raw", "apex"])].groupby("family"):
    g = g.reset_index(drop=True)
    mm = C.mask(g, cond)
    s = stats(g, mm)
    if s["n"] == 0:
        continue
    dd = [x.ret_pct[x.m].mean() - x.ret_pct[~x.m].mean() for _d, x in g.assign(m=mm).groupby("day") if x.m.any() and (~x.m).any()]
    s.update(family=fam, trades=len(g), all_mean=round(g.ret_pct.mean(), 2), days_blocked_worse=sum(v < 0 for v in dd), days_both=len(dd))
    rows.append(s)
print(pd.DataFrame(rows)[["family", "trades", "all_mean", "n", "days", "los", "win", "mean", "win_share", "kept_mean", "days_blocked_worse",
                          "days_both"]].to_string())

# account-level shuffle test: refuse, inside each day, the same NUMBER of baseline-account trades at random
# (the unit is the trade the baseline account actually took; its trigger is refused for every pool book)
print("\n== account-level shuffle test ==")
acct = []
for d in days:
    for x in base[d]["trades"]:
        acct.append({"day": d, "trig": int(round(float(x["trigger_t"]) * 100)), "ret": x["ret_pct"]})
acct = pd.DataFrame(acct)
pool["trig100"] = [k[1] for k in pool.akey]
pm = C.mask(pool, cond)
blocked_trig = set(pool.loc[pm, "trig100"])
acct["blk"] = acct.trig.isin(blocked_trig)
print(f"baseline account trades refused by the veto: {int(acct.blk.sum())} of {len(acct)} "
      f"({int((acct.ret[acct.blk] <= 0).sum())} losers, {int((acct.ret[acct.blk] > 0).sum())} winners, sum {acct.ret[acct.blk].sum():+.1f}) "
      f"on {acct.day[acct.blk].nunique()} days")
obs = sum(r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days)
rng = np.random.default_rng(21)
t0 = time.time()
NP = 1500
sims = np.empty(NP)
by_day = {d: g for d, g in acct.groupby("day")}
for k in range(NP):
    bl = set()
    for d, g in by_day.items():
        kk = int(g.blk.sum())
        if kk:
            bl.update(rng.choice(g.trig.to_numpy(), size=kk, replace=False).tolist())
    mm = pool.trig100.isin(bl).to_numpy()
    rr = C.account_with(pool, mm)
    sims[k] = sum(rr[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days)
print(f"observed account gain {obs:+.1f}; random refusals of the same count per day: median {np.median(sims):+.1f}, "
      f"5 % / 95 % {np.quantile(sims, 0.05):+.1f} / {np.quantile(sims, 0.95):+.1f}; share at least as good: {(sims >= obs).mean():.3f} "
      f"({round(time.time() - t0, 1)} s)")
