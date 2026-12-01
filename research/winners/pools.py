"""1 Dec (owner: "My previous code which had c20_9y book running ... performed much better"): which pool makes the
account the most money on the recorded days.

No replay. The account only mirrors its pool books (their trigger, fill and exit), so its day follows from the books'
recorded trades: apex/conductor/account_sim.simulate_day, the same walk the tests hold equal to the engine. Two sets
of book trades are used:
  replay  data/replay/batch/today28_<day> (doc 119: today's code on the 26 counted tapes; every book ran every day)
  live    data/paper/<day>.json (what each book really did that day with live fills; books exist from different dates)

The pullback and opening-range books keep the account's falling-knife refusal (the two others are off, as live since
1 Dec). c20_9y is taken as it trades, with no refusal, unless a candidate says otherwise.

    py -3.13 research/winners/pools.py            -> out/pools.txt"""
import copy
import glob
import json
import os
import sys

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT)
from apex.conductor import account_sim as AS                              # noqa: E402
from apex.engine import conductor as cond                                 # noqa: E402

cond.REGIME_V2_FROM = cond.REGIME_V3_FROM = cond.REGIME_V4_FROM = "2026-10-01"                  # today's rule on every day (this process only)
cond.VETO_OFF = frozenset({"vwap", "blowoff"})
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BOOKS = ("c20_9y", "apex_edge", "spot_orb45")
C, E, O = ({"book": "c20_9y", "tier": 1}, {"book": "apex_edge", "tier": 1}, {"book": "spot_orb45", "tier": 1})

# name -> (members on a normal day, members on an expiry day, c20 chop sieve on?)
CAND = {
    "today: opening-range + pullback, every day":            ([O, E], [O, E], False),
    "c20_9y alone, every day":                               ([C], [C], False),
    "c20_9y first, then opening-range + pullback":           ([C, O, E], [C, O, E], False),
    "opening-range + pullback first, then c20_9y":           ([O, E, C], [O, E, C], False),
    "expiry day: c20_9y alone; other days: today's two":     ([O, E], [C], False),
    "expiry day: all three; other days: today's two":        ([O, E], [C, O, E], False),
    "expiry day: c20_9y alone; other days: all three":       ([C, O, E], [C], False),
    "c20_9y first + the two, c20 with its old chop sieve":   ([C, O, E], [C, O, E], True),
    "THE LIVE RULE from 2 Dec (V4), through regime_admit":   ([C, O, E], [C, O, E], "real"),
}


def admit_for(day, sieve):
    def admit(trig, m, t, closed, books):
        if sieve == "real":                                               # the engine's own function, V4 in force
            return cond.regime_admit(day, m, t, closed=closed, now_s=trig)
        if m["book"] == "c20_9y":
            if sieve is True:
                w = t.get("weather_trig") or {}
                er = cond._finite_float(w, "er60", "eff_ratio")
                if er is not None and er < 0.08:
                    return "chop sieve"
            return None
        return cond.regime_admit(day, m, t, closed=closed, now_s=trig)
    return admit


def is_expiry(day, books):
    for b in books.values():
        for t in b.get("trades") or []:
            if t.get("expiry"):
                return str(t["expiry"]) == day
    return False


def load(kind):
    days = {}
    if kind == "replay":
        R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
        files = [(d, os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json"))
                 for d in sorted(R["days"]) if d != "2026-10-19"]
    else:
        files = [(os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))]
    for d, p in files:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if kind == "live" and not all(isinstance(J.get(b), dict) for b in BOOKS):
            continue                                                      # a day on which one of the three did not exist
        days[d] = {b: {"trades": [t for t in copy.deepcopy(J[b].get("trades") or []) if t.get("exit") is not None]}
                   for b in BOOKS if isinstance(J.get(b), dict)}
    return days


def run(days, lines):
    def P(s=""):
        print(s); lines.append(s)
    exp = {d: is_expiry(d, b) for d, b in days.items()}
    P(f"    {len(days)} days ({sum(exp.values())} expiry: {' '.join(d[5:] for d in days if exp[d])})")
    res = {}
    for name, (norm, ex, sieve) in CAND.items():
        rows = {}
        for d, books in days.items():
            mem = ex if exp[d] else norm
            order = {m["book"]: i for i, m in enumerate(mem)}
            rows[d] = AS.simulate_day(d, books, mem, order, admit=admit_for(d, sieve))
        res[name] = rows
        r = [x["ret_day_pct"] for x in rows.values()]
        n = sum(x["n"] for x in rows.values()); w = sum(x["wins"] for x in rows.values())
        rx = [rows[d]["ret_day_pct"] for d in days if exp[d]]; rn = [rows[d]["ret_day_pct"] for d in days if not exp[d]]
        srt = sorted(r, reverse=True)
        P(f"    {name:54s} day sum {sum(r):+8.1f} (expiry {sum(rx):+7.1f}, other {sum(rn):+7.1f}); up {sum(x > 0 for x in r):2d} down "
          f"{sum(x < 0 for x in r):2d} flat {sum(x == 0 for x in r)}; worst {min(r):+6.1f}, best {max(r):+6.1f}; without its 3 best days "
          f"{sum(srt[3:]):+7.1f}; trades {n}, won {w}")
    return res, exp


def main():
    lines = []
    out = {}
    for kind, title in (("replay", "REPLAY of doc 119 (today's code on the recorded tapes)"),
                        ("live", "LIVE record (each book's real trades with live fills, days on which all three existed)")):
        print(title); lines.append(title)
        days = load(kind)
        res, exp = run(days, lines)
        out[kind] = {n: {d: v["ret_day_pct"] for d, v in rows.items()} for n, rows in res.items()}
        a, b = "today: opening-range + pullback, every day", "c20_9y first, then opening-range + pullback"
        lines.append(f"    day by day, '{a}' against '{b}':"); print(lines[-1])
        for d in days:
            s = f"      {d}{' EXPIRY' if exp[d] else '       '} {res[a][d]['ret_day_pct']:+7.1f} ({res[a][d]['n']:2d} trades)   {res[b][d]['ret_day_pct']:+7.1f} ({res[b][d]['n']:2d} trades)"
            print(s); lines.append(s)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "pools.txt"), "w", encoding="utf-8").write("\n".join(lines))
    json.dump(out, open(os.path.join(OUT, "pools.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
