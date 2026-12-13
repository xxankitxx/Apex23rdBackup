"""Phase 2, step 1: every trade joined to the FROZEN phase-1 state at minute floor(trig_sec / 60), and one boolean per
entry rule (True = the rule would refuse the trade). No outcome column is read to build any state or rule.

    py -3.13 research/oiregime13dec/stat/p1_join.py        -> trades_joined.parquet

s = +1 for a CE buy, -1 for a PE buy. A missing state never refuses a trade.

PRE-REGISTERED (section B), written before any outcome was looked at:
 B1 OI state 2 (index below max pain, puts in the money) leaned up by 13-18 points in phase 1.
    Rule r_b1_pe_in_state2: refuse PE buys while oi_state == 2. Test: CE buys inside state 2 against PE buys inside it.
 B2 Direction label (Page CUSUM). Rule r_b2_against_dir: refuse a buy whose side is against regime_dir.
    Table: with / against / neutral.
 B3 Volatility state. Rule r_b3_quiet: refuse a buy made while regime_vol == 0 (quiet). Registered as a comparison,
    active against quiet; as a refusal it removes most trades and is not a candidate for the owner.
 B4 The put/call OI ratio keeps moving the old way for 15-30 minutes of a new leg. pcr15 = d_oi_p_15 - d_oi_c_15.
    It "agrees" with the side when s * pcr15 > 0. Hypothesis: DISAGREE marks early (good) entries.
    Rule r_b4_pcr_agrees: refuse when it agrees. Its complement r_b4x_pcr_disagrees is reported beside it.
SEARCH (section C), ten rules, each written with its reason before any test; thresholds fixed here:
 C1 r_c1_chase_ext: with the label and the CUSUM statistic of the trade's side >= 12. Reason: an extended run has no
    continuation (phase 1: random walk) and the premium is dear after it.
 C2 r_c2_against_strong: the CUSUM statistic of the OPPOSITE side >= 8. Reason: buying into a strong opposite tape.
 C3 r_c3_wall_close: the largest opposing OI strike ahead is within 0.15 remaining expected moves. Reason: the
    Leader's own rule generalised to all books and scaled.
 C4 r_c4_pain_far: s * mp_gap > 0.4 (index already far beyond max pain in the trade's direction). Reason: pin pull.
 C5 r_c5_oi_build_against: z of the 15-minute growth of OI on the trade's own side (calls for CE) > 1.5.
    Reason: writers adding fast against the buyer.
 C6 r_c6_joint_chase: CE while joint_state == 3 ("index has just risen") or PE while joint_state == 2 ("just fell").
    Reason: phase-1 discovery reversal after these states (it failed held-back; tested here on trades).
 C7 r_c7_fwd_dear: s * z_fwd_dev > 1, minute <= 363 only. Reason: the forward gives back 3-4 points when dear.
 C8 r_c8_dead_tape: regime_dir == 0, regime_vol == 0 and p_active < 0.1. Reason: a buyer needs movement.
 C9 r_c9_covering_move: z_foi_signed_15 < -1 and the trade is in the direction of the last 15 minutes' move.
    Reason: a move on falling futures OI is covering, not new money.
 C10 r_c10_pcr_level_against: s * z_pcr_oi < -1 (the trade's own side carries the heavier OI). Reason: crowd side.
"""
from lib import *

RULES = ["r_b1_pe_in_state2", "r_b2_against_dir", "r_b3_quiet", "r_b4_pcr_agrees", "r_b4x_pcr_disagrees", "r_c1_chase_ext", "r_c2_against_strong",
         "r_c3_wall_close", "r_c4_pain_far", "r_c5_oi_build_against", "r_c6_joint_chase", "r_c7_fwd_dear", "r_c8_dead_tape", "r_c9_covering_move", "r_c10_pcr_level_against"]

if __name__ == "__main__":
    t = pd.read_parquet(os.path.join(OUT, "trades.parquet"))
    L = pd.read_parquet(os.path.join(HERE, "labels.parquet"))
    S = pd.read_parquet(os.path.join(HERE, "oi_state.parquet"))
    raw = ["mp_gap", "pain_tilt", "wpnl_imb", "cwall_d", "pwall_d", "gam", "pcr_oi", "fwd_dev", "d_oi_c_15", "d_oi_p_15", "d_oi_c_30", "d_oi_p_30", "d_mi_15", "d_mi_30", "foi_15", "foi_signed_15", "rem"]
    L = L.merge(S[["day", "minute"] + raw], on=["day", "minute"], how="left")
    L["F_chg15"] = L.groupby("day").F.diff(15); L["F_chg30"] = L.groupby("day").F.diff(30)
    t["minute"] = (t.trig_sec // 60).astype(int)
    j = t.merge(L, on=["day", "minute"], how="left", validate="m:1")
    assert len(j) == len(t) and j.regime_dir.notna().all()
    s = np.where(j.side == "CE", 1, -1); j["s"] = s
    j["disc"] = j.day <= LAST_DISC
    j["dir_rel"] = (s * j.regime_dir).astype(int)                                  # +1 with, -1 against, 0 neutral
    j["pcr15"] = j.d_oi_p_15 - j.d_oi_c_15; j["pcr15_s"] = s * j.pcr15
    j["pcr30_s"] = s * (j.d_oi_p_30 - j.d_oi_c_30)
    j["mp_gap_s"] = s * j.mp_gap
    j["wall_ahead"] = np.where(s > 0, j.cwall_d, j.pwall_d); j["wall_behind"] = np.where(s > 0, j.pwall_d, j.cwall_d)
    j["cus_side"] = np.where(s > 0, j.cus_up, j.cus_dn); j["cus_opp"] = np.where(s > 0, j.cus_dn, j.cus_up)
    j["z_own_oi_15"] = np.where(s > 0, j.z_d_oi_c_15, j.z_d_oi_p_15)
    j["wpnl_s"] = s * j.wpnl_imb; j["d_mi_15_s"] = s * j.d_mi_15; j["F_chg15_s"] = s * j.F_chg15; j["F_chg30_s"] = s * j.F_chg30
    f = lambda c: c.fillna(False).astype(bool)
    j["r_b1_pe_in_state2"] = f((j.oi_state == 2) & (s < 0))
    j["r_b2_against_dir"] = j.dir_rel == -1
    j["r_b3_quiet"] = j.regime_vol == 0
    j["r_b4_pcr_agrees"] = f(j.pcr15_s > 0); j["r_b4x_pcr_disagrees"] = f(j.pcr15_s < 0)
    j["r_c1_chase_ext"] = (j.dir_rel == 1) & (j.cus_side >= 12)
    j["r_c2_against_strong"] = j.cus_opp >= 8
    j["r_c3_wall_close"] = f(j.wall_ahead < 0.15)
    j["r_c4_pain_far"] = f(j.mp_gap_s > 0.4)
    j["r_c5_oi_build_against"] = f(j.z_own_oi_15 > 1.5)
    j["r_c6_joint_chase"] = f(((s > 0) & (j.joint_state == 3)) | ((s < 0) & (j.joint_state == 2)))
    j["r_c7_fwd_dear"] = f((s * j.z_fwd_dev > 1) & (j.minute <= 363))
    j["r_c8_dead_tape"] = (j.regime_dir == 0) & (j.regime_vol == 0) & (j.p_active < 0.1)
    j["r_c9_covering_move"] = f((j.z_foi_signed_15 < -1) & (j.F_chg15_s > 0))
    j["r_c10_pcr_level_against"] = f(s * j.z_pcr_oi < -1)
    j.to_parquet(os.path.join(HERE, "trades_joined.parquet"), index=False)
    print("trades_joined.parquet", j.shape, " discovery", int(j.disc.sum()), " held-back", int((~j.disc).sum()))
    print("state known at entry: oi_state", j.oi_state.notna().sum(), " pcr15", j.pcr15.notna().sum(), " z vars", j.z_pcr_oi.notna().sum())
    print("refusals by rule (count only; discovery / held-back):")
    for r in RULES: print(f"  {r:28s} {int(j.loc[j.disc, r].sum()):4d} / {int(j.loc[~j.disc, r].sum()):4d}")
