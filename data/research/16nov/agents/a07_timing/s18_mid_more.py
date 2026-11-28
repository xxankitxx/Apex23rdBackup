"""s18: more checks on the 10:15-13:30 admission.
 1. the same book in every placement (any / before 10:15 / 10:15-13:30 / from 13:30 / ahead of the pool)
 2. by family x placement: how many books raise the account (books of one family share trades: read as ONE idea)
 3. flags on the candidates' taken trades (late_entry, fill delay) and leave-one-TRADE-out for spot_pb45
 4. two books together, with and without V1 (4 sims)
 5. how much of each clock window the live account is in a position at all (idle time)
 6. split halves and the days after these books stopped being champions
"""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
from s13_honour_veto import v1
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
T = pd.read_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.csv")
R = pickle.load(open(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.pkl", "rb"))
base = lab.account(); B = lab.books_by_day()
cols = ["book", "place", "scen", "taken", "tdays", "wins", "own_ret", "sum", "exbest", "better", "worse", "ok"]

print("== 1. the same book in every placement (scenario: all days) ==")
for b in ("spot_pb45", "t28_fill", "spot_dual_rg", "lvl_trail_rx_be", "t28_dur20", "orbfade", "n02_ctl_mr", "fade20", "fade60", "thr_sis"):
    print(T[(T.book == b) & (T.scen == "all")][cols].to_string(index=False, header=(b == "spot_pb45")))

print("\n== 2. family x placement, scenario all: books that raise the account / books, and the family's median change ==")
A = T[(T.scen == "all") & (T.taken > 0)]
g = A.groupby(["family", "place"]).agg(up=("sum", lambda s: int((s > 0).sum())), n=("sum", "size"), med=("sum", "median"))
g["txt"] = g.up.astype(str) + "/" + g.n.astype(str) + " (" + g.med.round(0).astype(int).astype(str) + ")"
print(g.txt.unstack().to_string())


def clock(lo, hi, bks, inner=None):
    def admit(trig, m, t, taken, books):
        if m["book"] not in bks:
            return inner(trig, m, t, taken, books) if inner else None
        mo = tlib.sod(trig) / 60.0
        return None if lo <= mo < hi else "outside its clock window"
    return admit


print("\n== 3. flags on the taken trades; leave one TRADE out ==")
for b in ("spot_pb45", "t28_fill"):
    r = lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, [b]))
    own = [(d, t) for d in sorted(r) for t in r[d]["trades"] if t["src"] == b]
    src = {(d, round(float(x["t_in"]), 3)): x for d in B for x in B[d][b]["trades"]}
    flags, delays = 0, []
    for d, t in own:
        x = src.get((d, round(float(t["t_in"]), 3)), {})
        flags += 1 if x.get("late_entry") else 0
        if x.get("trigger_t") is not None:
            delays.append(float(x["t_in"]) - float(x["trigger_t"]))
    print(f"{b}: taken {len(own)}; with late_entry flag {flags}; fill delay s: median {np.median(delays):.1f}, max {max(delays):.1f}; keys seen on a trade: {sorted(k for k in src[next(iter(src))].keys() if k != 'weather_trig')[:40]}")
b = "spot_pb45"
r = lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, [b]))
own = [(d, t) for d in sorted(r) for t in r[d]["trades"] if t["src"] == b]
print("spot_pb45 10:15-13:30, each taken trade removed in turn (the book's trade deleted, the account re-simulated):")
for d, t in own:
    ex = {d: {b: [x for x in B[d][b]["trades"] if round(float(x["t_in"]), 3) != round(float(t["t_in"]), 3)]}}
    r2 = lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, [b]), extra=ex)
    c = lab.compare(r2, base, n_perm=200, show=False)
    print(f"    without {d} {t['time_in']} ({float(t['ret_pct']):+.1f} %): account change {c['sum_diff']:+.1f}, better {c['better']}, worse {c['worse']}")

print("\n== 4. two books together (behind the pool, 10:15-13:30) ==")
rv = lab.account(admit=v1())
for nm, mem, adm in (("t28_fill then spot_pb45", ["t28_fill", "spot_pb45"], None), ("spot_pb45 then t28_fill", ["spot_pb45", "t28_fill"], None),
                     ("V1 + t28_fill then spot_pb45", ["t28_fill", "spot_pb45"], v1()), ("V1 + spot_pb45 then t28_fill", ["spot_pb45", "t28_fill"], v1())):
    r = lab.account(members=lab.LIVE_POOL + mem, admit=clock(60, 255, mem, inner=adm))
    tlib.show_cmp(nm, r, base, verbose=True)

print("\n== 5. the live account: share of each clock window spent IN a position ==")
rows = []
W = {"09:15-10:15": (0, 60), "10:15-13:30": (60, 255), "13:30-flat": (255, 365)}
for d in sorted(base):
    exp = d in lab.EXPIRY
    for nm, (lo, hi) in W.items():
        hi2 = min(hi, 345 if exp else 365)
        held = 0.0
        for t in base[d]["trades"]:
            a, z = tlib.sod(float(t["t_in"])) / 60.0, tlib.sod(float(t["t_out"])) / 60.0
            held += max(0.0, min(z, hi2) - max(a, lo))
        rows.append({"day": d, "kind": "expiry" if exp else "normal", "window": nm, "held_min": held, "len": hi2 - lo})
O = pd.DataFrame(rows)
g = O.groupby(["kind", "window"]).agg(held=("held_min", "sum"), total=("len", "sum")); g["in_position_%"] = (100 * g.held / g.total).round(0)
print(g.to_string())
print("16 Nov:", O[O.day == "2026-11-16"][["window", "held_min", "len"]].to_string(index=False))

print("\n== 6. halves, and the days from 3 Nov (after the spot / lvl / t28 books had stopped being champions) ==")
DAYS = lab.DISCOVERY
for b in ("spot_pb45", "t28_fill", "spot_dual_rg", "lvl_trail_rx_be", "t28_dur20"):
    d = R[(b, "mid")]["diff"]
    h1 = [d[x] for x in DAYS[:7]]; h2 = [d[x] for x in DAYS[7:]]; nov = [d[x] for x in DAYS if x >= "2026-11-03"]
    f = lambda v: f"{sum(v):+.0f} ({sum(x > 1e-9 for x in v)} better / {sum(x < -1e-9 for x in v)} worse of {len(v)})"
    print(f"   {b:18s} first 7 days {f(h1)} | last 6 days {f(h2)} | from 3 Nov {f(nov)}")
