"""Do the two Pythons compute the same numbers? Fixed inputs through the engine's own pure helpers and the numpy /
pandas operations they rest on; one sha256 of the float64 bytes per item. Offline, own APEX_DATA / APEX_PORT."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
os.environ.update(APEX_PORT="9489", APEX_DATA=os.path.join(HERE, "data_9489"))
sys.path.insert(0, ROOT)
import numpy as np, pandas as pd
out = {"numpy": np.__version__, "pandas": pd.__version__}
def h(name, fn):
    try:
        v = fn()
        if isinstance(v, (pd.Series, pd.DataFrame)): v = v.to_numpy()
        if isinstance(v, dict): v = [v[k] for k in sorted(v)]
        a = np.asarray(v, dtype=np.float64)
        out[name] = hashlib.sha256(a.tobytes()).hexdigest()[:16]
    except Exception as e:
        out[name] = f"ERR {type(e).__name__}: {str(e)[:60]}"
rng = np.random.default_rng(213)
x = 24000 + np.cumsum(rng.normal(0, 4, 4000)); v = rng.uniform(1e3, 1e5, 4000); r = rng.normal(0, 1, (300, 8))
h("inputs", lambda: np.concatenate([x, v, r.ravel()]))
for nm, fn in dict(median=lambda: np.median(x), mean=lambda: np.mean(x), std=lambda: np.std(x, ddof=1), var=lambda: np.var(x),
                   pct=lambda: np.percentile(x, [1, 5, 25, 50, 75, 95, 99]), quant=lambda: np.quantile(v, [.1, .9]),
                   sum=lambda: np.sum(v), cumsum=lambda: np.cumsum(v), exp=lambda: np.exp(r), log=lambda: np.log(v), sqrt=lambda: np.sqrt(v),
                   tanh=lambda: np.tanh(r), dot=lambda: r.T @ r, lstsq=lambda: np.linalg.lstsq(r, r[:, 0] * 2 + r[:, 1], rcond=None)[0],
                   polyfit=lambda: np.polyfit(np.arange(200.), x[:200], 2), corr=lambda: np.corrcoef(r.T), sort=lambda: np.sort(v),
                   argsort=lambda: np.argsort(v), diff=lambda: np.diff(x), interp=lambda: np.interp(np.linspace(0, 3999, 777), np.arange(4000.), x),
                   nanmean=lambda: np.nanmean(np.where(r > 1, np.nan, r), axis=0), convolve=lambda: np.convolve(x, np.ones(20) / 20, "valid"),
                   erf_like=lambda: np.cumsum(np.exp(-r ** 2))).items():
    h("np." + nm, fn)
s = pd.Series(x); sv = pd.Series(v)
for nm, fn in dict(ewm=lambda: s.ewm(span=20, adjust=False).mean(), ewm_alpha=lambda: s.ewm(alpha=1 / 14, adjust=False).mean(),
                   roll_mean=lambda: s.rolling(20).mean(), roll_std=lambda: s.rolling(20).std(), roll_max=lambda: s.rolling(50).max(),
                   roll_min=lambda: s.rolling(50).min(), pct_change=lambda: s.pct_change(), rank=lambda: sv.rank(pct=True),
                   cummax=lambda: s.cummax(), diff=lambda: s.diff(3), shift_div=lambda: s / s.shift(5), corr=lambda: s.rolling(30).corr(sv),
                   quantile=lambda: s.rolling(100).quantile(.8), wsum=lambda: (s * sv).rolling(30).sum() / sv.rolling(30).sum()).items():
    h("pd." + nm, fn)
from apex import greeks as g
F, T = 24000.0, 3 / 365
K = np.arange(23500., 24501., 50.)
h("greeks.b76_price", lambda: [g.b76_price(F, k, T, 0.13, c) for k in K for c in (True, False)])
prices = [(g.b76_price(F, k, T, 0.11 + abs(k - F) / F, c), k, c) for k in K for c in (True, False)]
h("greeks.implied_vol", lambda: [g.implied_vol(p, F, k, T, c) for p, k, c in prices])
def _gk():
    res = []
    for c in (True, False):
        o = g.greeks(np.full_like(K, F), K, np.full_like(K, T), np.full_like(K, 0.13), np.full(len(K), c))
        res.append([np.asarray(o[q], dtype=float) for q in sorted(o)] if isinstance(o, dict) else [np.asarray(q, dtype=float) for q in o])
    return np.concatenate([np.ravel(q) for part in res for q in part])
h("greeks.greeks", _gk)
h("greeks.ncdf", lambda: [g.ncdf(z) for z in np.linspace(-6, 6, 501)])
try:
    from apex.quant import svi
    iv = 0.12 + 0.6 * ((K - F) / F) ** 2 + 0.02 * (K - F) / F
    p = svi.fit(K, iv, F, T)
    h("svi.fit", lambda: list(p) if not isinstance(p, dict) else p)
    h("svi.iv_at", lambda: svi.iv_at(p, K, F, T))
except Exception as e:
    out["svi"] = f"ERR {type(e).__name__}: {str(e)[:60]}"
try:
    from apex.engine import indicators as I
    for nm in ("ema", "rma", "sma", "wma", "sd", "slope", "hh", "ll"):
        h("ind." + nm, lambda nm=nm: getattr(I, nm)(I.S(x) if hasattr(I, "S") else s, 14))
    h("ind.rsi_of", lambda: I.rsi_of(I.S(x), 14))
except Exception as e:
    out["indicators"] = f"ERR {type(e).__name__}: {str(e)[:60]}"
print(json.dumps(out))
