"""s14: the owner's design tested with no look-ahead: 'a book trades only in the scenario where its PAST data says it
is profitable'. For each spot book and each day from the 5th session on, the scenario is chosen from the book's own
trades on EARLIER days only (one fixed recipe, written before running): among the 20 photograph/clock scenarios with
>= 20 past trades on >= 3 past days and a positive past sum without its best past day, take the one with the highest
past mean return per trade; none eligible -> the book is not admitted that day. Then the account is run for that day
with the book behind the live pool under that scenario."""
import sys, json
from harness import *
import pandas as pd
B = lab.books_by_day()
DAYS = lab.DISCOVERY
PHOTO_CONDS = {k: v for k, v in CONDS.items() if not k.startswith("idle")}
b0 = base()

def past_stats(book, days, f):
    by = {}
    for d in days:
        for t in B[d].get(book, {}).get("trades", []):
            w = t.get("weather_trig") or {}
            trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
            try:
                ok = f(w, trig, [])
            except (KeyError, TypeError):
                ok = False
            if ok:
                by.setdefault(d, []).append(t["ret_pct"])
    n = sum(len(v) for v in by.values())
    sums = [sum(v) for v in by.values()]
    return n, len(by), (sum(sums) if sums else 0.0), ((sum(sums) - max(sums)) if sums else 0.0)

def choose(book, days):
    best = None
    for cn, f in PHOTO_CONDS.items():
        n, nd, s, s_nb = past_stats(book, days, f)
        if n >= 20 and nd >= 3 and s_nb > 0:
            m = s / n
            if best is None or m > best[1]:
                best = (cn, m, n, nd)
    return best

tot = {}
print(f"{'book':26s} " + " ".join(f"{d[5:]:>18s}" for d in DAYS[4:]) + "   total d   better/worse  add n W/L sum")
for book in SPOT:
    line, diffs, addn, addw, adds = [], [], 0, 0, 0.0
    for i in range(4, len(DAYS)):
        d = DAYS[i]
        ch = choose(book, DAYS[:i])
        if ch is None:
            line.append(f"{'-':>18s}"); diffs.append(0.0); continue
        r = lab.account(members=lab.LIVE_POOL + [book], admit=make_admit({book: PHOTO_CONDS[ch[0]]}), days=[d])
        diff = r[d]["ret_day_pct"] - b0[d]["ret_day_pct"]
        add = [t for t in r[d]["trades"] if t["src"] == book]
        addn += len(add); addw += sum(1 for t in add if t["pnl_rs"] > 0); adds += sum(t["ret_pct"] for t in add)
        diffs.append(diff)
        line.append(f"{ch[0][:11]:>11s} {diff:+6.0f}")
    tot[book] = {"sum": round(sum(diffs), 1), "better": sum(v > 1e-9 for v in diffs), "worse": sum(v < -1e-9 for v in diffs), "add_n": addn, "add_W": addw,
                 "add_sum": round(adds, 1), "noBest": round(sum(diffs) - max(diffs), 1)}
    print(f"{book:26s} " + " ".join(line) + f"   {sum(diffs):+7.1f}   {tot[book]['better']}/{tot[book]['worse']}   {addn} {addw}/{addn - addw} {adds:+.1f}")
json.dump(tot, open("s14_walkforward.json", "w"), indent=1)
print("\nbase account on the same 9 days:", round(sum(b0[d]["ret_day_pct"] for d in DAYS[4:]), 1))
print("books with a positive walk-forward total:", sum(1 for v in tot.values() if v["sum"] > 0), "of", len(tot))
