"""diagnostic added AFTER analyze.py (not part of the pre-registered bar): the count-matched rejection null is biased low
for ideas that trade densely (to fit n non-overlapping trades in the window it keeps books whose trades exit early,
and early exits are mostly stop-outs). This computes an unconditioned per-trade null instead: the expected result of
ONE random trade (a coin with the idea's call share) at the idea's own time-of-day distribution (+-5 min), averaged
over the sessions of each split, exactly from the label bank. Compared with the idea's per-trade mean (trade-level SE).
It also measures the bias directly: the rejection null's implied per-trade mean is printed next to it."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ML = r"D:\ApexOptions\data\research\14nov\agents\ml_linear"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

SPL = ("found", "judged", "window")
IDEAS = {"cv_white": ("normal", "expiry"), "cv_s60": ("normal", "expiry"), "s10_zunion": ("normal", "expiry"),
         "mlA_causal": ("normal",), "pushfade_k27_d10": ("normal",), "rx30": ("normal",)}


def ddays(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DD = {(sp, typ): ddays(sp, typ) for sp in SPL for typ in ("normal", "expiry")}
TR = pd.read_parquet(os.path.join(HERE, "pass_trades.parquet"))
cols = ["day", "minute", "CE_ret", "PE_ret"]
L = pd.concat([pd.read_parquet(os.path.join(ML, "labels_found.parquet"), columns=cols)]
              + [pd.read_parquet(os.path.join(HERE, f"labels_{sp}.parquet"), columns=cols) for sp in ("judged", "window")], ignore_index=True)
CE = L.pivot(index="day", columns="minute", values="CE_ret").reindex(columns=range(345))
PE = L.pivot(index="day", columns="minute", values="PE_ret").reindex(columns=range(345))
out = []
for name, typs in IDEAS.items():
    T = TR[(TR.variant == name) & (TR.delay == 0)]
    for typ in typs:
        alld = sum((DD[(sp, typ)] for sp in SPL), [])
        T0 = T[T.day.isin(alld)]
        m = np.clip(((T0.i_in.to_numpy() - 1 - 59) / 60.0).round().astype(int), 5, 344)
        lo, hi = m.min(), m.max()
        w = np.zeros(345)
        for j in range(-5, 6):
            np.add.at(w, np.clip(m + j, lo, hi), 1.0)
        w /= w.sum()
        pce = float((T0.side == "CE").mean())
        for sp in SPL:
            days = [d for d in DD[(sp, typ)] if d in CE.index]
            v = pce * CE.loc[days].to_numpy() + (1 - pce) * PE.loc[days].to_numpy()
            ok = np.isfinite(v)
            num = np.nansum(np.where(ok, v, 0) * w[None, :]); den = (ok * w[None, :]).sum()
            null_pt = num / den
            Ts = T0[T0.split == sp]
            pt = Ts.ret.mean() if len(Ts) else np.nan
            se = Ts.ret.std(ddof=1) / np.sqrt(len(Ts)) if len(Ts) > 1 else np.nan
            out.append(dict(idea=name, days=typ, split=sp, trades=len(Ts), idea_per_trade=round(pt, 2),
                            null_per_trade=round(null_pt, 2), diff=round(pt - null_pt, 2), t_vs_null=round((pt - null_pt) / se, 2) if se == se and se > 0 else None))
R = pd.DataFrame(out)
R.to_csv(os.path.join(HERE, "diag_pertrade.csv"), index=False)
pd.set_option("display.width", 200)
print(R.to_string(index=False))
