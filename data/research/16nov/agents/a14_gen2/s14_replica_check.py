"""s14: is the replica's LOGIC right? The same core (s09.core) is run on the engine's own recorded seconds for the 12
DISCOVERY sessions that fastlab holds (the cached 1-second grid: the future's quote mid and Nifty spot), and set beside
the engine's n02_ctl_mr trades of the same days in futures points. If the two agree here, the only difference in the
two-year test (s09/s10) is the price series (broker prints against engine quotes).
Reads data/research/fastlab/<day>.npz read-only (np.load), discovery days only; a sealed day raises."""
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import numpy as np
import pandas as pd
import s09_hist_fade as S

pd.set_option("display.width", 220)
CACHE = r"D:\ApexOptions\data\research\fastlab"
DISC = ["2026-10-19", "2026-10-21", "2026-10-26", "2026-10-27", "2026-10-29", "2026-11-03", "2026-11-04", "2026-11-06", "2026-11-09",
        "2026-11-11", "2026-11-12", "2026-11-13"]
d = pd.read_pickle(os.path.join(S.OUT, "o_cells.pkl"))
e = d[d.book == "n02_ctl_mr"].copy()
e["fpts"] = (e.fut_out - e.fut_in) * np.where(e.rr == "CE", 1.0, -1.0)
e["i_in"] = (e.sod_in - (9 * 3600 + 15 * 60)).round().astype(int)
e["rm"] = e.c_rm_on.fillna(False).astype(bool)
rows, allr = [], []
n = S.T_FLAT - S.T0 + 1
for day in DISC:
    assert day not in S.SEALED
    with np.load(os.path.join(CACHE, day + ".npz"), allow_pickle=False) as z:
        fmid = z["fmid"].astype(float)[:n]
        spot = z["sis"].astype(float)[:n, 2]
    P = fmid.tolist()
    A, last, lt = [0] * n, np.nan, -10 ** 9
    for i in range(n):
        v = P[i]
        if v == v:
            last, lt = v, i
        P[i] = last; A[i] = i - lt
    RP = pd.Series(spot).ffill(limit=30).tolist()
    r = pd.DataFrame(S.core(day, P, A, 5, RP))
    r["day"] = day
    allr.append(r)
    g = e[e.day == day]
    near = sum(1 for i in r.i_in if (abs(g.i_in - i) <= 3).any()) if len(r) and len(g) else 0
    rows.append({"day": day, "eng_n": len(g), "eng_pts": g.fpts.sum(), "eng_on_n": int(g.rm.sum()), "eng_on_pts": g[g.rm].fpts.sum(),
                 "rep_n": len(r), "rep_pts": r.pts.sum() if len(r) else 0.0, "rep_on_n": int(r.rm.sum()) if len(r) else 0,
                 "rep_on_pts": r[r.rm].pts.sum() if len(r) else 0.0, "within_3s": near})
t = pd.DataFrame(rows)
print(t.round(1).to_string(index=False))
r = pd.concat(allr, ignore_index=True)
g = e[e.day.isin(DISC)]
print(f"\n12 sessions. ENGINE book: {len(g)} trades, {g.fpts.mean():+.3f} pts a trade; range mode on {int(g.rm.sum())} trades {g[g.rm].fpts.mean():+.3f}; "
      f"off {int((~g.rm).sum())} trades {g[~g.rm].fpts.mean():+.3f}")
print(f"             REPLICA on the engine's seconds: {len(r)} trades, {r.pts.mean():+.3f} pts a trade; range mode on {int(r.rm.sum())} trades "
      f"{r[r.rm].pts.mean():+.3f}; off {int((~r.rm).sum())} trades {r[~r.rm].pts.mean():+.3f}")
print(f"             day sums: correlation engine vs replica {np.corrcoef(t.eng_pts, t.rep_pts)[0, 1]:+.2f} (all), "
      f"{np.corrcoef(t.eng_on_pts, t.rep_on_pts)[0, 1]:+.2f} (range mode on); replica entries within 3 s of an engine entry: "
      f"{int(t.within_3s.sum())} of {len(r)}")
r.to_parquet(os.path.join(S.OUT, "o_replica_discovery.parquet"), index=False)
