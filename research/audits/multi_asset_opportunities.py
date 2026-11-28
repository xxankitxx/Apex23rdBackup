"""Exploratory causal event study of new entry families on recorded quotes.

No parameter optimization, engine changes, downloaded data, or live orders.
Next fresh ask / fresh bid fixed-horizon outcomes are screening evidence only.
All recorded days have already been inspected by earlier research: no holdout claim.
"""
from pathlib import Path
import json
import hashlib
import warnings
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/research/multi_asset_opportunities"
N = 22501
MANIFEST = []
SPEC = {
    "version": 1, "fresh_option_seconds": 3, "fresh_stock_seconds": 5,
    "fresh_sister_seconds": 5, "minimum_weight_coverage": .70,
    "event_refractory_seconds": 300, "entry_delays_seconds": [1, 5, 15],
    "horizons_seconds": [180, 300, 600], "max_fill_wait_seconds": 5,
    "max_entry_spread_pct": 2, "contract": "nearest in-the-money strike at decision",
    "status": "exploratory, thresholds declared before this script's first results; reused history",
}


def track(path):
    s = path.stat()
    MANIFEST.append(dict(path=str(path.relative_to(ROOT)), size=s.st_size, mtime_ns=s.st_mtime_ns))


def shift(x, n):
    out = np.full_like(x, np.nan, dtype=float)
    out[n:] = x[:-n]
    return out


def load(day):
    paths = sorted((ROOT / "data/research/ds_v2").glob(day + "*.npz"))
    parts = []
    for path in paths:
        track(path)
        with np.load(path) as z:
            if z["t"].ndim == 1 and len(z["t"]) and z["opt"].ndim == 4:
                parts.append({k: z[k] for k in ("t", "fut", "fa", "opt", "age", "hw", "hwa", "sf", "sfa", "strikes", "w", "g", "sym", "expiry")})
    if not parts:
        return None
    K = np.unique(np.concatenate([p["strikes"] for p in parts]))
    aligned = []
    for p in parts:
        assert np.array_equal(p["sym"], parts[0]["sym"]), "stock universe changes within session"
        q = np.full((len(p["t"]), len(K), 2, 2), np.nan, np.float32)
        a = np.full(q.shape[:-1], np.inf, np.float32)
        ix = np.searchsorted(K, p["strikes"])
        q[:, ix] = p["opt"][:, :len(ix)]
        a[:, ix] = p["age"][:, :len(ix)]
        aligned.append((q, a))
    t = np.concatenate([p["t"] for p in parts])
    order = np.argsort(t, kind="stable")
    t = t[order]
    start = int(np.floor((t[0] + 19800) / 86400) * 86400 - 19800 + 33300)
    grid = start + np.arange(N)
    ix = np.searchsorted(t, grid, side="right") - 1
    lag = grid - t[np.maximum(ix, 0)]
    lag[ix < 0] = np.inf
    ix = np.maximum(ix, 0)

    def arr(k):
        return np.concatenate([p[k] for p in parts])[order][ix].astype(float)

    q = np.concatenate([a[0] for a in aligned])[order][ix]
    age = np.concatenate([a[1] for a in aligned])[order][ix] + lag[:, None, None]
    good = (q[..., 0] > 0) & (q[..., 1] >= q[..., 0]) & (age <= 3) & (age >= 0)
    q = np.where(good[..., None], q, np.nan)
    mid = q.mean(axis=-1)
    syn = K[None, :] + mid[:, :, 0] - mid[:, :, 1]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        rough = np.nanmedian(syn, axis=1)
        near = np.abs(K[None, :] - rough[:, None]) <= 150
        F = np.nanmedian(np.where(near, syn, np.nan), axis=1)
    F[np.sum(near & np.isfinite(syn), axis=1) < 3] = np.nan
    hw = arr("hw")
    hwa = arr("hwa") + lag[:, None]
    hw[(hw <= 0) | (hwa > 5) | (hwa < 0)] = np.nan
    sf = arr("sf"); sfa = arr("sfa") + lag[:, None]
    sfmid = np.where((sf[..., 0] > 0) & (sf[..., 1] >= sf[..., 0]) & (sfa <= 3), sf[..., :2].mean(axis=-1), np.nan)
    fu = arr("fut"); fa = arr("fa") + lag[:, None]
    fmid = np.where((fu[:, 0] > 0) & (fu[:, 1] >= fu[:, 0]) & (fa[:, 0] <= 3), fu[:, :2].mean(axis=1), np.nan)
    sister = np.full((N, 2), np.nan)
    sparts = []
    for path in sorted((ROOT / "data/research/13nov/work/R09/sister").glob(day + "*.npz")):
        track(path)
        with np.load(path) as z:
            sparts.append((z["t"], z["X"], z["A"]))
    if sparts:
        st = np.concatenate([p[0] for p in sparts]).astype(float); o = np.argsort(st, kind="stable"); st = st[o]
        si = np.searchsorted(st, grid, side="right") - 1
        sl = grid - st[np.maximum(si, 0)]; sl[si < 0] = np.inf; si = np.maximum(si, 0)
        X = np.concatenate([p[1] for p in sparts])[o][si]
        A = np.concatenate([p[2] for p in sparts])[o][si] + sl[:, None]
        sister[:, 0] = np.where((X[:, 6] > 0) & (X[:, 7] >= X[:, 6]) & (A[:, 3] <= 5), (X[:, 6] + X[:, 7]) / 2, np.nan)
        sister[:, 1] = np.where((X[:, 8] > 0) & (A[:, 4] <= 5), X[:, 8], np.nan)
    return dict(day=day, expiry=str(parts[0]["expiry"]), K=K, q=q, age=age, F=F, hw=hw, sf=sfmid,
                fmid=fmid, sis=sister, w=parts[0]["w"], groups=parts[0]["g"], symbols=parts[0]["sym"])


def features(D):
    F, hw, w = D["F"], D["hw"], D["w"]
    moves = {}
    for h in (60, 180, 300):
        r = hw / shift(hw, h) - 1
        ok = np.isfinite(r)
        den = (ok * w).sum(axis=1)
        valid = den >= .7 * w.sum()
        den = np.where(valid, den, np.nan)
        contrib = np.where(ok, r * w, 0)
        moves[f"hw{h}"] = F * contrib.sum(axis=1) / den
        moves[f"br{h}"] = np.where(ok, np.sign(r) * w, 0).sum(axis=1) / den
        moves[f"f{h}"] = F - shift(F, h)
        moves[f"cash_contribution{h}"] = F * contrib.sum(axis=1) / 100
        moves[f"coverage{h}"] = (ok * w).sum(axis=1) / w.sum()
        for label, mask in (("bank", D["groups"] == "bank"), ("nonbank", D["groups"] != "bank")):
            dd = (ok[:, mask] * w[mask]).sum(axis=1)
            dd = np.where(dd >= .7 * w[mask].sum(), dd, np.nan)
            moves[f"{label}{h}"] = F * contrib[:, mask].sum(axis=1) / dd
        absolute = np.abs(contrib)
        moves[f"concentration{h}"] = np.divide(absolute.max(axis=1), absolute.sum(axis=1), out=np.ones(N), where=absolute.sum(axis=1)>0)
        for j, label in enumerate(("bn", "fin")):
            moves[f"{label}{h}"] = F * (D["sis"][:, j] / shift(D["sis"][:, j], h) - 1)
    moves["future60"] = D["fmid"] - shift(D["fmid"], 60)
    moves["residual60"] = moves["hw60"] - moves["f60"]
    return moves


def signals(D, X):
    F = D["F"]
    hi = pd.Series(F).rolling(300, min_periods=270).max().shift(1).to_numpy()
    lo = pd.Series(F).rolling(300, min_periods=270).min().shift(1).to_numpy()
    prev_width = shift(hi-lo, 60)
    long_width = pd.Series(F).rolling(1800, min_periods=1500).max() - pd.Series(F).rolling(1800, min_periods=1500).min()
    out = {}
    for side, sign in (("CE", 1), ("PE", -1)):
        f, h, b, nb = (sign * X[k] for k in ("f60", "hw60", "bank60", "nonbank60"))
        br = sign * X["br60"]
        sis = (sign * X["bn60"] >= 8) & (sign * X["fin60"] >= 8)
        broad = (h >= 8) & (br >= .5) & (b > 0) & (nb > 0) & (X["concentration60"] <= .45)
        breakout = F > hi if sign == 1 else F < lo
        reversal = (sign * X["f300"] <= -12) & (f >= 4) & (br >= .35) & (nb > 0)
        rotation = (b >= 6) & (nb >= 4) & (sign * shift(X["nonbank60"], 60) <= 0) & (f >= 0)
        candidates = {
            "own_momentum_control": f >= 8,
            "heavyweight_thrust": (h >= 8) & (br >= .5),
            "broad_participation": broad & (f > 0),
            "sister_thrust": sis,
            "residual_catchup_proxy": (sign * X["residual60"] >= 8) & (h >= 8) & (f >= -2) & sis,
            "compression_release": breakout & (prev_width < .35 * long_width.to_numpy()) & (br >= .3) & (nb > 0),
            "breadth_reversal": reversal,
            "sector_rotation_release": rotation,
        }
        for family, condition in candidates.items():
            # Two consecutive observed seconds; no future confirmation or hindsight extrema.
            on = np.asarray(condition, bool)
            on &= np.r_[False, on[:-1]]
            eligible = np.flatnonzero(on & ~np.r_[False, on[:-1]] & np.isfinite(F) & (np.arange(N)>=1800) & (np.arange(N)<21000))
            last = -99999
            for i in eligible:
                if i-last >= SPEC["event_refractory_seconds"]:
                    out.setdefault(family, []).append((int(i), side))
                    last = i
    return {k: sorted(v) for k,v in out.items()}


def fills(D, i, side, delay, horizon):
    c = 0 if side == "CE" else 1
    F = D["F"][i]
    eligible = np.flatnonzero(D["K"] <= F if c == 0 else D["K"] >= F)
    if not len(eligible): return None, "no_contract"
    j = eligible[np.argmin(np.abs(D["K"][eligible]-F))]
    entry = None
    for t in range(i+delay, min(N, i+delay+6)):
        bid, ask = D["q"][t, j, c]
        if np.isfinite(ask) and t-D["age"][t,j,c] >= i+delay-1e-6:
            if 100*(ask-bid)/ask > SPEC["max_entry_spread_pct"]: return None,"wide_spread"
            entry = (t,float(ask)); break
    if entry is None: return None,"no_fresh_entry"
    tin, ask = entry; target=tin+horizon
    for t in range(target, min(N,target+6)):
        bid = D["q"][t,j,c,0]
        if np.isfinite(bid) and t-D["age"][t,j,c] >= target-1e-6:
            return dict(i_in=tin,i_out=t,K=float(D["K"][j]),entry=ask,exit=float(bid),
                        ret=100*(bid/ask-1),forward_move=(1 if c==0 else -1)*(D["F"][t]-F)),None
    return None,"no_fresh_exit"


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'spec.json').write_text(json.dumps(SPEC,indent=2))
    days=sorted({p.name[:10] for p in (ROOT/'data/research/ds_v2').glob('*.npz')})
    events=[]; outcomes=[]; coverage=[]; rejects=[]
    for day in days:
        D=load(day)
        if D is None: continue
        X=features(D); sig=signals(D,X)
        coverage.append(dict(day=day,expiry=D['expiry'],stock_weight=float(D['w'].sum()),
            forward_rows=int(np.isfinite(D['F']).sum()),hw60_rows=int(np.isfinite(X['hw60']).sum()),
            sister60_rows=int((np.isfinite(X['bn60'])&np.isfinite(X['fin60'])).sum())))
        for family, evs in sig.items():
            for i,side in evs:
                common=dict(day=day,expiry=D['expiry'],family=family,i=i,side=side,period='early' if day<'2026-11-05' else 'later')
                events.append(dict(common,**{k:float(v[i]) for k,v in X.items()}))
                for delay in SPEC['entry_delays_seconds']:
                    for h in SPEC['horizons_seconds']:
                        result,reason=fills(D,i,side,delay,h)
                        if result: outcomes.append(dict(common,delay=delay,horizon=h,**result))
                        else: rejects.append(dict(common,delay=delay,horizon=h,reason=reason))
        print(day,{k:len(v) for k,v in sig.items()},flush=True)
    E=pd.DataFrame(events); T=pd.DataFrame(outcomes)
    E.to_csv(OUT/'events.csv',index=False);T.to_csv(OUT/'outcomes.csv',index=False)
    pd.DataFrame(rejects).to_csv(OUT/'rejected_outcomes.csv',index=False)
    pd.DataFrame(coverage).to_csv(OUT/'coverage.csv',index=False)
    summary=[]
    for keys,g in T.groupby(['family','delay','horizon','period']):
        daily=g.groupby('day').ret.mean()
        summary.append(dict(zip(['family','delay','horizon','period'],keys),events=len(g),days=g.day.nunique(),
            mean_ret=float(g.ret.mean()),median_ret=float(g.ret.median()),win_pct=float(100*(g.ret>0).mean()),
            mean_daily_event_return=float(daily.mean()),positive_days=int((daily>0).sum())))
    payload=dict(spec=SPEC,summary=summary,manifest=MANIFEST,
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        limitations=['Events overlap across families and horizons; not independent trades or an account replay.',
          'No strategy-specific stops, source-book vetoes, integer sizing, charges or market impact.',
          'All history is reused development data; early/later split is descriptive only.',
          'Recorded receive-age freshness approximates quote arrival; not exchange execution.',
          'Residual catch-up is an uncalibrated proxy, not a fitted lead-lag model.'])
    (OUT/'results.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    print(pd.DataFrame(summary).query('delay==1 and horizon==300').to_string(index=False))


if __name__=='__main__': main()
