"""13 Dec, dealer angle, phase 2, step 1: join every trade to the frozen state at its entry minute and set the rule
flags. THIS SCRIPT NEVER READS ret_pct OR lost FOR A DECISION: they are only copied through.

    py -3.13 research/oiregime13dec/dealer/p2_join.py   -> trades_joined.parquet

State row = labels.parquet at minute floor(trig_sec / 60) of the trade's day (as of that second or earlier).
dir = +1 for CE (bets up), -1 for PE (bets down). labels.parquet is not changed.

Extra causal state built here:
  gex_rel  = gex_tot at the minute / median of gex_tot at the same minute over EARLIER days with the same sessions
             left (NaN when no earlier such day: the first cycle)
  d30_zflip = z_flip[m] - z_flip[m-30] (NaN before minute 35)
  ahead_A  = A(F + 50 dir) / A(F), the total-gamma profile 50 points ahead of the trade (prof.npz)
  kdist    = (kstar - F) * dir: points to the biggest OI x gamma strike, positive = ahead of the trade

PRE-REGISTERED RULES (written before any outcome was looked at). True = the rule would REFUSE the trade.
 B. from the phase-1 report and the coordinator's list
  B1_call_side   regime == CALL_SIDE. Lead: CALL_SIDE minutes had the lowest realized/implied in both samples; an
                 option buyer needs movement, so buys entered there should be worse.
  B2_pin         regime == PIN. (Phase 1 found PIN minutes NOT calm, so no direction is expected; registered as asked.)
  B3_gex_high    gex_rel > 1. Textbook: much gamma damps. Phase 1 gave no repeatable sign, so this is a two-sided look
                 with "refuse the high-gamma entries" as the stated rule.
  B4_flip_against dir * z_flip < 0: a call bought below the flip, or a put bought above it. Under B' the put side
                 trends and the call side damps, so "with" = away from the flip on the trade's side.
 C. search rules (7, each with its reason; thresholds use entry STATE of discovery trades only, never outcomes)
  C1_callside_CE CALL_SIDE and CE: buying calls where call gamma already dominates (the rally has been sold into).
  C2_callside_PE CALL_SIDE and PE: buying puts in the calm zone.
  C3_strike_ahead 0 < kdist <= 25 and wstar_share >= 0.1889 (phase-1 TH_PIN): a big gamma strike right ahead, any
                 book, any day (a gamma version of the Leader's own OI rule).
  C4_chasing     dir * d30_zflip > Q, Q = 67th percentile of |d30_zflip| over discovery entries: the money picture
                 has already swung the trade's way over 30 minutes; the other desks found OI follows the index by
                 1-30 minutes, so this is a late entry.
  C5_clock       expiry day and clock >= 0.10: decay moves the book more than usual; the buyer pays it.
  C6_sold_gamma  c2_share above the discovery-entry median for its kind of day (expiry / normal): aggressors have
                 net sold more gamma than usual today (volatility being sold).
  C7_gamma_ahead ahead_A > 1: total gamma rises in the trade's direction (moving toward the summit).
"""
import json
import numpy as np
import pandas as pd
import lib as L

if __name__ == "__main__":
    t = pd.read_parquet(L.OUT + "/trades.parquet")
    lab = pd.read_parquet(L.HERE + "/labels.parquet")
    th = json.load(open(L.HERE + "/thresholds.json"))
    prof = np.load(L.HERE + "/prof.npz")
    grid = prof["grid"]
    # gex_rel from earlier days only
    piv = lab.pivot(index="minute", columns="day", values="gex_tot_lots_pt")
    sl = lab.drop_duplicates("day").set_index("day").sess_left
    days = list(piv.columns)
    rel = {}
    for i, d in enumerate(days):
        prev = [o for o in days[:i] if sl[o] == sl[d]]
        rel[d] = piv[d] / piv[prev].median(axis=1) if prev else piv[d] * np.nan
    lab["gex_rel"] = [rel[d].get(m, np.nan) for d, m in zip(lab.day, lab.minute)]
    lab["d30_zflip"] = lab.z_flip - lab.groupby("day").z_flip.shift(30)
    lab.loc[lab.minute < 35, "d30_zflip"] = np.nan
    lab["d30_cp"] = lab.cp_share - lab.groupby("day").cp_share.shift(30)
    lab["d30_F"] = lab.F - lab.groupby("day").F.shift(30)
    lab["regime_30ago"] = lab.groupby("day").regime.shift(30)
    t["minute"] = np.floor(t.trig_sec / 60).astype(int)
    t["dir"] = np.where(t.side == "CE", 1, -1)
    j = t.merge(lab.drop(columns=["expiry_day"]), on=["day", "minute"], how="left", validate="m:1")
    assert len(j) == len(t) and j.regime.notna().all()
    i0 = len(grid) // 2
    aa = []
    for d, m, dr in zip(j.day, j.minute, j.dir):
        A = prof[d][m, 0]
        aa.append(A[i0 + 5 * dr] / A[i0] if np.isfinite(A[i0]) and A[i0] > 0 else np.nan)
    j["ahead_A"] = aa
    j["kdist"] = (j.kstar - j.F) * j.dir
    j["disc"] = j.day <= L.DISCOVERY_LAST
    j["flip_rel"] = np.where(j.dir * j.z_flip > 0, "with", "against")
    Q = float(j[j.disc].d30_zflip.abs().quantile(0.67))
    med = j[j.disc].groupby("expiry_day").c2_share.median()
    json.dump(dict(C4_Q=Q, C6_med_normal=float(med[False]), C6_med_expiry=float(med[True])), open(L.HERE + "/p2_thresholds.json", "w"), indent=1)
    j["B1_call_side"] = j.regime == "CALL_SIDE"
    j["B2_pin"] = j.regime == "PIN"
    j["B3_gex_high"] = j.gex_rel > 1
    j["B4_flip_against"] = j.dir * j.z_flip < 0
    j["C1_callside_CE"] = (j.regime == "CALL_SIDE") & (j.side == "CE")
    j["C2_callside_PE"] = (j.regime == "CALL_SIDE") & (j.side == "PE")
    j["C3_strike_ahead"] = (j.kdist > 0) & (j.kdist <= 25) & (j.wstar_share >= th["TH_PIN"])
    j["C4_chasing"] = j.dir * j.d30_zflip > Q
    j["C5_clock"] = j.expiry_day & (j.clock >= 0.10)
    j["C6_sold_gamma"] = j.c2_share > j.expiry_day.map(med)
    j["C7_gamma_ahead"] = j.ahead_A > 1
    j.to_parquet(L.HERE + "/trades_joined.parquet", index=False)
    rules = [c for c in j.columns if c[:2] in ("B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4", "C5", "C6", "C7")]
    print(len(j), "trades joined; thresholds", Q, med.to_dict())
    print(j.groupby("disc")[rules].sum().T.to_string())
    print(pd.crosstab(j.regime, j.disc).to_string())
