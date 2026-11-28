"""hmmlib: the engine's hidden-regime filter (apex/quant/regime.py GaussianHMM.filter, fed as apex/engine/quantview.py
does: every 60 s, x = (net move of the last 61 one-second samples, log1p(their range))) replayed on a per-second
price array, with the engine's own fitted parameters (apex/quant/params.json, read-only)."""
import json
import numpy as np

_P = None


def params():
    global _P
    if _P is None:
        h = json.load(open(r"D:\ApexOptions\apex\quant\params.json"))["hmm"]
        _P = {k: np.asarray(h[k], float) for k in ("pi", "A", "mu", "var")}
    return _P


def hmm_series(P):
    """(state, p_max, drift_of_state) per second, carried forward from the last finished bar; NaN before the first."""
    q = params()
    N = len(P)
    st, pm, dr = np.full(N, np.nan), np.full(N, np.nan), np.full(N, np.nan)
    ok = np.isfinite(P)
    if not ok.any():
        return st, pm, dr
    i0 = int(np.argmax(ok))
    alpha = None
    cur = (np.nan, np.nan, np.nan)
    n = 0
    for i in range(i0, N):
        n += 1
        if n % 60 == 0 and i - 60 >= i0:
            seg = P[i - 60:i + 1]
            hi, lo = float(seg.max()), float(seg.min())
            if hi > lo:
                x = np.array([seg[-1] - seg[0], np.log1p(hi - lo)])
                d = x[None, :] - q["mu"]
                lb = -0.5 * np.sum(np.log(2 * np.pi * q["var"]) + d * d / q["var"], axis=1)
                b = np.exp(lb - lb.max())
                a = (q["pi"] if alpha is None else alpha @ q["A"]) * b
                s = a.sum()
                alpha = a / s if s > 0 else np.full(len(a), 1.0 / len(a))
                k = int(np.argmax(alpha))
                cur = (float(k), float(alpha.max()), float(q["mu"][k, 0]))
        st[i], pm[i], dr[i] = cur
    return st, pm, dr
