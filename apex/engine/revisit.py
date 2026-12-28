"""7 Dec 2026 (owner: "when the spot was around 25741 I saw 25750 CE around 89-90, then it went down and again came up
to 25741 and this time 25750 CE was 91-93 ... opposite of theta decay ... big players are not allowing it to go cheap
at this level ... later the market shot up and this CE was 140+").

THE EVENT, in the owner's terms: the index comes BACK to a level it stood at some minutes ago, after having moved away
in between, and an option near the money costs MORE than it did at that level the first time, although time has passed
and it should cost less. This module finds that, for calls and for puts, and says where the extra came from.

One-minute readings (the mean of the last 10 seconds of each minute): the index S, the weekly forward F (from call
minus put), years to expiry T, and for each watched strike the call and put mid price and spread.

For minute m and one option, an EARLIER VISIT is a minute m0 with
    GAP_MIN <= m - m0 <= GAP_MAX,   |S[m0] - S[m]| <= TOL,   and in between the index was at least AWAY points off S[m].
The reference is the most recent earlier visit. With iv0 = the option's implied volatility at m0:
    fair    = price(F[m0] + (S[m] - S[m0]), T[m], iv0)   what it would cost now had ONLY time passed (same index level)
    extra   = price now - fair                            the part decay does not explain  (> 0: held up)
    basis   = price(F[m], T[m], iv0) - fair               from the forward standing higher/lower over the same index
    vol     = extra - basis                               from implied volatility itself rising/falling
    raw     = price now - price at m0 moved to today's index level by delta   (what the eye sees: 89-90 then 91-93)
It also counts how many of ALL the earlier visits in the window the option is dearer than (beats / refs).

A HELD-UP finding: extra >= max(MIN_EXTRA, PCT_EXTRA of the price), raw >= 0 (it really is dearer, not just "decayed
less"), and the extra is at least twice the option's spread. Its KIND reads the opposite option at the same strike:
    lean    the other side is cheaper than fair by half the bar -> the forward moved: buyers lean to this side
    both    the other side is dearer too                        -> a move is being priced, no side in it
    alone   the other side is about fair
Nothing here looks ahead: minute m uses minutes <= m only (tests/test_revisit_7dec.py cuts the day and compares)."""
import math

import numpy as np

from .. import config, greeks

GAP_MIN, GAP_MAX = 5, 60        # minutes between the two visits
TOL = 5.0                       # index points: "the same level"
AWAY = 12.0                     # it must have been at least this far from the level in between
MIN_EXTRA, PCT_EXTRA = 1.5, 0.015
MIN_DEARER = 4.0                # 10 Dec (owner: "only when the premiums are dearer by at least 4 points ... right now it looks like
                                # noise"): the panel and its sound take a finding only when the option costs this many points
                                # more than at the earlier visit, like for like (raw). scan() and the nightly record are unchanged.
N_STRIKES = 2                   # strikes watched on each side of the index (nearest first)
SAMPLE_S = 10                   # seconds averaged at the end of each minute
PCR_FLAT = 0.005                # a 30-minute change smaller than this is shown as flat (no lean)
PCR_STRIKES = 7                 # strikes nearest the index in the put-call ratio beside an event
TIGHT = 6.0                     # a sit inside this many points is marked "very still" (the one form with a hint on tape)
MAX_REFS = 12                   # earlier visits compared (most recent first); the finding itself uses the most recent only


def minute_mean(x, m, n=SAMPLE_S):
    """mean of the last n seconds of minute m of a per-second array (row 0 = 09:15:00); NaN if none is finite."""
    i1 = m * 60 + 60
    seg = np.asarray(x[max(0, i1 - n):i1], dtype=float)
    seg = seg[np.isfinite(seg) & (seg > 0)]
    return float(seg.mean()) if len(seg) else float("nan")


def watch(K, s, n=N_STRIKES):
    """indices of the strikes watched at index level s: for calls the n at or above it, for puts the n at or below
    (nearest first; K need not be sorted, 0 / NaN entries are empty slots)."""
    K = np.asarray(K, dtype=float)
    ok = np.isfinite(K) & (K > 0)
    iu = np.flatnonzero(ok & (K >= s))
    idn = np.flatnonzero(ok & (K <= s))
    up = [int(j) for j in iu[np.argsort(K[iu])][:n]]
    dn = [int(j) for j in idn[np.argsort(-K[idn])][:n]]
    return up, dn


def visits(S, m):
    """earlier minutes that count as a visit to S[m], most recent first, each with the signed excursion in between
    (negative: the index dipped below the level and came back; positive: it rose above and came back)."""
    out = []
    s1 = S[m]
    if not np.isfinite(s1):
        return out
    for m0 in range(m - GAP_MIN, max(-1, m - GAP_MAX - 1), -1):
        if m0 < 0 or not np.isfinite(S[m0]) or abs(S[m0] - s1) > TOL:
            continue
        seg = S[m0 + 1:m] - s1
        seg = seg[np.isfinite(seg)]
        if not len(seg):
            continue
        lo, hi = float(seg.min()), float(seg.max())
        if max(-lo, hi) < AWAY:
            continue
        out.append((m0, lo if -lo >= hi else hi))
    return out


def sit(S, m):
    """owner, 7 Dec: "you assumed that if the market just sat there it does not count". The SAT reference for minute m:
    the oldest minute GAP_MIN..GAP_MAX back within TOL of S[m] with every minute in between less than AWAY points from
    it (the longest sit). Returns (m0, largest move in between) or None."""
    s1 = S[m]
    if not np.isfinite(s1):
        return None
    best, mx = None, 0.0
    for m0 in range(m - 1, max(-1, m - GAP_MAX - 1), -1):
        if not np.isfinite(S[m0]):
            continue
        d = abs(S[m0] - s1)
        if m - m0 >= GAP_MIN and d <= TOL and mx < AWAY:
            best = (m0, mx)
        mx = max(mx, d)
        if mx >= AWAY:
            break
    return best


def scan_sat(m, S, F, T, K, ce, pe, ce_sp=None, pe_sp=None):
    """the same finding as scan() for a market that SAT (see sit()): each watched option now against the start of the
    sit. mode "sat", rng = the largest move in between, tight = it stayed inside TIGHT points."""
    r = sit(S, m)
    if r is None:
        return []
    m0, rng = r
    up, dn = watch(K, S[m])
    out = []
    for call, js in ((True, up), (False, dn)):
        p, q = (ce, pe) if call else (pe, ce)
        sp = ce_sp if call else pe_sp
        for rank, j in enumerate(js):
            k = float(K[j])
            main = compare(m, m0, S, F, T, k, p[:, j], call)
            if main is None:
                continue
            o = compare(m, m0, S, F, T, k, q[:, j], not call)
            spread = float(sp[m, j]) if sp is not None and np.isfinite(sp[m, j]) else 0.0
            bar = max(MIN_EXTRA, PCT_EXTRA * main["p1"])
            held = bool(main["extra"] >= bar and main["raw"] >= 0 and main["extra"] >= 2 * spread)
            oe = o["extra"] if o else None
            kind = None
            if held:
                kind = "alone" if oe is None or abs(oe) < bar / 2 else ("both" if oe > 0 else "lean")
            out.append(dict(main, m=int(m), side="CE" if call else "PE", strike=k, rank=rank, j=int(j), beats=int(main["extra"] > 0),
                            refs=1, other=oe, spread=spread, bar=float(bar), held=held, kind=kind, exc=0.0, mode="sat",
                            rng=float(rng), tight=bool(rng < TIGHT), s=float(S[m]), gap=int(m - m0)))
    return out


def _price(F, K, T, iv, call):
    # Scalar Black-76 with the same NumPy log and CDF as b76_price.
    # Keep the generic two-sided path for unusual values or FP policies.
    if (type(call) is bool and type(F) in (float, np.float64) and type(K) is float
            and type(T) in (float, np.float64) and type(iv) is float
            and 1.0 <= F <= 1e8 and 1.0 <= K <= 1e8 and 1e-8 <= T <= 10.0
            and 1e-4 <= iv <= 5.0 and np.geterr()["under"] == "ignore"):
        sT = iv * math.sqrt(T)
        d1 = (np.log(F / K) + 0.5 * sT * sT) / sT
        d2 = d1 - sT
        if call:
            return float(F * greeks.ncdf(d1) - K * greeks.ncdf(d2))
        return float(K * greeks.ncdf(-d2) - F * greeks.ncdf(-d1))
    return float(greeks.b76_price(F, K, T, iv, call))


def compare(m, m0, S, F, T, k, p, call, *, count_only=False, _iv=None):
    """one option (strike k, minute price array p) now against the visit m0. None when it cannot be priced."""
    p0, p1 = p[m0], p[m]
    if not (np.isfinite(p0) and np.isfinite(p1) and p0 > 0.5 and p1 > 0.5 and np.isfinite(F[m0]) and np.isfinite(F[m])):
        return None
    if _iv is None:
        _iv = greeks.implied_vol(np.array([p0]), F[m0], np.array([k]), T[m0], call)[0]
    iv0 = float(_iv)
    if not np.isfinite(iv0):
        return None
    ds = S[m] - S[m0]
    fair = _price(F[m0] + ds, k, T[m], iv0, call)
    if count_only:  # Older visits only vote on whether this premium beats fair value.
        return {"extra": float(p1 - fair)}
    mid = _price(F[m], k, T[m], iv0, call)
    same = _price(F[m0] + ds, k, T[m0], iv0, call)           # the first visit's price moved to today's index level
    return {"m0": int(m0), "p0": float(p0), "p1": float(p1), "fair": fair, "extra": float(p1 - fair),
            "basis": float(mid - fair), "vol": float(p1 - mid), "raw": float(p1 - same), "decay": float(fair - same),
            "iv0": iv0}


def _visit_ivs(m, refs, F, T, k, p, call):
    # The solver handles each row independently. Share only the NumPy
    # setup for complete reference sets, in the same most-recent-first order.
    if (len(refs) >= 3 and all(type(x) is np.ndarray and x.dtype == float and x.ndim == 1
                              for x in (p, F, T)) and p.shape == F.shape == T.shape):
        prices, forwards = p[refs], F[refs]
        if (np.isfinite(p[m]) and p[m] > 0.5 and np.isfinite(F[m])
                and (np.isfinite(prices) & (prices > 0.5) & np.isfinite(forwards)).all()):
            return greeks.implied_vol(prices, forwards, np.full(len(refs), k),
                                      T[refs], np.full(len(refs), call))
    return [None] * len(refs)


def scan(m, S, F, T, K, ce, pe, ce_sp=None, pe_sp=None):
    """every watched option at minute m against its earlier visits. Returns a list of dicts, one per option that has
    at least one earlier visit: side, strike, the comparison with the most recent visit, beats / refs over all visits,
    the other side's extra at the same strike, held (bool) and kind."""
    vs = visits(S, m)[:MAX_REFS]
    if not vs:
        return []
    minutes = [m0 for m0, _ in vs]
    up, dn = watch(K, S[m])
    out = []
    for call, js in ((True, up), (False, dn)):
        p, q = (ce, pe) if call else (pe, ce)
        sp = ce_sp if call else pe_sp
        for rank, j in enumerate(js):
            k = float(K[j])
            main, beats, refs = None, 0, 0
            column = p[:, j]
            ivs = _visit_ivs(m, minutes, F, T, k, column, call)
            for (m0, exc), iv in zip(vs, ivs, strict=True):
                c = compare(m, m0, S, F, T, k, column, call, count_only=main is not None, _iv=iv)
                if c is None:
                    continue
                refs += 1
                beats += c["extra"] > 0
                if main is None:
                    main = dict(c, exc=float(exc))
            if main is None:
                continue
            o = compare(m, main["m0"], S, F, T, k, q[:, j], not call)
            spread = float(sp[m, j]) if sp is not None and np.isfinite(sp[m, j]) else 0.0
            bar = max(MIN_EXTRA, PCT_EXTRA * main["p1"])
            held = bool(main["extra"] >= bar and main["raw"] >= 0 and main["extra"] >= 2 * spread)
            oe = o["extra"] if o else None
            kind = None
            if held:
                kind = "alone" if oe is None or abs(oe) < bar / 2 else ("both" if oe > 0 else "lean")
            out.append(dict(main, m=int(m), side="CE" if call else "PE", strike=k, rank=rank, j=int(j), beats=int(beats),
                            refs=int(refs), other=oe, spread=spread, bar=float(bar), held=held, kind=kind,
                            s=float(S[m]), gap=int(m - main["m0"])))
    return out


def minute_arrays(spot, fwd, T, bid, ask, nb):
    """per-second arrays (spot[N], fwd[N], T[N], bid/ask[N, K, 2]) -> the minute readings scan() takes, for minutes
    0..nb-1: S, F, Tm, ce, pe, ce_sp, pe_sp."""
    nk = bid.shape[1]
    S, F, Tm = np.full(nb, np.nan), np.full(nb, np.nan), np.full(nb, np.nan)
    ce, pe = np.full((nb, nk), np.nan), np.full((nb, nk), np.nan)
    cs, ps = np.full((nb, nk), np.nan), np.full((nb, nk), np.nan)
    for m in range(nb):
        i1 = m * 60 + 60
        a = slice(max(0, i1 - SAMPLE_S), i1)
        S[m], F[m] = minute_mean(spot, m), minute_mean(fwd, m)
        Tm[m] = float(T[min(i1 - 1, len(T) - 1)])
        b, k = bid[a], ask[a]
        ok = np.isfinite(b) & np.isfinite(k) & (b > 0) & (k >= b)
        mid = np.where(ok, 0.5 * (b + k), np.nan)
        spr = np.where(ok, k - b, np.nan)
        with np.errstate(all="ignore"):
            mm, ss = np.nanmean(mid, axis=0), np.nanmean(spr, axis=0)
        ce[m], pe[m], cs[m], ps[m] = mm[:, 0], mm[:, 1], ss[:, 0], ss[:, 1]
    return S, F, Tm, ce, pe, cs, ps


# ───────────────────────────────────────────────────────────────── live: one object a day, fed once a minute
NB = config.CONTINUOUS_MINUTES  # minutes 09:15 to 15:30 (375); the one definition is in config
MAXK = 128
ACTIVE_MIN = 3                  # an event is "now" while it was held within this many minutes
YEAR_S = 365.0 * 86400.0
WORDS = {"lean": "the other side got cheaper: buyers lean to this side",
         "both": "the other side is dearer too: a move is being priced, no side in it",
         "alone": "the other side is about where decay puts it"}


def hhmm(m):
    """clock time at the END of minute m (minute 0 = 09:15-09:16)."""
    t = 9 * 60 + 16 + int(m)
    return "%02d:%02d" % (t // 60, t % 60)


class Live:
    """The day's minute readings and the events found so far. minute(m, L) is called once when minute m has closed,
    with the council's LiveDay (per-second spot, forward, option quotes). view() is what the dashboard shows."""

    def __init__(self, day, expiry, record=None, prob=None):
        self.day, self.expiry = str(day), str(expiry)
        self.prob = prob            # revprob.Model or None: the win chances beside each event (never made up without it)
        try:
            from datetime import date as _date
            self.dte = (_date.fromisoformat(self.expiry) - _date.fromisoformat(self.day)).days
        except ValueError:
            self.dte = 1
        self.S, self.F, self.T = (np.full(NB, np.nan) for _ in range(3))
        self.ce, self.pe, self.cs, self.ps = (np.full((NB, MAXK), np.nan) for _ in range(4))
        self.oc, self.op = np.full((NB, MAXK), np.nan), np.full((NB, MAXK), np.nan)      # open interest, call / put
        self.K = np.zeros(MAXK)
        self.slot = {}
        self.events = []            # one per episode, newest last
        self.last = -1
        self.err = None
        self.record = record or {}
        y, mo, d = (int(x) for x in self.expiry.split("-"))
        from datetime import datetime
        from .. import config
        self._exp_ts = datetime(y, mo, d, 15, 30, tzinfo=config.IST).timestamp()

    hhmm = staticmethod(hhmm)

    def _read(self, m, L):
        i1 = min(m * 60 + 60, int(L.i) + 1)
        i0 = max(0, i1 - SAMPLE_S)
        if i1 <= i0:
            return False
        self.S[m] = _mean(L.spot[i0:i1])
        self.F[m] = _mean(L.fwd[i0:i1])
        self.T[m] = max(self._exp_ts - (L.t_open + i1 - 1), 60.0) / YEAR_S
        columns, slots = [], []
        for (k, rr), c in L.col.items():
            j = self.slot.get(k)
            if j is None:
                if len(self.slot) >= MAXK:
                    continue
                j = self.slot[k] = len(self.slot)
                self.K[j] = float(k)
            columns.append(c)
            slots.append((j, rr))
        if columns:
            # One contiguous row per contract, with the same float64 samples in
            # the same order as the individual means. Compact partial rows first.
            b = np.ascontiguousarray(L.bid[i0:i1, columns].T, dtype=float)
            a = np.ascontiguousarray(L.ask[i0:i1, columns].T, dtype=float)
            ok = np.isfinite(b) & np.isfinite(a) & (b > 0) & (a >= b)
            full = ok.all(axis=1)
            fb, fa = b[full], a[full]
            mid, spr = np.empty(len(slots)), np.empty(len(slots))
            mid[full] = (0.5 * (fb + fa)).mean(axis=1)
            spr[full] = (fa - fb).mean(axis=1)
            for row in np.flatnonzero(ok.any(axis=1)):
                if not full[row]:
                    rb, ra = b[row, ok[row]], a[row, ok[row]]
                    mid[row], spr[row] = (0.5 * (rb + ra)).mean(), (ra - rb).mean()
                j, rr = slots[row]
                if rr == "CE":
                    self.ce[m, j], self.cs[m, j] = mid[row], spr[row]
                else:
                    self.pe[m, j], self.ps[m, j] = mid[row], spr[row]
        oi = getattr(L, "oi", None)
        if oi is not None:
            for (k, rr), c in L.col.items():
                j = self.slot.get(k)
                v = float(oi[i1 - 1, c]) if j is not None else float("nan")
                if v == v and v > 0:
                    (self.oc if rr == "CE" else self.op)[m, j] = v
        return True

    def pcr(self, m):
        """put OI / call OI over the PCR_STRIKES strikes nearest the index at minute m, and its change over 15 and 30
        minutes on those same strikes. None until 30 minutes of open interest are held (research/reprice7dec/pcr.py)."""
        s = self.S[m]
        if m < 30 or not np.isfinite(s) or not self.slot:
            return None
        js = sorted(self.slot.values(), key=lambda j: abs(self.K[j] - s))[:PCR_STRIKES]
        def sums(mm):
            c, p = self.oc[mm, js], self.op[mm, js]
            if not (np.isfinite(c).all() and np.isfinite(p).all()) or c.sum() <= 0 or p.sum() <= 0:
                return None
            return float(c.sum()), float(p.sum())
        a0, a15, a30 = sums(m), sums(m - 15), sums(m - 30)
        if a0 is None or a15 is None or a30 is None:
            return None
        r0, r15, r30 = a0[1] / a0[0], a15[1] / a15[0], a30[1] / a30[0]
        return {"pcr": r0, "d15": r0 - r15, "d30": r0 - r30,
                "ce15": 100.0 * (a0[0] / a15[0] - 1.0), "pe15": 100.0 * (a0[1] / a15[1] - 1.0)}     # % change of call / put OI, 15 min

    def minute(self, m, L):
        """minute m has closed. Returns this minute's findings (all watched options with an earlier visit)."""
        if L is None or not (0 <= m < NB) or m <= self.last:
            return []
        self.last = m
        try:
            if not self._read(m, L):
                return []
            fs = scan(m, self.S, self.F, self.T, self.K, self.ce, self.pe, self.cs, self.ps)
            fs += scan_sat(m, self.S, self.F, self.T, self.K, self.ce, self.pe, self.cs, self.ps)
        except Exception as e:                     # never the engine's problem
            self.err = repr(e)
            return []
        self._track(m, fs)
        return fs

    def _px(self, m, side, strike):
        j = self.slot.get(int(strike))
        if j is None:
            return None
        v = (self.ce if side == "CE" else self.pe)[m, j]
        return float(v) if np.isfinite(v) else None

    def _track(self, m, fs):
        for e in self.events:                      # follow every event's option, held or not
            px = self._px(m, e["side"], e["strike"])
            if px is not None:
                e["now"] = px
                e["peak"] = max(e["peak"], px)
                e["low"] = min(e["low"], px)
        for side, mode in (("CE", "away"), ("PE", "away"), ("CE", "sat"), ("PE", "sat")):     # the two kinds are separate events
            h = [f for f in fs if f["held"] and f["raw"] >= MIN_DEARER and f["side"] == side and f.get("mode", "away") == mode]
            if not h:
                continue
            f = max(h, key=lambda x: x["extra"])
            e = next((x for x in reversed(self.events) if x["side"] == side and x["mode"] == mode and m - x["m_last"] <= 10), None)
            if e is None:
                e = {"side": side, "mode": mode, "strike": f["strike"], "m_start": m, "m_last": m, "mins": 0, "level": f["s"],
                     "p_then": f["p0"], "m_then": f["m0"], "p_start": f["p1"], "extra_start": f["extra"], "extra_max": f["extra"],
                     "now": f["p1"], "peak": f["p1"], "low": f["p1"]}
                self.events.append(e)
            e["m_last"] = m
            e["mins"] += 1
            e["extra_max"] = max(e["extra_max"], f["extra"])
            e["cur"] = {k: f[k] for k in ("strike", "s", "m0", "p0", "p1", "fair", "extra", "basis", "vol", "raw", "decay", "other",
                                          "beats", "refs", "kind", "exc", "gap")}
            if mode == "sat":
                e["cur"].update(rng=f["rng"], tight=f["tight"])
            pr = self._chance(m, f, mode)
            if pr:
                e["cur"]["prob"] = pr
                e.setdefault("prob_start", pr)
            pc = self.pcr(m)
            if pc:                                  # owner, 7 Dec: a call is supported when put OI rises AND call OI falls
                sg = 1.0 if side == "CE" else -1.0  # (a put: call OI rises AND put OI falls); the reverse is against; else mixed
                dc, dp = sg * pc["ce15"], sg * pc["pe15"]
                e["cur"].update(pcr=round(pc["pcr"], 3), dpcr15=round(pc["d15"], 3), dpcr30=round(pc["d30"], 3),
                                ce15=round(pc["ce15"], 2), pe15=round(pc["pe15"], 2),
                                oi="supports" if dp > 0 and dc < 0 else "against" if dp < 0 and dc > 0 else "mixed")
                if "oi_start" not in e:
                    e["oi_start"] = e["cur"]["oi"]

    def _chance(self, m, f, mode):
        """the win / lose chances for buying this option at the ask now (apex/engine/revprob.py), in per cent."""
        if self.prob is None:
            return None
        try:
            from . import revprob
            d = np.diff(self.S[max(0, m - 30):m + 1])
            d = d[np.isfinite(d)]
            rv = float(d.std()) if m >= 10 and len(d) >= 8 else None
            ft = revprob.features(f["side"], f["p1"], f["spread"], float(self.F[m]), f["strike"], float(self.T[m]), rv, m, self.dte,
                                  mode, f.get("rng"), f["extra"], f["vol"], f["basis"])
            pr = self.prob.predict(ft)
            if not pr:
                return None
            out = {}
            for t, v in pr.items():
                r = self.prob.reliability(t, v["p"])
                out[t] = {"p": round(100 * v["p"], 1), "lo": round(100 * v["lo"], 1), "hi": round(100 * v["hi"], 1),
                          "base": round(100 * v["base"], 1), "formula": round(100 * v["struct"], 1), "edge": v["edge"],
                          "rel": ({"lo": round(100 * r["lo"]), "hi": round(100 * r["hi"]), "n": r["n"], "happened": round(100 * r["happened"], 1),
                                   "ev_n": r.get("ev_n"), "ev_happened": (round(100 * r["ev_happened"], 1) if r.get("ev_happened") is not None else None)}
                                  if r else None)}
            return out
        except Exception as ex:
            self.err = repr(ex)
            return None

    def view(self, m=None):
        m = self.last if m is None else m
        rows = []
        for e in reversed(self.events):
            c = e.get("cur") or {}
            rows.append({
                "side": e["side"], "mode": e["mode"], "strike": int(e["strike"]), "active": bool(m - e["m_last"] <= ACTIVE_MIN),
                "start": hhmm(e["m_start"]), "last": hhmm(e["m_last"]), "mins": int(e["mins"]), "level": round(e["level"], 1),
                "then_t": hhmm(e["m_then"]), "then_px": round(e["p_then"], 1), "start_px": round(e["p_start"], 1),
                "extra_start": round(e["extra_start"], 1), "extra_max": round(e["extra_max"], 1),
                "now_px": round(e["now"], 1), "peak_px": round(e["peak"], 1), "low_px": round(e["low"], 1),
                "since_pct": round(100.0 * (e["now"] / e["p_start"] - 1.0), 1) if e["p_start"] else None,
                "best_pct": round(100.0 * (e["peak"] / e["p_start"] - 1.0), 1) if e["p_start"] else None,
                "worst_pct": round(100.0 * (e["low"] / e["p_start"] - 1.0), 1) if e["p_start"] else None,
                "cur": {k: (round(v, 3 if k.startswith(("pcr", "dpcr")) else 2 if k in ("ce15", "pe15") else 1) if isinstance(v, float) else v) for k, v in c.items()} if c else None,
                "cur_then_t": hhmm(c["m0"]) if c else None, "oi_start": e.get("oi_start"), "prob_start": e.get("prob_start"),
                "why": WORDS.get(c.get("kind")) if c else None,
            })
        return {"ok": True, "day": self.day, "expiry": self.expiry, "t": hhmm(m) if m >= 0 else None, "events": rows,
                "n_active": sum(r["active"] for r in rows), "err": self.err, "record": self.record,
                "prob_model": ({"days": self.prob.d.get("days"), "from": self.prob.d.get("from"), "to": self.prob.d.get("to")} if self.prob else None),
                "rule": {"gap_min": GAP_MIN, "gap_max": GAP_MAX, "tol": TOL, "away": AWAY, "min_extra": MIN_EXTRA, "min_dearer": MIN_DEARER,
                         "pct_extra": PCT_EXTRA, "strikes": N_STRIKES, "tight": TIGHT}}


def _mean(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x) & (x > 0)]
    return float(x.mean()) if len(x) else float("nan")
