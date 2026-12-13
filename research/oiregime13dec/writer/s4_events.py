"""13 Dec, writer angle, section 4a: every APPROACH of the forward to a strike, with what the open interest at that
strike did round the touch.  Reads out/panel_<day>.npz and state.parquet.  No outcome is used to define an event.

    py -3.13 research/oiregime13dec/writer/s4_events.py        -> events.parquet (all 37 days; analysis is s4_walls.py)

Event (frozen before any outcome was looked at):
  side c: the forward comes UP to strike K (calls stand above);  side p: the forward comes DOWN to K.   s = +1 / -1.
  X(m)   = clip(0.10 * sig_rem(m), 10, 30) points            (sig_rem = iv_atm * F * sqrt(T), the expected remaining move)
  touch  = first minute m with  s*(K - F(m)) <= X(m)  after the forward had stood at least 2X short of K
           (armed again only after it stands 2X short again);  a jump that lands more than X BEYOND K is not a touch.
  decide = m + 5 minutes. Everything used to classify is known then.
  dOI    = OI(K, own side) at decide  minus  at m - 10       (15 minutes round the touch), also as a share of OI(m-10)
  rupees = sum over those 15 minutes of (minute's dOI x that minute's premium)      [rupees of premium written (+) / bought back (-)]
  rank   = rank of OI(K, own side) at m-1 among that side's strikes beyond the forward (1 = the wall)
Outcomes from the decision minute (sgn = toward and through the strike):
  smove_h = s * (F[decide+h] - F[decide]);  first of BREAK (s*(F-K) >= +X) or REJECT (s*(F-K) <= -3X) within 60 minutes, else STALL.
"""
import numpy as np, pandas as pd
from common import *
from wbook import load, days

st = state()
rows = []
for day in days():
    p = load(day)
    g = st[st.day == day].sort_values("minute")
    F, sig, gap = g.F.values, g.sig_rem.values, g.after_gap.values
    K = p["K"].astype(float); oi, px = p["oi"], np.nan_to_num(p["px"]); src = p["oi_src"]
    M = len(F)
    X = np.clip(0.10 * sig, 10, 30)
    for si, s in ((0, +1), (1, -1)):
        for j, k in enumerate(K):
            armed = False
            for m in range(1, M - 6):
                if not (np.isfinite(F[m]) and np.isfinite(X[m])):
                    continue
                d = s * (k - F[m])                                    # points still to go (negative = through)
                if d >= 2 * X[m]:
                    armed = True
                    continue
                if armed and d <= X[m]:
                    armed = False
                    if d < -X[m] or m < 11:
                        continue
                    td = m + 5
                    if gap[m - 10:td + 1].any() or not np.isfinite(oi[m - 10, j, si]) or not np.isfinite(oi[td, j, si]):
                        continue
                    o0, o1 = oi[m - 10, j, si], oi[td, j, si]
                    doi = np.diff(oi[m - 10:td + 1, j, si]); doi = np.where(np.isfinite(doi), doi, 0)
                    rup = float((doi * px[m - 9:td + 1, j, si]).sum())
                    beyond = (s * (K - F[m - 1]) > 0)
                    oo = np.where(beyond, np.nan_to_num(oi[m - 1, :, si]), -1)
                    rank = int((oo > oo[j]).sum()) + 1
                    osd = 1 - si
                    od0, od1 = oi[m - 10, j, osd], oi[td, j, osd]
                    r = dict(day=day, side="c" if si == 0 else "p", s=s, K=k, m_touch=m, m_dec=td, X=X[m], F_touch=F[m], F_dec=F[td],
                             sig=sig[m], expiry_day=bool(p["expiry_day"]), oi0=o0, oi1=o1, doi=o1 - o0, doi_rel=(o1 - o0) / o0 if o0 > 0 else np.nan,
                             rupees=rup, px_dec=px[td, j, si], rank=rank, oi_share=o0 / max(np.nan_to_num(oi[m - 1, :, si]).sum(), 1),
                             other_doi_rel=(od1 - od0) / od0 if od0 and od0 > 0 else np.nan, src=int(src[td, j, si]),
                             r100=k % 100 == 0, r500=k % 500 == 0, pre15=s * (F[m] - F[m - 15]) if m >= 15 else np.nan)
                    for h in (5, 15, 30, 60):
                        r[f"smove_{h}"] = s * (F[td + h] - F[td]) if td + h < M else np.nan
                    res, tt = "stall", np.nan
                    for u in range(td, min(td + 61, M)):
                        e = s * (F[u] - k)
                        if e >= X[m]:
                            res, tt = "break", u - td; break
                        if e <= -3 * X[m]:
                            res, tt = "reject", u - td; break
                    r["result"], r["t_res"], r["full60"] = res, tt, td + 60 < M
                    w = F[td:min(td + 31, M)]
                    r["range_30"] = w.max() - w.min() if len(w) == 31 else np.nan
                    rows.append(r)
ev = pd.DataFrame(rows)
ev["disc"] = ev.day <= DISC_END
ev.to_parquet(os.path.join(HERE, "events.parquet"))
print(len(ev), "events on", ev.day.nunique(), "days;  discovery", int(ev.disc.sum()))
d = ev[ev.disc]
print("discovery, by rank bucket and roundness (counts only, no outcomes):")
d = d.assign(rb=pd.cut(d["rank"], [0, 1, 3, 5, 99], labels=["1", "2-3", "4-5", "6+"]))
print(d.groupby(["rb", "r100", "r500"], observed=True).size().unstack([1, 2]).fillna(0).astype(int))
print(d.doi_rel.describe(percentiles=[.1, .25, .5, .75, .9]).round(3).to_string())
print("src:", d.src.value_counts().to_dict())
