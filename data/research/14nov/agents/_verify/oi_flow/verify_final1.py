"""Skeptic check of FINAL1 (oi_flow/gen_cwab_h1800.py): reproduction, causality perturbation, delay, random null,
concentration. Read-only on everything outside this folder. py -3.13, single-threaded."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, pickle
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\oi_flow")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
import oi_lib

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\oi_flow"
GEN = r"D:\ApexOptions\data\research\14nov\agents\oi_flow\gen_cwab_h1800.py"
SPL = ("found", "judged", "window")
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


g = arena.load_gen(GEN)

# ── A. the official harness, expiry days (the generator returns [] on normal days: `if not D["dte0"]: return []`)
R = arena.evaluate(g, name="verify FINAL1", splits=SPL, day_types=("expiry",), save=os.path.join(OUT, "base_trades.parquet"))
R.to_csv(os.path.join(OUT, "A_evaluate.csv"), index=False)
arena.report(R)
log("A done")

# day lists exactly as evaluate builds them
DD = {}
for sp in SPL:
    DD[sp] = [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
json.dump(DD, open(os.path.join(OUT, "days.json"), "w"))

# memoise pricing per day inside THIS process only (the harness code path is unchanged; _price is pure)
_orig_price = arena._price
_PM = {}


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PM:
        _PM[k] = _orig_price(D, K, side, mode)
    return _PM[k]


arena._price = _price_memo

M_LO, M_HI = 15, (arena.EXP["t1"] - 59) // 60          # the rule's active minutes on expiry days (dcw15 needs m>=15)
store = {}
caus = []
for sp in SPL:
    for d in DD[sp]:
        _PM.clear()
        ctx = arena.context(d)
        if ctx is None:
            continue
        D = ctx["D"]
        sig = g(ctx)
        base = arena.run_day(ctx, sig)
        dl = {}
        for s_ in (30, 120):
            dl[s_] = arena.run_day(ctx, [(s[0] + s_, s[1], s[2], s[3]) for s in sig])
        # per-minute table: a CE bought at minute-end second 60m+59 with the idea's exits (hold 1800)
        tab = {}
        for m in range(M_LO, M_HI + 1):
            t = arena.run_day(ctx, [(60 * m + 59, "CE", "null", {"hold": 1800})])
            if t:
                tab[m] = (t[0]["i_in"], t[0]["i_out"], t[0]["ret"])
        # strike set vs prior close
        ch = oi_lib.chain(d)
        ks = ch["ks"] if ch else None
        pc = ctx["meta"]["pc"]
        cen = float(np.median(ks)) if ks is not None else np.nan
        # causality perturbation: cut the raw chain and the future after minute c, recompute signals, compare <= cut
        wx_full = arena._wx(d)
        t_ = pd.to_datetime(wx_full.datetime)
        mm = ((t_.dt.hour * 60 + t_.dt.minute) - 555).to_numpy()
        full_sig = sorted(int(s[0]) for s in sig)
        F0 = oi_lib.feats(ctx)
        bad = 0
        for c in (30, 75, 120, 180, 240, 300):
            wx_cut = wx_full[mm <= c].copy()
            arena._WXC[d] = wx_cut
            oi_lib._C.pop(d, None)
            D2 = dict(D)
            fw2 = np.array(D["fwd"], float).copy(); fw2[60 * c + 60:] = np.nan
            D2["fwd"] = fw2
            ctx2 = dict(ctx, D=D2)
            sig2 = sorted(int(s[0]) for s in g(ctx2))
            a = [x for x in full_sig if x <= 60 * c + 59]; b = [x for x in sig2 if x <= 60 * c + 59]
            F2 = oi_lib.feats(ctx2)
            rowsok = F0.minute <= c
            cols = [k for k in F0.columns if k not in ("minute", "i")]
            A0 = F0.loc[rowsok, cols].to_numpy(float); A2 = F2.loc[rowsok, cols].to_numpy(float)
            same = np.allclose(np.nan_to_num(A0, nan=-9e9), np.nan_to_num(A2, nan=-9e9), rtol=0, atol=1e-12)
            if a != b or not same:
                bad += 1
                diffc = [cols[j] for j in range(len(cols)) if not np.allclose(np.nan_to_num(A0[:, j], nan=-9e9), np.nan_to_num(A2[:, j], nan=-9e9))]
                caus.append(dict(day=d, cut=c, sig_full=len(a), sig_cut=len(b), diff_cols=diffc[:10]))
        arena._WXC[d] = wx_full
        oi_lib._C.pop(d, None)
        # bar-label alignment: does the option bar labelled minute m move with the future over (60m-1, 60m+59]?
        al = {}
        try:
            from s44_wxfeat import minute_grid
            katm = float(ks[np.argmin(np.abs(ks - pc))])
            cm = minute_grid(wx_full, f"opt:{int(katm)}:call")
            fw = FL._ffill0(D["fwd"])
            ends = np.minimum(np.arange(375) * 60 + 59, FL.N - 1)
            fe = fw[ends]
            dc = np.diff(cm); df_ = np.diff(fe)          # dc[k] = bar k+1 - bar k ; df_[k] = F(end k+1) - F(end k)
            for lagk, nm in ((0, "same"), (1, "fut_leads_1m"), (-1, "fut_lags_1m")):
                if lagk == 0:
                    x, y = dc, df_
                elif lagk == 1:
                    x, y = dc[:-1], df_[1:]
                else:
                    x, y = dc[1:], df_[:-1]
                ok = np.isfinite(x) & np.isfinite(y)
                al[nm] = float(np.corrcoef(x[ok], y[ok])[0, 1]) if ok.sum() > 30 else np.nan
        except Exception as e:
            al["err"] = str(e)
        store[d] = dict(split=sp, nsig=len(sig), sig_min=[int(s[0]) // 60 for s in sig], base=base, d30=dl[30], d120=dl[120],
                        tab=tab, pc=pc, cen=cen, ks=None if ks is None else ks.tolist(), caus_bad=bad, align=al,
                        open=ctx["meta"]["open"])
        log(sp, d, "sig", len(sig), "trades", len(base), "d30", len(dl[30]), "d120", len(dl[120]), "tab", len(tab),
            "pcATM", round(pc / 50) * 50 if pc else None, "cen", cen, "causal_bad", bad)
pickle.dump(dict(store=store, caus=caus), open(os.path.join(OUT, "store.pkl"), "wb"))
log("B done; causality failures:", len(caus))
for c in caus[:20]:
    print(c)
