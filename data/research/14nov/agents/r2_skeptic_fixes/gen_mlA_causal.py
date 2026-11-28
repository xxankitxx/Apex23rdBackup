"""item 3: ml_linear finalist A rebuilt as the skeptic asked: refit CAUSALLY each morning on the trailing 20 normal
sessions (at least 15 needed, else no trades that day) and trade only when the predicted result is above 0.

Everything else is ml_linear's procedure for model A (fit_final.py "A"), unchanged: one direction-mirrored ridge per
time-of-day block (B1 09:20-10:00, B2 10:00-11:30, B3 11:30-13:30, B4 13:30-15:00), candidate features BASE + DER
(price only, feats.py), stability selection (a feature is kept when its correlation with the result has the same sign
in all but at most one training sub-period and |mean corr| >= 0.02; the sub-periods are the trailing window cut into
4 consecutive chunks of sessions, standing in for the months of the frozen fit), ridge alpha 50, target = the
champion-ladder result (clipped -20..60), entry threshold = max(0, the 97th percentile of the in-sample predictions).
At each minute end the better side's prediction must clear its block's threshold. Normal days only.

Training labels: label tables built by the arena's own pricing (ml_linear/build_labels.day_labels): ml_linear's
labels_found.parquet plus this folder's labels_judged.parquet / labels_window.parquet. Only sessions strictly before
the trading day are used, so every input is known before the open. The holdout year is never read."""
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
ML = r"D:\ApexOptions\data\research\14nov\agents\ml_linear"
sys.path.insert(0, ML); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import feats as FT
import cv as C

CFG = dict(feats=C.BASE + C.DER, q=0.03, alpha=50.0, cmin=0.02, allow=1, n_train=20, n_min=15, chunks=4)
LCOLS = ["i", "minute"] + C.BASE + ["CE_ret", "CE_out", "PE_ret", "PE_out", "day", "expiry"]
HOLD_END = "2025-11-13"
_STORE = {}
_MODELS = {}


def load_store():
    if _STORE:
        return _STORE
    for p in [os.path.join(ML, "labels_found.parquet")] + sorted(glob.glob(os.path.join(HERE, "labels_*.parquet"))):
        if not os.path.exists(p):
            continue
        T = pd.read_parquet(p)
        T = T[[c for c in LCOLS if c in T.columns]]
        for d, g in T.groupby("day"):
            if d > HOLD_END:
                _STORE[d] = g.reset_index(drop=True)
    return _STORE


def fit(store, day, cfg=CFG):
    prior = sorted(d for d in store if d < day and d > HOLD_END and not bool(store[d].expiry.iloc[0]))[-cfg["n_train"]:]
    if len(prior) < cfg["n_min"]:
        return None
    key = (day, tuple(prior))
    if key in _MODELS:
        return _MODELS[key]
    T = pd.concat([store[d] for d in prior], ignore_index=True)
    chunk = {d: k * cfg["chunks"] // len(prior) for k, d in enumerate(prior)}
    model = {}
    for b, (a, z) in C.BLOCKS.items():
        tb = T[(T.minute >= a) & (T.minute <= z)].reset_index(drop=True)
        tb = tb.assign(month=tb.day.map(chunk).astype(str))
        X, y, side, meta = C.stack(tb, cfg["feats"])
        keep = C.stable(X, y, meta.month.to_numpy(), cmin=cfg["cmin"], allow=cfg["allow"])
        if not keep:
            continue
        m = C.Ridge(cfg["alpha"]).fit(X[:, keep], y)
        p = m.predict(X[:, keep])
        thr = max(0.0, float(np.quantile(p[np.isfinite(p)], 1 - cfg["q"])))
        model[b] = dict(minutes=[a, z], feats=[cfg["feats"][j] for j in keep], mu=m.mu, sd=m.sd, b0=float(m.b0), w=m.w, thr=thr)
    _MODELS.clear()
    _MODELS[key] = model
    return model


def signals(ctx, store=None):
    D = ctx["D"]
    if D["dte0"] or not ctx["meta"].get("em"):
        return []
    store = load_store() if store is None else store
    model = fit(store, ctx["day"])
    if not model:
        return []
    F = C.add_derived(FT.feats(ctx))
    G = C.add_derived(FT.mirror(FT.feats(ctx)))
    for c in C.DER:
        G[c] = -F[c]
    sig = []
    for b, blk in model.items():
        a, z = blk["minutes"]
        k = ((F.minute >= a) & (F.minute <= z)).to_numpy()
        if not k.any():
            continue
        sc = []
        for V in (F[k], G[k]):
            X = V[blk["feats"]].to_numpy(float)
            Z = np.clip(np.nan_to_num((X - blk["mu"]) / blk["sd"]), -4, 4)
            sc.append(blk["b0"] + Z @ blk["w"])
        for i, a1, b1 in zip(F.i.to_numpy()[k], sc[0], sc[1]):
            if max(a1, b1) > blk["thr"]:
                sig.append((int(i), "CE" if a1 >= b1 else "PE", "mlc_" + b))
    return sorted(sig, key=lambda s: s[0])
