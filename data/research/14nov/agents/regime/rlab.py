"""rlab: the regime lab. Simulates minute-end entry rules EXACTLY as arena.run_day would (one position at a time, cool
60 s, the day type's entry window, the arena's strike pick, prices and default ladder) from the per-minute outcome cache
(b1_cache.py), so dozens of regime rules can be screened on the found split without re-pricing. The finalists are then
written as generators and scored by arena.evaluate itself (the lab is only the screen).

Regime features (all causal: at minute m they read the 1-minute closes c[0..m] only, i.e. the forward at the decision
second 60*m+59; see feats()):
  vr5   variance ratio VR(5) of the session's 1-minute returns so far (Lo-MacKinlay; 1 = random walk, > 1 trending,
        < 1 mean-reverting)
  h     aggregated-variance Hurst exponent of the session so far (slope of log sd of q-minute returns on log q, q=1,2,4,8)
  h90   the same on the last 90 minutes
  er    efficiency ratio of the session so far, |c_m - c_0| / path
  ac    lag-1 autocorrelation of 1-minute returns so far
  hmm   posterior probability of the high-volatility state of a 2-state Gaussian HMM on 1-minute returns / em
        (forward filter only; parameters set by hand, not fitted: a random walk with day sigma em has a 1-minute sd of
        em / sqrt(375) = 0.052 em, so the calm state is 0.035 em and the busy state 2.2 x that, stay probability 0.97)
"""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache_found.parquet")


def days_of(split):
    dd = {}
    for d in arena.sessions(split):
        if d not in lab1s.meta():
            continue
        ex = arena.is_expiry(d)
        if ex and not arena.has_wx(d):
            continue
        if not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        dd[d] = "expiry" if ex else "normal"
    return dd


def _vr(r, q=5):
    if len(r) < 4 * q:
        return np.nan
    v1 = np.var(r)
    cs = np.r_[0.0, np.cumsum(r)]
    rq = cs[q:] - cs[:-q]
    return np.var(rq) / (q * v1) if v1 > 0 else np.nan


def _hurst(r):
    if len(r) < 40:
        return np.nan
    cs = np.r_[0.0, np.cumsum(r)]
    s = np.array([np.std(cs[q:] - cs[:-q]) for q in (1, 2, 4, 8)])
    if (s <= 0).any():
        return np.nan
    return np.polyfit(np.log([1, 2, 4, 8]), np.log(s), 1)[0]


HMM = dict(s_lo=0.035, ratio=2.2, stay=0.97)


def hmm_filter(r, em, s_lo=None, ratio=None, stay=None):
    """forward filter of a 2-state Gaussian HMM on 1-minute returns in em units: P(high-vol state | r[0..k])."""
    s_lo = HMM["s_lo"] if s_lo is None else s_lo; ratio = HMM["ratio"] if ratio is None else ratio
    stay = HMM["stay"] if stay is None else stay
    x = np.asarray(r, float) / em
    s = np.array([s_lo, s_lo * ratio])
    A = np.array([[stay, 1 - stay], [1 - stay, stay]])
    p = np.array([0.5, 0.5]); out = np.zeros(len(x))
    for k, v in enumerate(x):
        p = A.T @ p
        lk = np.exp(-0.5 * (v / s) ** 2) / s
        p = p * lk; p = p / p.sum() if p.sum() > 0 else np.array([0.5, 0.5])
        out[k] = p[1]
    return out


def feats(c, em):
    """per minute m (0..374): the regime features from c[0..m]."""
    n = len(c); r = np.diff(c)
    F = {k: np.full(n, np.nan) for k in ("vr5", "h", "h90", "er", "ac")}
    hm = hmm_filter(r, em)
    F["hmm"] = np.r_[np.nan, hm]
    for m in range(20, n):
        rt = r[:m]
        F["vr5"][m] = _vr(rt, 5)
        F["h"][m] = _hurst(rt)
        F["h90"][m] = _hurst(r[max(0, m - 90):m])
        p = np.abs(rt).sum()
        F["er"][m] = abs(c[m] - c[0]) / p if p > 0 else np.nan
        F["ac"][m] = np.corrcoef(rt[:-1], rt[1:])[0, 1] if np.std(rt) > 0 else np.nan
    return F


class Lab:
    def __init__(self, split="found", cache=CACHE):
        self.days = days_of(split)
        C = pd.read_parquet(cache)
        self.C = {}
        for d, g in C.groupby("day"):
            A = {k: np.full((375, 2), np.nan) for k in ("ret_a", "out_a", "ret_b", "out_b")}
            s = (g.side == "PE").to_numpy().astype(int); m = g.m.to_numpy()
            for k in A:
                A[k][m, s] = g[k].to_numpy(float)
            self.C[d] = A
        self.close = {}; self.em = {}; self.F = {}
        fp = os.path.join(HERE, f"feats_{split}.pkl")
        if os.path.exists(fp):
            import pickle
            self.F, self.close, self.em = pickle.load(open(fp, "rb"))
        else:
            for d in self.days:
                mt = lab1s.meta()[d]
                c = np.asarray(mt["c"], float) - mt["basis"]
                self.close[d] = c; self.em[d] = float(mt["em"])
                self.F[d] = feats(c, float(mt["em"]))
            import pickle
            pickle.dump((self.F, self.close, self.em), open(fp, "wb"))
        ch = arena.champion_trades()
        self.champ = ch[ch.day.isin(list(self.days))]

    def run(self, rule, ladder="a", types=("normal", "expiry")):
        """rule(day, typ, c, em, F) -> [(m, side, tag)] ; returns the trades DataFrame (arena columns used by stats)."""
        out = []
        for d, typ in self.days.items():
            if typ not in types or d not in self.C:
                continue
            base = arena.EXP if typ == "expiry" else arena.NORM
            A = self.C[d]
            sig = sorted(rule(d, typ, self.close[d], self.em[d], self.F[d]) or [], key=lambda x: x[0])
            free = base["t0"]
            for s in sig:
                m, side, tag = s[0], s[1], s[2]
                lad = s[3] if len(s) > 3 else ladder
                i = 60 * m + 59
                if i < free or i < base["t0"] or i > base["t1"]:
                    continue
                j = 0 if side == "CE" else 1
                ret = A[f"ret_{lad}"][m, j]; o = A[f"out_{lad}"][m, j]
                if not np.isfinite(ret):
                    continue
                out.append(dict(day=d, typ=typ, i_in=i + 1, i_out=int(o), ret=float(ret), side=side, tag=tag, m=m))
                free = int(o) + 60
        return pd.DataFrame(out)

    def score(self, T, name="", pooled=True, show=True):
        rows = []
        for typ in ("normal", "expiry"):
            dd = [d for d, t in self.days.items() if t == typ]
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=name, days=typ, **arena.stats(Tt, dd))
            if pooled:
                Ct = self.champ[self.champ.day.isin(dd)]
                both = arena.pool(Ct, Tt) if len(Tt) else Ct
                sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
                r.update(champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                         pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), pooled_trades=sb.get("trades", 0))
            rows.append(r)
        R = pd.DataFrame(rows)
        if show:
            cols = [c for c in ("idea", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up",
                                "worst_day", "champ_day_sum", "pooled_day_sum", "pooled_gain") if c in R]
            print(R[cols].to_string(index=False, header=show == "h"))
        return R


def halves(T, days):
    """day_sum on the first and second half of the found days (a stability check inside the tuning split)."""
    ds = sorted(days); h = len(ds) // 2
    a, b = ds[:h], ds[h:]
    sa = arena.stats(T[T.day.isin(a)] if len(T) else T, a); sb = arena.stats(T[T.day.isin(b)] if len(T) else T, b)
    return sa.get("day_sum", 0), sb.get("day_sum", 0)
