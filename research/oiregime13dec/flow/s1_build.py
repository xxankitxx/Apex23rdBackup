"""13 Dec, flow step 1: opening-versus-closing decomposition of option volume, per strike, side and minute.

    py -3.13 research/oiregime13dec/flow/s1_build.py scan      lag scan on discovery days (second level + minute level)
    py -3.13 research/oiregime13dec/flow/s1_build.py build L   build out/flow_<day>.npz for all days with lag L seconds

Method. The exchange republishes each strike's open interest once a minute, each strike at its own second of the
minute. For a strike and side, let t_1 < t_2 < ... be the seconds at which its OI changes. For interval i:
    dOI_i = OI(t_i) - OI(t_{i-1});   V_i, B_i, S_i = traded, buyer-signed, seller-signed quantity in (t_{i-1}-L, t_i-L]
    open_i = min(max(dOI_i,0), V_i), close_i = min(max(-dOI_i,0), V_i);  b_i = B_i/(B_i+S_i)
    long opening LO = open*b, writing WR = open*(1-b), short covering SC = close*b, long liquidation LL = close*(1-b)
    rupees = quantity x mean mid price of the interval. With B+S = 0 the quantity goes to 'unsigned' (UO, UC).
Each interval is credited to the grid minute m with 60(m-1) < t_i <= 60m: known at minute m, causal.
"""
import sys, os
import numpy as np
from scipy.stats import rankdata
import flowlib as L_

def load(day):
    z = np.load(os.path.join(L_.OPT, f"opt_{day}.npz"), allow_pickle=True)
    a = np.load(os.path.join(L_.PAN, f"aux_{day}.npz"), allow_pickle=True)
    K = z["K"].astype(int)
    ak = {int(k): j for j, k in enumerate(a["K1"])}
    sel = np.array([ak.get(int(k), -1) for k in K])
    oi = L_.ffill(z["oi"])
    tq = np.nan_to_num(L_.ffill(z["ttq"]))
    bid, ask, ltp = L_.ffill(z["bid"]), L_.ffill(z["ask"]), L_.ffill(z["ltp"])
    mid = np.where((bid > 0) & (ask >= bid), 0.5 * (bid + ask), ltp)
    def sg(nm):
        o = np.zeros((L_.N, len(K), 2))
        o[:, sel >= 0] = a[nm][:, sel[sel >= 0]]
        return np.cumsum(o, axis=0)
    return K, oi, tq, mid, sg("obuy"), sg("osell")


def scan():
    lags = list(range(-20, 41, 4)) + [50, 60, 90, 120, 180]
    rows = []
    mrows = []
    for day in L_.DISC:
        K, oi, tq, mid, cb, cs = load(day)
        d = np.diff(oi, axis=0)
        tick = np.isfinite(d) & (d != 0)
        r = []
        for Lg in lags:
            xs, ys = [], []
            for j in range(len(K)):
                for s in (0, 1):
                    t = np.where(tick[:, j, s])[0] + 1
                    t = t[(t - 60 - Lg >= 0) & (t - Lg < L_.N) & (t - Lg >= 0)]
                    if len(t) < 30:
                        continue
                    v = tq[t - Lg, j, s] - tq[t - 60 - Lg, j, s]
                    xs.append(rankdata(np.abs(d[t - 1, j, s])) / len(t))
                    ys.append(rankdata(v) / len(t))
            r.append(np.corrcoef(np.concatenate(xs), np.concatenate(ys))[0, 1])
        rows.append(r)
        # minute grid: |dOI[m]| against V[m-k], k = -1..3 (rank correlation inside each strike-day)
        p = L_.panel(day)
        kt = np.isin(p["K"], p["K_tape"])
        o, v = p["oi"][:, kt], p["vol"][:, kt]
        do = np.abs(np.diff(o, axis=0, prepend=o[:1]))
        mr = []
        for k in (-1, 0, 1, 2, 3):
            xs, ys = [], []
            for j in range(o.shape[1]):
                for s in (0, 1):
                    a_, b_ = do[5:, j, s], np.roll(v[:, j, s], k)[5:]
                    ok = np.isfinite(a_) & np.isfinite(b_)
                    if ok.sum() > 100 and a_[ok].std() > 0 and b_[ok].std() > 0:
                        xs.append(rankdata(a_[ok]) / ok.sum()); ys.append(rankdata(b_[ok]) / ok.sum())
            mr.append(np.corrcoef(np.concatenate(xs), np.concatenate(ys))[0, 1])
        mrows.append(mr)
        print(day, "sec-lag best", lags[int(np.argmax(r))], " minute-lag corr", np.round(mr, 3), flush=True)
    R = np.array(rows)
    print("second-level lag scan, mean rank corr over", len(L_.DISC), "discovery days (lag s: corr, days where best)")
    best = np.array(lags)[R.argmax(1)]
    for i, Lg in enumerate(lags):
        print(f"  {Lg:4d}: {R[:, i].mean():.4f}  best on {int((best == Lg).sum())} days")
    MR = np.array(mrows)
    print("minute-grid lag k (V shifted k minutes earlier than dOI) -1,0,1,2,3:", np.round(MR.mean(0), 4),
          " best k per day counts:", np.bincount(MR.argmax(1), minlength=5))
    np.savez(os.path.join(L_.OUT, "lagscan.npz"), lags=lags, R=R, MR=MR, days=L_.DISC)


def build(Lg):
    stats = []
    for day in L_.DAYS:
        K, oi, tq, mid, cb, cs = load(day)
        p = L_.panel(day)
        nk = len(K)
        cm = np.cumsum(np.nan_to_num(mid), axis=0)
        cn = np.cumsum(np.isfinite(mid), axis=0)
        names = ["V", "B", "S", "dOI", "LO", "SC", "WR", "LL", "UO", "UC", "LO_r", "SC_r", "WR_r", "LL_r", "V_r", "clip"]
        A = {n: np.zeros((L_.M, nk, 2)) for n in names}
        viol = tot = 0
        sumabs = sumV = 0.0
        for j in range(nk):
            for s in (0, 1):
                x = oi[:, j, s]
                d = np.diff(x)
                t = np.where(np.isfinite(d) & (d != 0))[0] + 1
                if len(t) < 2:
                    continue
                t0, t1 = t[:-1], t[1:]
                a0, a1 = np.clip(t0 - Lg, 0, L_.N - 1), np.clip(t1 - Lg, 0, L_.N - 1)
                doi = x[t1] - x[t0]
                V = tq[a1, j, s] - tq[a0, j, s]
                B = cb[a1, j, s] - cb[a0, j, s]
                S = cs[a1, j, s] - cs[a0, j, s]
                n_ = np.maximum(cn[a1, j, s] - cn[a0, j, s], 1)
                px = (cm[a1, j, s] - cm[a0, j, s]) / n_
                px = np.where(px > 0, px, np.nan_to_num(mid[t1, j, s]))
                V = np.maximum(V, 0)
                opn = np.minimum(np.maximum(doi, 0), V)
                cls = np.minimum(np.maximum(-doi, 0), V)
                bs = B + S
                b = np.where(bs > 0, B / np.where(bs > 0, bs, 1), np.nan)
                has = bs > 0
                m = np.minimum((t1 + 59) // 60, L_.M - 1)
                q = dict(V=V, B=B, S=S, dOI=doi, LO=np.where(has, opn * b, 0), WR=np.where(has, opn * (1 - b), 0),
                         SC=np.where(has, cls * b, 0), LL=np.where(has, cls * (1 - b), 0),
                         UO=np.where(has, 0, opn), UC=np.where(has, 0, cls), clip=(np.abs(doi) > V).astype(float))
                for n in ("LO", "SC", "WR", "LL"):
                    q[n + "_r"] = np.nan_to_num(q[n]) * px
                q["V_r"] = V * px
                for n, v in q.items():
                    np.add.at(A[n][:, j, s], m, np.nan_to_num(v))
                viol += int((np.abs(doi) > V).sum()); tot += len(doi)
                sumabs += float(np.minimum(np.abs(doi), V).sum()); sumV += float(V.sum())
        kx = {int(k): i for i, k in enumerate(p["K"])}
        jj = np.array([kx[int(k)] for k in K])
        ex = {n: p[n][:, jj] for n in ("px", "delta", "oi", "tbq", "tsq", "spread", "quoted")}
        ex["iv"], ex["gamma"] = p["iv"][:, jj], p["gamma"][:, jj]
        np.savez_compressed(os.path.join(L_.OUT, f"flow_{day}.npz"), day=day, K=K, lag=Lg, expiry_day=bool(p["expiry_day"]),
                            F=p["agg_F"], T=p["agg_T_years"], after_gap=p["agg_after_gap"], **A, **ex)
        r = A["LO_r"].sum() + A["SC_r"].sum() + A["WR_r"].sum() + A["LL_r"].sum()
        stats.append((day, tot, viol / max(tot, 1), sumabs / max(sumV, 1), r / max(A["V_r"].sum(), 1)))
        print(day, f"intervals {tot}  |dOI|>V {viol / max(tot, 1):.3f}  sum|dOI|/sumV {sumabs / max(sumV, 1):.3f}  "
              f"classified rupees/turnover {r / max(A['V_r'].sum(), 1):.3f}  "
              f"LO {A['LO_r'].sum() / 1e7:,.0f} WR {A['WR_r'].sum() / 1e7:,.0f} SC {A['SC_r'].sum() / 1e7:,.0f} LL {A['LL_r'].sum() / 1e7:,.0f} cr", flush=True)
    import pandas as pd
    pd.DataFrame(stats, columns=["day", "intervals", "viol_share", "absdoi_over_vol", "classified_share"]).to_csv(
        os.path.join(L_.OUT, "build_stats.csv"), index=False)


if __name__ == "__main__":
    if sys.argv[1] == "scan":
        scan()
    else:
        build(int(sys.argv[2]))
