"""1 Dec: every trade of the 26 counted replay days, with what was known at entry and what the option did afterwards.

Owner, 1 Dec: "find all winners and all losers in all the data you have replayed. Find something which is common to
all losers and common to all winners. What is that factor which gives winners that extra wings to run more."

Source: data/replay/batch/today28_<day>/paper/<day>.json (the full-engine replay of doc 119; nothing is replayed here).
Path:   apex.fastlab's 1-second arrays of the recorded option quotes, so each trade is followed to 15:20 whatever the
        book's own exit did. That is what lets "would it have run?" be answered for a trade the book sold at +20 %.

Reads only. Writes research/winners/out/trades.pkl.

    py -3.13 research/winners/build.py"""
import json
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
from apex import fastlab as FL                                            # noqa: E402

BATCH = os.path.join(ROOT, "data", "replay", "batch")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
QUARANTINED = {"2026-10-19"}
SOURCES = ("apex_edge", "spot_orb45")
MARKS = (30, 60, 120, 180, 300, 600, 900, 1800)
UPS = (5, 10, 15, 20, 30, 40, 50, 75, 100)
DOWNS = (5, 10, 15, 20, 30)
T_END = FL.T_FLAT                                                         # 15:20


def days():
    R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
    return sorted(d for d in R["days"] if d not in QUARANTINED)


def num(v):
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)) and v is not None and np.isfinite(v):
        return float(v)
    return None


def facts(t):
    """every number known when the entry fired; names are prefixed by where they come from."""
    f = {}
    for grp, pre in (("weather_trig", "w"), ("edge_trig", "e"), ("signal_trig", "s"), ("pb", "pb"), ("orb", "orb"),
                     ("sr_in", "sr")):
        for k, v in (t.get(grp) or {}).items():
            x = num(v)
            if x is not None:
                f[f"{pre}.{k}"] = x
            elif isinstance(v, str) and k in ("regime", "strad_state", "phase", "phase_bucket", "ep_type"):
                f[f"{pre}.{k}={v}"] = 1.0
    for k in ("delta_in", "iv_in", "entry", "dte_in", "iv_rise_in", "iv_rise_interp_in", "trig_str", "fill_slip",
              "fill_delay_s", "trade_age_in"):
        x = num(t.get(k))
        if x is not None:
            f[f"t.{k}"] = x
    f["t.gap"] = 1.0 if t.get("gap") else 0.0
    f["t.is_call"] = 1.0 if t.get("rr") == "CE" else 0.0
    f[f"t.regime={t.get('regime')}"] = 1.0
    if t.get("entry_bid") and t.get("entry_ask") and t.get("entry"):
        f["t.spread_pct"] = 100.0 * (t["entry_ask"] - t["entry_bid"]) / t["entry"]
    for k, v in (t.get("advisors") or {}).items():
        f[f"adv.{k}"] = 1.0 if (v or {}).get("veto") else 0.0
    f["adv.n_veto"] = float(sum(1 for v in (t.get("advisors") or {}).values() if (v or {}).get("veto")))
    c = t.get("conviction") or {}
    for k in ("score", "p_10", "p_20", "p_30", "expected_peak"):
        x = num(c.get(k))
        if x is not None:
            f[f"c.{k}"] = x
    r = c.get("reach") or {}
    for k in ("p", "need", "speed", "sigma_pts_root_min", "one_sigma_pts", "speed_after", "bounce_pts",
              "theta_drag_pts_min", "p_stop_first", "p_clock"):
        x = num(r.get(k))
        if x is not None:
            f[f"r.{k}"] = x
    return f


def path(D, t):
    """the option's bid from the entry second to 15:20, as % of the entry price. None when the lab has no quotes."""
    K = D["K"]
    j = int(np.argmin(np.abs(K - float(t["strike"]))))
    if abs(K[j] - float(t["strike"])) > 1 or str(t.get("expiry")) != D["expiry"]:
        return None
    c = 0 if t["rr"] == "CE" else 1
    i0 = int(round(float(t["t_in"]) - D["t_open"]))
    if i0 < 0 or i0 >= T_END:
        return None
    bid = D["opt"][i0:T_END + 1, j, c, 0].astype(float)
    if np.isfinite(bid).mean() < 0.5:
        return None
    last = np.nan
    for n in range(len(bid)):                                             # carry the last live bid over short gaps
        if np.isfinite(bid[n]):
            last = bid[n]
        else:
            bid[n] = last
    g = 100.0 * (bid / float(t["entry"]) - 1.0)
    return g


def first(g, level, up=True):
    hit = np.nonzero(g >= level if up else g <= -level)[0]
    return int(hit[0]) if len(hit) else None


def follow(g, hold_s):
    """what the bid did after entry, ignoring the book's exit."""
    o = {}
    fin = np.where(np.isfinite(g), g, -1e9)
    o["mfe_day"] = float(np.nanmax(g))
    o["mae_day"] = float(np.nanmin(g))
    o["end_day"] = float(g[-1]) if np.isfinite(g[-1]) else None
    for m in MARKS:
        o[f"g{m}"] = float(g[m]) if m < len(g) and np.isfinite(g[m]) else None
        seg = g[:m + 1]
        o[f"mfe{m}"] = float(np.nanmax(seg)) if np.isfinite(seg).any() else None
        o[f"mae{m}"] = float(np.nanmin(seg)) if np.isfinite(seg).any() else None
    for u in UPS:
        o[f"t_up{u}"] = first(fin, u)
    low = np.where(np.isfinite(g), g, 1e9)
    for d in DOWNS:
        o[f"t_dn{d}"] = first(low, d, up=False)
    # after the book's own exit: how much further the same option went, and how much it fell
    h = int(round(hold_s))
    if 0 < h < len(g) - 1:
        after = g[h:]
        o["after_exit_max"] = float(np.nanmax(after)) if np.isfinite(after).any() else None
        o["after_exit_min"] = float(np.nanmin(after)) if np.isfinite(after).any() else None
        o["at_exit"] = float(g[h]) if np.isfinite(g[h]) else None
    return o


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, nopath, seen_all = [], 0, set()
    for d in days():
        J = json.load(open(os.path.join(BATCH, f"today28_{d}", "paper", f"{d}.json"), encoding="utf-8"))
        D = FL.load_day(d)
        acc = {(t["key"], round(t["t_in"])) for t in (J.get("conductor") or {}).get("trades", [])}
        for book, B in J.items():
            if not isinstance(B, dict) or book == "conductor":
                continue
            for t in B.get("trades") or []:
                if t.get("ret_pct") is None or t.get("t_in") is None or t.get("exit") is None:
                    continue
                src = book in SOURCES
                uniq = (d, t["key"], int(round(t["t_in"])) // 5, t.get("ep_type"))
                if not src and uniq in seen_all:                          # the same entry taken by many variant books
                    continue
                seen_all.add(uniq)
                g = path(D, t) if D is not None else None
                if g is None:
                    nopath += 1
                r = dict(day=d, book=book, src=src, in_account=(t["key"], round(t["t_in"])) in acc, key=t["key"],
                         rr=t["rr"], strike=t["strike"], time_in=t["time_in"], time_out=t["time_out"], t_in=t["t_in"],
                         entry=t["entry"], exit=t["exit"], ret=float(t["ret_pct"]), hold_s=float(t["hold_s"]),
                         reason=str(t["reason"]).split(" (")[0], ep_type=t.get("ep_type"), dte0=bool(D and D["dte0"]),
                         best_prem_pct=100.0 * (float(t.get("best_prem") or t["entry"]) / t["entry"] - 1.0),
                         why=t.get("why"), facts=facts(t), g=None if g is None else g.astype(np.float32),
                         follow=None if g is None else follow(g, float(t["hold_s"])))
                rows.append(r)
    pickle.dump(rows, open(os.path.join(OUT, "trades.pkl"), "wb"))
    s = [r for r in rows if r["src"]]
    print(f"days {len(days())}; trades kept {len(rows)}; from the two source books {len(s)} "
          f"(pullback {sum(r['book'] == 'apex_edge' for r in s)}, ORB {sum(r['book'] == 'spot_orb45' for r in s)}); "
          f"without a quote path {nopath}; taken by the account {sum(r['in_account'] for r in s)}")
    print(f"facts per source trade: {int(np.median([len(r['facts']) for r in s]))}")


if __name__ == "__main__":
    main()
