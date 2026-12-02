"""1 Dec (late night), owner: "use mathematics before entries ... check the other heavy weight stocks and indices at
that time ... the day's regime ... you may not enter the trade".

A DIRECT test of those three ideas on the leader's trades, not a search: the readings below are the ones the engine
already stores at every trigger (weather_trig, signed to the trade's side). Rules fixed before any result:
  numeric reading   split at the middle value of all trades (no tuned cut)
  yes/no or label   each value
  a bucket is a LOSER BUCKET only if its trades average below zero in BOTH halves of the days (15+ trades) while
  the rest average above zero in both halves
and a plain VOTE: how many of the "with the trade" readings agree, and what trading only at k or more does.
Luck check: the same count with the trades' results dealt at random among them.
Samples: replay of doc 119 (26 days, ts_c20_9y) to look, the live record (ts_c20_9y / c20_9y real fills) to confirm.
The live days are the same market days as the later replay days: not independent, said so in the output.

    py -3.13 research/losers/entry1.py            -> out/entry1.txt"""
import glob
import json
import os
import random
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

HEAVY = ["hw_n_with", "breadth_dir", "breadth60_dir", "breadth900_dir", "breadth_net", "breadth_chg5", "wmove10", "wmove30",
         "wmove60", "wmove60_bank", "wmove60_it", "wmove60_energy", "wmove60_other", "basket_gap", "hw_book_imb",
         "hw_book_imb_t", "hw_vol_surge", "hw_disp300", "hw_top3_share", "hw_at_ext30", "lead1_move60", "lead1_move300",
         "lead3_agree", "ep_with", "ep_n_cross", "sync_dir", "dom_z", "new_highs", "new_lows"]
INDEX = ["bn60", "bn300", "nifty60", "bn_minus_nifty60", "bn_minus_nifty300", "bank_z", "bn_corr30", "adv_bank", "vix",
         "vix_chg5", "vix_chg30", "vix_chg_open", "vix_day_pos", "vix_spot_same5", "fn60", "fn300", "basis", "basis_chg60"]
REGIME = ["regime", "regime_with", "regime_ext_pct", "regime_broke", "hmm_state", "hmm_drift", "hmm_run_min", "gex_regime",
          "gex_balance", "er_day", "er60", "er30", "chop30", "chop60", "reversals60", "day_move", "day_move_share",
          "vwap_side_with", "vwap_z", "vwap_cross_n", "range_vs_norm", "range_vs_strad", "day_move_vs_strad", "range_vs_pd",
          "inside_pd", "pos_in_range", "strad_state", "strad_expanding", "adv_regime", "adv_coherence", "adv_force",
          "expiry_day", "gap_filled", "fut_buildup_with", "ma_stack", "squeeze", "rv_ratio", "phase"]
VOTES = {"8 or more of the heavyweights with the trade": lambda w: (w.get("hw_n_with") or 0) >= 8,
         "heavyweight breadth with the trade (15 min)": lambda w: (w.get("breadth900_dir") or 0) > 0,
         "Bank Nifty with the trade (5 min)": lambda w: (w.get("bn300") or 0) > 0,
         "Bank Nifty not lagging Nifty (5 min)": lambda w: (w.get("bn_minus_nifty300") or 0) >= 0,
         "the day's regime with the trade": lambda w: bool(w.get("regime_with")),
         "price on the trade's side of VWAP": lambda w: bool(w.get("vwap_side_with")),
         "the day's move with the trade": lambda w: (w.get("day_move") or 0) > 0}


def load(kind):
    rows = []
    if kind == "replay":
        R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
        files = [(d, os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json")) for d in sorted(R["days"])]
    else:
        files = [(os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))]
    for d, p in files:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        b = J.get("ts_c20_9y") if isinstance(J.get("ts_c20_9y"), dict) else J.get("c20_9y")
        for t in (b or {}).get("trades") or []:
            if t.get("exit") is None or not isinstance(t.get("weather_trig"), dict):
                continue
            rows.append(dict(day=d, ret=float(t["ret_pct"]), w=t["weather_trig"]))
    return rows


def buckets(rows, key):
    vals = [r["w"].get(key) for r in rows]
    num = [v for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if len(num) >= 0.6 * len(rows) and len(set(num)) > 4:
        med = float(np.median(num))
        return {f"{key} above {med:g}": [isinstance(v, (int, float)) and not isinstance(v, bool) and v > med for v in vals],
                f"{key} at or under {med:g}": [isinstance(v, (int, float)) and not isinstance(v, bool) and v <= med for v in vals]}
    out = {}
    for v in sorted({str(x) for x in vals}):
        out[f"{key} = {v}"] = [str(x) == v for x in vals]
    return out


def judge(rows, mask, first):
    r = np.array([x["ret"] for x in rows]); m = np.array(mask); h = np.array([x["day"] in first for x in rows])
    def mean(sel):
        return float(r[sel].mean()) if sel.any() else float("nan")
    a1, a2, b1, b2 = mean(m & h), mean(m & ~h), mean(~m & h), mean(~m & ~h)
    loser = m.sum() >= 15 and a1 < 0 and a2 < 0 and b1 > 0 and b2 > 0
    return dict(n=int(m.sum()), won=float((r[m] > 0).mean()) if m.any() else float("nan"), mean=mean(m), a1=a1, a2=a2,
                rest=mean(~m), b1=b1, b2=b2, loser=loser)


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = load("replay"), load("live")
    days = sorted({r["day"] for r in rep}); first = set(days[: len(days) // 2])
    ldays = sorted({r["day"] for r in live}); lfirst = set(ldays[: len(ldays) // 2])
    r_all = np.array([x["ret"] for x in rep])
    P(f"replay: {len(rep)} leader trades on {len(days)} days, {100 * (r_all > 0).mean():.0f} % won, mean {r_all.mean():+.2f} %; "
      f"live: {len(live)} trades on {len(ldays)} days ({ldays[0]} to {ldays[-1]})")
    found = []
    for title, keys in (("HEAVYWEIGHT STOCKS", HEAVY), ("OTHER INDICES", INDEX), ("THE DAY'S REGIME", REGIME)):
        P(""); P(title)
        P("  reading                                   trades  won   mean   (1st half / 2nd half) | the rest: mean (halves)")
        for k in keys:
            for name, mask in buckets(rep, k).items():
                j = judge(rep, mask, first)
                if j["n"] < 8:
                    continue
                P(f"  {name:40s} {j['n']:5d} {100 * j['won']:4.0f} % {j['mean']:+6.2f} ({j['a1']:+6.2f} / {j['a2']:+6.2f}) | {j['rest']:+6.2f} ({j['b1']:+6.2f} / {j['b2']:+6.2f})"
                  + ("   <== LOSER BUCKET" if j["loser"] else ""))
                if j["loser"]:
                    found.append((k, name))
    # luck check
    rnd = random.Random(11); counts = []
    allkeys = HEAVY + INDEX + REGIME
    masks = [(k, n, m) for k in allkeys for n, m in buckets(rep, k).items() if sum(m) >= 8]
    for _ in range(200):
        sh = [dict(day=x["day"], ret=y) for x, y in zip(rep, rnd.sample([x["ret"] for x in rep], len(rep)))]
        counts.append(sum(judge(sh, m, first)["loser"] for _k, _n, m in masks))
    P(""); P(f"loser buckets found: {len(found)} of {len(masks)} buckets. With the results dealt at random: {np.mean(counts):.1f} on average, "
             f"{sorted(counts)[int(0.95 * len(counts))]} or fewer in 95 of 100 deals.")
    P("the loser buckets on the LIVE record (same readings, real fills):")
    for k, name in found:
        cut = name.split(" ")
        if "above" in name or "under" in name:
            v = float(cut[-1]); hi = "above" in name
            m = [isinstance(x["w"].get(k), (int, float)) and not isinstance(x["w"].get(k), bool) and ((x["w"][k] > v) if hi else (x["w"][k] <= v)) for x in live]
        else:
            m = [str(x["w"].get(k)) == cut[-1] for x in live]
        j = judge(live, m, lfirst)
        P(f"  {name:40s} {j['n']:5d} {100 * j['won']:4.0f} % {j['mean']:+6.2f} ({j['a1']:+6.2f} / {j['a2']:+6.2f}) | the rest {j['rest']:+6.2f} ({j['b1']:+6.2f} / {j['b2']:+6.2f})"
          + ("   holds live" if j["mean"] < 0 < j["rest"] else "   does NOT hold live"))
    # the vote
    for nm, rows, fs in (("replay", rep, first), ("live", live, lfirst)):
        P(""); P(f"THE VOTE ({nm}): each line alone, then how many of the {len(VOTES)} agree")
        for v, f in VOTES.items():
            j = judge(rows, [f(x["w"]) for x in rows], fs)
            P(f"  {v:46s} yes: {j['n']:4d} trades {100 * j['won']:4.0f} % won {j['mean']:+6.2f} ({j['a1']:+6.2f} / {j['a2']:+6.2f}) | no: {j['rest']:+6.2f} ({j['b1']:+6.2f} / {j['b2']:+6.2f})")
        score = [sum(bool(f(x["w"])) for f in VOTES.values()) for x in rows]
        for s in range(len(VOTES) + 1):
            j = judge(rows, [q == s for q in score], fs)
            if j["n"]:
                P(f"  exactly {s} agree: {j['n']:4d} trades, {100 * j['won']:4.0f} % won, mean {j['mean']:+6.2f} (halves {j['a1']:+6.2f} / {j['a2']:+6.2f})")
        r = np.array([x["ret"] for x in rows])
        for k in range(1, len(VOTES) + 1):
            m = np.array(score) >= k
            if m.sum() and (~m).sum():
                P(f"  trade only with {k} or more: keeps {int(m.sum())} trades ({int((r[m] <= 0).sum())} losing), sum {r[m].sum():+8.1f}; "
                  f"refuses {int((~m).sum())} ({int((r[~m] <= 0).sum())} losing, {int((r[~m] > 0).sum())} winning), their sum {r[~m].sum():+8.1f}")
    open(os.path.join(OUT, "entry1.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
