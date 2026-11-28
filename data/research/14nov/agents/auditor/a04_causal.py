"""auditor a04: a direct look-ahead test. Scramble everything AFTER a cut second (the per-second future, the 1-second
future file, every minute bar of the option chain / heavyweights / sisters after the cut minute), rebuild ctx["X"],
ctx["M"] (s44_wxfeat.one into a scratch folder, never the shared one) and the reference signals, and compare every
value at or before the cut. Any difference = the value read the future. Also: the basis look-ahead in D["fwd"]."""
import os, sys, json, shutil, tempfile
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s, hist1s, fam, s44_wxfeat as S

SCR = os.environ.get("AUD_SCR", tempfile.mkdtemp())
_read = pd.read_parquet
_sess = lab1s.session


def build(day, cut_s, tag):
    """the minute features with the world after cut_s scrambled (cut_s None = untouched)."""
    fe = os.path.join(SCR, tag); os.makedirs(fe, exist_ok=True)
    S.FE = fe
    S.labels = lambda D, rows: {k: np.full(len(rows), np.nan) for k in ("CE", "PE", "CE_hold", "PE_hold")}
    rng = np.random.default_rng(7)
    cut_m = None if cut_s is None else cut_s // 60

    def rp(path, *a, **k):
        df = _read(path, *a, **k)
        if cut_s is None or "datetime" not in df:
            return df
        df = df.copy()
        t = pd.to_datetime(df.datetime)
        sec = ((t - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy()
        late = sec > (cut_m * 60 + 59 if "hist_wx" in str(path) else cut_s)
        if "hist_wx" in str(path):          # minute bars: a bar labelled minute m closes at 60 m + 59
            late = sec >= (cut_m + 1) * 60
        for c in ("open", "high", "low", "close", "volume", "open_interest"):
            if c in df:
                v = df[c].to_numpy(float).copy()
                v[late] = v[late] * rng.uniform(0.5, 1.5, late.sum()) + rng.normal(0, 50, late.sum())
                df[c] = v
        return df

    def sess(d, fwd=None):
        D = _sess(d, fwd)
        if D is None or cut_s is None:
            return D
        f = D["fwd"].copy()
        f[cut_s + 1:] = f[cut_s + 1:] + np.cumsum(rng.normal(0, 3, len(f) - cut_s - 1)) + 300
        D["fwd"] = f; D["fs"] = FL.ema(f, 5.0)
        return D

    S.pd.read_parquet = rp; lab1s.session = sess
    try:
        r = S.one(day)
    finally:
        S.pd.read_parquet = _read; lab1s.session = _sess
    M = _read(os.path.join(fe, f"{day}.parquet")) if os.path.exists(os.path.join(fe, f"{day}.parquet")) else None
    D = sess(day)
    return r, M, D


def main():
    out = []
    for day in ("2026-07-22", "2026-08-25"):
        r0, M0, D0 = build(day, None, f"base_{day}")
        X0 = lab1s.feats_full(D0)
        for cut_min in (90, 200):
            cut_s = cut_min * 60 + 59
            r1, M1, D1 = build(day, cut_s, f"cut{cut_min}_{day}")
            X1 = lab1s.feats_full(D1)
            # X arrays
            badx = [k for k in X0 if np.nanmax(np.abs(np.nan_to_num(X0[k][:cut_s + 1], nan=-7.0) - np.nan_to_num(X1[k][:cut_s + 1], nan=-7.0))) > 1e-9]
            # M rows at or before the cut minute
            A = M0[M0.minute <= cut_min].reset_index(drop=True); B = M1[M1.minute <= cut_min].reset_index(drop=True)
            badm = []
            for c in A.columns:
                if c.startswith("y_") or not pd.api.types.is_numeric_dtype(A[c]):
                    continue
                a, b = A[c].to_numpy(float), B[c].to_numpy(float)
                dif = np.nanmax(np.abs(np.nan_to_num(a, nan=-7.0) - np.nan_to_num(b, nan=-7.0)))
                if dif > 1e-6:
                    badm.append((c, float(dif), int(A.minute[np.argmax(np.abs(np.nan_to_num(a, nan=-7.0) - np.nan_to_num(b, nan=-7.0)))])))
            # later rows must change (the scramble did reach the inputs)
            later_changed = int((np.abs(M0[M0.minute > cut_min + 1].f_mom1.to_numpy() - M1[M1.minute > cut_min + 1].f_mom1.to_numpy()) > 1e-6).sum())
            # reference signals
            def sigs(D, X):
                return dict(pb=[s for s in fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0) if s[0] <= cut_s],
                            exp=[s for s in lab1s.sig_exp(D, X) if s[0] <= cut_s],
                            fade=[s for s in lab1s.sig_fade(D, 20, 0.6) if s[0] <= cut_s])
            s0, s1 = sigs(D0, X0), sigs(D1, X1)
            print(f"{day} cut {FL.hm(cut_s)}: X arrays that changed at or before the cut: {badx or 'none'}; M columns: {badm or 'none'}; "
                  f"later M rows changed: {later_changed}; signals same: {all(s0[k] == s1[k] for k in s0)}", flush=True)
            out.append(dict(day=day, cut=cut_min, badx=str(badx), badm=str(badm), later_changed=later_changed))
    pd.DataFrame(out).to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "causal_test.csv"), index=False)
    # basis: the day's fwd = future - ONE basis per day (the median over the whole day of future - spot, h4.build)
    import lab1
    fut = lab1._tab("fut"); spot = lab1._tab("spot")
    rows = []
    for day in sorted(set(fut.day) & set(spot.day))[-260::13]:
        f = fut[fut.day == day].drop_duplicates("ts").set_index("ts").c; s = spot[spot.day == day].drop_duplicates("ts").set_index("ts").c
        b = (f - s).dropna()
        if len(b) < 300:
            continue
        rows.append(dict(day=day, full_median=b.median(), first5=b.iloc[:5].median(), drift_open_close=b.iloc[-15:].median() - b.iloc[:15].median(),
                         intraday_sd=b.std()))
    B = pd.DataFrame(rows)
    B["causal_err"] = B.full_median - B.first5
    print("\nbasis (future - spot, points), every 13th of the last 260 sessions:")
    print(B[["full_median", "causal_err", "drift_open_close", "intraday_sd"]].describe().round(1).to_string())


if __name__ == "__main__":
    main()
