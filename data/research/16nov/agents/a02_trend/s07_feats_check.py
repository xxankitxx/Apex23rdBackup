"""s07: do the recomputed items agree with the photograph? On the 12 discovery sessions that fastlab holds, for every
trade of c20_9y and c20_9x (the trigger second), compare feats.trend_feats on the recorded futures mid with w_<item>."""
from common import *
from feats import trend_feats, ffill

CACHE = r"D:\ApexOptions\data\research\fastlab"
df = load()
g = df[df.book.isin(["c20_9y", "c20_9x", "c20_8x"])].copy()
rows = []
for day, gd in g.groupby("day"):
    assert day in lab.DISCOVERY and day not in lab.SEALED
    p = os.path.join(CACHE, day + ".npz")
    if not os.path.exists(p):
        continue
    with np.load(p, allow_pickle=False) as z:
        P, V, t_open = ffill(z["fmid"].astype(float)), ffill(z["fvol"].astype(float)), int(z["t_open"])
    for _, r in gd.iterrows():
        trig = r.trigger_t if pd.notna(r.trigger_t) else r.t_in
        i = int(round(trig - t_open))
        d = 1 if r.rr == "CE" else -1
        f = trend_feats(P, i, d, V)
        f.update(day=day, book=r.book, i=i, ret=r.ret_pct, exp=bool(r.expiry_day))
        for it in ITEMS:
            if "w_" + it in gd.columns:
                v = r["w_" + it]
                f["w_" + it] = (np.nan if v is None or v is pd.NA else float(v) if not isinstance(v, str) else v)
        rows.append(f)
F = pd.DataFrame(rows)
F.to_pickle(os.path.join(HERE, "out_s07_feats_check.pkl"))
print("trades compared:", len(F), "days", F.day.nunique())
print(f"{'item':16s} {'n':>4s} {'spearman':>9s} {'pearson':>8s} {'median |diff|':>14s} {'photo median':>13s} {'mine median':>12s} {'agree (flags)':>14s}")
for it in ["er_day", "er60", "er30", "dir60", "reversals60", "pos_in_range", "pos_dir", "give", "day_move_share", "with_share30", "rsi14_1m", "z20",
           "ma_stack", "ma20_slope", "hh_hl5", "regime_with", "imp_depth", "imp_with", "imp_age_min", "vwap_ext", "vwap_z", "vwap_side_with",
           "vwap_cross_n", "regime_ext_pct"]:
    if it not in F.columns or "w_" + it not in F.columns:
        print(it, "missing")
        continue
    a, b = pd.to_numeric(F[it], errors="coerce"), pd.to_numeric(F["w_" + it], errors="coerce")
    ok = a.notna() & b.notna()
    if ok.sum() < 5:
        print(it, "too few", int(ok.sum()))
        continue
    a, b = a[ok], b[ok]
    agree = (a == b).mean() if it in ("dir60", "ma_stack", "hh_hl5", "regime_with", "imp_with", "vwap_side_with") else np.nan
    print(f"{it:16s} {int(ok.sum()):4d} {a.rank().corr(b.rank()):9.3f} {a.corr(b):8.3f} {(a - b).abs().median():14.3f} {b.median():13.3f} {a.median():12.3f} {agree:14.3f}")
