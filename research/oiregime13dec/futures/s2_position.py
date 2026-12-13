"""13 Dec, futures desk, step 2: futures positioning in rupees. Writes state_pos.parquet, out_pos_days.csv; prints.

P = futures last traded price (fut_ltp; the quoted bid/ask in the packets is stale by several points, see findings),
OI = futures open interest (one update a minute). For a window of w minutes ending at minute m:
    dP_w = P[m] - P[m-w]          dOI_w = OI[m] - OI[m-w]          notional_w = dOI_w x P[m]   (rupees)
    class: LB long build (dP>0, dOI>0)  SC short covering (dP>0, dOI<0)
           SB short build (dP<0, dOI>0) LU long unwinding (dP<0, dOI<0)
    nf_w = sum(fut_buy - fut_sell) over the window (units), the packet-signed net initiative.
The day's books (non-overlapping 5-minute blocks, minute 5..375): cumLB, cumSC, cumSB, cumLU = running sums of |dOI_5|
in each class; long_net = cumLB - cumLU, short_net = cumSB - cumSC (units); x P for rupees.
Carried across days: recon = OI at the first packet of the next session - OI at today's last packet (same contract).
    py -3.13 research/oiregime13dec/futures/s2_position.py
"""
import os
import numpy as np
import pandas as pd
import lib

m = lib.load()
m["P"] = m.fut_ltp
g = m.groupby("day")
for w in (1, 5, 15, 30):
    m[f"dP_{w}"] = m.P - g.P.shift(w)
    m[f"dOI_{w}"] = m.fut_oi - g.fut_oi.shift(w)
    nf = (m.fut_buy - m.fut_sell).where(~m.after_gap, 0.0)
    m[f"nf_{w}"] = nf.groupby(m.day).transform(lambda x: x.rolling(w, min_periods=w).sum())
    gap = m.after_gap.astype(float).groupby(m.day).transform(lambda x: x.rolling(w, min_periods=1).max())
    m[f"gap_{w}"] = gap > 0


def cls(dp, doi):
    return np.select([(dp > 0) & (doi > 0), (dp > 0) & (doi < 0), (dp < 0) & (doi > 0), (dp < 0) & (doi < 0)],
                     ["LB", "SC", "SB", "LU"], "--")


for w in (1, 5, 15, 30):
    m[f"cls_{w}"] = cls(m[f"dP_{w}"], m[f"dOI_{w}"])

# the day's books on 5-minute blocks
blk = m[(m.minute % 5 == 0) & (m.minute >= 5)].copy()
for c in ("LB", "SC", "SB", "LU"):
    blk["u_" + c] = np.where((blk.cls_5 == c) & ~blk.gap_5, blk.dOI_5.abs(), 0.0)
    blk["cum" + c] = blk.groupby("day")["u_" + c].cumsum()
m = m.merge(blk[["day", "minute", "cumLB", "cumSC", "cumSB", "cumLU"]], on=["day", "minute"], how="left")
for c in ("cumLB", "cumSC", "cumSB", "cumLU"):
    m[c] = m.groupby("day")[c].ffill().fillna(0.0)
m["long_net"] = m.cumLB - m.cumLU
m["short_net"] = m.cumSB - m.cumSC
m["pos_net"] = m.long_net - m.short_net          # units; + = the day's OI change sits on the long-initiated side

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)
print("== does the packet-signed flow agree with the direction of price in each class? (windows without a feed gap) ==")
for w in (1, 5, 15, 30):
    x = m[(m.minute % w == 0) & (m.minute >= w) & ~m[f"gap_{w}"] & (m[f"cls_{w}"] != "--")]
    ag = np.sign(x[f"nf_{w}"]) == np.sign(x[f"dP_{w}"])
    t = x.assign(ag=ag).groupby(f"cls_{w}").agg(n=("ag", "size"), agree=("ag", "mean"), med_dOI=(f"dOI_{w}", "median"),
                                                 med_absdP=(f"dP_{w}", lambda s: s.abs().median()),
                                                 nf_per_dOI=(f"nf_{w}", "median"))
    pd_ = x.assign(ag=ag).groupby("day").ag.mean()
    print(f"window {w} min: blocks {len(x)}, agree {ag.mean():.3f}, per-day min {pd_.min():.2f} median {pd_.median():.2f}")
    print(t.round(3).to_string())
    c = x.groupby("day").apply(lambda q: np.corrcoef(q[f"nf_{w}"], q[f"dP_{w}"])[0, 1], include_groups=False)
    c2 = x.groupby("day").apply(lambda q: np.corrcoef(q[f"nf_{w}"], q[f"dOI_{w}"])[0, 1], include_groups=False)
    c3 = x.groupby("day").apply(lambda q: np.corrcoef(q[f"nf_{w}"].abs(), q[f"dOI_{w}"].abs())[0, 1], include_groups=False)
    c4 = x.groupby("day").apply(lambda q: np.corrcoef(q[f"dP_{w}"], q[f"dOI_{w}"])[0, 1], include_groups=False)
    print(f"   per-day corr(nf,dP) median {c.median():.2f}; corr(nf,dOI) {c2.median():+.2f}; corr(|nf|,|dOI|) {c3.median():+.2f}; corr(dP,dOI) {c4.median():+.2f} (days +: {(c4 > 0).sum()}/{len(c4)})")

# day table
rows = []
days = sorted(m.day.unique())
for i, d in enumerate(days):
    q = m[m.day == d]
    b = blk[blk.day == d]
    last = q.iloc[-1]
    P = q.P.iloc[-1]
    oi_open, oi_close = q.fut_oi.dropna().iloc[0], q.fut_oi.dropna().iloc[-1]
    nxt = m[m.day == days[i + 1]] if i + 1 < len(days) else None
    same = nxt is not None and nxt.fexp.iloc[0] == q.fexp.iloc[0]
    recon = nxt.fut_oi.dropna().iloc[0] - oi_close if same else np.nan
    rows.append(dict(day=d, disc=bool(q.disc.iloc[0]), expiry_day=bool(q.expiry_day.iloc[0]), roll_week=bool(q.roll_week.iloc[0]),
                     P_open=q.P.dropna().iloc[0], P_close=P, dP_day=P - q.P.dropna().iloc[0],
                     dF_day=q.F.iloc[-2] - q.F.iloc[1],
                     oi_open=oi_open, oi_close=oi_close, dOI_day=oi_close - oi_open, dOI_cr=(oi_close - oi_open) * P / 1e7,
                     LB=last.cumLB, SC=last.cumSC, SB=last.cumSB, LU=last.cumLU, long_net=last.long_net, short_net=last.short_net,
                     pos_net=last.pos_net, pos_net_cr=last.pos_net * P / 1e7,
                     gross_cr=(last.cumLB + last.cumSC + last.cumSB + last.cumLU) * P / 1e7,
                     nf_day=(q.fut_buy - q.fut_sell)[~q.after_gap].sum(), vol=q.fut_vol[~q.after_gap].sum(),
                     recon=recon, carried=(oi_close - oi_open) + recon if same else np.nan,
                     next_dF=(nxt.spot.iloc[360] - nxt.spot.iloc[5]) if nxt is not None else np.nan,          # cash index 09:20 -> 15:15
                     next_gap=(nxt.spot.iloc[5] - q.spot.iloc[360]) if nxt is not None else np.nan))
D = pd.DataFrame(rows)
D["dom"] = D[["LB", "SC", "SB", "LU"]].idxmax(axis=1)
print("\n== per day: units of futures OI moved in each class (5-minute blocks), rupees in crore ==")
print(D[["day", "expiry_day", "roll_week", "dP_day", "dOI_day", "dOI_cr", "LB", "SC", "SB", "LU", "dom", "pos_net", "pos_net_cr", "gross_cr", "nf_day", "recon", "carried", "next_gap", "next_dF"]].round(0).to_string())
D.to_csv(os.path.join(lib.HERE, "out_pos_days.csv"), index=False)

print("\n== what the end-of-day reconciliation takes away ==")
x = D.dropna(subset=["recon"])
nr = x[~x.roll_week]
print(f"same-contract day pairs {len(x)}, negative {int((x.recon < 0).sum())}; non-roll pairs {len(nr)}: median recon {nr.recon.median():,.0f} units "
      f"({nr.recon.median() / lib.LOT:,.0f} lots), median intraday dOI {nr.dOI_day.median():,.0f}, median carried {nr.carried.median():,.0f}")
for c in ("dOI_day", "vol", "LB", "SB", "SC", "LU", "gross_cr"):
    print(f"   corr(recon, {c}) non-roll: {np.corrcoef(nr.recon, nr[c])[0, 1]:+.2f}")
print(f"   share of days where sign(intraday dOI) == sign(carried): {(np.sign(nr.dOI_day) == np.sign(nr.carried)).mean():.2f} (n={len(nr)})")

print("\n== does the day's futures positioning say anything about the next session? (all days with a next day) ==")
x = D.dropna(subset=["next_dF"])
for lab, sel in (("discovery", x.disc), ("held-back", ~x.disc)):
    q = x[sel]
    for c in ("pos_net", "dOI_day", "nf_day", "carried", "dP_day"):
        qq = q.dropna(subset=[c])
        s = np.sign(qq[c]) * qq.next_dF
        s2 = np.sign(qq[c]) * (qq.next_dF + qq.next_gap)
        p, k, n = lib.sign_test(s)
        p2, k2, n2 = lib.sign_test(s2)
        print(f"   {lab:9s} sign({c:8s}) x next open-to-close: mean {s.mean():+7.1f} pts, right {k}/{n} p={p:.2f} | x next close-to-close: mean {s2.mean():+7.1f}, right {k2}/{n2} p={p2:.2f}")

keep = ["day", "minute", "P", "fut_oi"] + [f"{a}_{w}" for w in (1, 5, 15, 30) for a in ("dP", "dOI", "nf", "gap", "cls")] + \
       ["cumLB", "cumSC", "cumSB", "cumLU", "long_net", "short_net", "pos_net"]
m[keep].to_parquet(os.path.join(lib.HERE, "state_pos.parquet"))
