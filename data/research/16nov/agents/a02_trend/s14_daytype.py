"""s14: DAY TYPES. Is there a kind of day, measurable at a clock time with no hindsight, on which the pullback entries
should not trade, or should trade one way only?

Out of sample (135 normal sessions before the window, real c20_9x class): the day's state at 10:00 / 10:30 / 11:00 /
12:00 from the futures series up to that second, against the result of the pullback trades ENTERED AFTER that second.
Then the same table for the 8 normal discovery sessions that fastlab holds (illustration: 8 days prove nothing).
Only days < 2026-10-19 are read from the history."""
import json
from histlib import *
from feats import trend_feats, ffill
from scipy.stats import spearmanr

H = r"D:\ApexOptions\data\research\hist1s"
CACHE = r"D:\ApexOptions\data\research\fastlab"
N = 22501
CLOCKS = {"10:00": 2700, "10:30": 4500, "11:00": 6300, "12:00": 9900}
KEYS = ["er_day", "range_now", "pos_in_range", "day_move", "vwap_ext", "vwap_cross_n", "er60", "reversals60", "give"]


def day_state(P, V):
    out = {}
    for name, i in CLOCKS.items():
        f = trend_feats(P, i, 1, V)
        out[name] = {k: f.get(k, np.nan) for k in KEYS}
    return out


T = pd.read_parquet(os.path.join(HERE, "out_s08_hist.parquet"))
T = T[T.book == "c20_9x"]
assert T.day.max() < "2026-10-19"
FUTEXP = json.load(open(os.path.join(H, "fut_expiry.json")))
rows = []
for day, g in T.groupby("day"):
    assert day < "2026-10-19" and day not in lab.SEALED
    d0 = pd.read_parquet(os.path.join(H, f"fut_{FUTEXP[day]}_x_0_{day}.parquet"), columns=["datetime", "close", "volume"])
    ii = ((pd.to_datetime(d0.datetime) - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (ii >= 0) & (ii < N)
    px, v = np.full(N, np.nan), np.zeros(N)
    px[ii[ok]] = d0.close.to_numpy(float)[ok]
    v[ii[ok]] = d0.volume.to_numpy(float)[ok]
    P, V = ffill(px), np.cumsum(v)
    st = day_state(P, V)
    for name, i in CLOCKS.items():
        a = g[g.i_in > i]
        d = np.where(a.side == "CE", 1, -1)
        mv = st[name]["day_move"]
        rows.append(dict(day=day, clock=name, **st[name], n_after=len(a), sum_after=float(a.ret_pct.sum()),
                         n_with=int((d * np.sign(mv) > 0).sum()), sum_with=float(a.ret_pct[d * np.sign(mv) > 0].sum()),
                         n_against=int((d * np.sign(mv) < 0).sum()), sum_against=float(a.ret_pct[d * np.sign(mv) < 0].sum()),
                         n_vw_with=int((d * np.sign(st[name]["vwap_ext"]) > 0).sum()), sum_vw_with=float(a.ret_pct[d * np.sign(st[name]["vwap_ext"]) > 0].sum()),
                         n_vw_against=int((d * np.sign(st[name]["vwap_ext"]) < 0).sum()), sum_vw_against=float(a.ret_pct[d * np.sign(st[name]["vwap_ext"]) < 0].sum())))
D = pd.DataFrame(rows)
D.to_parquet(os.path.join(HERE, "out_s14_daytype.parquet"))
days = sorted(D.day.unique())
half = days[len(days) // 2]
# the range so far against the median of the 10 sessions before (earlier days only)
D = D.sort_values(["clock", "day"]).reset_index(drop=True)
D["range_rel"] = D.groupby("clock").range_now.transform(lambda s: s / s.shift(1).rolling(10, min_periods=5).median())
D["abs_move_share"] = D.day_move.abs() / D.range_now
D["mid_range"] = (D.pos_in_range - 0.5).abs()
print("OUT OF SAMPLE: the day's state at a clock time against the pullback trades entered after it (135 normal sessions)")
print("rank correlation (Spearman) of the state with the SUM of the later trades' returns, days with at least one later trade;")
print("then the mean return per later trade in the lowest / middle / highest third of days, and the two halves of the year (low third - high third).\n")
for clock in CLOCKS:
    X = D[(D.clock == clock) & (D.n_after > 0)]
    print(f"--- {clock}: {len(X)} days with a later trade, {int(X.n_after.sum())} trades, mean per trade {X.sum_after.sum() / X.n_after.sum():+.2f} ---")
    for k in ("er_day", "range_now", "range_rel", "abs_move_share", "mid_range", "vwap_cross_n", "er60", "reversals60", "give"):
        Y = X[X[k].notna()]
        if len(Y) < 30:
            continue
        rho, p = spearmanr(Y[k], Y.sum_after)
        q = Y[k].rank(pct=True)
        ter = []
        for lo, hi in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.0001)):
            Z = Y[(q > lo) & (q <= hi)]
            ter.append(Z.sum_after.sum() / max(Z.n_after.sum(), 1))
        hv = []
        for hsel in (Y.day < half, Y.day >= half):
            Z = Y[hsel]
            qq = Z[k].rank(pct=True)
            lo_, hi_ = Z[qq <= 1 / 3], Z[qq > 2 / 3]
            hv.append(lo_.sum_after.sum() / max(lo_.n_after.sum(), 1) - hi_.sum_after.sum() / max(hi_.n_after.sum(), 1))
        print(f"   {k:15s} rho {rho:+.2f} (p {p:.2f})   thirds: {ter[0]:+5.2f} / {ter[1]:+5.2f} / {ter[2]:+5.2f}   low-high by half: {hv[0]:+5.2f}, {hv[1]:+5.2f}")
    w, a_ = X.sum_with.sum() / max(X.n_with.sum(), 1), X.sum_against.sum() / max(X.n_against.sum(), 1)
    vw, va = X.sum_vw_with.sum() / max(X.n_vw_with.sum(), 1), X.sum_vw_against.sum() / max(X.n_vw_against.sum(), 1)
    print(f"   ONE DIRECTION ONLY? later trades WITH the open-to-{clock} move: {int(X.n_with.sum())} trades {w:+.2f} a trade; AGAINST it: {int(X.n_against.sum())} trades {a_:+.2f}")
    for nm, hsel in (("half 1", X.day < half), ("half 2", X.day >= half)):
        Z = X[hsel]
        print(f"        {nm}: with {Z.sum_with.sum() / max(Z.n_with.sum(), 1):+.2f} ({int(Z.n_with.sum())}), against {Z.sum_against.sum() / max(Z.n_against.sum(), 1):+.2f} ({int(Z.n_against.sum())})")
    print(f"   later trades on the side of VWAP the future is on at {clock}: {int(X.n_vw_with.sum())} trades {vw:+.2f}; the other side: {int(X.n_vw_against.sum())} trades {va:+.2f}")
    # strong trend days only: does direction matter there?
    Z = X[X.abs_move_share > 0.6]
    print(f"   days with the move from the open > 60 % of the range at {clock} ({len(Z)} days): with {Z.sum_with.sum() / max(Z.n_with.sum(), 1):+.2f} ({int(Z.n_with.sum())}), "
          f"against {Z.sum_against.sum() / max(Z.n_against.sum(), 1):+.2f} ({int(Z.n_against.sum())})")

# discovery: the 8 normal sessions fastlab holds
print("\nDISCOVERY (8 normal sessions in fastlab; 16 Nov is not there): the state at 10:30 and c20_9y's pullback trades after 10:30")
df = load()
y = book(df, "c20_9y")
rows = []
for day in lab.DISCOVERY:
    if day in lab.EXPIRY:
        continue
    assert day not in lab.SEALED
    p = os.path.join(CACHE, day + ".npz")
    if not os.path.exists(p):
        continue
    with np.load(p, allow_pickle=False) as z:
        P, V, t_open = ffill(z["fmid"].astype(float)), ffill(z["fvol"].astype(float)), int(z["t_open"])
    f = trend_feats(P, 4500, 1, V)
    g = y[y.day == day]
    a = g[(g.trigger_t.fillna(g.t_in) - t_open) > 4500]
    d = np.where(a.rr == "CE", 1, -1)
    rows.append(dict(day=day, er_day=round(f["er_day"], 3), range_now=round(f["range_now"]), pos=round(f["pos_in_range"], 2), day_move=round(f["day_move"]),
                     vwap_ext=round(f["vwap_ext"]), vwap_cross=int(f["vwap_cross_n"]), all_day_sum=round(g.ret_pct.sum(), 1), n_after=len(a),
                     sum_after=round(a.ret_pct.sum(), 1), with_move=round(a.ret_pct[d * np.sign(f["day_move"]) > 0].sum(), 1),
                     against_move=round(a.ret_pct[d * np.sign(f["day_move"]) < 0].sum(), 1)))
print(pd.DataFrame(rows).to_string(index=False))
