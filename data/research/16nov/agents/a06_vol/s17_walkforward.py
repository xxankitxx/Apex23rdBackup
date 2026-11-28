"""s17: would the SEARCH have helped going forward? No look-ahead: conditions and thresholds are built from earlier
sessions only, the best one is picked there, and it is applied to the sessions that follow.
(1) One split: search on the first 6 sessions (19 Oct - 3 Nov), apply the five best to the last 7 (4 - 16 Nov).
    Where does the put / VIX-fell rule rank in the first 6?
(2) Walk forward: before each of the last 6 sessions pick the best condition on all earlier sessions and apply it to
    that one session.  Family: every volatility condition, for all trades, for puts and for calls (1,233 each time)."""
import numpy as np
import pandas as pd
from common import book, conditions, day_stats, z_within_day, perm_returns

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 70)
c = book("c20_9y")
DAYS = sorted(c.day.unique())


def family(train):
    """[(label, item, op, th, side)] with thresholds from `train` only."""
    out = []
    for label, it, op, th, mask in conditions(train):
        for side in ("all", "PE", "CE"):
            out.append((f"{side} | {label}", it, op, th, side))
    return out


def apply(d, it, op, th, side):
    s = d["w_" + it]
    if op == "==":
        m = (s == th).fillna(False).to_numpy().astype(bool)
    else:
        s = pd.to_numeric(s, errors="coerce").astype(float)
        m = ((s < th) if op == "<" else (s > th)).fillna(False).to_numpy()
    if side != "all":
        m = m & (d.rr == side).to_numpy()
    return m


def rank(train, min_n=8, min_days=4):
    ds = day_stats(train)
    rows = []
    for label, it, op, th, side in family(train):
        m = apply(train, it, op, th, side)
        n = int(m.sum())
        if n < min_n or train.day[m].nunique() < min_days:
            continue
        b = train[m]
        obs, mu, z = z_within_day(m, train, ds)
        rows.append(dict(cond=label, it=it, op=op, th=th, side=side, n=n, days=int(b.day.nunique()), win=int((b.ret_pct > 0).sum()), sum=round(b.ret_pct.sum(), 1),
                         mean=round(b.ret_pct.mean(), 2), z=round(z, 2), shape=bool(b.ret_pct.mean() < 0 and (b.ret_pct > 0).sum() <= n / 3 + 1e-9)))
    return pd.DataFrame(rows).sort_values("z").reset_index(drop=True)


print("(1) search on the first 6 sessions, apply to the last 7")
tr = c[c.day.isin(DAYS[:6])].reset_index(drop=True)
te = c[c.day.isin(DAYS[6:])].reset_index(drop=True)
R = rank(tr, min_n=6, min_days=3)
print(f"    first 6 sessions: {len(tr)} trades; conditions that block >= 6 trades on >= 3 days: {len(R)}; of the bar's shape (mean < 0, winners <= 1/3): {int(R['shape'].sum())}")
Pte = perm_returns(te, 3000, 5)
rte = te.ret_pct.to_numpy()
rows = []
top = R[R["shape"]].head(10)
for _, x in top.iterrows():
    m = apply(te, x["it"], x["op"], x["th"], x["side"])
    b = te[m]
    p = float((Pte[:, m].sum(axis=1) <= rte[m].sum() + 1e-12).mean()) if m.any() else np.nan
    rows.append(dict(cond=x["cond"], train_n=x["n"], train_win=x["win"], train_sum=x["sum"], train_z=x["z"], test_n=len(b), test_days=b.day.nunique(), test_win=int((b.ret_pct > 0).sum()),
                     test_sum=round(b.ret_pct.sum(), 1), test_mean=round(b.ret_pct.mean(), 2) if len(b) else None, test_p=round(p, 3)))
T = pd.DataFrame(rows)
print("    last 7 sessions:", len(te), "trades,", int((te.ret_pct > 0).sum()), "winners, mean", round(te.ret_pct.mean(), 2))
print(T.to_string(index=False))
print("    of the ten best in-sample rules, blocked sets that LOSE on the later sessions (sum < 0):", int((T.test_sum < 0).sum()), "; with winners <= 1/3:",
      int(((T.test_win <= T.test_n / 3) & (T.test_n > 0)).sum()), "; with test p <= 0.05:", int((T.test_p <= 0.05).sum()))
pv = R[(R.it == "vix_chg5") & (R.side == "PE") & (R.op == "<")]
print("    the put / VIX-fell conditions in the first 6 sessions (rank among", len(R), "by z):")
print(pv.assign(rank=pv.index + 1)[["rank", "cond", "n", "days", "win", "sum", "z"]].to_string(index=False))
m = ((tr.rr == "PE") & (tr.w_vix_chg5 <= -0.02)).to_numpy()
print("    P1 exactly, first 6 sessions:", int(m.sum()), "blocked,", int((tr[m].ret_pct > 0).sum()), "winners, sum", round(tr[m].ret_pct.sum(), 1), "on", tr[m].day.nunique(), "days")

print("\n(2) walk forward over the last 6 sessions: the best rule of the bar's shape on all earlier sessions, applied to the next session")
tot_n = tot_w = 0
tot_s = 0.0
for k in range(7, 13):
    tr = c[c.day.isin(DAYS[:k])].reset_index(drop=True)
    te = c[c.day == DAYS[k]].reset_index(drop=True)
    R = rank(tr)
    R = R[R["shape"]]
    if not len(R):
        print(f"    {DAYS[k]}: no rule of the bar's shape in the earlier {k} sessions")
        continue
    x = R.iloc[0]
    m = apply(te, x["it"], x["op"], x["th"], x["side"])
    b = te[m]
    tot_n += len(b); tot_w += int((b.ret_pct > 0).sum()); tot_s += b.ret_pct.sum()
    p1 = ((te.rr == "PE") & (te.w_vix_chg5 <= -0.02)).to_numpy()
    print(f"    {DAYS[k]}: picked '{x['cond']}' (train n {x['n']}, {x['win']}W, sum {x['sum']:+.1f}, z {x['z']}) -> blocks {len(b)} of {len(te)} that day, "
          f"{int((b.ret_pct > 0).sum())}W, sum {b.ret_pct.sum():+.1f}  | P1 that day: {int(p1.sum())} blocked, sum {te[p1].ret_pct.sum():+.1f}")
print(f"    walk-forward total: {tot_n} trades blocked, {tot_w} winners, sum of blocked {tot_s:+.1f} % (negative = the search removed losses)")
