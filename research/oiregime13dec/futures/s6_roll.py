"""13 Dec, futures desk, step 6: roll. (a) the monthly future's OI leaving in its last sessions; (b) open interest and
worth moving into the NEXT weekly expiry on the last two days of each week (13 strikes on tape only), and the index
over the next sessions. Writes out_roll_weeks.csv; prints. All weeks are shown: there are too few to hold any back.

For a weekly expiry E with D = the session before it (both taped), on the strikes of the next expiry present on both days:
  dOI_c, dOI_p   = next-expiry OI at 15:25 of E minus at 09:20 of D, calls / puts (units)
  money_c, money_p = sum over minutes and strikes of (minute's OI change x mid of that minute), rupees: premium attached
  tilt_oi    = (dOI_p - dOI_c) / (|dOI_p| + |dOI_c|)          + = put-heavy build
  tilt_money = (money_p - money_c) / (|money_p| + |money_c|)
  pcr_close  = next-expiry put OI / call OI at 15:25 of E (same strikes); worth_pcr = put worth / call worth
Outcome: cash index at 15:15 of the next session(s) minus at 15:15 of E.
    py -3.13 research/oiregime13dec/futures/s6_roll.py
"""
import os
import numpy as np
import pandas as pd
import lib

m = lib.load()
days = sorted(m.day.unique())
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)

print("== (a) the monthly future in its last sessions: OI at the open as a share of its level 6 sessions before expiry ==")
cad = pd.read_csv(os.path.join(lib.HERE, "out_cadence.csv"))
for fe in ("2026-10-27", "2026-11-23"):
    q = cad[cad.fexp == fe].tail(6)
    base = q.oi_open.iloc[0]
    print(f"   contract {fe}: " + "; ".join(f"{r.day[5:]} open {r.oi_open / 1e6:.2f} M ({100 * r.oi_open / base:.0f} %) day {r.oi_day_chg / 1e3:+,.0f} k, recon {r.overnight_step / 1e3:+,.0f} k" for r in q.itertuples()))
print("   the contract that takes the OI is not on tape (one futures contract a day), so where the OI went is not observable.")

spot_c = m[m.minute == 360].set_index("day").spot
exps = sorted(m[m.expiry_day].day.unique())
rows = []
for E in exps:
    i = days.index(E)
    if i == 0:
        continue
    D = days[i - 1]
    pD = np.load(os.path.join(lib.OUT, f"panel_{D}.npz"), allow_pickle=True)
    pE = np.load(os.path.join(lib.OUT, f"panel_{E}.npz"), allow_pickle=True)
    if str(pD["expiry2"]) != str(pE["expiry2"]) or str(pD["expiry"]) != E:
        print("   skipped", E, "next expiry differs between the two days:", str(pD["expiry2"]), str(pE["expiry2"]))
        continue
    K = np.intersect1d(pD["K2"], pE["K2"])
    jD = np.array([np.where(pD["K2"] == k)[0][0] for k in K])
    jE = np.array([np.where(pE["K2"] == k)[0][0] for k in K])
    oD, oE = pD["oi2"][:, jD], pE["oi2"][:, jE]
    xD, xE = pD["px2"][:, jD], pE["px2"][:, jE]
    d_oi = np.nan_to_num(oE[370]) - np.nan_to_num(oD[5])
    mon = np.zeros(2)
    for o, x in ((oD, xD), (oE, xE)):
        do = np.diff(o[5:371], axis=0)
        mon += np.nansum(do * x[6:371], axis=(0, 1))
    mon += np.nansum((oE[5] - oD[370]) * xE[5], axis=0)                     # the overnight step, at the first price of E
    dc, dp = d_oi[:, 0].sum(), d_oi[:, 1].sum()
    oc, op = np.nansum(oE[370, :, 0]), np.nansum(oE[370, :, 1])
    wc, wp = np.nansum(oE[370, :, 0] * xE[370, :, 0]), np.nansum(oE[370, :, 1] * xE[370, :, 1])
    FE = float(pE["agg_F"][370])
    nxt = [days[i + k] if i + k < len(days) else None for k in (1, 2, 3)]
    rows.append(dict(expiry=E, next_expiry=str(pE["expiry2"]), strikes=len(K), F_close=FE, K_lo=int(K[0]), K_hi=int(K[-1]),
                     dOI_c=dc, dOI_p=dp, money_c_cr=mon[0] / 1e7, money_p_cr=mon[1] / 1e7,
                     tilt_oi=(dp - dc) / (abs(dp) + abs(dc)), tilt_money=(mon[1] - mon[0]) / (abs(mon[1]) + abs(mon[0])),
                     pcr_close=op / oc, worth_pcr=wp / wc,
                     week_move=float(spot_c.get(E, np.nan) - spot_c.get(D, np.nan)),
                     next1=float(spot_c[nxt[0]] - spot_c[E]) if nxt[0] else np.nan,
                     next2=float(spot_c[nxt[1]] - spot_c[E]) if nxt[1] else np.nan,
                     next3=float(spot_c[nxt[2]] - spot_c[E]) if nxt[2] else np.nan))
W = pd.DataFrame(rows)
W.to_csv(os.path.join(lib.HERE, "out_roll_weeks.csv"), index=False)
print(f"\n== (b) into the next weekly expiry over the last two sessions: {len(W)} weeks ==")
print(W.round(2).to_string())
print("\n   does the tilt say anything about the next sessions? (sign agreement, all weeks; + tilt = put-heavy)")
for c in ("tilt_oi", "tilt_money", "pcr_close", "worth_pcr"):
    x = W[c] - (1.0 if "pcr" in c else 0.0)
    for o in ("next1", "next2", "next3"):
        ok = W[o].notna()
        agree = int((np.sign(x[ok]) == np.sign(W[o][ok])).sum())
        from scipy.stats import spearmanr
        rho = spearmanr(W[c][ok], W[o][ok])
        print(f"      {c:10s} against {o}: put-heavy followed by up / call-heavy by down in {agree}/{int(ok.sum())} weeks; rank correlation {rho.statistic:+.2f} (p={rho.pvalue:.2f}); put-heavy weeks {(x[ok] > 0).sum()}")
