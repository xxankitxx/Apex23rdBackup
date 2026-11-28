"""s16: the owner's design, tested the only honest way this data allows. "Each book will work under different weather
conditions and only when the past data suggests it is profitable under that scenario."
Day by day: on day D every (charter book, scenario cell) is scored on the days BEFORE D only (ask-in / bid-out
returns). A cell that passes the rule is switched on for day D; a charter book's trade is admitted to the live account
(behind the c20 books) when it falls in a switched-on cell of that book. The c20 pool is never filtered.
Three rules, fixed before the run:
  strict   >= 30 earlier trades on >= 4 days, mean >= +0.3 % a trade, days up >= 2 x days down, positive without its best day
  loose    >= 20 earlier trades on >= 3 days, mean >= +0.2 %, more days up than down
  book     the strict rule on the whole book (no scenario at all)
The first four sessions have too little history, so the comparison is on the sessions from the fifth on.
usage: py -3.13 -B -u s16_walkforward.py strict|loose|book   (one rule a run, to stay inside the time limit)"""
import pickle
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a14_gen2")
import common as C
import numpy as np
import pandas as pd

lab = C.lab
OUT = r"D:\ApexOptions\data\research\16nov\agents\a14_gen2"
RULE = sys.argv[1]
t00 = time.time()
d = pd.read_pickle(OUT + r"\o_cells.pkl")
DAYS = lab.DISCOVERY
di = {x: i for i, x in enumerate(DAYS)}
BOOKS = sorted(d.book.unique())
CELLS = list(C.SCEN)
# per (book, cell): arrays over the 13 days of trade count and ask-bid sum.  cell None = the whole book
d["di"] = d.day.map(di)
N, S = {}, {}
for c in [None] + CELLS:
    g = d if c is None else d[d["c_" + c].fillna(False).astype(bool)]
    a = g.groupby(["book", "di"]).ret_ab.agg(["size", "sum"])
    for (b, i), r in a.iterrows():
        N.setdefault((b, c), np.zeros(13))[i] = r["size"]
        S.setdefault((b, c), np.zeros(13))[i] = r["sum"]
print("tables built", round(time.time() - t00, 1), "s", flush=True)


def passes(n, s, rule):
    tr = n.sum()
    days = int((n > 0).sum())
    if tr == 0:
        return False
    sd = s[n > 0]
    mean, up, dn, wo = s.sum() / tr, int((sd > 0).sum()), int((sd < 0).sum()), s.sum() - sd.max()
    if rule == "loose":
        return tr >= 20 and days >= 3 and mean >= 0.2 and up > dn
    return tr >= 30 and days >= 4 and mean >= 0.3 and up >= 2 * dn and wo > 0


ON = {}
for i, day in enumerate(DAYS):
    ON[day] = set()
    if i < 4:
        continue
    for (b, c), n in N.items():
        if (RULE == "book") != (c is None):
            continue
        if passes(n[:i], S[(b, c)][:i], RULE):
            ON[day].add((b, c))
print(f"rule '{RULE}': cells switched on, by day")
for day in DAYS[4:]:
    v = sorted(ON[day], key=str)
    print(f"  {day[5:]}: {len(v)}  " + ", ".join(f"{b}/{c}" if c else b for b, c in v[:16]) + (" ..." if len(v) > 16 else ""), flush=True)


def admit_day(day):
    on = {}
    for b, c in ON[day]:
        on.setdefault(b, []).append(c)

    def admit(trig, m, t, taken, books):
        b = m["book"]
        if b in C.LIVE:
            return None
        cs = on.get(b)
        if not cs:
            return "no scenario of this book is switched on today"
        if None in cs:
            return None
        w = t.get("weather_trig") or {}
        return None if any(C.in_cell(c, w) for c in cs) else "outside the switched-on scenarios"
    return admit, sorted(on)


base = C.base()
test_days = DAYS[4:]
res = {}
for day in test_days:
    adm, bks = admit_day(day)
    res[day] = lab.account(members=C.LIVE + bks, admit=adm, days=[day])[day] if bks else base[day]
c = lab.compare(res, {x: base[x] for x in test_days}, show=False, n_perm=5000)
tr = [t for x in res for t in res[x]["trades"] if t["src"] not in C.LIVE]
own = {}
for t in tr:
    own[t["src"]] = own.get(t["src"], 0) + 1
ratio = {x: 100.0 * ((1 + res[x]["ret_day_pct"] / 100.0) / (1 + base[x]["ret_day_pct"] / 100.0) - 1.0) for x in test_days}
print(f"\nbaseline on the nine test sessions {sum(base[x]['ret_day_pct'] for x in test_days):+.1f}")
print(f"rule '{RULE}': account sum {sum(res[x]['ret_day_pct'] for x in test_days):+.1f}; new - old {c['sum_diff']:+.1f}, better {c['better']}, "
      f"worse {c['worse']}, same {c['same']}, sign-flip p {c['p_signflip']:.3f}; added trades {len(tr)} "
      f"({sum(1 for t in tr if t['pnl_rs'] > 0)} winners, {sum(1 for t in tr if t['pnl_rs'] < 0)} losers)")
print("   diff by day:  " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in c["by_day"].items()))
print("   ratio by day: " + "  ".join(f"{x[5:]} {v:+.1f}" for x, v in ratio.items()) + f"   sum {sum(ratio.values()):+.1f}")
print("   added trades by book:", dict(sorted(own.items(), key=lambda kv: -kv[1])))
with open(OUT + rf"\o_wf_{RULE}.pkl", "wb") as fh:
    pickle.dump({"on": ON, "by_day": c["by_day"], "ratio": ratio, "own": own}, fh)
print("seconds", round(time.time() - t00, 1))
