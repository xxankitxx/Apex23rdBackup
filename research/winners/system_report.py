"""3 Dec 2026 (owner: "a report in tabular format as to how this system would have performed compared to other books
on all taped data").

THE SYSTEM = the account as it stands from 3 Dec: ts_c20_9y (leader, same-side rule) + spot_orb45 + apex_edge +
noise_brk (last), through the engine's own admission (conductor.regime_admit) with today's rule on every day.
No replay is run: apex/conductor/account_sim walks the books' recorded trades.
  26 days   doc 119 full-engine replay (today's code, every book every day): data/replay/batch/today28_<day>
  3 days    30 Nov, 1 Dec, 2 Dec: the live paper files (real fills)
  noise_brk did not exist in either set before 2 Dec: its trades are the fastlab walk of the real book over the tape
  (another fill model; 2 Dec uses its live trades).
Each day starts from Rs 1,00,000, all-in; a day's % is compounded over its trades; "sum" adds the days' %.
In-sample throughout.

    py -3.13 research/winners/system_report.py <noise_brk fastlab pkl>      -> out/system_report.txt, .json"""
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
from apex.conductor import account_sim as AS                              # noqa: E402
from apex.engine import conductor as cond, rules                          # noqa: E402
import pools                                                              # noqa: E402,F401  (V4 on every day, two refusals off)
import addbook                                                            # noqa: E402

cond.REGIME_NOISE_FROM = cond.SAME_SIDE_FROM = "2026-10-01"               # today's rule on every day (this process only)
OUT = pools.OUT
REG = rules.register_rules()
LEAD = cond.REGIME_V4_LEAD
FOUR = (LEAD, "spot_orb45", "apex_edge", "noise_brk")
LIVE_EXTRA = ("2026-11-30", "2026-12-01", "2026-12-02")


def noise_trades(day, fl, expiry):
    y, m, d = (int(x) for x in day.split("-"))
    t0 = datetime(y, m, d, 9, 15, 0, tzinfo=config.IST).timestamp()
    out = []
    for t in fl.get(day) or []:
        out.append({"key": f"NIFTY|OPT|{expiry}|{int(t['K'])}|{t['side']}", "strike": float(t["K"]), "rr": t["side"], "expiry": expiry,
                    "trigger_t": t0 + t["i_in"] - 1, "t_in": t0 + t["i_in"], "t_out": t0 + t["i_out"], "entry": float(t["e"]),
                    "exit": float(t["x"]), "qty": 65, "ret_pct": float(t["ret"]), "pnl_rs": (t["x"] - t["e"]) * 65,
                    "reason": str(t["why"]), "why": str(t.get("tag") or ""), "delta_in": 0.55, "weather_trig": {"delta": 0.55}})
    return out


def load(fl):
    addbook.THREE = (LEAD, "spot_orb45", "apex_edge")
    days = {d: ("replay", b) for d, b in addbook.load("replay").items()}
    for d, b in addbook.load("live").items():
        if d in LIVE_EXTRA:
            days[d] = ("live", b)
    for d, (src, books) in days.items():
        if "noise_brk" not in books:
            exp = next((t.get("expiry") for b in books.values() for t in b["trades"] if t.get("expiry")), None)
            books["noise_brk"] = {"trades": noise_trades(d, fl, exp) if exp else []}
    return dict(sorted(days.items()))


def account(day, books, names, same_side=True):
    cond.SAME_SIDE_FROM = "2026-10-01" if same_side else "9999-12-31"
    mem = [{"book": n, "tier": 1} for n in names]
    return AS.simulate_day(day, copy.deepcopy({n: books[n] for n in names if n in books}), mem,
                           {n: i for i, n in enumerate(names)}, reg=REG,
                           admit=lambda trig, m, t, closed, bk: cond.regime_admit(day, m, t, closed=closed, now_s=trig))


def alone(books, n):
    tr = sorted((books.get(n) or {}).get("trades") or [], key=lambda t: t.get("t_in") or 0)
    c = 1.0
    for t in tr:
        c *= 1.0 + float(t.get("ret_pct") or 0.0) / 100.0
    return 100.0 * (c - 1.0), len(tr), sum(1 for t in tr if float(t.get("ret_pct") or 0.0) <= 0)


def row(per):
    """per: {day: (day %, trades, losing)}"""
    v = list(per.values())
    return dict(sum=sum(x[0] for x in v), n=sum(x[1] for x in v), lose=sum(x[2] for x in v),
                up=sum(x[0] > 0 for x in v), down=sum(x[0] < 0 for x in v), flat=sum(x[0] == 0 for x in v),
                worst=min(x[0] for x in v), best=max(x[0] for x in v), days=len(v))


def main():
    fl = pickle.load(open(sys.argv[1], "rb"))
    days = load(fl)
    systems = {
        "THE SYSTEM NOW (4 books, same-side rule)": lambda d, b: account(d, b, FOUR),
        "the same without the breakout book (2 Dec account)": lambda d, b: account(d, b, FOUR[:3]),
        "the 4 books without the same-side rule": lambda d, b: account(d, b, FOUR, same_side=False),
        "c20_9y leading the 4 books, no same-side rule": None,
    }
    res, per_day = {}, {}
    for name, f in systems.items():
        per = {}
        for d, (_src, books) in days.items():
            if f is None:
                bk = dict(books); bk[LEAD] = books.get("c20_9y") or {"trades": []}      # c20_9y's trades in the leader's row
                r = account(d, bk, FOUR, same_side=False)
            else:
                r = f(d, books)
            per[d] = (r["ret_day_pct"], r["n"], r["n"] - r["wins"])
        res[name] = row(per); per_day[name] = per
    names = sorted({n for _s, b in days.values() for n in b})
    books = {}
    for n in names:
        per = {d: alone(b, n) for d, (_s, b) in days.items() if n in b}
        if len(per) == len(days):
            books[n] = row(per); per_day[n] = per
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    def line(name, r):
        return (f"{name:52s} {r['sum']:+9.1f} {r['n']:6d} {r['lose']:6d} {100.0 * (1 - r['lose'] / r['n']) if r['n'] else 0:5.0f}%"
                f" {r['up']:4d} {r['down']:5d} {r['worst']:+8.1f} {r['best']:+8.1f}")
    P(f"{len(days)} days ({sum(s == 'replay' for s, _b in days.values())} replay, {sum(s == 'live' for s, _b in days.values())} live)")
    P(f"{'':52s} {'day sum':>9s} {'trades':>6s} {'losing':>6s} {'won':>6s} {'up':>4s} {'down':>5s} {'worst':>8s} {'best':>8s}")
    for n, r in res.items():
        P(line(n, r))
    P("")
    rank = sorted(books, key=lambda n: -books[n]["sum"])
    me = res["THE SYSTEM NOW (4 books, same-side rule)"]["sum"]
    P(f"books that ran on every day: {len(rank)}; books with a higher day sum than the system: {sum(books[n]['sum'] > me for n in rank)}")
    for k, n in enumerate(rank, 1):
        P(f"{k:3d} " + line(n, books[n])[:200])
    P("")
    P("day by day")
    cols = list(systems)[:2] + ["c20_9y", LEAD, "spot_orb45", "apex_edge", "noise_brk"]
    P("day        src    " + " ".join(f"{c[:14]:>14s}" for c in cols))
    for d, (src, _b) in days.items():
        P(f"{d} {src:6s} " + " ".join(f"{per_day[c][d][0]:+8.1f} ({per_day[c][d][1]:2d})" if c in per_day and d in per_day[c] else f"{'':14s}" for c in cols))
    open(os.path.join(OUT, "system_report.txt"), "w", encoding="utf-8").write("\n".join(lines))
    json.dump({"systems": res, "books": books, "per_day": {k: v for k, v in per_day.items() if k in cols or k in systems}},
              open(os.path.join(OUT, "system_report.json"), "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
