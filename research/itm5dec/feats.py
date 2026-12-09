"""5 Dec (owner: "leverage data from ITM options ... combined along with VWAP and AVWAP"; "which trades you missed
on taped data"; "how you could have avoided loss-making trades").

READINGS, WRITTEN BEFORE ANY RESULT. Every reading is +1 (points up), -1 (points down) or 0, at each second, from
rows up to that second only. "ITM call" = the call whose strike is 100 to 150 points under the forward; "ITM put" = the
put whose strike is 100 to 150 points over it. The strike is re-chosen each second; each option is read against its OWN
history, so a change of strike is not a jump.

  itm_vwap    ITM call trades above its own day VWAP (the exchange's average traded price) AND ITM put below its own
              -> up.   Call below and put above -> down.   Otherwise 0.
  itm_avwap   each option against its own anchored VWAPs (one-minute bars of its last price and traded quantity,
              anchors = its session high so far and its session low so far):
              STRONG = above its AVWAP from its high;  WEAK = below its AVWAP from its low.
              call STRONG and put WEAK -> up;  put STRONG and call WEAK -> down.
  itm_flow    traded quantity in the last 5 minutes: (ITM call - ITM put) / (sum), beyond +-0.33
  itm_oi      last 15 minutes: ITM call price up with its open interest up (fresh buying), and not the same in the
              ITM put -> up; mirrored -> down
  itm_book    resting buy share of the book, tbq / (tbq + tsq), ITM call minus ITM put, 60-second mean beyond +-0.10
  itm_ext     time value (price minus intrinsic) of the ITM call rose and of the ITM put fell over 5 minutes, by at
              least 1 point each -> up; mirrored -> down
  fut_vwap    the future above its session VWAP -> up, below -> down
  av5         the future against the two five-day AVWAPs (apex/engine/avwap.py): above both -> up, below both -> down
Also stored, for the trade's own side: gap5 (points beyond the supportive five-day AVWAP).
The fixed numbers (0.33, 0.10, 1 point, 5 / 15 minutes, 100-150 points) were set here, before any table, and are not tuned.

    py -3.13 research/itm5dec/feats.py        writes out/feat_<day>.npz for every recorded day"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
from apex.engine import avwap as AV
OUT = os.path.join(ROOT, "research", "itm5dec", "out")
N = FL.N
NAMES = ("itm_vwap", "itm_avwap", "itm_flow", "itm_oi", "itm_book", "itm_ext", "fut_vwap", "av5")


def ff(a):
    s = a.shape
    return pd.DataFrame(a.reshape(s[0], -1)).ffill().to_numpy().reshape(s)


def lag(x, L):
    o = np.full(x.shape, np.nan); o[L:] = x[:-L]; return o


def opt_avwap(ltp, ttq):
    """[N, K, 2] last price and cumulative quantity (forward filled) -> (from_high, from_low) [N, K, 2]: the AVWAP of
    each option anchored at its session high / low so far, from one-minute bars BEFORE the current minute."""
    n, K, _ = ltp.shape
    m = 375
    x = ltp[:m * 60].reshape(m, 60, K, 2)
    h, l, c = np.nanmax(x, 1), np.nanmin(x, 1), x[:, -1]
    q = ttq[:m * 60].reshape(m, 60, K, 2)[:, -1]
    v = np.diff(np.concatenate([np.nan_to_num(ttq[:1]), np.nan_to_num(q)]), axis=0)
    v = np.where(np.isfinite(v) & (v > 0), v, 0.0)
    tp = np.nan_to_num((h + l + c) / 3.0)
    v = np.where(np.isfinite(h), v, 0.0)
    cpv, cv = np.cumsum(tp * v, 0), np.cumsum(v, 0)
    cpv0, cv0 = np.concatenate([np.zeros((1, K, 2)), cpv]), np.concatenate([np.zeros((1, K, 2)), cv])
    hi, lo = np.full((m, K, 2), np.nan), np.full((m, K, 2), np.nan)
    ah, al = np.zeros((K, 2), int), np.zeros((K, 2), int)
    mh, ml = np.full((K, 2), -np.inf), np.full((K, 2), np.inf)
    kk, ss = np.meshgrid(np.arange(K), np.arange(2), indexing="ij")
    for b in range(1, m):                       # bars [0, b): bar b-1 has just finished
        nh, nl = h[b - 1], l[b - 1]
        up, dn = np.isfinite(nh) & (nh > mh), np.isfinite(nl) & (nl < ml)
        mh, ml = np.where(up, nh, mh), np.where(dn, nl, ml)
        ah, al = np.where(up, b - 1, ah), np.where(dn, b - 1, al)
        for out, a in ((hi, ah), (lo, al)):
            w = cv0[b] - cv0[a, kk, ss]
            out[b] = np.where(w > 0, (cpv0[b] - cpv0[a, kk, ss]) / np.where(w > 0, w, 1.0), np.nan)
    rep = lambda a: np.concatenate([np.repeat(a, 60, 0), a[-1:]])
    return rep(hi), rep(lo)


def one(day):
    p = os.path.join(OUT, f"opt_{day}.npz")
    D = FL.load_day(day)
    if D is None or not os.path.exists(p):
        return day, False
    z = np.load(p)
    if str(z["expiry"]) != str(D["expiry"]):
        return day, False
    K = z["K"].astype(float)
    ltp, avg, ttq, oi, tbq, tsq = (ff(z[k].astype(float)) for k in ("ltp", "avg", "ttq", "oi", "tbq", "tsq"))
    avg = np.where(avg > 0, avg, np.nan)
    fwd = pd.Series(D["fwd"].astype(float)).ffill().to_numpy()
    ok = np.isfinite(fwd)
    f0 = np.where(ok, fwd, K.mean())
    kc, kp = np.floor(f0 / 50.0) * 50.0 - 100.0, np.ceil(f0 / 50.0) * 50.0 + 100.0
    jc, jp = np.searchsorted(K, kc), np.searchsorted(K, kp)
    good = ok & (jc >= 0) & (jc < len(K)) & (jp < len(K))
    good &= (K[np.clip(jc, 0, len(K) - 1)] == kc) & (K[np.clip(jp, 0, len(K) - 1)] == kp)
    jc, jp = np.clip(jc, 0, len(K) - 1), np.clip(jp, 0, len(K) - 1)
    r = np.arange(N)
    C = lambda a, L=0: a[np.clip(r - L, 0, N - 1), jc, 0]     # the strike chosen NOW, read L seconds ago
    P = lambda a, L=0: a[np.clip(r - L, 0, N - 1), jp, 1]
    sg = lambda up, dn: np.where(up & ~dn, 1.0, np.where(dn & ~up, -1.0, 0.0))
    F = {}
    c, pt = C(ltp), P(ltp)
    F["itm_vwap"] = sg((c > C(avg)) & (pt < P(avg)), (c < C(avg)) & (pt > P(avg)))
    hi, lo = opt_avwap(ltp, ttq)
    cs, cw = c > C(hi), c < C(lo)
    ps, pw = pt > P(hi), pt < P(lo)
    F["itm_avwap"] = sg(cs & pw, ps & cw)
    dc, dp = C(ttq) - C(ttq, 300), P(ttq) - P(ttq, 300)
    fl = np.where((dc + dp) > 0, (dc - dp) / np.where((dc + dp) > 0, dc + dp, 1.0), np.nan)
    F["itm_flow"] = sg(fl > 0.33, fl < -0.33)
    cu = (C(oi) > C(oi, 900)) & (c > C(ltp, 900))
    pu = (P(oi) > P(oi, 900)) & (pt > P(ltp, 900))
    F["itm_oi"] = sg(cu, pu)
    bs = lambda a, b: a / np.where((a + b) > 0, a + b, np.nan)
    bk = pd.Series(bs(C(tbq), C(tsq)) - bs(P(tbq), P(tsq))).rolling(60, min_periods=30).mean().to_numpy()
    F["itm_book"] = sg(bk > 0.10, bk < -0.10)
    ec = (c - np.maximum(fwd - K[jc], 0.0)) - (C(ltp, 300) - np.maximum(lag(fwd, 300) - K[jc], 0.0))
    ep = (pt - np.maximum(K[jp] - fwd, 0.0)) - (P(ltp, 300) - np.maximum(K[jp] - lag(fwd, 300), 0.0))
    F["itm_ext"] = sg((ec >= 1.0) & (ep <= -1.0), (ep >= 1.0) & (ec <= -1.0))
    fm = pd.Series(D["fmid"].astype(float)).ffill().to_numpy()
    cvol = FL._ffill0(D["fvol"].astype(float))
    dv = np.diff(np.r_[cvol[0], cvol]); dv = np.where(np.isfinite(dv) & (dv > 0) & np.isfinite(fm), dv, 0.0)
    w = np.cumsum(dv)
    vw = np.where(w > 0, np.cumsum(np.nan_to_num(fm) * dv) / np.where(w > 0, w, 1.0), np.nan)
    F["fut_vwap"] = sg(fm > vw, fm < vw)
    S = AV.load_bars()
    hi5, lo5 = np.full(N, np.nan), np.full(N, np.nan)
    if day in S:
        prior = [S[d] for d in sorted(S) if d < day]
        for b in range(2, 376):
            lv = AV.levels(prior, S[day], b)
            if lv and lv["hi"] is not None and lv["lo"] is not None:
                hi5[b * 60:(b + 1) * 60], lo5[b * 60:(b + 1) * 60] = lv["hi"], lv["lo"]
    F["av5"] = sg((fm > hi5) & (fm > lo5), (fm < hi5) & (fm < lo5))
    for k in ("itm_vwap", "itm_avwap", "itm_flow", "itm_oi", "itm_book", "itm_ext"):
        F[k] = np.where(good, F[k], np.nan)
    np.savez_compressed(os.path.join(OUT, f"feat_{day}.npz"), fm=fm, fwd=fwd, vw=vw, hi5=hi5, lo5=lo5, good=good,
                        cvw=c / C(avg) - 1.0, pvw=pt / P(avg) - 1.0, **{k: v.astype(np.float32) for k, v in F.items()})
    return day, True


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    days = [d for d in FL.days() if len(sys.argv) < 2 or d in sys.argv[1:]]
    with ProcessPoolExecutor(max_workers=5) as ex:
        for d, ok in ex.map(one, days):
            print(d, ok, flush=True)
