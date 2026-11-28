"""gamma_rent generator factory. At each minute's decision second i = 60*m + 59 (rows <= i only):

  rho = rv_N / iv      rv_N = realised vol of the last N minutes from 15-s log returns of the forward, annualised in
                        trading time (252 x 22 500 s); iv = the day's model IV D["iv"] ("model", every split) or the
                        real ATM straddle IV of that minute M.o_iv / 100 ("real", sessions with broker minute bars)
  gamma is cheap (rent covered) when rho >= thr  ->  buy, side by a simple direction rule over the last L minutes:
        "trend": with the L-minute move     "fade": against it

A signal is emitted every minute the state holds (state, not edge): the harness keeps one position at a time and the
idea's cooldown, so a persistent cheap-gamma spell re-enters after each exit (more trades)."""
import numpy as np

TY = 252 * 22500.0


def rv_minutes(D, N):
    """rv_N at every decision second of minutes 0..374 (NaN when fewer than 4 returns)."""
    from apex import fastlab as FL
    fw = FL._ffill0(D["fwd"])
    lf = np.log(fw)
    n = len(lf)
    r = np.full(n, np.nan); r[15:] = lf[15:] - lf[:-15]
    q = np.where(np.isfinite(r), r * r, 0.0)
    ok = np.isfinite(r).astype(float)
    # 15-s grid ending at each decision second: phase of 59 mod 15 = 14
    g = np.arange(14, n, 15)
    cq = np.concatenate([[0.0], np.cumsum(q[g])]); co = np.concatenate([[0.0], np.cumsum(ok[g])])
    rows = np.arange(375) * 60 + 59
    rows = rows[rows < n]
    k = (rows - 14) // 15 + 1                 # number of grid points <= row
    w = 4 * N
    a = np.maximum(k - w, 0)
    s = cq[k] - cq[a]; c = co[k] - co[a]
    with np.errstate(all="ignore"):
        return np.where(c >= 4, np.sqrt(s / (15.0 * np.maximum(c, 1)) * TY), np.nan)


def make(N=15, thr=1.0, iv="model", dirn="trend", L=15, m0=15, m1=330, exits=None, tag="gr", mind=0.0, z=None,
         rho_max=None, gap=0, days="all", volx=None):
    """z: also require |L-minute move| >= z x the one-sigma day move (the stretched-move gate of the fade family);
    rho_max: the QUIET regime instead (rho <= rho_max, thr ignored); gap: seconds between signals of one side;
    days: "all" | "normal" | "expiry"; volx=(c, sl): exits scaled by the realised vol, trail = max(40, c x the
    realised one-sigma 15-minute move in points), stop-loss sl."""
    def signals(ctx):
        D, M = ctx["D"], ctx["M"]
        if (days == "normal" and D["dte0"]) or (days == "expiry" and not D["dte0"]):
            return []
        fs = D["fs"]
        em = ctx["meta"]["em"]
        if z is not None and not em:
            return []
        last = {"CE": -10 ** 9, "PE": -10 ** 9}
        rv = rv_minutes(D, N)
        if iv == "real":
            if M is None:
                return []
            ivr = np.full(375, np.nan)
            mm = M["minute"].to_numpy().astype(int)
            ivr[mm] = M["o_iv"].to_numpy(float) / 100.0
        out = []
        for m in range(max(m0, 5), min(m1, 344) + 1):
            i = 60 * m + 59
            ivv = D["iv"] if iv == "model" else ivr[m]
            if not (ivv == ivv and ivv > 0) or not (rv[m] == rv[m]):
                continue
            rho = rv[m] / ivv
            if rho_max is not None:
                if rho > rho_max:
                    continue
            elif rho < thr:
                continue
            j = i - 60 * L
            if j < 0 or fs[i] != fs[i] or fs[j] != fs[j]:
                continue
            mv = fs[i] - fs[j]
            if abs(mv) <= mind or (z is not None and abs(mv) < z * em):
                continue
            up = mv > 0
            if dirn == "fade":
                up = not up
            side = "CE" if up else "PE"
            if i - last[side] < gap:
                continue
            last[side] = i
            ex = exits
            if volx is not None:
                mv15 = fs[i] * rv[m] * np.sqrt(900.0 / TY)
                ex = dict(exits or {}, trail=float(max(40.0, volx[0] * mv15)), sl=float(volx[1]))
            out.append((i, side, tag, ex) if ex else (i, side, tag))
        return out
    return signals
