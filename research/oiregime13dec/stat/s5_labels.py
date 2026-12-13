"""Step 6: the causal labels handed over (labels.parquet), the onset list (onsets.csv) and the appendix tables.

    py -3.13 research/oiregime13dec/stat/s5_labels.py

labels.parquet, one row a day-minute, everything known at that minute:
  sigma, z            causal one-minute volatility (points) and the standardised change
  cus_up, cus_dn      Page CUSUM statistics;  regime_dir = +1 / -1 / 0 (frozen k, h, h_exit);  dir_onset = +1 / -1 at an entry
  p_active, regime_vol   filtered probability of the active state of a 2-state HMM on z (fitted on discovery days); 1 = active
  vol_onset           1 at a quiet -> active change
  z_<30 OI variables> standardised on EARLIER days only (NaN on the first 3 days)
  oi_state, joint_state   filtered state of the 4-state HMMs of s3c (5-minute grid, carried forward to the minute)
"""
import warnings; warnings.filterwarnings("ignore")
from lib import *
from features import table
from s2_oistate import VARS
from hmm import GHMM

T = table()
dd = sorted(T.day[T.disc].unique())
sq = lambda days: [np.clip(np.nan_to_num(T.loc[T.day == d, "z"].values[1:]), -6, 6)[:, None] for d in days]
h = GHMM(2, sticky=5.0, seed=1).fit(sq(dd))
act = int(np.argmax(h.var[:, 0]))
print("2-state HMM on z: sd", np.sqrt(h.var[:, 0]).round(3), "dwell (min)", (1 / (1 - np.diag(h.A))).round(1), "active =", act)
pa = pd.Series(np.nan, index=T.index)
for d in sorted(T.day.unique()):
    ix = T.index[T.day == d]; pa[ix[1:]] = h.filt(sq([d])[0])[:, act]
T["p_active"] = pa.fillna(0.5)
# hysteresis: active when p > 0.7, quiet again when p < 0.3 (fixed in advance, not tuned)
vol = np.zeros(len(T), int)
for d, g in T.groupby("day"):
    s = 0; out = []
    for p in g.p_active.values:
        if s == 0 and p > 0.7: s = 1
        elif s == 1 and p < 0.3: s = 0
        out.append(s)
    vol[g.index.values] = out
T["regime_vol"] = vol
prev = T.groupby("day").cus_state.shift(1).fillna(0)
T["regime_dir"] = T.cus_state
T["dir_onset"] = np.where((T.cus_state != 0) & (prev != T.cus_state), T.cus_state, 0)
T["vol_onset"] = ((T.regime_vol == 1) & (T.groupby("day").regime_vol.shift(1).fillna(0) == 0)).astype(int)
J = pd.read_parquet(os.path.join(HERE, "joint_states.parquet"))[["day", "minute", "oi_state", "joint_state"]]
T = T.merge(J, on=["day", "minute"], how="left")
T[["oi_state", "joint_state"]] = T.groupby("day")[["oi_state", "joint_state"]].ffill()
cols = ["day", "minute", "F", "sigma", "z", "cus_up", "cus_dn", "regime_dir", "dir_onset", "p_active", "regime_vol", "vol_onset"] + ["z_" + v for v in VARS] + ["oi_state", "joint_state"]
T[cols].to_parquet(os.path.join(HERE, "labels.parquet"), index=False)
print("labels.parquet", T[cols].shape, "days", T.day.nunique())
# vol label quality: next-30 range inside active v quiet, per day
for nm, sel in (("discovery", T.disc), ("held-back", ~T.disc)):
    X = T[sel & T.range_30.notna() & (T.minute >= 10)]
    per = X.groupby("day").apply(lambda g: g.loc[g.regime_vol == 1, "range_30"].mean() - g.loc[g.regime_vol == 0, "range_30"].mean())
    per2 = X.groupby("day").apply(lambda g: g.loc[g.regime_vol == 1, "lrange_30_s"].mean() - g.loc[g.regime_vol == 0, "lrange_30_s"].mean())
    print(f"{nm}: share of minutes active {X.regime_vol.mean():.2f}; vol onsets a day {T[sel].groupby('day').vol_onset.sum().mean():.1f}; next-30 range, active minus quiet, points: {cluster_t(per.values)}; in units of the causal volatility level (log): {cluster_t(per2.values)}")
# onsets list with what the money was doing and what the index then did
rows = []
for d, g in T.groupby("day"):
    F = g.F.values; st = g.regime_dir.values; n = len(g)
    for i in np.where(g.dir_onset.values != 0)[0]:
        s = st[i]; j = i
        while j + 1 < n and st[j + 1] == s: j += 1
        r = g.iloc[i]
        rows.append(dict(day=d, time=hhmm(r.minute), minute=int(r.minute), regime="up" if s > 0 else "down", disc=bool(r.disc), expiry=bool(r.expiry_day),
                         held_min=int(j - i), pts_to_exit=s * (F[min(j + 1, n - 1)] - F[i]), pts_next30=s * r.move_30 if np.isfinite(r.move_30) else np.nan,
                         truth_at_onset={1: "up", -1: "down", 0: "range"}[int(r.truth)], vol_state=int(r.regime_vol),
                         mp_gap=r.mp_gap, pcr_oi=r.pcr_oi, d_oi_c_15=r.d_oi_c_15, d_oi_p_15=r.d_oi_p_15, d_mi_15=r.d_mi_15, wpnl_imb=r.wpnl_imb, cwall_d=r.cwall_d, pwall_d=r.pwall_d,
                         oi_state=r.oi_state, joint_state=r.joint_state))
O = pd.DataFrame(rows); O.to_csv(os.path.join(HERE, "onsets.csv"), index=False)
print("\ndirection onsets:", len(O), " per day", round(len(O) / 37, 2))
for nm, sel in (("discovery", O.disc), ("held-back", ~O.disc)):
    X = O[sel]
    print(f"{nm}: {len(X)} onsets; onset inside a same-way retrospective trend {(X.regime == X.truth_at_onset).mean():.2f}; signed points to the label's exit: per-day mean {cluster_t(X.groupby('day').pts_to_exit.mean().values)}; "
          f"signed next-30: {cluster_t(X.groupby('day').pts_next30.mean().values)}; share of onsets with next-30 > 0: {(X.pts_next30 > 0).mean():.2f}")
# appendix tables (markdown)
seg = pd.read_csv(os.path.join(HERE, "price_segments.csv"))
with open(os.path.join(HERE, "appendix_segments.md"), "w") as f:
    f.write("| day | expiry | kind | start | end | minutes | points | efficiency |\n|---|---|---|---|---|---|---|---|\n")
    for r in seg.itertuples():
        f.write(f"| {r.day} | {'E' if r.exp else ''} | {r.kind} | {r.start_t} | {r.end_t} | {r.minutes} | {r.points:+.0f} | {r.eff:.2f} |\n")
with open(os.path.join(HERE, "appendix_onsets.md"), "w") as f:
    f.write("| day | causal direction onsets: time, side (signed points over the next 30 minutes) | active-volatility onsets |\n|---|---|---|\n")
    for d, g in T.groupby("day"):
        o = O[O.day == d]
        a = "; ".join(f"{r.time} {r.regime} ({r.pts_next30:+.0f})" if np.isfinite(r.pts_next30) else f"{r.time} {r.regime} (-)" for r in o.itertuples())
        v = ", ".join(hhmm(mm) for mm in g.minute[g.vol_onset == 1])
        f.write(f"| {d}{' E' if g.expiry_day.iloc[0] else ''}{'' if g.disc.iloc[0] else ' (held-back)'} | {a} | {v} |\n")
print("appendix written")
