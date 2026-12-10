"""10 Dec 2026 (owner: "how would this system have performed if it started with 1 lac and kept going all-in in every
trade starting from the time it was taping ... show me all the trades").

THE SYSTEM = the live account as it stands: ts_c20_9y (leader, same-side rule) + spot_orb45 (10 % premium stop) +
apex_edge + noise_brk, through the engine's own admission (conductor.regime_admit), today's rule on every day.
No replay is run. Three kinds of day:
  replay   21 Oct - 27 Nov (26 days): the doc 119 full-engine replay's book trades, walked by account_sim
           (research/winners/system_report.py); the opening-range book's 10 % stop is applied on the recorded quotes
           (research/winners/orb_stop.py); noise_brk's trades are the REAL book stepped over the recorded second
           rows (apex.fastlab.play, kept in out/noise_fl.pkl; the book did not exist before 2 Dec)
  rebuilt  30 Nov - 2 Dec (3 days): the same walk over the books' LIVE trades (the account then held other books)
  live     3 Dec onward: the account's own live paper trades, as they happened
One capital, carried from trade to trade and day to day: whole lots of 65, all-in, no charges.

    py -3.13 research/winners/compound_report.py      -> out/compound_report.json"""
import copy
import glob
import json
import os
import pickle
import sys
from datetime import datetime

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apex import config                                                    # noqa: E402
import system_report as SR                                                 # noqa: E402
import orb_stop as OS                                                      # noqa: E402

LOT = 65
START = 100000.0
LIVE_FROM = "2026-12-03"
STOP_REWALK_TO = "2026-12-01"          # the 10 % stop was live from 2 Dec


def hms(ts):
    return datetime.fromtimestamp(float(ts), config.IST).strftime("%H:%M:%S")


def row(day, src, t, book):
    return dict(day=day, src=src, book=book, strike=int(float(t["strike"])), rr=t["rr"], entry=float(t["entry"]), exit=float(t["exit"]),
                t_in=float(t["t_in"]), time_in=t.get("time_in") or hms(t["t_in"]),
                time_out=t.get("time_out") or (hms(t["t_out"]) if t.get("t_out") else ""),
                reason=str(t.get("reason") or ""), expiry=t.get("expiry"))


def noise_walk():
    """{day: trades} of the real noise_brk book on every day before it existed live, by apex.fastlab.play."""
    path = os.path.join(SR.OUT, "noise_fl.pkl")
    if os.path.exists(path):
        return pickle.load(open(path, "rb"))
    from apex import fastlab as FL
    fl = {}
    for d in FL.days():
        if d >= "2026-12-02":
            continue
        D = FL.load_day(d)
        fl[d] = FL.play(D, FL.live_day(D), "noise_brk") if D is not None else []
    pickle.dump(fl, open(path, "wb"))
    return fl


def build():
    days = SR.load(noise_walk())
    out, changed = [], []
    for d, (src, books) in days.items():
        if d >= LIVE_FROM:
            continue
        b = copy.deepcopy(books)
        if d <= STOP_REWALK_TO:
            for n, t in enumerate(b.get("spot_orb45", {}).get("trades", [])):
                u, ch, how = OS.stopped(d, t, 10.0)
                if ch:
                    b["spot_orb45"]["trades"][n] = u
                    changed.append((d, t.get("time_in"), float(t["ret_pct"]), float(u["ret_pct"]), how))
        r = SR.account(d, b, SR.FOUR)
        for t in sorted(r["trades"], key=lambda x: x["t_in"]):
            out.append(row(d, "replay" if src == "replay" else "rebuilt", t, t.get("src") or t.get("book")))
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json"))):
        d = os.path.basename(p)[:10]
        if d < LIVE_FROM:
            continue
        J = json.load(open(p, encoding="utf-8"))
        for t in sorted((J.get("conductor") or {}).get("trades") or [], key=lambda x: x["t_in"]):
            if t.get("exit") is None:
                continue
            out.append(row(d, "live", t, t.get("src") or t.get("book")))
    return out, changed


def compound(trades, cost_pct=0.0, whole_lots=True):
    cap, rows = START, []
    for t in trades:
        lots = int(cap // (t["entry"] * LOT)) if whole_lots else cap / (t["entry"] * LOT)
        pnl = lots * LOT * (t["exit"] - t["entry"]) - cost_pct / 100.0 * lots * LOT * t["entry"]
        rows.append(dict(t, lots=lots, cap_before=cap, pnl=pnl, cap_after=cap + pnl, ret=100.0 * (t["exit"] / t["entry"] - 1.0)))
        cap += pnl
    return rows


def main():
    trades, changed = build()
    rows = compound(trades)
    res = dict(start=START, lot=LOT, trades=rows, orb_changed=changed,
               final=rows[-1]["cap_after"],
               final_half_pct_cost=compound(trades, 0.5)[-1]["cap_after"],
               final_fractional=compound(trades, 0.0, False)[-1]["cap_after"])
    json.dump(res, open(os.path.join(SR.OUT, "compound_report.json"), "w", encoding="utf-8"), indent=1)
    days = {}
    for r in rows:
        days.setdefault(r["day"], []).append(r)
    for d, v in days.items():
        print(f"{d} {v[0]['src']:7s} trades {len(v):2d} lost {sum(x['pnl'] <= 0 for x in v):2d}  start {v[0]['cap_before']:16,.0f}  "
              f"day {100 * (v[-1]['cap_after'] / v[0]['cap_before'] - 1):+8.1f} %  end {v[-1]['cap_after']:16,.0f}")
    print(f"{len(rows)} trades, {len(days)} days; final {res['final']:,.0f}; with 0.5 % cost a trade {res['final_half_pct_cost']:,.0f}; "
          f"fractional lots {res['final_fractional']:,.0f}; ORB trades changed by the 10 % stop: {len(changed)}")


if __name__ == "__main__":
    main()
