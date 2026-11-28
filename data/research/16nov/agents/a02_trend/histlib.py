"""histlib: the out-of-sample pullback trades (s08) as a frame shaped like lab.trades(), and day-clustered tests."""
from common import *

HITEMS = ["er_day", "er60", "er30", "dir60", "reversals60", "ma_stack", "ma20_slope", "vwap_ext", "vwap_z", "vwap_side_with", "vwap_cross_n",
          "pos_in_range", "pos_dir", "give", "day_move_share", "hh_hl5", "with_share30", "rsi14_1m", "z20", "imp_depth", "imp_with",
          "imp_age_min", "regime_with", "regime_ext_pct", "er5", "er1", "regime_broke_with", "mv300", "mins_open", "range_now", "day_move",
          "imp_rng"]


def hist(book="c20_9x"):
    F = pd.read_parquet(os.path.join(HERE, "out_s08_hist.parquet"))
    F = F[F.book == book].sort_values(["day", "i_in"]).reset_index(drop=True)
    assert F.day.max() < "2026-10-19"
    F = F.rename(columns={c: "w_" + c for c in HITEMS if c in F.columns})
    F["expiry_day"] = False
    days = sorted(F.day.unique())
    half = days[len(days) // 2]
    F["half"] = np.where(F.day < half, 1, 2)
    return F


def boot_p(ret, mask, days, n_boot=2000, seed=7):
    """day-clustered bootstrap of (mean of the blocked - mean of the kept): share of resamples in which the blocked
    trades are NOT worse than the kept ones (one-sided p)."""
    rng = np.random.default_rng(seed)
    ud, inv = np.unique(days, return_inverse=True)
    nb = np.bincount(inv, weights=mask.astype(float), minlength=len(ud))
    sb = np.bincount(inv, weights=ret * mask, minlength=len(ud))
    nk = np.bincount(inv, weights=(~mask).astype(float), minlength=len(ud))
    sk = np.bincount(inv, weights=ret * (~mask), minlength=len(ud))
    idx = rng.integers(0, len(ud), size=(n_boot, len(ud)))
    NB, SB, NK, SK = nb[idx].sum(1), sb[idx].sum(1), nk[idx].sum(1), sk[idx].sum(1)
    ok = (NB > 0) & (NK > 0)
    diff = SB[ok] / NB[ok] - SK[ok] / NK[ok]
    return float((diff >= 0).mean()), float((SB[ok] / NB[ok] >= 0).mean())


def line(F, mask, label=""):
    """one row of numbers for a blocking mask on the history frame."""
    r = F.ret_pct.to_numpy(float)
    m = np.asarray(mask, bool)
    b = r[m]
    if not len(b) or m.all():
        return dict(label=label, n=int(m.sum()))
    p_diff, p_neg = boot_p(r, m, F.day.to_numpy())
    h = F.half.to_numpy()
    out = dict(label=label, n=int(m.sum()), share=round(float(m.mean()), 2), days=int(F.day[m].nunique()), L=int((b <= 0).sum()), Wn=int((b > 0).sum()),
               win=round(float((b > 0).mean()), 2), sum=round(float(b.sum()), 1), mean=round(float(b.mean()), 2), kept_mean=round(float(r[~m].mean()), 2),
               kept_win=round(float((r[~m] > 0).mean()), 2), p_diff=round(p_diff, 3), p_neg=round(p_neg, 3))
    for k in (1, 2):
        bb, kk = r[m & (h == k)], r[~m & (h == k)]
        out[f"h{k}_n"] = len(bb)
        out[f"h{k}_mean"] = round(float(bb.mean()), 2) if len(bb) else np.nan
        out[f"h{k}_kept"] = round(float(kk.mean()), 2) if len(kk) else np.nan
    return out
