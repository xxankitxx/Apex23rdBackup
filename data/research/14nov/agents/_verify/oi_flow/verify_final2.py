"""Skeptic check of FINAL2 (oi_flow/gen_cwab_nf_h1800.py: call-wall abandon + bullish near-the-money writer flow, CE,
expiry days, hold 1800): reproduction, causality perturbation, 30/120-s delay, per-minute outcome table for the random
null. Read-only on everything outside this folder. py -3.13, single-threaded. Writes f2_* files here."""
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
GEN = r"D:\ApexOptions\data\research\14nov\agents\oi_flow\gen_cwab_nf_h1800.py"
SPL = ("found", "judged", "window")
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


g = arena.load_gen(GEN)

# ── A. the official harness on expiry days (the generator returns [] on normal days: `if not D["dte0"]: return []`)
R = arena.evaluate(g, name="verify FINAL2", splits=SPL, day_types=("expiry",), save=os.path.join(OUT, "f2_base_trades.parquet"))
R.to_csv(os.path.join(OUT, "f2_A_evaluate.csv"), index=False)
arena.report(R)
log("A done")

DD = {}
for sp in SPL:
    DD[sp] = [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
json.dump(DD, open(os.path.join(OUT, "f2_days.json"), "w"))

# normal-day sanity: the generator must return [] on a normal session (two sampled)
nd = [d for d in arena.sessions("found") if d in lab1s.meta() and not arena.is_expiry(d)][:2]
for d in nd:
    c = arena.context(d)
    if c is not None:
        log("normal day", d, "signals", len(g(c) or []))

_orig_price = arena._price
_PM = {}


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PM:
        _PM[k] = _orig_price(D, K, side, mode)
    return _PM[k]


arena._price = _price_memo

M_LO, M_HI = 15, (arena.EXP["t1"] - 59) // 60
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
        dl = {s_: arena.run_day(ctx, [(s[0] + s_, s[1], s[2], s[3]) for s in sig]) for s_ in (30, 120)}
        tab = {}
        for m in range(M_LO, M_HI + 1):
            t = arena.run_day(ctx, [(60 * m + 59, "CE", "null", {"hold": 1800})])
            if t:
                tab[m] = (int(t[0]["i_in"]), int(t[0]["i_out"]), float(t[0]["ret"]))
        # causality perturbation: drop the raw chain rows after minute c and the future after second 60c+59;
        # every feature and signal at or before minute c must be unchanged
        wx_full = arena._wx(d)
        t_ = pd.to_datetime(wx_full.datetime)
        mm = ((t_.dt.hour * 60 + t_.dt.minute) - 555).to_numpy()
        full_sig = sorted(int(s[0]) for s in sig)
        oi_lib._C.pop(d, None)
        F0 = oi_lib.feats(ctx)
        bad = 0
        for c in (20, 45, 90, 150, 210, 270, 320):
            arena._WXC[d] = wx_full[mm <= c].copy()
            oi_lib._C.pop(d, None)
            D2 = dict(D)
            fw2 = np.array(D["fwd"], float).copy(); fw2[60 * c + 60:] = np.nan
            D2["fwd"] = fw2
            ctx2 = dict(ctx, D=D2)
            sig2 = sorted(int(s[0]) for s in g(ctx2))
            a = [x for x in full_sig if x <= 60 * c + 59]; b = [x for x in sig2 if x <= 60 * c + 59]
            F2 = oi_lib.feats(ctx2)
            rowsok = (F0.minute <= c).to_numpy()
            cols = [k for k in F0.columns if k not in ("minute", "i")]
            A0 = F0.loc[rowsok, cols].to_numpy(float); A2 = F2.loc[rowsok, cols].to_numpy(float)
            same = np.allclose(np.nan_to_num(A0, nan=-9e9), np.nan_to_num(A2, nan=-9e9), rtol=0, atol=1e-12)
            if a != b or not same:
                bad += 1
                diffc = [cols[j] for j in range(len(cols)) if not np.allclose(np.nan_to_num(A0[:, j], nan=-9e9), np.nan_to_num(A2[:, j], nan=-9e9))]
                caus.append(dict(day=d, cut=c, sig_full=len(a), sig_cut=len(b), diff_cols=diffc[:10]))
        arena._WXC[d] = wx_full
        oi_lib._C.pop(d, None)
        # which signals FINAL1 had that the nf15 > 0 condition removed (for the incremental-value check)
        O = oi_lib.feats(ctx)
        wall = (O.dcw15.to_numpy() <= -0.008)
        nfpos = (O.nf15.to_numpy() > 0)
        store[d] = dict(split=sp, nsig=len(sig), sig_min=[int(s[0]) // 60 for s in sig], base=base, d30=dl[30], d120=dl[120],
                        tab=tab, caus_bad=bad, wall_min=O.minute.to_numpy()[wall].tolist(),
                        wall_nf_min=O.minute.to_numpy()[wall & nfpos].tolist())
        log(sp, d, "sig", len(sig), "trades", len(base), "d30", len(dl[30]), "d120", len(dl[120]), "tab", len(tab),
            "wall", int(wall.sum()), "wall&nf", int((wall & nfpos).sum()), "causal_bad", bad)
pickle.dump(dict(store=store, caus=caus, cool=int(arena.EXP["cool"]), t0=int(arena.EXP["t0"]), t1=int(arena.EXP["t1"])),
            open(os.path.join(OUT, "f2_store.pkl"), "wb"))
log("B done; causality failures:", len(caus))
for c in caus[:20]:
    print(c)
