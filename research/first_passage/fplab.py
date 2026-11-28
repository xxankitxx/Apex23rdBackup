"""fplab (28 Nov): a first-passage lab for the apex_edge pullback book.

Question: the book buys a pullback and holds a FIXED premium bracket (+20 % / -10 % / 30 min). How far is +20 % in
units of what Nifty is actually doing, how often should it be reached by chance alone, and what happens when the
bracket is sized to the market's speed instead of a fixed percentage?

Two kinds of session:
  real  : the 27 recorded sessions (apex.fastlab arrays; real option bid/ask each second)
  hist  : the broker's 1-second futures history (data/research/hist1s) with a Black-76 model option (no IV moves)

The entry is the engine's own pullback rule (apex/engine/impulse.ImpulseWindow + paper.evaluate_pullback + the day's
range mode + the buyer-edge gate), re-walked each second. It is a research twin, not the engine: fills are the ask one
second after the signal and the bid one second after the exit decision. Expiry days are left out (the live book
trades a different entry there)."""
import json, math, os, pickle, sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "data", "research", "14nov", "work"))
from apex import fastlab as FL
from apex.engine.impulse import ImpulseWindow

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache"); os.makedirs(CACHE, exist_ok=True)
N = FL.N
R0, R_END, R_FLAT = 600, (14 * 60 + 45 - 555) * 60, (15 * 60 - 555) * 60     # 09:25, 14:45, 15:00
HALF = 0.0011                     # half the bid-ask spread of the model option, as lab1s (recorded median)


# ── sessions ────────────────────────────────────────────────────────────────────────────────────────────────────────
def real_session(day):
    D = FL.load_day(day)
    if D is None or D["dte0"]:
        return None
    sp = D["sis"][:, 2].astype(float)
    fw = np.asarray(D["fwd"], float)
    if np.isfinite(sp).mean() < 0.8:                     # no spot panel that day: the parity forward stands in
        sp = fw.copy()
    return dict(kind="real", day=day, spot=FL._ffill0(sp), fwd=FL._ffill0(fw), T=D["T"], D=D, black=D["black"])


_L1 = None


def hist_days():
    import hist1s
    fe = json.load(open(os.path.join(hist1s.OUT, "fut_expiry.json")))
    return sorted(d for d in fe if os.path.exists(os.path.join(hist1s.OUT, f"fut_{fe[d]}_x_0_{d}.parquet")))


def hist_session(day):
    global _L1
    if _L1 is None:
        import lab1s
        _L1 = lab1s
    D = _L1.session(day)
    if D is None or D["dte0"]:
        return None
    fw = FL._ffill0(np.asarray(D["fwd"], float))
    return dict(kind="hist", day=day, spot=fw, fwd=fw, T=D["T"], iv=float(D["iv"]), black=np.zeros(N, bool))


# ── the engine's pullback state, second by second (cached) ──────────────────────────────────────────────────────────
def pb_state(S):
    """arrays per second: d, ext_t (row), rng, f, fmax, range_on, ok — what paper.evaluate_pullback reads."""
    p = os.path.join(CACHE, f"pb_{S['kind']}_{S['day']}.npz")
    if os.path.exists(p):
        z = np.load(p)
        return {k: z[k] for k in z.files}
    sp = S["spot"]
    w = ImpulseWindow(2700)
    out = {k: np.full(N, np.nan) for k in ("d", "ext", "rng", "f", "fmax", "hi", "lo")}
    ron = np.zeros(N, bool); ok = np.zeros(N, bool)
    hi = lo = None; t_hi = t_lo = 0; range_on = False
    for i in range(R_FLAT + 1):
        x = sp[i]
        if x != x:
            continue
        w.add(float(i), x)
        new_ext = False
        if hi is None or x > hi:
            new_ext = hi is not None; hi, t_hi = x, i
        if lo is None or x < lo:
            new_ext = new_ext or lo is not None; lo, t_lo = x, i
        if new_ext and range_on:
            range_on = False
        leg = hi - lo
        if not range_on and leg >= 100.0:
            give = (hi - x) / leg if t_hi > t_lo else (x - lo) / leg
            if give >= 0.618:
                range_on = True
        ron[i] = range_on
        if i < R0:
            continue
        v = w.view()
        if not v["ok"] or not v["d"] or v["pbx"] is None or v["rng"] <= 0:
            continue
        d = v["d"]; ext_px = v["hi"] if d > 0 else v["lo"]
        ok[i] = True
        out["d"][i] = d; out["ext"][i] = v["ext_t"]; out["rng"][i] = v["rng"]
        out["f"][i] = (ext_px - x) * d / v["rng"]; out["fmax"][i] = (ext_px - v["pbx"]) * d / v["rng"]
        out["hi"][i] = v["hi"]; out["lo"][i] = v["lo"]
    out["range_on"] = ron; out["ok"] = ok
    np.savez(p, **out)
    return out


def var_min(sp, i, window=1800):
    """the engine's v_min30: mean squared 1-minute change of spot over the last 30 min (points^2 per minute)."""
    a = sp[max(0, i - window): i + 1: 60]
    a = a[np.isfinite(a)]
    if len(a) < 6:
        return None
    d = np.diff(a)
    return float(np.mean(d * d))


# ── the option for one entry ────────────────────────────────────────────────────────────────────────────────────────
def option(S, i, side):
    """(bid[N], ask[N], greeks at i) of the strike the book would buy (|delta| >= 0.52, nearest 0.52)."""
    call = side == "CE"
    F = S["fwd"][i]
    if not np.isfinite(F):
        return None
    if S["kind"] == "real":
        D = S["D"]
        j = FL.pick(D, i, side, dt=0.52)
        if j is None:
            return None
        c = 0 if call else 1
        q = D["opt"][:, j, c].astype(float)
        bid, ask = q[:, 0], q[:, 1]
        K = float(D["K"][j])
        mid = 0.5 * (bid[i] + ask[i])
        iv = float(FL.iv_of(F, K, S["T"][i], mid, call))
        if not np.isfinite(iv):
            return None
    else:
        Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-4, 5)).astype(float)
        iv = S["iv"]
        dl, _, _ = FL.greeks(F, Ks, S["T"][i], iv, call)
        ad = np.abs(dl); good = ad >= 0.52
        if not good.any():
            return None
        K = float(Ks[int(np.argmin(np.where(good, np.abs(ad - 0.52), 9.0)))])
        with np.errstate(all="ignore"):
            px = FL.b76(S["fwd"], K, S["T"], iv, call)
        bid, ask = px * (1 - HALF), px * (1 + HALF)
    dl, gm, th = (float(x) for x in FL.greeks(F, K, S["T"][i], iv, call))
    return dict(bid=bid, ask=ask, K=K, iv=iv, delta=dl, gamma=gm, theta=th)


# ── first-passage mathematics ───────────────────────────────────────────────────────────────────────────────────────
def need_pts(gain_pts, delta, gamma, up=True):
    """Nifty points (in the trade's direction if up, against it if not) for the premium to change by gain_pts,
    by the delta-gamma expansion: |delta| x + 0.5 gamma x^2 = gain (favourable), |delta| x - 0.5 gamma x^2 = loss."""
    b, a = abs(delta), 0.5 * max(gamma, 0.0)
    g = abs(gain_pts)
    if a <= 0:
        return g / max(b, 1e-9)
    if up:
        return (-b + math.sqrt(b * b + 4 * a * g)) / (2 * a)
    disc = b * b - 4 * a * g
    return (b - math.sqrt(disc)) / (2 * a) if disc > 0 else b / (2 * a)


def first_passage(a, b, sig, T, mu=0.0, terms=60):
    """Brownian motion from 0 with volatility sig per sqrt(minute) and drift mu per minute, barriers +a (target) and
    -b (stop), horizon T minutes. Returns (P target first, P stop first, P neither by T). Eigenfunction series of the
    heat equation on [0, a + b] (the drift enters by the usual exponential change of measure)."""
    L = a + b
    if sig <= 0 or L <= 0:
        return 0.0, 0.0, 1.0
    x0 = b
    s2 = sig * sig

    def hit_upper(x0_, mu_):
        # u(x,t) = P(exit at the upper end before t); with drift: u = e^{mu (L - x)/s2} * w, w solves a killed heat eq.
        tot = 0.0
        for n in range(1, terms + 1):
            lam = 0.5 * s2 * (n * math.pi / L) ** 2 + mu_ * mu_ / (2 * s2)
            # flux of the n-th mode through the upper end, integrated over [0, T]
            c = (n * math.pi * s2 / (L * L)) * math.sin(n * math.pi * x0_ / L) * (-1) ** (n + 1)
            tot += c * (1 - math.exp(-lam * T)) / lam
        return math.exp(mu_ * (L - x0_) / s2) * tot

    pu = min(max(hit_upper(x0, mu), 0.0), 1.0)
    pd = min(max(hit_upper(L - x0, -mu), 0.0), 1.0)
    return pu, pd, max(0.0, 1.0 - pu - pd)


def touch_prob(a, sig, T):
    """P(a driftless Brownian path touches +a within T) = 2 (1 - Phi(a / (sig sqrt T))) (the reflection principle)."""
    if sig <= 0:
        return 0.0
    z = a / (sig * math.sqrt(T))
    return math.erfc(z / math.sqrt(2))


# ── the account: one position at a time, all-in ─────────────────────────────────────────────────────────────────────
BASE = dict(tgt=20.0, stop=10.0, hold=1800, gt_min=0.5)


def entry_facts(S, st, i, side, o):
    sp = S["spot"]
    v = var_min(sp, i)
    ask = o["ask"][min(i + 1, N - 1)]
    bid0 = o["bid"][min(i + 1, N - 1)]
    if v is None or not np.isfinite(ask) or not np.isfinite(bid0) or ask <= 0:
        return None
    sig = math.sqrt(v)                                             # Nifty points per sqrt(minute), last 30 min
    sig_iv = S["fwd"][i] * o["iv"] / math.sqrt(252 * 375.0)        # the option's own priced-in speed
    gt = 0.5 * o["gamma"] * v / abs(o["theta"]) if o["theta"] else None
    return dict(i=i, side=side, entry=float(ask), bid0=float(bid0), v=v, sig=sig, sig_iv=float(sig_iv), gt=gt,
                delta=o["delta"], gamma=o["gamma"], theta=o["theta"], iv=o["iv"], K=o["K"],
                rng=float(st["rng"][i]), f=float(st["f"][i]),
                imp_age=float(i - st["ext"][i]),
                pb_speed=float(st["f"][i] * st["rng"][i] / max(float(i - st["ext"][i]), 1.0) * 60.0),   # Nifty pts / min
                sig_prem=100.0 * abs(o["delta"]) * sig * math.sqrt(30.0) / float(ask))   # 1-sigma 30-min move, % of premium


def bracket(e, pol):
    """(target %, stop %) for this entry under a policy."""
    tgt, stop = pol.get("tgt", 20.0), pol.get("stop", 10.0)
    k = pol.get("k_tgt")
    if k is not None:                      # target = k x the 30-min one-sigma premium move, inside [lo, hi]
        s = e["sig_prem"] if pol.get("sig", "rv") == "rv" else 100.0 * abs(e["delta"]) * e["sig_iv"] * math.sqrt(30.0) / e["entry"]
        if pol.get("sig") == "blend":
            s = 0.5 * (e["sig_prem"] + 100.0 * abs(e["delta"]) * e["sig_iv"] * math.sqrt(30.0) / e["entry"])
        tgt = min(max(k * s, pol.get("lo", 6.0)), pol.get("hi", 20.0))
        if pol.get("k_stop") is not None:
            stop = min(max(pol["k_stop"] * s, pol.get("slo", 5.0)), pol.get("shi", 10.0))
    return tgt, stop


def fp_of(e, tgt, stop, hold_min=30.0, sig=None, mu=0.0):
    """first-passage numbers for an entry: needed points and the three probabilities."""
    sig = e["sig"] if sig is None else sig
    th = abs(e["theta"]) * hold_min * 0.5                           # theta paid by the middle of the hold
    fr = e["entry"] - e["bid0"]                                     # the spread is paid before anything else
    a = need_pts(tgt / 100.0 * e["entry"] + fr + th, e["delta"], e["gamma"], True)
    b = need_pts(max(stop / 100.0 * e["entry"] - fr - th, 0.5), e["delta"], e["gamma"], False)
    pu, pd, pn = first_passage(a, b, sig, hold_min, mu)
    return dict(a=a, b=b, p_tgt=pu, p_stop=pd, p_time=pn, z=a / (sig * math.sqrt(hold_min)) if sig > 0 else None)


def run_day(S, pol=BASE, skip=None):
    """walk one session. skip(e) -> True refuses an entry (the impulse is spent, as when the engine's gate refuses)."""
    st = pb_state(S)
    ok = st["ok"] & ~st["range_on"] & (st["rng"] >= pol.get("min_rng", 60.0)) & ~S["black"]
    with np.errstate(invalid="ignore"):
        zone = ok & (st["f"] >= 0.50) & (st["f"] <= 0.78) & (st["fmax"] <= 0.80)
        if pol.get("confirm") is not None:     # wait for the pullback to turn: spot has come back c points off its deepest point
            c = pol["confirm"]
            bounce = (st["fmax"] - st["f"]) * st["rng"]
            zone = ok & (st["fmax"] >= 0.50) & (st["fmax"] <= 0.80) & (st["f"] >= 0.30) & (st["f"] <= 0.78) & (bounce >= c)
    rows = np.flatnonzero(zone)
    rows = rows[(rows >= R0) & (rows < R_END)]
    out = []; free = R0; done = None
    for i in rows:
        if i < free:
            continue
        key = (st["d"][i], st["ext"][i])
        if key == done or i - st["ext"][i] < 30:
            continue
        if st["rng"][i] < 60.0:                 # a smaller impulse counts only when its pullback is fast (policy A45)
            age = max(float(i - st["ext"][i]), 1.0)
            if st["f"][i] * st["rng"][i] / age * 60.0 < pol.get("fast", 11.0):
                continue                        # not a signal: the impulse is not spent
        done = key
        side = "CE" if st["d"][i] > 0 else "PE"
        o = option(S, i, side)
        if o is None:
            continue
        e = entry_facts(S, st, i, side, o)
        if e is None or e["gt"] is None or e["gt"] < pol.get("gt_min", 0.5):
            continue
        if skip is not None and skip(e):
            continue
        tgt, stop = bracket(e, pol)
        hold = pol.get("hold", 1800)
        if pol.get("slow_tgt") is not None and e["pb_speed"] < pol.get("fast", 11.0):
            tgt = pol["slow_tgt"]               # a slow pullback has shown no drift: take the nearer target
        j0 = i + 2; j1 = min(i + 1 + hold, R_FLAT)
        bid = o["bid"][j0: j1 + 1]; ask = o["ask"][j0: j1 + 1]
        mid = 0.5 * (bid + ask)
        r = 100.0 * (mid / e["entry"] - 1.0)
        with np.errstate(invalid="ignore"):
            hit_t = r >= tgt; hit_s = r <= -stop
        kt = int(np.argmax(hit_t)) if hit_t.any() else 10 ** 9
        ks = int(np.argmax(hit_s)) if hit_s.any() else 10 ** 9
        k = min(kt, ks)
        if k < 10 ** 9:
            why = "TARGET" if kt <= ks else "STOP"
            jx = j0 + k + 1
        else:
            why = "TIME"; jx = j1 + 1
        jx = min(jx, N - 1)
        px = o["bid"][jx]
        n = 0
        while not np.isfinite(px) and n < 30 and jx + 1 < N:           # a sale fills at the first live bid
            jx += 1; n += 1; px = o["bid"][jx]
        if not np.isfinite(px):
            continue
        with np.errstate(invalid="ignore"):
            rb = 100.0 * (o["bid"][j0: jx + 1] / e["entry"] - 1.0)
        peak = float(np.nanmax(rb)) if np.isfinite(rb).any() else float("nan")
        kp = int(np.nanargmax(rb)) if np.isfinite(rb).any() else 0
        f30 = S["fwd"][min(i + 1800, N - 1)] - S["fwd"][i]
        d = 1 if side == "CE" else -1
        e.update(day=S["day"], kind=S["kind"], i_out=jx, exit=float(px), ret=100.0 * (float(px) / e["entry"] - 1.0),
                 why=why, tgt=tgt, stop=stop, peak=peak, t_peak=kp, fav30=float(d * f30),
                 fav_max=float(np.nanmax(d * (S["fwd"][i: min(i + 1800, N - 1) + 1] - S["fwd"][i]))),
                 adv_max=float(np.nanmax(-d * (S["fwd"][i: min(i + 1800, N - 1) + 1] - S["fwd"][i]))),
                 mins=(555 * 60 + i) / 60.0)
        e.update({"fp_" + k_: v_ for k_, v_ in fp_of(e, 20.0, 10.0).items()})
        sp = S["spot"]; op = sp[np.flatnonzero(np.isfinite(sp))[0]]
        e["day_z"] = float(d * (sp[i] - op) / (e["sig_iv"] * math.sqrt(max(i / 60.0, 1.0))))
        e["imp_age"] = float(i - st["ext"][i])
        e["pb_speed"] = float(e["f"] * e["rng"] / max(e["imp_age"], 1.0) * 60.0)
        e["turn60"] = float(d * (sp[i] - (np.nanmin(sp[i - 60: i + 1]) if d > 0 else np.nanmax(sp[i - 60: i + 1]))))
        e["mom5"] = float(d * (sp[i] - sp[i - 300])) if i >= 300 else float("nan")
        v5 = var_min(sp, i, 600)
        e["vol_ratio"] = float(math.sqrt(v5 / e["v"])) if v5 else float("nan")
        seg = sp[max(0, i - 1800): i + 1: 60]; path = float(np.nansum(np.abs(np.diff(seg))))
        e["er30"] = float(d * (seg[-1] - seg[0]) / path) if path > 0 else 0.0
        e["nth"] = len(out) + 1
        e["prev_ret"] = out[-1]["ret"] if out else 0.0
        f = d * (S["fwd"][i: min(i + 1800, N - 1) + 1] - S["fwd"][i])
        for m_ in (1, 2, 5, 10, 15, 20, 30):
            e[f"fav{m_}"] = float(f[min(m_ * 60, len(f) - 1)])
        out.append(e)
        free = jx + 1
    return out


def day_sum(trades):
    """all-in, fresh capital each day: per-day compounded %, summed over days (the account's own arithmetic)."""
    by = {}
    for t in trades:
        by[t["day"]] = by.get(t["day"], 1.0) * (1.0 + t["ret"] / 100.0)
    ds = {d: 100.0 * (v - 1.0) for d, v in by.items()}
    return ds


def summary(trades, ndays=None):
    if not trades:
        return dict(n=0)
    r = np.array([t["ret"] for t in trades])
    ds = day_sum(trades)
    dv = np.array(list(ds.values()))
    return dict(n=len(r), mean=round(float(r.mean()), 3), win=round(float((r > 0).mean()) * 100, 1),
                losers=int((r < 0).sum()), big_losers=int((r <= -8).sum()), sum=round(float(r.sum()), 1),
                day_sum=round(float(dv.sum()), 1), days_up=int((dv > 0).sum()), days_dn=int((dv < 0).sum()),
                days=len(dv), worst_day=round(float(dv.min()), 1),
                tgt=int(sum(t["why"] == "TARGET" for t in trades)), stp=int(sum(t["why"] == "STOP" for t in trades)),
                tim=int(sum(t["why"] == "TIME" for t in trades)))
