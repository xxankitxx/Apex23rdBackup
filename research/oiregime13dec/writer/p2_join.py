"""13 Dec, writer angle, PHASE 2 step 1: join every Conductor trade to the writers' state at its trigger minute and
attach one boolean per entry rule (True = the rule would REFUSE the trade).  No outcome is read or printed here.

    py -3.13 research/oiregime13dec/writer/p2_join.py      -> trades_joined.parquet
State row = labels.parquet at minute floor(trig_sec / 60) of that day (as of that second or earlier). d = +1 for CE, -1 for PE.
"opp" = the writers the trade must beat (calls for a CE buy, puts for a PE buy); "own" = the writers on the trade's side
(puts for a CE buy).  THETA = 0.03, TAU = 0.25 as in phase 1.  A rule whose inputs are missing does not refuse.

PRE-REGISTERED (section B), written before any trade outcome was looked at. Phase-1 lead -> entry rule:
  B1 lead "a rejection is rarer after the wall's OI falls at a touch (19 %) than after it rises (40 % / 32 %)"
     -> REFUSE a buy when the latest WALL touch (rank 1-3, phase-1 event) in the trade's own direction had its decision
        minute in the last 30 minutes (entry-30 <= m_dec <= entry) and was a DEFENCE (that strike's OI up > 2 %).
        (b1_cap marks the mirror state, latest such touch a CAPITULATION: a state for the card, not a refusal.)
  B2 lead "the index continues the way the call wall rolled (about 20 points in 30 minutes)"
     -> REFUSE a buy AGAINST the direction of the latest call-wall roll in the last 30 minutes (phase-1 roll event,
        entry-30 <= m <= entry).  (b2_with marks trades WITH the roll.)
  B3 lead "in the hour after 'calls written, puts not' minutes the index rose about 16 points"
     -> REFUSE a PE buy while the regime at entry is CALL_CTRL.  (b3_with marks CE buys in CALL_CTRL.)
  B4 lead "the 30 minutes after a wall touch are quieter than after a plain round strike"
     -> REFUSE any buy when a wall touch (rank 1-3, either direction) had its decision minute in the last 15 minutes.
  X  the Leader's 25-point rule in the writers' terms, on all four books:
     REFUSE a buy on a NORMAL day when the largest opposing OI strike ahead (CE: largest call OI at or above F;
     PE: largest put OI at or below F, whole chain) is within 25 points: 0 <= d * (wallK_opp - F) <= 25.

SEARCH (section C): ten further rules, each written here with its reason BEFORE it was tested; thresholds are the
phase-1 constants, nothing was tuned on trade outcomes; all ten go to the held-back trades once.
  C1  opposing writing: g_opp > THETA and g_own <= THETA.           Reason: writers are leaning against the trade.
  C2  chasing the cover: S_opp >= TAU and g_opp < -THETA.           Reason: trapped writers already buying back; the book lags
                                                                     the index, so the move is late (trapped regimes failed held-back).
  C3  regime BOXED at entry.                                        Reason: two-sided writing, the buyer pays decay.
  C4  away from max pain: d * (maxpain - F) < -0.25 * sig_rem.      Reason: buying a move that adds to settlement pain.
  C5  own-side writers trapped: S_own >= TAU.                       Reason: the trade is against the side the day's money has beaten.
  C6  regime QUIET at entry.                                        Reason: no open-interest participation either way.
  C7  confident opposition: S_opp < 0 and g_opp > THETA.            Reason: writers in profit adding against the trade.
  C8  late follow: the book centre (mean of call and put OI centroids) moved more than 20 points in the trade's
      direction over the last 30 minutes.                           Reason: the book follows the index; a big shift says the move is old.
  C9  expiry-day pin: expiry day and pain_curv above the discovery expiry-day median of the state. Reason: dense OI at the money.
  C10 wall inside the noise, any day: 0 <= d * (wallK_opp - F) <= clip(0.10 * sig_rem, 10, 30).  Reason: the Leader rule scaled, expiry days included.
"""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
THETA, TAU = 0.03, 0.25
t = pd.read_parquet(os.path.join(os.path.dirname(HERE), "out", "trades.parquet")).reset_index(drop=True)
L = pd.read_parquet(os.path.join(HERE, "labels.parquet")).reset_index(drop=True)
L["cb"] = 0.5 * (L.centroid_c + L.centroid_p)
L["cb30"] = L.groupby("day").cb.diff(30)
L["past30"] = L.groupby("day").F.diff(30)
L["past15"] = L.groupby("day").F.diff(15)
t["minute"] = np.floor(t.trig_sec / 60).astype(int)
keep = ["day", "minute", "F", "sig_rem", "hours_left", "after_gap", "g_c", "g_p", "flr30_c", "flr30_p", "stress_cn", "stress_pn", "uw_cn", "uw_pn",
        "uwshare_cn", "uwshare_pn", "brshare_cn", "brshare_pn", "wpi_n", "stress_diff_n", "maxpain", "mp_gap", "mp_gap_sig", "pain_slope", "pain_curv",
        "pain_excess", "centroid_c", "centroid_p", "wallK_c", "wallK_p", "raw", "regime", "regime_dir", "since_onset", "cb30", "past30", "past15"]
j = t.merge(L[keep], on=["day", "minute"], how="left", validate="m:1")
assert len(j) == len(t) and j.F.notna().all()
j["d"] = np.where(j.side == "CE", 1, -1)
j["disc"] = j.day <= "2026-11-20"
ce = j.d == 1
j["S_opp"] = np.where(ce, j.stress_cn, j.stress_pn); j["S_own"] = np.where(ce, j.stress_pn, j.stress_cn)
j["g_opp"] = np.where(ce, j.g_c, j.g_p); j["g_own"] = np.where(ce, j.g_p, j.g_c)
j["fl_opp_cr"] = np.where(ce, j.flr30_c, j.flr30_p) / 1e7; j["fl_own_cr"] = np.where(ce, j.flr30_p, j.flr30_c) / 1e7
j["wall_ahead"] = j.d * (np.where(ce, j.wallK_c, j.wallK_p) - j.F)              # points to the largest opposing OI strike ahead
j["to_maxpain"] = j.d * (j.maxpain - j.F)                                       # + = the trade travels toward max pain
j["wpi_side"] = np.sign(j.wpi_n) * j.d                                          # + = losing writers are the ones the trade squeezes
j["regime_side"] = np.where(j.regime_dir == 0, 0, j.regime_dir * j.d)           # + with the regime's expected direction
j["cb30_side"] = j.cb30 * j.d
# phase-1 events
ev = pd.read_parquet(os.path.join(HERE, "events.parquet")); ev = ev[ev["rank"] <= 3]
ev["cls"] = np.where(ev.doi_rel > 0.02, "defence", np.where(ev.doi_rel < -0.02, "capitulation", "flat"))
rl = pd.concat([pd.read_csv(os.path.join(HERE, f"rolls_{w}.csv")) for w in ("disc", "held")]); rl = rl[rl.side == "c"]
b1, b1c, b2, b2w, b4, last_touch, last_roll = [], [], [], [], [], [], []
for r in j.itertuples():
    e = ev[(ev.day == r.day) & (ev.m_dec <= r.minute)]
    own = e[(e.s == r.d) & (e.m_dec >= r.minute - 30)].sort_values("m_dec")
    c = own.cls.iloc[-1] if len(own) else "none"
    b1.append(c == "defence"); b1c.append(c == "capitulation"); last_touch.append(c)
    b4.append(bool((e.m_dec >= r.minute - 15).any()))
    q = rl[(rl.day == r.day) & (rl.m <= r.minute) & (rl.m >= r.minute - 30)].sort_values("m")
    dr = q["dir"].iloc[-1] if len(q) else 0
    b2.append(dr != 0 and dr != r.d); b2w.append(dr != 0 and dr == r.d); last_roll.append(dr * r.d)
j["touch_own30"] = last_touch; j["roll_side"] = last_roll
j["B1_defended_wall"] = b1; j["b1_cap"] = b1c; j["B2_against_roll"] = b2; j["b2_with"] = b2w
j["B3_pe_in_callctrl"] = (j.regime == "CALL_CTRL") & (j.d == -1); j["b3_with"] = (j.regime == "CALL_CTRL") & (j.d == 1)
j["B4_after_touch15"] = b4
j["X_leader25"] = (~j.expiry_day) & (j.wall_ahead >= 0) & (j.wall_ahead <= 25)
dl = L[(L.day <= "2026-11-20") & L.expiry_day & (L.minute % 15 == 0) & (L.minute >= 15)]
curv_med = float(dl.pain_curv.median())
j["C1_opp_writing"] = (j.g_opp > THETA) & (j.g_own <= THETA)
j["C2_chase_cover"] = (j.S_opp >= TAU) & (j.g_opp < -THETA)
j["C3_boxed"] = j.regime == "BOXED"
j["C4_away_maxpain"] = j.to_maxpain < -0.25 * j.sig_rem
j["C5_own_trapped"] = j.S_own >= TAU
j["C6_quiet"] = j.regime == "QUIET"
j["C7_confident_opp"] = (j.S_opp < 0) & (j.g_opp > THETA)
j["C8_late_follow"] = j.cb30_side > 20
j["C9_expiry_pin"] = j.expiry_day & (j.pain_curv > curv_med)
j["C10_wall_noise"] = (j.wall_ahead >= 0) & (j.wall_ahead <= np.clip(0.10 * j.sig_rem, 10, 30))
RULES = [c for c in j.columns if c[:2] in ("B1", "B2", "B3", "B4", "X_") or (c[0] == "C" and c[1].isdigit())]
for c in RULES + ["b1_cap", "b2_with", "b3_with"]:
    j[c] = j[c].fillna(False).astype(bool)
j.to_parquet(os.path.join(HERE, "trades_joined.parquet"))
print(len(j), "trades joined;", "expiry pin curvature cut", round(curv_med), "; rules:", RULES)
print("refusals per rule (count only):", {c: int(j[c].sum()) for c in RULES})
print("regime at entry:", j.regime.value_counts().to_dict())
