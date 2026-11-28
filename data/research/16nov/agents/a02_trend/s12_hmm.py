"""s12: the hidden-regime items (hmm_state, hmm_p). (a) does my replay of the engine's filter match the photograph on
the discovery sessions (forward and futures mid)? (b) the in-sample lead `hmm_p < 0.8` on normal-day pullbacks,
asked of the out-of-sample set (135 sessions before the window; filter replayed on the broker's 1-second future).
Only days < 2026-10-19 are read from the history."""
import json
from histlib import *
from feats import ffill
from hmmlib import hmm_series

CACHE = r"D:\ApexOptions\data\research\fastlab"
H = r"D:\ApexOptions\data\research\hist1s"
N = 22501
df = load()
g = df[df.book.isin(["c20_9y"])].copy()
rows = []
for day, gd in g.groupby("day"):
    assert day in lab.DISCOVERY and day not in lab.SEALED
    p = os.path.join(CACHE, day + ".npz")
    if not os.path.exists(p):
        continue
    with np.load(p, allow_pickle=False) as z:
        fw, fm, t_open = ffill(z["fwd"].astype(float)), ffill(z["fmid"].astype(float)), int(z["t_open"])
    s1, p1, _ = hmm_series(fw)
    s2, p2, _ = hmm_series(fm)
    for _, r in gd.iterrows():
        i = int(round((r.trigger_t if pd.notna(r.trigger_t) else r.t_in) - t_open))
        rows.append(dict(day=day, i=i, w_state=r.w_hmm_state, w_p=r.w_hmm_p, st_fwd=s1[i], p_fwd=p1[i], st_fut=s2[i], p_fut=p2[i],
                         exp=bool(r.expiry_day), ret=r.ret_pct))
V = pd.DataFrame(rows)
print("(a) replay against the photograph, c20_9y trades on 12 sessions:", len(V))
for k in ("fwd", "fut"):
    ok = V.w_state.notna() & V["st_" + k].notna()
    print(f"   from the {k}: state agrees on {100 * (V.w_state[ok] == V['st_' + k][ok]).mean():.0f}% of {int(ok.sum())}; "
          f"hmm_p spearman {V.w_p[ok].rank().corr(V['p_' + k][ok].rank()):.2f}; "
          f"(hmm_p < 0.8) agrees on {100 * ((V.w_p[ok] < 0.8) == (V['p_' + k][ok] < 0.8)).mean():.0f}%; "
          f"share below 0.8: photo {100 * (V.w_p[ok] < 0.8).mean():.0f}%, replay {100 * (V['p_' + k][ok] < 0.8).mean():.0f}%")
print("   state counts photo:", V.w_state.value_counts().sort_index().to_dict(), "replay fwd:", V.st_fwd.value_counts().sort_index().to_dict(),
      "replay fut:", V.st_fut.value_counts().sort_index().to_dict())

# (b) out of sample
F = pd.read_parquet(os.path.join(HERE, "out_s08_hist.parquet"))
assert F.day.max() < "2026-10-19"
FUTEXP = json.load(open(os.path.join(H, "fut_expiry.json")))
st_, p_, dr_ = {}, {}, {}
for day, gd in F.groupby("day"):
    assert day < "2026-10-19" and day not in lab.SEALED
    d0 = pd.read_parquet(os.path.join(H, f"fut_{FUTEXP[day]}_x_0_{day}.parquet"), columns=["datetime", "close"])
    out = np.full(N, np.nan)
    ii = ((pd.to_datetime(d0.datetime) - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
    ok = (ii >= 0) & (ii < N)
    out[ii[ok]] = d0.close.to_numpy(float)[ok]
    s, p, dr = hmm_series(ffill(out))
    for idx, r in gd.iterrows():
        i = int(r.i_in) - 1
        st_[idx], p_[idx], dr_[idx] = s[i], p[i], dr[i] * (1 if r.side == "CE" else -1)
F["hmm_state"], F["hmm_p"], F["hmm_drift"] = pd.Series(st_), pd.Series(p_), pd.Series(dr_)
F[["day", "book", "i_in", "hmm_state", "hmm_p", "hmm_drift"]].to_parquet(os.path.join(HERE, "out_s12_hist_hmm.parquet"))
X = F[F.book == "c20_9x"].sort_values(["day", "i_in"]).reset_index(drop=True)
days = sorted(X.day.unique())
X["half"] = np.where(X.day < days[len(days) // 2], 1, 2)
print("\n(b) out of sample, c20_9x pullbacks:", len(X), "| replayed state counts:", X.hmm_state.value_counts().sort_index().to_dict(),
      "| share with hmm_p < 0.8: %.0f%%" % (100 * (X.hmm_p < 0.8).mean()))
for T in (0.6, 0.7, 0.76, 0.8, 0.85, 0.9):
    a = line(X, (X.hmm_p < T).to_numpy())
    print(f"   hmm_p < {T}: n {a['n']:3d} on {a['days']:3d}d  {a['Wn']}W/{a['L']}L  mean {a['mean']:+.2f} (kept {a['kept_mean']:+.2f})  sum {a['sum']:+.1f}  p {a['p_diff']:.3f}"
          f" | halves {a['h1_mean']:+.2f} vs {a['h1_kept']:+.2f}, {a['h2_mean']:+.2f} vs {a['h2_kept']:+.2f}")
for s in sorted(X.hmm_state.dropna().unique()):
    m = (X.hmm_state == s).to_numpy()
    a = line(X, m)
    print(f"   hmm_state == {int(s)}: n {a['n']:3d}  winners {a['win']:.2f}  mean {a['mean']:+.2f} (others {a['kept_mean']:+.2f})  p(worse) {a['p_diff']:.3f}"
          f" | halves {a['h1_mean']:+.2f}, {a['h2_mean']:+.2f}")
y = book(df, "c20_9y")
yn = y[~y.expiry_day.astype(bool)]
print("\n   discovery, c20_9y normal-day pullbacks by hmm_state:")
print(yn.groupby("w_hmm_state").ret_pct.agg(["size", lambda v: int((v > 0).sum()), "sum", "mean"]).round(1).to_string())
print("   discovery, hmm_p < 0.8:", stats(yn[yn.w_hmm_p < 0.8]), "| hmm_p >= 0.8:", stats(yn[yn.w_hmm_p >= 0.8]))
