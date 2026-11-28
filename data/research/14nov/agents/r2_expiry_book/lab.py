"""r2_expiry_book lab: one pass over the FOUND expiry sessions (tuning only), every stream x exit variant priced by
arena.run_day (pricing memoised per (day, strike, side) inside this process; arena's file is not edited).

Streams (expiry days only):
  champ   the champion's expiry breakout (lab1s.sig_exp, as gen_champion.py)
  fb      failed_brk OR15 slow failure (gen_fb_or15slow.py)
  gk70/80/90  greeks_select late deep-ITM momentum at dt 0.70 / 0.80 / 0.90 (plateau check)
  hmmF    the busy-follow leg of regime gen_hmm_switch (fade leg removed)
  cwab    oi_flow call-wall abandon (reference only)
Exit overlays: hold 900 / 1800 / 2700 / 3600; OI writer-flow exit for LOSING trades (15-min PCR change against the
position by q, forward against the entry at that minute end) at q 0.05 / 0.10; side filters all / PE / CE.
Output: lab_found_trades.parquet (one row per trade, column var) and lab_found_sigs.pkl."""
import os, sys, time, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
AG = os.path.dirname(HERE)
for p in (r"D:\ApexOptions", r"D:\ApexOptions\data\research\14nov\work", os.path.join(AG, "failed_brk"),
          os.path.join(AG, "greeks_select"), os.path.join(AG, "regime"), os.path.join(AG, "oi_flow")):
    sys.path.insert(0, p)
import numpy as np, pandas as pd
import arena, lab1s
import fb_books, gk, regime_lib, oi_lib, gen_cwab

_PC = {}
_orig_price = arena._price


def _cached_price(D, K, side, mode):
    key = (D["day"], float(K), side, mode)
    if key not in _PC:
        _PC[key] = _orig_price(D, K, side, mode)
    return _PC[key]


arena._price = _cached_price

FB = fb_books.union(fb_books.OR15_X)
GK = {f"gk{int(d*100)}": gk.make(mode="mom", W=20, g=0.30, dt=d, days="expiry") for d in (0.70, 0.80, 0.90)}
HMMF = regime_lib.make([(10, 0.2, -1.0, 0.7, ("expiry",))])


def oi_hold(i, side, O, fs, q, H):
    """seconds after the fill (row i+1) at which the writer-flow exit fires for a LOSING trade, else H."""
    if O is None:
        return H
    sg = 1.0 if side == "CE" else -1.0
    rows = O.i.to_numpy(); dp = O.dpcr15.to_numpy()
    with np.errstate(invalid="ignore"):
        m = (rows > i + 1) & (rows <= i + 1 + H) & (sg * dp <= -q) & (sg * (fs[rows] - fs[i]) < 0)
    w = np.flatnonzero(m)
    return H if not len(w) else int(rows[w[0]] - (i + 1))


def with_exits(sigs, hold, q, O, fs, sidef):
    out = []
    for s in sigs:
        i, side, tag = int(s[0]), s[1], s[2]
        if sidef != "all" and side != sidef:
            continue
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        H = hold if hold else ex.get("hold", arena.EXP["hold"])
        if q:
            H = oi_hold(i, side, O, fs, q, H)
        ex["hold"] = H
        out.append((i, side, tag, ex))
    return out


def main(days=None):
    days = days or [d for d in arena.sessions("found") if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)]
    allT, allS, info = [], {}, []
    t0 = time.time()
    for n, d in enumerate(days):
        ta = time.time()
        ctx = arena.context(d)
        if ctx is None:
            continue
        D, X = ctx["D"], ctx["X"]
        O = oi_lib.feats(ctx)
        fs = np.asarray(D["fs"], float)
        S = {"champ": list(lab1s.sig_exp(D, X)), "fb": FB(ctx), "hmmF": HMMF(ctx), "cwab": gen_cwab.signals(ctx)}
        for k, g in GK.items():
            S[k] = g(ctx)
        allS[d] = S
        fw = arena.FL._ffill0(D["fwd"])
        info.append(dict(day=d, open=float(fw[60]), close=float(fw[20700]), hi=float(np.nanmax(fw[60:20700])), lo=float(np.nanmin(fw[60:20700])),
                         em=ctx["meta"]["em"], has_oi=O is not None))
        tb = time.time()
        for st, sigs in S.items():
            holds = (None, 1800, 2700, 3600) if st not in ("gk70", "gk90", "cwab") else (None, 2700)
            for hold in holds:
                for q in (0, 0.05, 0.10):
                    for sidef in ("all", "PE", "CE"):
                        if st in ("gk70", "gk90", "cwab") and (q or sidef != "all"):
                            continue
                        v = f"{st}|h{hold or 'def'}|q{q}|{sidef}"
                        T = arena.run_day(ctx, with_exits(sigs, hold, q, O, fs, sidef))
                        for t in T:
                            t["var"] = v
                        allT += T
        _PC.clear()
        print(f"{n+1}/{len(days)} {d} ctx {tb-ta:.1f}s runs {time.time()-tb:.1f}s  sigs " + " ".join(f"{k}:{len(v)}" for k, v in S.items()), flush=True)
    T = pd.DataFrame(allT)
    T.to_parquet(os.path.join(HERE, "lab_found_trades.parquet"))
    pickle.dump(dict(sigs=allS, info=info), open(os.path.join(HERE, "lab_found_sigs.pkl"), "wb"))
    print("done", len(T), f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
