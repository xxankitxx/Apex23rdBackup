"""auditor a03: re-derive by hand (independent loop code, own Black-76 / IV / exit ladder) the champion's and the
20-minute fade's trades on a few sessions, and compare with arena.run_day trade by trade. Also: the prior-day levels
in ctx["meta"] against the session's own (basis-adjusted) forward, and on a recorded session the tape itself."""
import os, sys, math, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena, lab1s, hist1s, fam

N = 22501; T_FLAT = 365 * 60; HALF = 0.0011; YEAR = 365.0 * 86400.0


# ── independent maths ───────────────────────────────────────────────────────────────────────────────────────────────
def ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def b76_1(F, K, T, s, call):
    if not (F == F) or T <= 0 or s <= 0:
        return float("nan")
    v = s * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * v * v) / v
    d2 = d1 - v
    c = F * ncdf(d1) - K * ncdf(d2)
    return c if call else c - F + K


def iv_1(F, K, T, px, call):
    intr = max(F - K, 0.0) if call else max(K - F, 0.0)
    if not (px == px) or px <= intr + 1e-6:
        return float("nan")
    lo, hi = 1e-3, 8.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if b76_1(F, K, T, mid, call) < px:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def my_fwd(day, basis):
    exp = json.load(open(os.path.join(hist1s.OUT, "fut_expiry.json")))[day]
    df = pd.read_parquet(os.path.join(hist1s.OUT, f"fut_{exp}_x_0_{day}.parquet"))
    out = [float("nan")] * N
    t0 = pd.Timestamp(day + " 09:15:00")
    for t, c in zip(pd.to_datetime(df.datetime), df.close.astype(float)):
        k = int((t - t0).total_seconds())
        if 0 <= k < N:
            out[k] = c
    last = float("nan")
    for k in range(N):
        if out[k] == out[k]:
            last = out[k]
        out[k] = last
    return np.array(out) - basis


def my_ema(x, tau=5.0):
    out = []; prev = float("nan")
    for v in x:
        if v == v:
            prev = v if prev != prev else prev + (v - prev) / tau
        out.append(prev)
    return np.array(out)


def my_T(day, expiry):
    import datetime as dt
    t_open = dt.datetime.fromisoformat(day + "T09:15:00")
    t_exp = dt.datetime.fromisoformat(expiry + "T15:30:00")
    tot = (t_exp - t_open).total_seconds()
    return np.array([max(tot - k, 60.0) / YEAR for k in range(N)])


def my_realiv_px(day, wx, fw, T, K, side):
    """option close per minute -> IV at second 60m+59 with the forward then -> linear in time -> Black-76 per second."""
    call = side == "CE"
    g = wx[wx.what == f"opt:{int(K)}:{'call' if call else 'put'}"]
    if not len(g):
        return None
    close = {}
    for t, c in zip(pd.to_datetime(g.datetime), g.close.astype(float)):
        m = t.hour * 60 + t.minute - 555
        if 0 <= m < 375:
            close[m] = c
    ivm = []; last_c = float("nan")
    for m in range(375):
        if m in close:
            last_c = close[m]
        e = min(60 * m + 59, N - 1)
        ivm.append(iv_1(fw[e], K, T[e], last_c, call))
    ivm = pd.Series(ivm).ffill().bfill().to_numpy()
    ends = [min(60 * m + 59, N - 1) for m in range(375)]
    px = np.empty(N)
    for k in range(N):
        if k <= ends[0]:
            s = ivm[0]
        elif k >= ends[-1]:
            s = ivm[-1]
        else:
            m = (k - 59) // 60          # ends[m] <= k < ends[m+1]
            w = (k - ends[m]) / 60.0
            s = ivm[m] + w * (ivm[m + 1] - ivm[m])
        px[k] = b76_1(fw[k], K, T[k], max(s, 0.01), call)
    return px


def my_strike(F, T, iv, side, dt):
    call = side == "CE"
    best = None
    base = math.floor(F / 50.0) * 50.0
    for n in range(-6, 7):
        K = base + 50.0 * n
        v = iv * math.sqrt(T)
        d1 = (math.log(F / K) + 0.5 * v * v) / v
        dl = abs(ncdf(d1) if call else ncdf(d1) - 1.0)
        if dl >= 0.52 and (best is None or abs(dl - dt) < best[0]):
            best = (abs(dl - dt), K)
    return None if best is None else best[1]


def my_exit(bid, ask, fs, i, side, P):
    """the champion's ladder, one second at a time. bid/ask: per-second arrays of the contract."""
    a = i + 1
    e = ask[a]
    if not (e == e and e > 0):
        return None
    b_end = min(N - 2, a + P["hold"], max(T_FLAT, a))
    sg = 1.0 if side == "CE" else -1.0
    best = sg * fs[i]; pk = e; lastb = float("nan")
    k_exit = None; why = None
    bb = []
    for r in range(a, b_end + 2):
        v = bid[r]
        if v == v:
            lastb = v
        bb.append(lastb if lastb == lastb else e)
    for k, r in enumerate(range(a, b_end + 1)):
        b = bb[k]
        f = sg * fs[r]
        best = max(best, f) if f == f else best
        pk = max(pk, b)
        g = pk / e - 1.0
        hit = None
        if b <= e * (1 - P["sl"]):
            hit = "SL"
        if hit is None and g >= 0.15:
            if P["floor"] == "ramp":
                if g < 0.25:
                    fl = e
                else:
                    u = min(max((g - 0.25) / 0.25, 0.0), 1.0)
                    fl = e * (1 + g * (0.45 + 0.25 * u))
            elif P["floor"] == "pex":
                fl = e * (1 + 0.70 * g) if g >= 0.60 else e
            else:
                fl = None
            if fl is not None and b <= fl:
                hit = "FLOOR"
        on = P.get("ptrail") and g >= 0.70
        if hit is None and on and b <= pk * 0.92:
            hit = "PREM_TRAIL"
        if hit is None and not on and (best - f) >= P["trail"]:
            hit = "TRAIL"
        if hit:
            k_exit, why = k, hit
            break
    if k_exit is None:
        k_exit = b_end - a; why = "FLAT" if b_end >= T_FLAT else "TIME"
    xb = bb[min(k_exit + 1, len(bb) - 1)]
    return dict(i_in=a, i_out=a + k_exit + 1, e=e, x=xb, ret=100.0 * (xb / e - 1.0), why=why)


def my_fade(fs, em, Wmin=20, z=0.6):
    W = 60 * Wmin; out = []; last = {"CE": -10 ** 9, "PE": -10 ** 9}
    for m in range(375):
        i = 60 * m + 59
        if i - W < 0 or i >= N:
            continue
        a, b = fs[i], fs[i - W]
        if a != a or b != b:
            continue
        side = "PE" if a - b >= z * em else ("CE" if a - b <= -z * em else None)
        if side and i - last[side] >= W:
            out.append((i, side)); last[side] = i
    return out


def my_run(day, D, sigs, P, wx, fw_use):
    T = my_T(day, D["expiry"]); fs = D["fs"]
    out = []; free = P["t0"]; cache = {}
    for i, side in sorted(sigs):
        if i < free or i > P["t1"]:
            continue
        K = my_strike(D["fwd"][i], T[i], D["iv"], side, P["dt"])
        if K is None:
            continue
        if (K, side) not in cache:
            cache[(K, side)] = my_realiv_px(day, wx, fw_use, T, K, side)
        px = cache[(K, side)]
        if px is None:
            continue
        t = my_exit(px * (1 - HALF), px * (1 + HALF), fs, i, side, P)
        if t is None:
            continue
        t.update(side=side, K=K, sig=i); out.append(t)
        free = t["i_out"] + 60
    return out


def main():
    meta = lab1s.meta()
    days = ["2026-06-10", "2026-07-22", "2026-09-15", "2026-08-25", "2026-10-06"]   # normal, normal, normal, expiry?, normal
    rep = []
    for d in days:
        if d not in meta or not arena.has_wx(d):
            print(d, "no meta / wx"); continue
        ctx = arena.context(d); D = ctx["D"]; m = meta[d]
        P = arena.EXP if D["dte0"] else arena.NORM
        # 1. the forward and its EMA
        fw = my_fwd(d, m["basis"]) if d not in arena.REC else D["fwd"]
        fsm = my_ema(fw)
        ok = np.isfinite(fw) & np.isfinite(D["fwd"])
        print(f"\n{d} dte0={D['dte0']} dte={D['dte']}: fwd max|diff| {np.nanmax(np.abs(fw[ok] - D['fwd'][ok])):.4f}  fs max|diff| {np.nanmax(np.abs(fsm - D['fs'])[ok]):.4f}")
        # 2. signals
        csig = fam.sig_pb(D, ctx["X"], W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0) if not D["dte0"] else lab1s.sig_exp(D, ctx["X"])
        fsig_h = my_fade(D["fs"], m["em"]); fsig_a = [(s[0], s[1]) for s in lab1s.sig_fade(D, 20, 0.6)]
        print(f"  fade signals: hand {fsig_h}  arena {fsig_a}  same={fsig_h == fsig_a}")
        wx = arena._wx(d)
        FW = FL._ffill0(D["fwd"])
        for name, sig in (("champion", [(s[0], s[1]) for s in csig]), ("fade20", fsig_h)):
            hand = my_run(d, D, sig, P, wx, FW)
            arn = arena.run_day(ctx, [(i, s, name) for i, s in sig])
            print(f"  {name}: hand {len(hand)} trades, arena {len(arn)}")
            for h, a_ in zip(hand, arn):
                print(f"    in {h['i_in']}/{a_['i_in']} out {h['i_out']}/{a_['i_out']} {h['side']} K {h['K']:.0f}/{a_['K']} "
                      f"e {h['e']:.2f}/{a_['e']:.2f} ret {h['ret']:+.2f}/{a_['ret']:+.2f} {h['why']}/{a_['why']}")
                rep.append(dict(day=d, gen=name, hand_ret=h["ret"], arena_ret=a_["ret"], hand_why=h["why"], arena_why=a_["why"],
                                d_in=h["i_in"] - a_["i_in"], d_out=h["i_out"] - a_["i_out"]))
            # price arrays, one contract
            if arn:
                t0_ = arn[0]
                mine = my_realiv_px(d, wx, FW, my_T(d, D["expiry"]), float(t0_["K"]), t0_["side"])
                theirs = arena.realiv_series(D, float(t0_["K"]), t0_["side"])
                okp = np.isfinite(mine) & np.isfinite(theirs) & (theirs > 1)
                print(f"    price series {t0_['K']} {t0_['side']}: max rel diff {np.max(np.abs(mine[okp] / theirs[okp] - 1)):.2e}")
    R = pd.DataFrame(rep)
    if len(R):
        R["diff"] = R.hand_ret - R.arena_ret
        print("\nhand vs arena trade results: n", len(R), "max |diff|", round(R["diff"].abs().max(), 4), "same exit reason", (R.hand_why == R.arena_why).mean())
    R.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_vs_arena.csv"), index=False)

    # 3. prior-day levels in meta against the forward the generators see
    print("\nprior close / high / low in ctx['meta'] vs the previous session's basis-adjusted forward (points):")
    ss = arena.sessions()
    rows = []
    for k in range(1, len(ss)):
        d, p = ss[k], ss[k - 1]
        if d not in meta or p not in meta or meta[d]["pc"] is None:
            continue
        mp = meta[p]
        if k % 6:                      # every sixth session (speed)
            continue
        rows.append(dict(day=d, pc_minus_prev_adj_close=meta[d]["pc"] - (mp["c"][-1] - mp["basis"]), prev_basis=mp["basis"],
                         today_basis=meta[d]["basis"], gap_raw=meta[d]["o"][0] - meta[d]["pc"],
                         gap_adj=(meta[d]["o"][0] - meta[d]["basis"]) - (mp["c"][-1] - mp["basis"]), roll=meta[d]["expiry"] != mp["expiry"]))
    L = pd.DataFrame(rows)
    print(L.describe().round(1).to_string())
    print("sessions where raw gap and basis-adjusted gap differ by > 20 points:", int(((L.gap_raw - L.gap_adj).abs() > 20).sum()), "of", len(L))


if __name__ == "__main__":
    main()
