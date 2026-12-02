"""1 Dec (late night): the remaining groups of stored entry readings, tested unasked with the same direct method as
entry1/entry3 (middle-value split; loser bucket = below zero in both halves while the rest is above zero in both;
luck check): open interest, order flow and book, levels (walls, support/resistance, pivots, round numbers), the
other books at that moment, volume, and the candle shape. Leader's trades, replay to look, live to confirm.

    py -3.13 research/losers/entry6.py            -> out/entry6.txt"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry1 as E1                                                       # noqa: E402
import entry3 as E3                                                       # noqa: E402

GROUPS = {
    "OPEN INTEREST": ["oi_own_chg5", "oi_other_chg5", "oi_net_help5", "oi_own_chg15", "oi_other_chg15", "oi_net_help15",
                      "oi_own_chg30", "oi_net_help30", "oi_own_chg_open", "own_oi", "own_vol_oi", "own_oi_share", "own_vs_opp_oi",
                      "fut_oi_chg5", "fut_oi_chg30", "fut_buildup", "fut_buildup_with", "pcr", "pcr_chg30", "max_pain_dist",
                      "gex_regime", "gex_balance", "gex_flip_ahead", "gex_wall_ahead", "gex_wall_behind"],
    "ORDER FLOW AND THE BOOK": ["agg_net", "agg_with_rs", "e_fut_ofi60", "e_fut_imb5", "e_fut_tot_imb", "fut_imb_o", "fut_imb_q",
                                "fut_imb_t_chg30", "fut_lead", "fut_opp_q", "fut_pulled", "absorb60", "rest_with_rs", "rest_opp_rs",
                                "opt_book_imb", "opt_depth_ratio", "opt_opp_q", "opt_imb_chg30", "opt_lead", "opt_run", "hk_ratio",
                                "hk_buy", "hk_sell", "kyle_lambda", "e_fut_micro", "sign_out_share60", "with_vol_share60",
                                "with_vol_share300", "cp_vol_tilt60", "cp_vol_tilt_chg", "vol_ratio_with", "prem_ratio_with"],
    "LEVELS": ["wall_up", "wall_dn", "wall_room", "sl_room_up_pct", "sl_room_dn_pct", "sl_n_res", "sl_n_sup", "sl_next_res",
               "round_dist", "strike50_ahead", "strike_pin", "pivot_dist", "piv_next_ahead", "to_pdh", "to_pdl", "to_pdc",
               "dist_hi", "dist_lo", "swing_ahead", "swing_behind", "hi_age_min", "lo_age_min", "imp_depth", "imp_age_min",
               "imp_with", "imp_rng", "pd_close_pos", "or_pos", "or15_pos", "or30_pos", "or45_pos", "after_break", "adv_room",
               "adv_gex_room"],
    "THE OTHER BOOKS AT THAT MOMENT": ["agree_same", "agree_other", "fires5_same", "fires5_other", "fires30_same", "fires30_other",
                                       "flip_n15", "held_same", "held_other", "held_same_winning", "fam_n", "fam_busy",
                                       "all_n_today", "all_win_today", "n_same_side_today", "n_losses_today", "last_fire_other_s"],
    "VOLUME": ["fut_vol60", "fut_vol_vs_norm", "fut_vol_surge", "fut_vol_accel", "fut_vol300", "hw_vol60", "hw_vol_vs_norm",
               "hw_vol_accel", "band_vol_accel", "opt_vol1", "opt_vol_chg1", "fut_ttq60"],
    "CANDLES AND MOMENTUM": ["mv5", "mv10", "mv30", "mv60", "mv120", "mv300", "accel15", "accel30", "fmv60", "fmv300", "bar5_body",
                             "bar5_body_share", "bar5_wick_ahead", "bar1_body", "bar1_range_vs15", "run1_with", "with_share30",
                             "hh_hl5", "pos5", "pos15", "pos60", "rsi14_1m", "rsi14_5m", "z20", "ma5_dist", "ma20_dist",
                             "ma60_dist", "ma20_slope", "range5", "range15", "range60", "atr1_15", "kv", "kvt", "bp_sig", "jump_z",
                             "cusum", "ac1_30", "vr5_60", "max_adv1_15", "adv_bars15", "speed15", "sigma15", "trig_str"],
}


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = E3.load("replay"), E3.load("live")
    days = sorted({r["day"] for r in rep}); first = set(days[: len(days) // 2])
    ldays = sorted({r["day"] for r in live}); lfirst = set(ldays[: len(ldays) // 2])
    h = np.array([r["day"] in first for r in rep]); ret = np.array([r["ret"] for r in rep])
    P(f"replay: {len(rep)} leader trades, {int((ret <= 0).sum())} losing; live: {len(live)} trades")
    found, masks, gaps = [], [], []
    for title, keys in GROUPS.items():
        P(""); P(title)
        n_g = 0
        for k in keys:
            for name, mask in E1.buckets(rep, k).items():
                j = E1.judge(rep, mask, first)
                if j["n"] < 8:
                    continue
                masks.append(np.array(mask)); n_g += 1
                P(f"  {name:40s} {j['n']:5d} {100 * j['won']:4.0f} % {j['mean']:+6.2f} ({j['a1']:+6.2f} / {j['a2']:+6.2f}) | rest {j['rest']:+6.2f} ({j['b1']:+6.2f} / {j['b2']:+6.2f})"
                  + ("   <== LOSER BUCKET" if j["loser"] else ""))
                if j["loser"]:
                    found.append((title, k, name))
                if 20 <= j["n"] <= len(rep) - 20 and (j["a1"] - j["b1"]) * (j["a2"] - j["b2"]) > 0:
                    gaps.append((abs(j["mean"] - j["rest"]), title, k, name, j))
        P(f"  ({n_g} buckets)")
    rnd = np.random.default_rng(9); counts = []
    for _ in range(200):
        sh = rnd.permutation(ret); c = 0
        for m in masks:
            if m.sum() >= 15:
                a1, a2 = sh[m & h], sh[m & ~h]; b1, b2 = sh[~m & h], sh[~m & ~h]
                if len(a1) and len(a2) and len(b1) and len(b2) and a1.mean() < 0 and a2.mean() < 0 and b1.mean() > 0 and b2.mean() > 0:
                    c += 1
        counts.append(c)
    P(""); P(f"loser buckets found: {len(found)} of {len(masks)}. With the results dealt at random: {np.mean(counts):.1f} on average, {sorted(counts)[189]} or fewer in 95 of 100 deals.")

    def live_judge(k, name):
        cut = name.split(" ")
        if "above" in name or "under" in name:
            v = float(cut[-1]); hi = "above" in name
            m = [isinstance(x["w"].get(k), (int, float)) and not isinstance(x["w"].get(k), bool) and ((x["w"][k] > v) if hi else (x["w"][k] <= v)) for x in live]
        else:
            m = [str(x["w"].get(k)) == cut[-1] for x in live]
        return E1.judge(live, m, lfirst), np.array(m)

    lr = np.array([x["ret"] for x in live])
    for title, k, name in found:
        j, m = live_judge(k, name); rm = np.array([bool(x) for x in E1.buckets(rep, k)[name]])
        P(f"  {title}: {name}: replay {int(rm.sum())} trades ({int((ret[rm] <= 0).sum())} losing, {int((ret[rm] > 0).sum())} winning, sum {ret[rm].sum():+.1f}); "
          f"live {j['n']} trades ({int((lr[m] <= 0).sum())} losing, {int((lr[m] > 0).sum())} winning, sum {lr[m].sum():+.1f}), mean {j['mean']:+.2f} vs rest {j['rest']:+.2f}"
          + ("   HOLDS LIVE" if j["n"] >= 8 and j["mean"] < 0 < j["rest"] else "   does not hold live"))
    P(""); P("the ten widest gaps with the same sign in both replay halves, and the same bucket on the live record:")
    for g, title, k, name, j in sorted(gaps, key=lambda x: -x[0])[:10]:
        jl, _m = live_judge(k, name)
        P(f"  {title[:14]:14s} {name:36s} replay {j['n']:3d} tr {100 * j['won']:3.0f} % {j['mean']:+6.2f} vs rest {j['rest']:+6.2f} | live {jl['n']:3d} tr {100 * jl['won'] if jl['n'] else 0:3.0f} % {jl['mean']:+6.2f} vs rest {jl['rest']:+6.2f}"
          + ("   same way live" if jl["n"] >= 8 and (jl["mean"] - jl["rest"]) * (j["mean"] - j["rest"]) > 0 else ""))
    open(os.path.join(E1.OUT, "entry6.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
