"""ml_gbm: gradient-boosted trees that score a call and a put at every minute, walk-forward INSIDE the found half.

Table: table_found.parquet (build_table.py): price-only inputs (feats_px), captured inputs (ctx["M"]), and labels
priced exactly as arena prices them (real-IV), for two exit ladders: "def" (the champion's normal-day ladder) and
"short" (sl 10 %, trail 25 points, hold 20 min).

Models (sklearn HistGradientBoostingRegressor, single thread; target = the trade's result in %, clipped -20..+60):
  "side"  one model per side (as s45_learn.py)
  "sym"   ONE model for both sides: the put's rows are the call's inputs mirrored (signed inputs negated, high/low
          swapped, call/put chain inputs swapped) plus a put flag, so a pattern learned on a rally also serves a fall.
Trading (exactly as arena.run_day: one position, the first minute at or after the previous exit + 60 s cooldown whose
best side scores above the threshold; result and exit second from the label).
Walk-forward: test months 2026-07, -08, -09, -10 (to 16 Oct), each fitted on every earlier found month.

    py -3.13 learn.py
"""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

COOL = 60
# signed price inputs: negated for the put's view; pairs: swapped (and negated) for the put's view
PX_SIGNED = ["m1", "m5", "m15", "m30", "m60", "acc5", "acc15", "acc1", "pos5", "pos20", "pos60", "dpos", "from_open", "gap", "from_pc", "dev20"]
PX_PAIRS_NEG = [("dhi", "dlo"), ("vs_ph", "vs_pl"), ("or_up", "or_dn")]
PX_PAIRS = [("age_hi", "age_lo")]
PX_UNSIGNED = ["minute", "rng5", "rng20", "rng60", "er5", "er20", "er60", "drng", "rv5", "rv15", "rv60", "dte", "iv", "Tdays", "em", "rv20_iv"]
M_SIGNED = ["f_mom1", "f_mom5", "f_mom15", "f_mom30", "f_mom60", "f_pos20", "f_pos60", "f_daypos", "f_from_open", "f_vwap_d", "c_gap",
            "hw_mv1", "hw_brd1", "hw_bank_x1", "hw_lead1", "hw_mv5", "hw_brd5", "hw_bank_x5", "hw_lead5", "hw_mv15", "hw_brd15", "hw_bank_x15",
            "hw_lead15", "sis_ban1", "sis_ban5", "sis_ban15", "sis_fin1", "sis_fin5", "sis_fin15", "sis_lead1", "sis_lead5", "sis_lead15"]
M_PAIRS = [("c_brk_up", "c_brk_dn"), ("o_oi_call5", "o_oi_put5"), ("o_oi_call15", "o_oi_put15"), ("o_wall_call", "o_wall_put"),
           ("o_wall_call_dist", "o_wall_put_dist")]
M_UNSIGNED = ["f_rng20", "f_rng60", "f_dayrng", "f_rv5", "f_rv15", "f_rv60", "f_er20", "c_dte", "c_rv20", "c_em", "o_iv", "o_iv5", "o_iv15",
              "o_iv_rich", "o_vol_pace", "o_skew", "o_pcr"]


def cols(fs):
    px = PX_SIGNED + [a for p in PX_PAIRS_NEG + PX_PAIRS for a in p] + PX_UNSIGNED
    if fs == "px":
        return px
    return px + M_SIGNED + [a for p in M_PAIRS for a in p] + M_UNSIGNED


def mirror(F, fs):
    G = F.copy()
    for c in PX_SIGNED:
        G[c] = -F[c]
    for a, b in PX_PAIRS_NEG:
        G[a], G[b] = -F[b], -F[a]
    for a, b in PX_PAIRS:
        G[a], G[b] = F[b], F[a]
    if fs != "px":
        for c in M_SIGNED:
            G[c] = -F[c]
        for a, b in M_PAIRS:
            G[a], G[b] = F[b], F[a]
        G["o_pcr"] = 1.0 / F["o_pcr"]
    return G


def model(**kw):
    p = dict(max_depth=3, learning_rate=0.05, max_iter=150, min_samples_leaf=400, l2_regularization=1.0, max_bins=64, random_state=0)
    p.update(kw)
    return HistGradientBoostingRegressor(**p)


def design(T, fs, style, side=None):
    """rows for fitting / scoring. style side: the side's own inputs; sym: CE rows as is + PE rows mirrored, put flag."""
    C = cols(fs)
    if style == "side":
        return T[C].astype(float)
    A = T[C].astype(float)
    if side == "CE":
        return A.assign(put=0.0)
    return mirror(A, fs).assign(put=1.0)


class Scorer:
    """fits on a table, scores CE and PE per row."""
    def __init__(self, fs="px", style="sym", lad="def", clip=(-20, 60), **kw):
        self.fs, self.style, self.lad, self.clip, self.kw = fs, style, lad, clip, kw

    def fit(self, T):
        y = {s: T[f"y_{s}_{self.lad}"].clip(*self.clip) for s in ("CE", "PE")}
        if self.style == "side":
            self.m = {}
            for s in ("CE", "PE"):
                ok = y[s].notna().to_numpy()
                self.m[s] = model(**self.kw).fit(design(T, self.fs, "side")[ok], y[s][ok])
        else:
            Xs, ys = [], []
            for s in ("CE", "PE"):
                ok = y[s].notna().to_numpy()
                Xs.append(design(T, self.fs, "sym", s)[ok]); ys.append(y[s][ok])
            self.m = model(**self.kw).fit(pd.concat(Xs, ignore_index=True), pd.concat(ys, ignore_index=True))
        self.train_scores = self.score(T)
        return self

    def score(self, T):
        if self.style == "side":
            X = design(T, self.fs, "side")
            return {s: self.m[s].predict(X) for s in ("CE", "PE")}
        return {s: self.m.predict(design(T, self.fs, "sym", s)) for s in ("CE", "PE")}


def trade(T, sc, th, lad="def"):
    """arena.run_day's sequencing on the label table: the first minute >= free whose best side clears th."""
    out = []
    day = T.day.to_numpy(); ii = T.i.to_numpy()
    S = {s: np.asarray(sc[s], float) - th for s in ("CE", "PE")}
    Y = {s: T[f"y_{s}_{lad}"].to_numpy(float) for s in ("CE", "PE")}
    Xo = {s: T[f"x_{s}_{lad}"].to_numpy(float) for s in ("CE", "PE")}
    hit = np.flatnonzero((S["CE"] > 0) | (S["PE"] > 0))
    free_by_day = {}
    for r in hit:
        d = day[r]; i = int(ii[r])
        if i < free_by_day.get(d, 60):
            continue
        a, b = S["CE"][r], S["PE"][r]
        for side in (("CE", "PE") if a >= b else ("PE", "CE")):
            if S[side][r] <= 0:
                continue
            y = Y[side][r]
            if y == y:
                out.append(dict(day=d, i_in=i + 1, i_out=int(Xo[side][r]), side=side, ret=float(y), minute=i // 60))
                free_by_day[d] = int(Xo[side][r]) + COOL
                break
    return pd.DataFrame(out)


def stats(Tr, days):
    if not len(Tr):
        return dict(sessions=len(days), trades=0)
    dd = Tr.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
    sd = dd.std(ddof=1)
    mm = dd.groupby(pd.Index(days).str[:7]).sum()
    return dict(sessions=len(days), trades=len(Tr), per_day=round(len(Tr) / len(days), 2), winners=round(100 * (Tr.ret > 0).mean(), 1),
                per_trade=round(Tr.ret.mean(), 2), day_sum=round(dd.sum(), 1), t=round(dd.mean() / (sd / np.sqrt(len(dd))), 2) if sd > 0 else np.nan,
                days_up=int((dd > 0).sum()), months=" ".join(f"{v:+.0f}" for v in mm.to_numpy()))


def walk(T, sc_kw, ths, test_months=("2026-07", "2026-08", "2026-09", "2026-10"), qs=()):
    """walk-forward: for each test month fit on every earlier month; trade the test month at each threshold.
    ths: absolute predicted-result thresholds (%); qs: thresholds as quantiles of the training scores."""
    T = T.copy(); T["month"] = T.day.str[:7]
    res = {("abs", th): [] for th in ths}; res.update({("q", q): [] for q in qs})
    for M in test_months:
        tr, te = T[T.month < M], T[T.month == M]
        S = Scorer(**sc_kw).fit(tr)
        sc = S.score(te)
        sc = {s: pd.Series(v, index=te.index) for s, v in sc.items()}
        for th in ths:
            res[("abs", th)].append(trade(te, sc, th, sc_kw.get("lad", "def")))
        for q in qs:
            allsc = np.r_[S.train_scores["CE"], S.train_scores["PE"]]
            res[("q", q)].append(trade(te, sc, float(np.quantile(allsc, q)), sc_kw.get("lad", "def")))
    days = sorted(T[T.month.isin(test_months)].day.unique())
    return {k: (pd.concat(v, ignore_index=True) if any(len(x) for x in v) else pd.DataFrame()) for k, v in res.items()}, days


if __name__ == "__main__":
    import arena
    t0 = time.time()
    T = pd.read_parquet(os.path.join(HERE, "table_found.parquet"))
    T = T[T.expiry == 0].reset_index(drop=True)
    print("normal sessions", T.day.nunique(), "rows", len(T), "with M", int(T.groupby("day").has_M.first().sum()))
    for lad in ("def", "short"):
        print(f"blind buy ({lad}): CE {T[f'y_CE_{lad}'].mean():+.2f} %  PE {T[f'y_PE_{lad}'].mean():+.2f} %  "
              f"winners {100 * (T[f'y_CE_{lad}'] > 0).mean():.0f} / {100 * (T[f'y_PE_{lad}'] > 0).mean():.0f} %")
    rows = []
    grid = [dict(fs=fs, style=st, lad=lad) for lad in ("def", "short") for fs in ("px", "all") for st in ("sym", "side")]
    for kw in grid:
        R, days = walk(T, kw, ths=(0.0, 1.0, 2.0, 3.0), qs=(0.8, 0.9, 0.95))
        for k, Tr in R.items():
            r = dict(fs=kw["fs"], style=kw["style"], lad=kw["lad"], th=f"{k[0]}{k[1]}", **stats(Tr, days))
            rows.append(r)
        print(f"{kw} done {time.time() - t0:.0f}s", flush=True)
    W = pd.DataFrame(rows)
    W.to_csv(os.path.join(HERE, "walk_forward.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(W.to_string(index=False))
    arena.record("ml_gbm", "walk-forward grid (label sim, found half Jul-Oct)", W.drop(columns=["months"]),
                 note=f"{len(W)} rows = {len(grid)} model configs x 7 thresholds; label-table sim, arena pricing; not arena.evaluate")
