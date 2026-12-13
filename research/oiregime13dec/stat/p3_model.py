"""Phase 2, section C extra: nested WALK-FORWARD models of a trade's outcome from what was known at entry.

    py -3.13 research/oiregime13dec/stat/p3_model.py

Every trading day after 8 warm-up days is scored by models fitted on EARLIER days only (trades, principal components,
scaling, penalties: all from earlier days).
  FLAT  one number: the earlier share of trades that ended in profit (for ret_pct: the earlier mean).
  BOOK  the book's own earlier record, shrunk to the flat number with 5 pseudo-trades.
  BOOK+OI  ridge(-logistic) on the BOOK number, the first 9 principal components of the 30 OI-money variables at the
           entry minute, and the same 9 signed by the trade's side (CE +1, PE -1). Penalty by leave-days-out inside
           the earlier days. A trade with no OI state (before 09:50, stale chain) gets component values of zero.
Scores: Brier (profit = ret_pct > 0), squared error of ret_pct, and the trades / LOSERS / sum ret_pct of the top and
bottom thirds by prediction; differences with a bootstrap over days. Out: p3_out.txt, p3_scored.csv.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from s2_oistate import VARS
from sklearn.linear_model import LogisticRegression

NPC, WARM, PSEUDO = 9, 8, 5
J = pd.read_parquet(os.path.join(HERE, "trades_joined.parquet"))[["day", "book", "side", "trig_sec", "minute", "ret_pct", "lost", "s", "disc"]]
S = pd.read_parquet(os.path.join(HERE, "oi_state.parquet"))
J = J.merge(S[["day", "minute"] + VARS], on=["day", "minute"], how="left").sort_values(["day", "trig_sec"]).reset_index(drop=True)
J["win"] = (J.ret_pct > 0).astype(int)
days = sorted(J.day.unique())
rng = np.random.default_rng(99)


def pcs_from(earlier_minutes, X):
    mu, sd = earlier_minutes.mean(), earlier_minutes.std()
    Z = ((earlier_minutes - mu) / sd).clip(-5, 5).dropna()
    ev, evec = np.linalg.eigh(np.cov(Z.values.T)); o = np.argsort(ev)[::-1][:NPC]
    P = (((X - mu) / sd).clip(-5, 5).values - Z.values.mean(0)) @ evec[:, o] / np.sqrt(ev[o])
    return np.nan_to_num(P)                                   # unknown state -> 0 on every component


def book_feats(tr, te):
    pa, ma = tr.win.mean(), tr.ret_pct.mean()
    g = tr.groupby("book").agg(n=("win", "size"), w=("win", "sum"), r=("ret_pct", "sum"))
    def f(b):
        if b in g.index: return (g.w[b] + PSEUDO * pa) / (g.n[b] + PSEUDO), (g.r[b] + PSEUDO * ma) / (g.n[b] + PSEUDO)
        return pa, ma
    return pa, ma, np.array([f(b) for b in te.book])


def loo_book(tr):
    """the BOOK numbers for the training trades themselves, each from the OTHER training days (no self-use)"""
    out = np.zeros((len(tr), 2))
    for d in tr.day.unique():
        m = (tr.day == d).values
        out[m] = book_feats(tr[~m], tr[m])[2]
    return out


rows = []
for i, d in enumerate(days):
    if i < WARM: continue
    tr, te = J[J.day < d], J[J.day == d]
    pa, ma, bte = book_feats(tr, te)
    btr = loo_book(tr)
    em = S.loc[S.day < d, VARS]
    Ptr, Pte = pcs_from(em, tr[VARS]), pcs_from(em, te[VARS])
    lg = lambda p: np.log(np.clip(p, 0.05, 0.95) / (1 - np.clip(p, 0.05, 0.95)))
    Xtr = np.c_[lg(btr[:, 0]), Ptr, Ptr * tr.s.values[:, None]]; Xte = np.c_[lg(bte[:, 0]), Pte, Pte * te.s.values[:, None]]
    mu, sd = Xtr.mean(0), Xtr.std(0); sd[sd == 0] = 1; Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
    dtr = tr.day.values; ud = np.unique(dtr); folds = [ud[k::5] for k in range(5)]
    best = None
    for C in (0.001, 0.003, 0.01, 0.03, 0.1):
        ll = 0.0
        for f in folds:
            m = np.isin(dtr, f)
            if m.sum() == 0 or tr.win.values[~m].min() == tr.win.values[~m].max(): continue
            p = LogisticRegression(C=C, max_iter=500).fit(Xtr[~m], tr.win.values[~m]).predict_proba(Xtr[m])[:, 1]
            ll += ((p - tr.win.values[m]) ** 2).sum()
        if best is None or ll < best[0]: best = (ll, C)
    p_full = LogisticRegression(C=best[1], max_iter=500).fit(Xtr, tr.win.values).predict_proba(Xte)[:, 1]
    # ret_pct
    Rtr = np.c_[btr[:, 1], Ptr, Ptr * tr.s.values[:, None]]; Rte = np.c_[bte[:, 1], Pte, Pte * te.s.values[:, None]]
    mu, sd = Rtr.mean(0), Rtr.std(0); sd[sd == 0] = 1; Rtr, Rte = (Rtr - mu) / sd, (Rte - mu) / sd
    y = tr.ret_pct.values; bestr = None
    for a in (30.0, 100.0, 300.0, 1000.0, 3000.0):
        sse = 0.0
        for f in folds:
            m = np.isin(dtr, f)
            if m.sum() == 0: continue
            A = Rtr[~m] - Rtr[~m].mean(0); b = np.linalg.solve(A.T @ A + a * np.eye(A.shape[1]), A.T @ (y[~m] - y[~m].mean()))
            sse += ((y[m] - (y[~m].mean() + (Rtr[m] - Rtr[~m].mean(0)) @ b)) ** 2).sum()
        if bestr is None or sse < bestr[0]: bestr = (sse, a)
    A = Rtr - Rtr.mean(0); b = np.linalg.solve(A.T @ A + bestr[1] * np.eye(A.shape[1]), A.T @ (y - y.mean()))
    r_full = y.mean() + (Rte - Rtr.mean(0)) @ b
    for k, t in enumerate(te.itertuples()):
        rows.append(dict(day=d, book=t.book, side=t.side, trig_sec=t.trig_sec, ret_pct=t.ret_pct, lost=t.lost, win=t.win, disc=t.disc,
                         p_flat=pa, p_book=bte[k, 0], p_full=p_full[k], r_flat=ma, r_book=bte[k, 1], r_full=r_full[k], C=best[1], alpha=bestr[1], n_train=len(tr)))
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "p3_scored.csv"), index=False)
pd.set_option("display.width", 250)


def daydiff(X, a, b):
    """mean per trade of (a - b), bootstrap over days"""
    g = X.assign(v=a - b).groupby("day").v.agg(["sum", "size"])
    ix = rng.integers(0, len(g), (4000, len(g)))
    bs = g["sum"].values[ix].sum(1) / g["size"].values[ix].sum(1)
    return (a - b).mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), bs.std()


for nm, X in (("discovery days after warm-up", R[R.disc]), ("HELD-BACK", R[~R.disc]), ("all scored", R)):
    print(f"\n=== {nm}: {len(X)} trades on {X.day.nunique()} days, {int(X.lost.sum())} lost, {int(X.win.sum())} in profit, sum ret_pct {X.ret_pct.sum():.1f}")
    br = {k: ((X[k] - X.win) ** 2).mean() for k in ("p_flat", "p_book", "p_full")}
    print(f"  Brier: FLAT {br['p_flat']:.4f}   BOOK {br['p_book']:.4f}   BOOK+OI {br['p_full']:.4f}   (always saying 0.5 = 0.2500)")
    for a, b, lab in (("p_book", "p_flat", "BOOK minus FLAT"), ("p_full", "p_book", "BOOK+OI minus BOOK"), ("p_full", "p_flat", "BOOK+OI minus FLAT")):
        m, lo, hi, se = daydiff(X, (X[a] - X.win) ** 2, (X[b] - X.win) ** 2)
        print(f"    {lab}: {m:+.4f} (95 % over days {lo:+.4f} to {hi:+.4f}; negative = better); smallest improvement detectable with 80 % power: {2.8 * se:.4f}")
    se_ = {k: ((X[k] - X.ret_pct) ** 2).mean() for k in ("r_flat", "r_book", "r_full")}
    print(f"  ret_pct mean squared error: FLAT {se_['r_flat']:.1f}   BOOK {se_['r_book']:.1f}   BOOK+OI {se_['r_full']:.1f}")
    m, lo, hi, se = daydiff(X, (X.r_full - X.ret_pct) ** 2, (X.r_book - X.ret_pct) ** 2)
    print(f"    BOOK+OI minus BOOK: {m:+.1f} ({lo:+.1f} to {hi:+.1f}); as a share of the variance of ret_pct: {m / X.ret_pct.var():+.3f}, detectable {2.8 * se / X.ret_pct.var():.3f}")
    for k, lab in (("p_book", "BOOK, P(profit)"), ("p_full", "BOOK+OI, P(profit)"), ("r_book", "BOOK, ret"), ("r_full", "BOOK+OI, ret")):
        o = X.sort_values(k, kind="stable"); n3 = len(o) // 3; bot, top = o.head(n3), o.tail(n3)
        g = X.assign(t=X.index.isin(top.index), b=X.index.isin(bot.index))
        dd = g.assign(v=np.where(g.t, g.ret_pct, 0) - np.where(g.b, g.ret_pct, 0)).groupby("day").v.sum().values
        bs = dd[rng.integers(0, len(dd), (4000, len(dd)))].sum(1)
        print(f"  thirds by {lab:20s}: TOP {len(top)} trades, {int(top.lost.sum())} lost, sum {top.ret_pct.sum():+.1f} | BOTTOM {len(bot)} trades, {int(bot.lost.sum())} lost, sum {bot.ret_pct.sum():+.1f} | "
              f"top minus bottom {top.ret_pct.sum() - bot.ret_pct.sum():+.1f} (95 % over days {np.percentile(bs, 2.5):+.0f} to {np.percentile(bs, 97.5):+.0f})")
    n3 = len(X) // 3; p = X.win.mean()
    print(f"  power, thirds of {n3}: a gap in the share ending in profit smaller than {2.8 * np.sqrt(2 * p * (1 - p) / n3):.2f} "
          f"or in mean ret_pct smaller than {2.8 * X.ret_pct.std() * np.sqrt(2 / n3):.1f} points a trade (sum gap {2.8 * X.ret_pct.std() * np.sqrt(2 * n3):.0f}) could not be told from chance")
    print(f"  correlation of the BOOK+OI probability with ret_pct {np.corrcoef(X.p_full, X.ret_pct)[0, 1]:+.3f}; of BOOK {np.corrcoef(X.p_book, X.ret_pct)[0, 1]:+.3f}; penalties chosen C median {X.C.median()}, alpha median {X.alpha.median()}")
