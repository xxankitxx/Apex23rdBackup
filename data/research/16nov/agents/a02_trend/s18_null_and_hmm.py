"""s18: (1) how many candidates clear the book-level bar BY CHANCE in this aspect's single-item scan? The returns are
shuffled within each day (so the photograph keeps its structure and no item can know anything), 2,000 times, and the
whole scan of s03 is repeated on each shuffle with the same bar (>= 8 blocked on >= 4 days, blocked mean < 0, winners
<= 1/3 of the blocked, blocked sum in the lowest 5 % of its own shuffle distribution).
(2) the one lead that clears the bar on the account, `normal day and hmm_p < T`: thresholds, the account, the twins.
(3) the same condition on the OTHER families' normal-day trades of the same sessions (other entries, same days)."""
from scanlib import *

df = load()
g = book(df, "c20_9y").reset_index(drop=True)
C = candidates(g)
r = g.ret_pct.to_numpy(float)
days = g.day.to_numpy()
M = np.array([c["mask"] for c in C], dtype=float)
nb = M.sum(1)
nd = np.array([len(set(days[c["mask"]])) for c in C])
R = perm_returns(g, 4000, seed=11)
S = R @ M.T                                             # shuffled blocked sums
elig = (nb >= 8) & (nd >= 4) & (S.std(0) > 1e-9)        # a veto that takes whole days only has no shuffle test: left out
Wn = (R > 0).astype(float) @ M.T                         # shuffled blocked winners
q05 = np.quantile(S[:2000], 0.05, axis=0)                # the 5 % line of each candidate, from the first 2,000 shuffles
obs_S, obs_W = M @ r, M @ (r > 0).astype(float)
obs_pass = elig & (obs_S < 0) & (obs_W <= nb / 3.0 + 1e-9) & (obs_S <= q05)
T = S[2000:]
TW = Wn[2000:]
null_pass = (elig[None, :] & (T < 0) & (TW <= nb[None, :] / 3.0 + 1e-9) & (T <= q05[None, :])).sum(1)
print(f"(1) single-item scan: {len(C)} candidates, {int(elig.sum())} of them block >= 8 trades on >= 4 days and can be shuffle-tested.")
print(f"    observed to clear the book-level bar: {int(obs_pass.sum())}:", [f"{C[k]['scope']} {C[k]['text']}" for k in np.flatnonzero(obs_pass)])
print(f"    under the shuffle (2,000 scans of pure noise): mean {null_pass.mean():.1f} clear it, median {np.median(null_pass):.0f}, "
      f"90th percentile {np.quantile(null_pass, 0.9):.0f}; share of noise scans with at least as many as observed: {(null_pass >= obs_pass.sum()).mean():.2f}")
for sc in ("ALL", "EXP", "NORM"):
    ks = np.array([c["scope"] == sc for c in C])
    npass = (elig[None, ks] & (T[:, ks] < 0) & (TW[:, ks] <= nb[None, ks] / 3.0 + 1e-9) & (T[:, ks] <= q05[None, ks])).sum(1)
    print(f"    scope {sc}: observed {int(obs_pass[ks].sum())}; noise mean {npass.mean():.1f}, share of noise scans with >= observed {(npass >= obs_pass[ks].sum()).mean():.2f}")

print("\n(2) normal day and hmm_p < T on the live account")
base = lab.account()
sb = lab.summary(base)
for T_ in (0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95):
    def admit(trig, m, t, taken, books, T_=T_):
        w = t.get("weather_trig") or {}
        return "veto" if (not w.get("expiry_day")) and w.get("hmm_p") is not None and w["hmm_p"] < T_ else None
    res = lab.account(admit=admit)
    s, c = lab.summary(res), lab.compare(res, base, show=False)
    yn = g[~g.expiry_day.astype(bool)]
    b = yn[yn.w_hmm_p < T_]
    print(f"   T {T_:.2f}: c20_9y blocks {len(b):2d} on {b.day.nunique()}d {int((b.ret_pct > 0).sum())}W/{int((b.ret_pct <= 0).sum())}L sum {b.ret_pct.sum():+6.1f} | "
          f"account {s['sum_pct']:+7.1f} ({c['sum_diff']:+6.1f}), w/o best day {s['sum_without_best_day']:+6.1f}, trades {s['trades']}, W {s['winners']}, L {s['losers']}, "
          f"better {c['better']}, worse {c['worse']} | " + " ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 0.5))
for nm, cond in (("ANY day and hmm_p < 0.8", lambda w: w.get("hmm_p") is not None and w["hmm_p"] < 0.8),
                 ("EXPIRY day and hmm_p < 0.8", lambda w: bool(w.get("expiry_day")) and w.get("hmm_p") is not None and w["hmm_p"] < 0.8)):
    def admit(trig, m, t, taken, books, cond=cond):
        return "veto" if cond(t.get("weather_trig") or {}) else None
    res = lab.account(admit=admit)
    s, c = lab.summary(res), lab.compare(res, base, show=False)
    print(f"   {nm}: account {s['sum_pct']:+.1f} ({c['sum_diff']:+.1f}), better {c['better']}, worse {c['worse']}")
ye = g[g.expiry_day.astype(bool)]
b = ye[ye.w_hmm_p < 0.8]
print(f"   expiry-day breakouts of c20_9y with hmm_p < 0.8: {len(b)} trades, {int((b.ret_pct > 0).sum())}W, sum {b.ret_pct.sum():+.1f}, mean {b.ret_pct.mean():+.2f} (the rest {ye[ye.w_hmm_p >= 0.8].ret_pct.mean():+.2f})")
print("   the twins and older siblings, normal days, hmm_p < 0.8 against >= 0.8:")
for bk in ("c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "c20_9e", "st15_c20_9y", "tp_c20_9y", "fx_c20_9y"):
    x = book(df, bk)
    x = x[~x.expiry_day.astype(bool)]
    lo, hi = x[x.w_hmm_p < 0.8], x[x.w_hmm_p >= 0.8]
    print(f"      {bk:12s} below: {len(lo):2d} trades {int((lo.ret_pct > 0).sum()):2d}W mean {lo.ret_pct.mean():+6.2f} sum {lo.ret_pct.sum():+7.1f} | at or above: {len(hi):2d} trades "
          f"{int((hi.ret_pct > 0).sum()):2d}W mean {hi.ret_pct.mean():+6.2f}")

print("\n(3) other families, normal days of the discovery sessions: mean return with hmm_p < 0.8 against >= 0.8 (and how many of the 9 days agree)")
o = df[~df.expiry_day.astype(bool) & ~df.family.isin(["account", "c20", "c20_twin"]) & df.w_hmm_p.notna()].copy()
o["low"] = o.w_hmm_p < 0.8
rows = []
for fam_, x in o.groupby("family"):
    lo, hi = x[x.low], x[~x.low]
    if len(lo) < 20 or len(hi) < 20:
        continue
    dd = x.groupby(["day", "low"]).ret_pct.mean().unstack()
    dd = dd.dropna()
    rows.append(dict(family=fam_, n_low=len(lo), mean_low=round(lo.ret_pct.mean(), 2), win_low=round((lo.ret_pct > 0).mean(), 2), n_high=len(hi),
                     mean_high=round(hi.ret_pct.mean(), 2), win_high=round((hi.ret_pct > 0).mean(), 2), days_low_worse=int((dd[True] < dd[False]).sum()), days=len(dd)))
print(pd.DataFrame(rows).to_string(index=False))
