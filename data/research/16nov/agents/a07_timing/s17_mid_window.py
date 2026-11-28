"""s17: the sceptic's checks on 'admit an older book behind the pool between 10:15 and 13:30'.
 1. the three CONTROL books (random entries, futures only, premium momentum) in the same placements: is it the window?
 2. the candidates' OWN trades by clock window and day type (all of them, not only the ones the account would take)
 3. the edges of the window: start 09:45..10:45, end 12:45..14:15 (16 windows) for four books: plateau or cliff?
 4. the taken trades, one by one, for spot_pb45 and t28_fill
 5. on top of V1 (the lead's refusal honoured)
Sims counted in the report: 4 books x 16 windows + 8.
"""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
from s13_honour_veto import v1
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
T = pd.read_csv(r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.csv")
base = lab.account()
CAND = ["spot_pb45", "t28_fill", "spot_dual_rg", "lvl_trail_rx_be"]

print("== 1. controls behind the pool, by placement (scenario all / normal / expiry) ==")
print(T[T.book.isin(["random_entry", "futures_only", "premium_momentum"]) & T.scen.isin(["all", "normal", "expiry"]) & (T.place != "first")]
      [["book", "place", "scen", "taken", "tdays", "wins", "own_ret", "sum", "exbest", "better", "worse"]].sort_values(["book", "scen", "place"]).to_string(index=False))

print("\n== 2. own trades of the candidates by clock window x day type (every own trade) ==")
df = lab.trades()
for b in CAND + ["c20_9y"]:
    g = df[df.book == b].copy(); g["ret"] = g.ret_pct
    g["win_"] = np.where(g.w_mins_open < 60, "1 before 10:15", np.where(g.w_mins_open < 255, "2 10:15-13:30", "3 from 13:30"))
    g["kind"] = np.where(g.expiry_day, "expiry", "normal")
    print(f"-- {b}: {len(g)} trades, sum {g.ret.sum():+.1f}"); print(tlib.grp(g, ["kind", "win_"]).to_string())


def clock(lo, hi, book, inner=None):
    def admit(trig, m, t, taken, books):
        if m["book"] != book:
            return inner(trig, m, t, taken, books) if inner else None
        mo = tlib.sod(trig) / 60.0
        return None if lo <= mo < hi else "outside its clock window"
    return admit


print("\n== 3. window edges (account change vs the live account; better/worse days) ==")
for b in CAND:
    rows = []
    for lo in (30, 45, 60, 75, 90):
        row = {"start": f"{9 + (15 + lo) // 60:02d}:{(15 + lo) % 60:02d}"}
        for hi in (210, 240, 255, 285, 300):
            r = lab.account(members=lab.LIVE_POOL + [b], admit=clock(lo, hi, b))
            c = lab.compare(r, base, n_perm=200, show=False)
            n = sum(1 for d in r for t in r[d]["trades"] if t["src"] == b)
            row[f"end {9 + (15 + hi) // 60:02d}:{(15 + hi) % 60:02d}"] = f"{c['sum_diff']:+.0f} ({c['better']}/{c['worse']}) n{n}"
        rows.append(row)
    print(f"-- {b}"); print(pd.DataFrame(rows).to_string(index=False))

print("\n== 4. the taken trades ==")
for b in ("spot_pb45", "t28_fill"):
    r = lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, b))
    s, c = tlib.show_cmp(f"{b} behind the pool 10:15-13:30", r, base, verbose=True)
    lab.compare(r, base)
    for d in sorted(r):
        own = [t for t in r[d]["trades"] if t["src"] == b]
        lost = {(t["src"], t["time_in"]) for t in base[d]["trades"]} - {(t["src"], t["time_in"]) for t in r[d]["trades"]}
        if own or lost:
            print(f"   {d}: " + "; ".join(f"{t['time_in']}-{t['time_out']} {t['rr']} {float(t['ret_pct']):+.1f}%" for t in own) + (f"   | c20 trades displaced: {sorted(lost)}" if lost else ""))

print("\n== 5. on top of V1 ==")
rv = lab.account(admit=v1())
tlib.show_cmp("V1 alone", rv, base)
for b in CAND:
    r = lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, b, inner=v1()))
    tlib.show_cmp(f"V1 + {b} 10:15-13:30 (vs live)", r, base, verbose=True)
    c = lab.compare(r, rv, n_perm=2000, show=False)
    print(f"      vs V1 alone: {c['sum_diff']:+.1f}, better {c['better']}, worse {c['worse']}")
