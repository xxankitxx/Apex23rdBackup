"""trend_day (14 Nov 2026, 30-agent search): read the day's character every minute and trade it.

Decision at each minute's last second i = 60m+59, rows <= i only, normal (non-expiry) sessions, 10:15 to 14:45:
  R     = day range so far / em (the one-sigma day move)                     range expansion
  one   = (price - open) / day range so far, in [-1, 1]                      one-sidedness
  sg    = sign(price - open)                                                 the day's direction
  vside = mean sign of (price - VWAP) over the last 60 minutes               VWAP from the captured minute data
          (the time-weighted average from the open when the session has none)
  hwd   = sg x mean over 30 minutes of the 15-minute heavyweight breadth     one-sided (> 0) or diverging (< 0)

TREND day (R >= 0.55 and |one| >= 0.5):
  mode "union"/"div": the heavyweights stop agreeing (hwd < 0) -> buy AGAINST the day (the found-half table showed
                      buying WITH the trend on detected trend days loses about 2.5 % a trade at every threshold)
  mode "with":        the theme's original hypothesis, kept for the record: hwd > 0, price above VWAP for most of the
                      hour (vside >= 0.6 in the day's direction), a pullback of >= 0.3 x em15 from the day's extreme
                      and the last 5 minutes resuming -> buy WITH the day
RANGE day (R < 0.55 and |vside| < 0.5, mode "union"): fade the day-range edge (pos >= 0.9 -> PE, <= 0.1 -> CE).
Exits: the champion's normal-day ladder (arena default). Expiry days: no trades (every expiry variant lost on found).
"""
import numpy as np

P = dict(mode="union", R_T=0.55, ONE_T=0.5, HWD=0.0, VS_R=0.5, POS=0.9, M0=60, M1=330, VS_W=0.6, PB_W=0.3)


def signals(ctx, p=None):
    p = dict(P, **(p or {}))
    D, X, M, meta = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
    if D["dte0"]:
        return []
    em = meta.get("em")
    if not em or em != em:
        return []
    fs = np.asarray(D["fs"], float)
    ok = np.isfinite(fs)
    if not ok.any():
        return []
    first = int(np.argmax(ok))
    v = fs.copy()
    v[:first] = fs[first]
    for k in np.flatnonzero(~np.isfinite(v)):
        v[k] = v[k - 1]
    op = v[first]
    hi = np.maximum.accumulate(v); lo = np.minimum.accumulate(v)
    twap = np.cumsum(v) / np.arange(1, len(v) + 1)
    n = len(v)
    vwd = np.full(n, np.nan); hwb = np.full(n, np.nan)
    if M is not None:
        ii = M["i"].to_numpy().astype(int)
        keep = ii < n
        if "f_vwap_d" in M:
            vwd[ii[keep]] = M["f_vwap_d"].to_numpy(float)[keep]
        if "hw_brd15" in M:
            hwb[ii[keep]] = M["hw_brd15"].to_numpy(float)[keep]
    em15, mom300 = X["em15"], X["mom300"]
    out = []; signs = []; brd = []
    for m in range(5, 345):
        i = 60 * m + 59
        if i >= n:
            break
        x = vwd[i]
        if x != x:
            x = v[i] - twap[i]
        signs.append(np.sign(x)); brd.append(hwb[i])
        if m < p["M0"] or m > p["M1"]:
            continue
        rg = max(hi[i] - lo[i], 1.0)
        R = rg / em; one = (v[i] - op) / rg; sg = 1.0 if v[i] > op else (-1.0 if v[i] < op else 0.0)
        vs = float(np.mean(signs[-60:])) if len(signs) >= 20 else np.nan
        b = np.asarray(brd[-30:], float); b = b[np.isfinite(b)]
        hwd = sg * float(b.mean()) if len(b) >= 10 else np.nan
        trend = R >= p["R_T"] and abs(one) >= p["ONE_T"] and sg != 0
        if trend:
            if p["mode"] in ("union", "div"):
                if hwd == hwd and hwd < p["HWD"]:
                    out.append((i, "PE" if sg > 0 else "CE", "td_div"))
            elif p["mode"] == "with":
                pb = (hi[i] - v[i]) if sg > 0 else (v[i] - lo[i])
                if (hwd == hwd and hwd > 0 and vs == vs and sg * vs >= p["VS_W"] and em15[i] == em15[i]
                        and pb >= p["PB_W"] * em15[i] and mom300[i] == mom300[i] and sg * mom300[i] > 0):
                    out.append((i, "CE" if sg > 0 else "PE", "td_with"))
            continue
        if p["mode"] == "union" and R < p["R_T"] and vs == vs and abs(vs) < p["VS_R"]:
            pos = (v[i] - lo[i]) / rg
            if pos >= p["POS"]:
                out.append((i, "PE", "rd_edge"))
            elif pos <= 1 - p["POS"]:
                out.append((i, "CE", "rd_edge"))
    return out
