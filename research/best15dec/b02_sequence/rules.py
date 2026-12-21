"""The named day-so-far rules (predicates on facts.facts)."""
R = {
 "A_leader_puts_stop_14": lambda f: f["book"] == "L" and f["side"] == "PE" and f["hr"] >= 14,
 "B_breakout_no_cheaper_reentry": lambda f: f["book"] == "B" and f["s_vs_exit"] is not None and f["s_vs_exit"] < 0,
 "C_stale_after_win_50_90": lambda f: bool(f["p_win"]) and 50 <= f["gap"] < 90,
 "D_breakout_off_1145_1300": lambda f: f["book"] == "B" and 11.75 <= f["hr"] < 13,
 "E_pullback_off_11_12": lambda f: f["book"] == "P" and 11 <= f["hr"] < 12,
 "F_leader_no_dearer_reentry_after_win": lambda f: f["book"] == "L" and f["s_vs_exit"] is not None and f["s_vs_exit"] > 3 and bool(f["s_win"]),
 "G_pullback_stale_after_win_40_120": lambda f: f["book"] == "P" and bool(f["p_win"]) and 40 <= f["gap"] < 120,
 "H_breakout_not_after_pullback_loss_same_side": lambda f: f["book"] == "B" and f["p_book"] == "P" and f["p_win"] is False and f["flip"] is False,
}
def anyof(*names):
    ps = [R[n] for n in names]
    return lambda f: any(p(f) for p in ps)
