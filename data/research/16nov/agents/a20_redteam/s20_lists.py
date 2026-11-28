"""s20: the throw-out list, built from the audits (col_audit.csv, parity_items.csv, item_usage.csv) and the code
reading. One row per photograph item with every class it falls in; throw_out_list.csv. Classes:

  HEALTH      the brief's own ignore-list (engine health / provenance)
  MACHINE     more items that describe the machine, the feed or a model's warm-up, not the market (weather5 calls
              them instrumentation; docs/38: "not automatic trade gates"), and the feed-health block of weather.py
  NOT_LIVE    the replay does not reproduce the live value: on matched live / replay trades of 9-13 Nov the rank
              correlation is under 0.80, or a cut at the median puts over 15 % of trades on the other side, or (yes/no
              and text items) under 90 % of trades have the same value
  WEAK_LIVE   reproduced, but loosely: rank correlation 0.80-0.90 or 10-15 % of trades on the other side
  ENSEMBLE    counts over the other books in the engine: the value changes when a book is added, removed or re-timed
  DAY_LABEL   90 % or more of the item's variance is BETWEEN days: a cut on it picks days, and there are 13
  DAY_MOSTLY  75-90 % between days
  BOOK_DAY    the SOURCE BOOK's own day so far (it takes every trigger), not the account's day
  REPLAY_DEF  defined differently in a one-tape replay than live (no prior-day strike levels in the replay)
  FITTED      uses model parameters fitted on these same tapes (apex/quant/params.json, 5 Nov)
  CAL_MISSING missing on whole days by the calendar (the clock norms need three earlier days)
  WARMUP      missing early in the session on 5 % or more of c20_9y's trades: 'missing refuses' turns it into a clock rule
  SIDE        carries the option's sign: a cut at zero is 'calls' or 'puts'
"""
import numpy as np
import pandas as pd
import rt

A = pd.read_csv("col_audit.csv")
PI = pd.read_csv("parity_items.csv").set_index("item")
U = pd.read_csv("item_usage.csv").set_index("item")
MACHINE = set("""feed_state chain_age depth_age_fut n_hero_stale n_hero_wide gap_s_today gaps_today quote_age fut_age spot_age
trig_print_age_s trig_ltp_vs_mid_pts trig_quote_ok opt_path_s opt_path_gap_n300 opt_path_gap_max_s hw_fresh_w hwf_fresh_w
hw_stale_top5_n hw_stale_max_s hw_cover60_w hw_cover300_w grp_cover_min300_w sign_out_share60 sign_tick_share60
sign_none_share60 sign_out_share300 sign_none_share300 resp_beta10 resp_beta60 resp_h_ratio resp_resid_sd60_pts resp_fit60_n
resp_clean_s resp_ready n02_cond n02_se_fast n02_se_slow n02_sum_sd n02_ready req_first req_retry_n req_cluster_s
req_lapsed_n sig_age_s norm_days breadth_n""".split())
ENSEMBLE = set("""agree_same agree_other fires5_same fires5_other fires30_same fires30_other flip_n15 last_fire_other_s held_same
held_other held_same_winning fam_n fam_busy fam_free all_n_today all_win_today all_last_same_s all_last_same_won
all_last5_same_win adv_book""".split())
BOOK_DAY = set("""n_today ret_today streak last_exit_s last_won last_reason last_same_side n_same_side_today n_losses_today
since_last_loss_s last_ret_pct last_peak_pts last_hold_s same_key_as_last prem_vs_last_exit_pct prem_vs_last_entry_pct
best_today worst_today ret_last3 win_share_today dd_today""".split())
REPLAY_DEF = set("sl_room_up_pct sl_room_dn_pct sl_n_res sl_n_sup sl_next_res".split())
FITTED = set("hmm_state hmm_p hmm_run_min hmm_left_min hmm_drift hk_buy hk_sell hk_ratio".split())
CAL = set("norm_days range_vs_norm rv5_vs_norm fut_vol_vs_norm hw_vol_vs_norm".split())
SIDE = set("delta charm_min speed_g vanna".split())
rows = []
for r in A.itertuples():
    it = r.col[2:]
    cls, why = [], []
    if rt.is_health(r.col):
        cls.append("HEALTH")
    if it in MACHINE:
        cls.append("MACHINE")
    p = PI.loc[it] if it in PI.index else None
    if p is not None and not rt.is_health(r.col):
        if p.get("kind") == "num" and pd.notna(p.get("rank_corr")):
            if p.rank_corr < 0.80 or p.same_side_of_median < 0.85:
                cls.append("NOT_LIVE"); why.append(f"live-vs-replay rank corr {p.rank_corr:.2f}, same side of the median {p.same_side_of_median:.2f}")
            elif p.rank_corr < 0.90 or p.same_side_of_median < 0.90:
                cls.append("WEAK_LIVE"); why.append(f"rank corr {p.rank_corr:.2f}, same side {p.same_side_of_median:.2f}")
        elif p.get("kind") == "cat" and pd.notna(p.get("equal")) and p.both >= 200:
            if p.equal < 0.90:
                cls.append("NOT_LIVE"); why.append(f"same value live and replay on {p.equal:.2f} of matched trades")
            elif p.equal < 0.95:
                cls.append("WEAK_LIVE"); why.append(f"same value on {p.equal:.2f}")
    if it in ENSEMBLE:
        cls.append("ENSEMBLE")
    if pd.notna(r.between_share) and r.between_share >= 0.90 and r.nuniq > 1:
        cls.append("DAY_LABEL"); why.append(f"{r.between_share:.2f} of variance between days")
    elif pd.notna(r.between_share) and r.between_share >= 0.75 and r.nuniq > 1:
        cls.append("DAY_MOSTLY"); why.append(f"{r.between_share:.2f} between days")
    if it in BOOK_DAY:
        cls.append("BOOK_DAY")
    if it in REPLAY_DEF:
        cls.append("REPLAY_DEF")
    if it in FITTED:
        cls.append("FITTED")
    if it in CAL:
        cls.append("CAL_MISSING"); why.append("missing on 19 and 21 Oct")
    elif r.miss_9y >= 0.05 and not rt.is_health(r.col) and r.miss_9y < 0.99:
        cls.append("WARMUP"); why.append(f"missing on {r.miss_9y:.2f} of c20_9y's trades")
    if it in SIDE:
        cls.append("SIDE")
    if r.nuniq <= 1 or r.miss_pool >= 0.99:
        cls.append("EMPTY")
    rows.append({"item": it, "classes": " ".join(cls), "why": "; ".join(why), "agents_using": int(U.agents.get(it, 0)), "miss_9y": r.miss_9y})
L = pd.DataFrame(rows)
L.to_csv("throw_out_list.csv", index=False)
hard = ("HEALTH", "MACHINE", "NOT_LIVE", "ENSEMBLE", "DAY_LABEL", "REPLAY_DEF", "EMPTY")
L["hard"] = L.classes.apply(lambda s: any(c in s.split() for c in hard))
print("photograph items:", len(L), "; with no flag:", int((L.classes == "").sum()), "; with a HARD flag (do not build a rule on it):", int(L.hard.sum()),
      "; soft flags only:", int(((L.classes != "") & ~L.hard).sum()))
for c in ("HEALTH", "MACHINE", "NOT_LIVE", "WEAK_LIVE", "ENSEMBLE", "DAY_LABEL", "DAY_MOSTLY", "BOOK_DAY", "REPLAY_DEF", "FITTED", "CAL_MISSING", "WARMUP", "SIDE", "EMPTY"):
    g = L[L.classes.apply(lambda s: c in s.split())]
    print(f"\n{c} ({len(g)}):", ", ".join(g.item.tolist()))
print("\nitems the team is using (2+ agents) that carry a hard flag:")
print(L[L.hard & (L.agents_using >= 2)].sort_values("agents_using", ascending=False)[["item", "agents_using", "classes", "why"]].to_string(index=False))
