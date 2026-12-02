"""1 Dec (late night), owner: "research further by checking how greeks and individual IVs were. Can the loss making
trades have been avoided".

The same direct test as entry1.py (middle-value split, loser bucket = below zero in both halves while the rest is
above zero in both, luck check by dealing the results at random), on the Greeks and the IV readings stored at each
trigger, for the leader's trades (replay 26-27 days to look, live record to confirm). Then, for the losing trades:
how the Greeks and IVs stood against the winners', and how much of each loss was Nifty, IV and time.

    py -3.13 research/losers/entry3.py            -> out/entry3.txt"""
import glob
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry1 as E1                                                       # noqa: E402

GREEKS = ["delta", "gamma", "theta_min", "theta_pct", "theta_be", "theta_be15", "theta_ratio", "vega", "vanna", "vomma",
          "charm_min", "color_min", "speed_g", "zomma", "gamma_theta", "gamma_1pct", "gearing", "moneyness_pts",
          "moneyness_pct", "intrinsic", "extrinsic", "extrinsic_pct", "premium", "spread_pct", "spread_be_pts"]
IVS = ["iv_in", "iv_rise_in", "e_iv_atm", "atm_iv_med", "iv_vs_med", "opt_iv_vs_atm", "opt_iv_chg1", "opt_iv_chg5",
       "atm_iv_chg1", "atm_iv_chg5", "e_iv_chg5", "opp_iv_chg1", "atm_iv_day_pos", "iv_spot_corr15", "e_iv_rv", "e_rv15",
       "rv1", "rv5", "skew_atm", "skew_chg5", "term_atm", "term_chg5", "rr100", "fly100", "svi_res", "strad_chg5",
       "strad_excess", "strad_state", "strad_expanding", "strad_vs_open_pct", "prem_chg1_pct", "prem_chg5_pct",
       "opp_prem_chg1_pct", "opp_prem_chg5_pct", "pair_chg1", "prem_resp1", "prem_rv5", "vix", "adv_iv_late", "adv_premium",
       "adv_gamma_leg", "hrs_to_expiry"]


def load(kind):
    rows = []
    if kind == "replay":
        R = json.load(open(os.path.join(E1.ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
        files = [(d, os.path.join(E1.ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json")) for d in sorted(R["days"])]
    else:
        files = [(os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(E1.ROOT, "data", "paper", "2026-1?-??.json")))]
    for d, p in files:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        b = J.get("ts_c20_9y") if isinstance(J.get("ts_c20_9y"), dict) else J.get("c20_9y")
        for t in (b or {}).get("trades") or []:
            if t.get("exit") is None or not isinstance(t.get("weather_trig"), dict):
                continue
            w = dict(t["weather_trig"], iv_in=t.get("iv_in"), iv_rise_in=t.get("iv_rise_in"))
            rows.append(dict(day=d, ret=float(t["ret_pct"]), w=w, t=t))
    return rows


def med(x):
    x = [v for v in x if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return float(np.median(x)) if x else float("nan")


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = load("replay"), load("live")
    days = sorted({r["day"] for r in rep}); first = set(days[: len(days) // 2])
    ldays = sorted({r["day"] for r in live}); lfirst = set(ldays[: len(ldays) // 2])
    P(f"replay: {len(rep)} leader trades, {sum(r['ret'] <= 0 for r in rep)} losing; live: {len(live)} trades, {sum(r['ret'] <= 0 for r in live)} losing")
    found = []; masks = []
    for title, keys in (("THE GREEKS AT ENTRY", GREEKS), ("THE IVs AT ENTRY", IVS)):
        P(""); P(title)
        P("  reading                                   trades  won   mean   (1st half / 2nd half) | the rest: mean (halves) | middle value: winners / losers")
        for k in keys:
            mw, ml = med([r["w"].get(k) for r in rep if r["ret"] > 0]), med([r["w"].get(k) for r in rep if r["ret"] <= 0])
            for name, mask in E1.buckets(rep, k).items():
                j = E1.judge(rep, mask, first)
                if j["n"] < 8:
                    continue
                masks.append(mask)
                P(f"  {name:40s} {j['n']:5d} {100 * j['won']:4.0f} % {j['mean']:+6.2f} ({j['a1']:+6.2f} / {j['a2']:+6.2f}) | {j['rest']:+6.2f} ({j['b1']:+6.2f} / {j['b2']:+6.2f}) | {mw:g} / {ml:g}"
                  + ("   <== LOSER BUCKET" if j["loser"] else ""))
                if j["loser"]:
                    found.append((k, name))
    rnd = random.Random(5); counts = []
    for _ in range(200):
        sh = [dict(day=x["day"], ret=y) for x, y in zip(rep, rnd.sample([x["ret"] for x in rep], len(rep)))]
        counts.append(sum(E1.judge(sh, m, first)["loser"] for m in masks))
    P(""); P(f"loser buckets found: {len(found)} of {len(masks)}. With the results dealt at random: {np.mean(counts):.1f} on average, "
             f"{sorted(counts)[int(0.95 * len(counts))]} or fewer in 95 of 100 deals.")
    P("each loser bucket on the LIVE record, and what refusing it would have done:")
    for k, name in found:
        cut = name.split(" ")
        if "above" in name or "under" in name:
            v = float(cut[-1]); hi = "above" in name
            f = lambda x, k=k, v=v, hi=hi: isinstance(x["w"].get(k), (int, float)) and not isinstance(x["w"].get(k), bool) and ((x["w"][k] > v) if hi else (x["w"][k] <= v))
        else:
            f = lambda x, k=k, c=cut[-1]: str(x["w"].get(k)) == c
        for nm, rows, fs in (("replay", rep, first), ("live", live, lfirst)):
            m = [f(x) for x in rows]; j = E1.judge(rows, m, fs); r = np.array([x["ret"] for x in rows]); mm = np.array(m)
            P(f"  {name:40s} {nm:6s}: {j['n']:4d} trades ({int((r[mm] <= 0).sum())} losing, {int((r[mm] > 0).sum())} winning), mean {j['mean']:+6.2f} (halves {j['a1']:+6.2f} / {j['a2']:+6.2f}), their sum {r[mm].sum():+7.1f}; the rest mean {j['rest']:+6.2f}"
              + ("" if nm == "replay" else ("   HOLDS LIVE" if j["mean"] < 0 < j["rest"] else "   does not hold live")))
    # what the losses were made of
    P(""); P("WHAT EACH RESULT WAS MADE OF (entry delta x Nifty's move, vega x the option's IV change, theta x minutes held; % of the entry price)")
    for nm, rows in (("replay", rep), ("live", live)):
        for lab, sel in (("losing trades", lambda r: r["ret"] <= 0), ("winning trades", lambda r: r["ret"] > 0)):
            dN, dV, dT, tot, ivc = [], [], [], [], []
            for r in rows:
                t, w = r["t"], r["w"]
                try:
                    e = float(t["entry"]); s = 1 if t["rr"] == "CE" else -1
                    dn = abs(float(w["delta"])) * s * (float(t["fut_out"]) - float(t["fut_in"]))
                    dv = float(w["vega"]) * (float(t["iv_out"]) - float(t["iv_in"]))
                    dt = float(w["theta_min"]) * float(t["hold_s"]) / 60.0
                except (KeyError, TypeError, ValueError):
                    continue
                if sel(r):
                    dN.append(100 * dn / e); dV.append(100 * dv / e); dT.append(100 * dt / e); tot.append(r["ret"]); ivc.append(float(t["iv_out"]) - float(t["iv_in"]))
            if tot:
                P(f"  {nm:6s} {lab:14s} {len(tot):4d}: result {np.mean(tot):+6.2f} % = Nifty {np.mean(dN):+6.2f}, IV {np.mean(dV):+6.2f}, time {np.mean(dT):+6.2f}, "
                  f"rest (fill, spread, curvature) {np.mean(tot) - np.mean(dN) - np.mean(dV) - np.mean(dT):+6.2f}; IV change in points: middle {np.median(ivc):+.2f}, fell on {100 * np.mean(np.array(ivc) < 0):.0f} %")
    open(os.path.join(E1.OUT, "entry3.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
