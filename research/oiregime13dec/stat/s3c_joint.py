"""Step 3c: an unsupervised regime model on the OI-money vector, alone and jointly with the index's own state.

    py -3.13 research/oiregime13dec/stat/s3c_joint.py [--held]

Observation every 5th minute from 09:50: the first 6 principal components (fitted on discovery days) of the 30
OI-money variables ("OI"), or those 6 plus three price-only numbers ret15, ret30, lrv30 ("JOINT").
Sticky diagonal-Gaussian hidden Markov model (hmm.py). Number of states: 5 folds of discovery days, held-out
log-likelihood per observation; the largest K whose gain over K-1 is positive with day-clustered p < 0.05.
States are then FILTERED (causal). Out: joint_states.parquet, s3c tables.
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from features import *
from s2_oistate import VARS
from hmm import GHMM

HELD = "--held" in sys.argv
NPC = 6
PRICE3 = ["ret15", "ret30", "lrv30"]
KMAX = 7


def prep():
    T = table()
    T = T[(T.minute >= 35) & (T.minute % 5 == 0)].copy()
    D = T[T.disc]
    mu, sd = D[VARS].mean(), D[VARS].std()
    Z = ((T[VARS] - mu) / sd).clip(-5, 5)
    Zd = Z[T.disc.values].dropna()
    ev, evec = np.linalg.eigh(np.cov(Zd.values.T)); o = np.argsort(ev)[::-1][:NPC]
    W = evec[:, o]; pcs = (Z.values - Zd.values.mean(0)) @ W            # NaN rows stay NaN
    pcs = pcs / np.sqrt(ev[o])
    for j in range(NPC): T[f"pc{j + 1}"] = pcs[:, j]
    T.loc[T.after_gap.values, [f"pc{j + 1}" for j in range(NPC)]] = np.nan
    m3, s3 = D[PRICE3].mean(), D[PRICE3].std()
    for c in PRICE3: T["p_" + c] = ((T[c] - m3[c]) / s3[c]).clip(-5, 5)
    load = pd.DataFrame(W, index=VARS, columns=[f"pc{j + 1}" for j in range(NPC)])
    return T, load, ev[o] / ev.sum()


def seqs(T, cols, days):
    return [T.loc[T.day == d, cols].values for d in days]


def choose_k(T, cols, dd):
    folds = [dd[i::5] for i in range(5)]; cv = {}
    for K in range(1, KMAX + 1):
        per = {}
        for f in folds:
            tr = [d for d in dd if d not in f]
            h = GHMM(K, sticky=2.0, seed=3, n_iter=40).fit(seqs(T, cols, tr))
            for d, l, s in zip(f, h.loglik(seqs(T, cols, f)), seqs(T, cols, f)): per[d] = l / max(np.isfinite(s).all(1).sum(), 1)
        cv[K] = pd.Series(per)
    rows = []; best = 1
    for K in range(1, KMAX + 1):
        r = dict(K=K, ll_per_obs=cv[K].mean())
        if K > 1:
            ct = cluster_t((cv[K] - cv[K - 1]).values); r.update(gain=ct["mean"], se=ct["se"], p=ct["p"], days_better=ct["pos"])
        rows.append(r)
    for K in range(2, KMAX + 1):
        if rows[K - 1]["gain"] > 0 and rows[K - 1]["p"] < 0.05 and best == K - 1: best = K
    return pd.DataFrame(rows), best


def describe(T, name, cols, K, load, tag):
    dd = sorted(T.day[T.disc].unique()); hd = sorted(T.day[~T.disc].unique())
    h = GHMM(K, sticky=2.0, seed=3, n_iter=80).fit(seqs(T, cols, dd))
    order = np.argsort(-h.pi @ np.linalg.matrix_power(h.A, 200))        # by stationary share
    st = pd.Series(np.nan, index=T.index); pmax = pd.Series(np.nan, index=T.index)
    for d in sorted(T.day.unique()):
        ix = T.index[T.day == d]; P = h.filt(T.loc[ix, cols].values)[:, order]
        st[ix] = P.argmax(1); pmax[ix] = P.max(1)
    T[f"{name}_state"] = st.astype(int); T[f"{name}_p"] = pmax
    print(f"\n=== {name}: K = {K}; state means in observation units (sd of discovery days), ordered by share of time")
    M = pd.DataFrame(h.mu[order], columns=cols).round(2); M["dwell_model_min"] = (5 / (1 - np.diag(h.A)[order])).round(0)
    print(M.to_string())
    # what the states are in the original variables: mean z of the 30 variables by state (discovery)
    D = T[T.disc]
    zz = ((D[VARS] - D[VARS].mean()) / D[VARS].std())
    top = zz.groupby(D[f"{name}_state"]).mean()
    for s in top.index:
        r = top.loc[s].sort_values(key=np.abs, ascending=False)[:6]
        print(f"  state {s}: " + ", ".join(f"{k} {v:+.2f}" for k, v in r.items()))
    rows = []
    samples = [("disc", T.disc)] + ([("held", ~T.disc)] if HELD else [])
    for nm, sel in samples:
        X = T[sel]
        runs = []
        for d, g in X.groupby("day"):
            s = g[f"{name}_state"].values; c = 1
            for i in range(1, len(s)):
                if s[i] == s[i - 1]: c += 1
                else: runs.append((s[i - 1], c * 5)); c = 1
            runs.append((s[-1], c * 5))
        runs = pd.DataFrame(runs, columns=["s", "min"])
        sw = X.groupby("day")[f"{name}_state"].apply(lambda s: (s.values[1:] != s.values[:-1]).sum())
        nst = X.groupby("day")[f"{name}_state"].nunique()
        print(f"  {nm}: switches a day median {sw.median():.0f} (min {sw.min()}, max {sw.max()}); distinct states a day median {nst.median():.0f}; "
              f"share of the variance of the state indicator that is BETWEEN days: {np.mean([X.groupby('day')[f'{name}_state'].apply(lambda s: (s == k).mean()).var() / max(((X[f'{name}_state'] == k).mean() * (1 - (X[f'{name}_state'] == k).mean())), 1e-9) for k in range(K)]):.2f}")
        for k in range(K):
            inside = X[X[f"{name}_state"] == k]
            r = dict(model=name, sample=nm, state=k, share=len(inside) / len(X), days_present=inside.day.nunique(), n_runs=(runs.s == k).sum(),
                     median_run_min=runs.loc[runs.s == k, "min"].median(), expiry_share=inside.expiry_day.mean() if len(inside) else np.nan,
                     mean_minute=inside.minute.mean() if len(inside) else np.nan)
            for y in ("move_30_s", "lrange_30_s", "eff_30", "abs_move_30_s"):
                col = y if y != "abs_move_30_s" else "move_30_s"
                f = (lambda v: v.abs()) if y == "abs_move_30_s" else (lambda v: v)
                # per day: mean inside the state minus mean of that day's other minutes
                per = []
                for d, g in X.groupby("day"):
                    a = f(g.loc[g[f"{name}_state"] == k, col]).dropna(); b = f(g.loc[g[f"{name}_state"] != k, col]).dropna()
                    if len(a) >= 3 and len(b) >= 3: per.append(a.mean() - b.mean())
                ct = cluster_t(per)
                r[y] = f(inside[col]).mean() if len(inside) else np.nan
                r[y + "_diff"] = ct["mean"]; r[y + "_t"] = ct["t"]; r[y + "_p"] = ct["p"]; r[y + "_n"] = ct["n"]
                r[y + "_mde"] = mde(np.std(per, ddof=1), len(per)) if len(per) > 2 else np.nan
            # agreement with the retrospective truth
            r["truth_up"] = (inside.truth == 1).mean(); r["truth_down"] = (inside.truth == -1).mean(); r["truth_range"] = (inside.truth == 0).mean()
            rows.append(r)
        ll = h.loglik(seqs(T, cols, sorted(X.day.unique()))).sum() / np.isfinite(X[cols]).all(1).sum()
        print(f"  {nm}: log-likelihood per observation {ll:.3f}")
    R = pd.DataFrame(rows)
    if HELD:
        # refit on the held-back days alone and match states to the discovery fit by their means
        from scipy.optimize import linear_sum_assignment
        h2 = GHMM(K, sticky=2.0, seed=3, n_iter=80).fit(seqs(T, cols, hd))
        d2 = ((h.mu[order][:, None, :] - h2.mu[None]) ** 2).sum(2)
        ri, ci = linear_sum_assignment(d2)
        cors = [np.corrcoef(h.mu[order][i], h2.mu[j])[0, 1] for i, j in zip(ri, ci)]
        print(f"  refit on held-back days alone, states matched by means: correlation of matched state mean-vectors {np.round(cors, 2).tolist()}; rms distance {np.round(np.sqrt(d2[ri, ci] / len(cols)), 2).tolist()} sd")
    return R


if __name__ == "__main__":
    pd.set_option("display.width", 280); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 60)
    T, load, sh = prep()
    print("principal components of the 30 OI variables (discovery): variance shares", np.round(sh, 3).tolist(), " sum", round(float(sh.sum()), 3))
    for c in load.columns:
        r = load[c].sort_values(key=np.abs, ascending=False)[:5]; print(f"  {c}: " + ", ".join(f"{k} {v:+.2f}" for k, v in r.items()))
    dd = sorted(T.day[T.disc].unique())
    OI = [f"pc{j + 1}" for j in range(NPC)]; JOINT = OI + ["p_" + c for c in PRICE3]
    tag = "held" if HELD else "disc"
    allR = []
    for name, cols in (("oi", OI), ("joint", JOINT), ("price", ["p_" + c for c in PRICE3])):
        cv, K = choose_k(T, cols, dd)
        print(f"\n{name}: held-out log-likelihood per observation by number of states (5 folds of 23 discovery days)"); print(cv.round(4).to_string(index=False)); print("chosen K =", K)
        cv.to_csv(os.path.join(HERE, f"s3c_cv_{name}.csv"), index=False)
        R = describe(T, name, cols, K, load, tag); allR.append(R)
        show = ["sample", "state", "share", "days_present", "n_runs", "median_run_min", "expiry_share", "mean_minute", "move_30_s", "move_30_s_diff", "move_30_s_p",
                "abs_move_30_s_diff", "abs_move_30_s_p", "lrange_30_s_diff", "lrange_30_s_p", "eff_30_diff", "eff_30_p", "truth_up", "truth_down", "truth_range"]
        print(R[show].round(3).to_string(index=False))
    pd.concat(allR).to_csv(os.path.join(HERE, f"s3c_states_{tag}.csv"), index=False)
    T[["day", "minute", "oi_state", "oi_p", "joint_state", "joint_p", "price_state", "price_p"] + OI].to_parquet(os.path.join(HERE, "joint_states.parquet"))
