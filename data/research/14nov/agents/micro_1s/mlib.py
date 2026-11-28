"""micro_1s library: one-second microstructure features of the Nifty future (rows <= i only) and an exact
arena-priced label grid for screening.

Features (all causal; computed on the full per-second arrays, then read at grid seconds):
  v{k}      fs[i] - fs[i-k]  (k = 15, 30, 60, 120, 300 s), points
  ze{k}     v{k} in day-sigma units scaled to the horizon: v / (em * sqrt(k / 22500))
  zl{k}     v{k} in LOCAL units: v / (rv900 * sqrt(k)), rv900 = sd of 1-s changes of the raw future over 900 s
  acc60     v60(i) - v60(i-60): acceleration over the last two minutes
  rvr       rv60 / rv900: realised-volatility jump (burst of activity)
  rvr300    rv300 / rv1800
  jmp300    1 - bipower / realised variance over 300 s (share of variance from jumps)
  vr30      variance ratio over 900 s: mean (f[t]-f[t-30])^2 / (30 * mean r1^2); > 1 trending, < 1 reverting
  er1s300   |f[i]-f[i-300]| / sum |r1| over 300 s  (1-s path efficiency)
  nh300 / nl300  onsets of a new 60-s high / low of fs in the last 300 s (distinct pushes); nhs300/nls300 seconds
  nh900 / nl900  the same over 900 s
  bars_up / bars_dn  consecutive completed 1-minute bars with a higher high AND higher low (lower high AND lower low)
  act60     share of the last 60 s with a changed raw future, over the same share in the last 900 s
  m20, m60  20- / 60-minute move in day sigmas (em); pos20 position in the 20-min range (0..1)
  dayhi_age / daylo_age  seconds since the session high / low of fs
"""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
from apex import fastlab as FL
N = FL.N
HERE = os.path.dirname(os.path.abspath(__file__))
GRID = np.arange(299, 345 * 60 + 1, 15)          # i = 15k + 14 (every minute end 60m+59 is on the grid)


def _rs(x, W):
    return FL.roll_sum(np.where(np.isfinite(x), x, 0.0), W)


def micro_feats(D, em):
    """dict of full-length (N) causal arrays."""
    f = FL._ffill0(D["fwd"].astype(float)); fs = D["fs"].astype(float)
    r1 = np.r_[0.0, np.diff(f)]
    r1[~np.isfinite(r1)] = 0.0
    X = {}
    q = {W: _rs(r1 * r1, W) / W for W in (60, 300, 900, 1800)}
    rv = {W: np.sqrt(np.maximum(q[W], 1e-12)) for W in q}
    X["rv60"], X["rv900"] = rv[60], rv[900]
    X["rvr"] = rv[60] / rv[900]
    X["rvr300"] = rv[300] / rv[1800]
    ab = np.abs(r1)
    bp = (np.pi / 2) * _rs(ab * np.r_[0.0, ab[:-1]], 300) / 300
    X["jmp300"] = 1.0 - bp / np.maximum(q[300], 1e-12)
    d30 = np.r_[np.zeros(30), f[30:] - f[:-30]]
    X["vr30"] = (_rs(d30 * d30, 900) / 900) / np.maximum(30 * q[900], 1e-12)
    X["er1s300"] = np.abs(np.r_[np.zeros(300), f[300:] - f[:-300]]) / np.maximum(_rs(ab, 300), 1e-9)
    for k in (15, 30, 60, 120, 300):
        v = FL.lagdiff(fs, k)
        X[f"v{k}"] = v
        X[f"ze{k}"] = v / (em * np.sqrt(k / 22500.0)) if em else np.full(N, np.nan)
        X[f"zl{k}"] = v / (rv[900] * np.sqrt(k))
    X["acc60"] = X["v60"] - np.r_[np.full(60, np.nan), X["v60"][:-60]]
    hi60, lo60 = FL.roll_ext(fs, 60)
    with np.errstate(invalid="ignore"):
        nh = (fs > hi60).astype(float); nl = (fs < lo60).astype(float)
    nho = nh * (1 - np.r_[0.0, nh[:-1]]); nlo = nl * (1 - np.r_[0.0, nl[:-1]])
    for W in (300, 900):
        X[f"nh{W}"] = _rs(nho, W); X[f"nl{W}"] = _rs(nlo, W)
        X[f"nhs{W}"] = _rs(nh, W); X[f"nls{W}"] = _rs(nl, W)
    ch = (np.abs(r1) > 1e-9).astype(float)
    X["act60"] = (_rs(ch, 60) / 60) / np.maximum(_rs(ch, 900) / 900, 1e-3)
    # completed 1-minute bars of fs
    nm = N // 60
    fb = fs[:nm * 60].reshape(nm, 60)
    with np.errstate(all="ignore"):
        bh = np.nanmax(fb, axis=1); bl = np.nanmin(fb, axis=1)
    up = np.r_[False, (bh[1:] > bh[:-1]) & (bl[1:] > bl[:-1])]
    dn = np.r_[False, (bh[1:] < bh[:-1]) & (bl[1:] < bl[:-1])]
    ru = np.zeros(nm); rd = np.zeros(nm)
    for m in range(nm):
        ru[m] = (ru[m - 1] + 1) if (up[m] and m) else 0
        rd[m] = (rd[m - 1] + 1) if (dn[m] and m) else 0
    mi = np.arange(N) // 60 - 1                      # the last COMPLETED minute at second i (minute m done at 60m+59)
    last_done = np.where((np.arange(N) % 60) == 59, np.arange(N) // 60, mi)
    ok = last_done >= 0
    X["bars_up"] = np.where(ok, ru[np.clip(last_done, 0, nm - 1)], 0.0)
    X["bars_dn"] = np.where(ok, rd[np.clip(last_done, 0, nm - 1)], 0.0)
    for W, nmw in ((1200, "m20"), (3600, "m60")):
        X[nmw] = FL.lagdiff(fs, W) / em if em else np.full(N, np.nan)
    hi20, lo20 = FL.roll_ext(fs, 1200)
    X["pos20"] = (fs - lo20) / np.maximum(hi20 - lo20, 1e-6)
    # ages of the session high / low
    s = pd.Series(fs)
    cmx = s.cummax().to_numpy(); cmn = s.cummin().to_numpy()
    idx = np.arange(N, dtype=float)
    thi = pd.Series(np.where(fs >= cmx, idx, np.nan)).ffill().to_numpy()
    tlo = pd.Series(np.where(fs <= cmn, idx, np.nan)).ffill().to_numpy()
    X["dayhi_age"] = idx - thi; X["daylo_age"] = idx - tlo
    X["from_hi"] = (cmx - fs) / em if em else np.full(N, np.nan)
    X["from_lo"] = (fs - cmn) / em if em else np.full(N, np.nan)
    return X


# ── exact arena labels (the same pricing / ladder code path as arena.run_day, with a shared contract cache) ────────
class Labeler:
    def __init__(self, ctx):
        import arena
        self.A = arena
        self.ctx = ctx; self.D = ctx["D"]
        d = ctx["day"]
        self.mode = "realiv" if arena.has_wx(d) else ("model" if not self.D["dte0"] else None)
        self.base = arena.EXP if self.D["dte0"] else arena.NORM
        self.cache = {}

    def trade(self, i, side, ex=None):
        A = self.A; D = self.D
        if self.mode is None:
            return None
        ex = dict(ex or {})
        P = dict(self.base, **{k: v for k, v in ex.items() if k in ("sl", "trail", "hold", "floor", "ptrail", "tp", "dt", "cool")})
        P["dt"] = max(float(P.get("dt", self.base["dt"])), 0.52)
        if i < self.base["t0"] or i > self.base["t1"]:
            return None
        K = A.pick_strike(D, i, side, P["dt"])
        if K is None:
            return None
        key = (K, side)
        if key not in self.cache:
            px, how = A._price(D, K, side, self.mode)
            if px is None:
                self.cache[key] = None
            else:
                o = np.full((N, 1, 2, 2), np.nan, np.float32)
                c = 0 if side == "CE" else 1
                o[:, 0, c, 0] = px * (1 - A.HALF); o[:, 0, c, 1] = px * (1 + A.HALF)
                Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                self.cache[key] = Dm
        Dm = self.cache[key]
        if Dm is None:
            return None
        ext = None
        if ex.get("stall"):
            import fam
            ext = fam.stall(*ex["stall"])
        return FL.exit_ladder(Dm, i, side, 0, P, ext)


def day_sim(ev, cool=60):
    """one position at a time from a time-sorted event table with columns i, y (ret %), x (exit second)."""
    free = -1; keep = []
    for r in ev.itertuples():
        if r.i < free or not np.isfinite(r.y):
            continue
        keep.append(r.Index); free = r.x + cool
    return ev.loc[keep]
