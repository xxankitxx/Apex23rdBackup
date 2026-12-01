"""1 Dec (evening): every trade of the three books the account mirrors (c20_9y, apex_edge, spot_orb45) on all recorded days, with
what was known at the trigger and the option's own bid and ask from five minutes BEFORE the entry to 15:20.

Owner, 1 Dec night: "check all the loss-making entries and also those entries which fell more than 5% after taking an
entry. Also, compare it with profit making entries ... for all days."

Days: the 26 counted days of the doc 119 replay (today's code on the tapes) and the live record of 30 Nov and 1 Dec.
1 Dec has no per-second quote arrays yet, so its trades carry their record only (no path).
Reads only; no replay. Writes research/losers/out/trades.pkl.

    py -3.13 research/losers/build.py"""
import json
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
from apex import fastlab as FL                                            # noqa: E402
import build as WB                                                        # noqa: E402  (facts())

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BOOKS = ("c20_9y", "apex_edge", "spot_orb45")
PRE = 300
T_END = FL.T_FLAT


def sources():
    R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
    out = [(d, "replay", os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json"))
           for d in sorted(R["days"]) if d != "2026-10-19"]
    last = out[-1][0]
    for d in ("2026-11-30", "2026-12-01"):
        p = os.path.join(ROOT, "data", "paper", f"{d}.json")
        if d > last and os.path.exists(p):
            out.append((d, "live", p))
    return out


def ffill(a):
    a = a.astype(float).copy(); last = np.nan
    for n in range(len(a)):
        if np.isfinite(a[n]):
            last = a[n]
        else:
            a[n] = last
    return a


def quotes(D, t):
    """(bid, ask, fwd, i0): arrays from PRE seconds before the entry second to 15:20; i0 = index of the entry second."""
    if D is None:
        return None
    K = D["K"]; j = int(np.argmin(np.abs(K - float(t["strike"]))))
    if abs(K[j] - float(t["strike"])) > 1 or str(t.get("expiry")) != D["expiry"]:
        return None
    c = 0 if t["rr"] == "CE" else 1
    i = int(round(float(t["t_in"]) - D["t_open"]))
    if i < 0 or i >= T_END:
        return None
    a = max(i - PRE, 0)
    q = D["opt"][a:T_END + 1, j, c].astype(float)
    if np.isfinite(q[i - a:, 0]).mean() < 0.5:
        return None
    return dict(bid=ffill(q[:, 0]).astype(np.float32), ask=ffill(q[:, 1]).astype(np.float32),
                fwd=ffill(np.asarray(D["fwd"][a:T_END + 1], float)).astype(np.float32), i0=i - a)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for d, kind, p in sources():
        J = json.load(open(p, encoding="utf-8"))
        try:
            D = FL.load_day(d)
        except Exception:
            D = None
        for b in BOOKS:
            for t in (J.get(b) or {}).get("trades") or []:
                if t.get("exit") is None or t.get("ret_pct") is None:
                    continue
                keep = {k: t.get(k) for k in ("key", "rr", "strike", "expiry", "t_in", "t_out", "time_in", "time_out", "entry", "exit",
                                              "entry_bid", "entry_ask", "exit_bid", "exit_ask", "mid_in", "mid_out", "trigger_ltp",
                                              "trigger_t", "fill_slip", "fill_delay_s", "fut_in", "fut_out", "spot_in", "delta_in",
                                              "delta_out", "iv_in", "iv_out", "worst_pts", "best_prem", "peak_pts", "hold_s", "why",
                                              "ep_type", "dte_in", "regime", "weather_hold", "dir")}
                rows.append(dict(keep, day=d, kind=kind, book=b, ret=float(t["ret_pct"]), reason=str(t["reason"]).split(" (")[0],
                                 expiry_day=str(t.get("expiry")) == d, facts=WB.facts(t), advisors=t.get("advisors") or {},
                                 q=quotes(D, t)))
    pickle.dump(rows, open(os.path.join(OUT, "trades.pkl"), "wb"))
    for b in BOOKS:
        T = [r for r in rows if r["book"] == b]
        print(f"{b}: {len(T)} trades on {len(set(r['day'] for r in T))} days; with quote path {sum(r['q'] is not None for r in T)}; "
              f"won {sum(r['ret'] > 0 for r in T)}, lost {sum(r['ret'] <= 0 for r in T)}")


if __name__ == "__main__":
    main()
