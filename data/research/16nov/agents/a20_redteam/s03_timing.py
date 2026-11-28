"""s03: how fast is lab.account(), and what does the pool look like per day (pool trades, distinct trigger seconds)."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab

t0 = time.time(); B = lab.books_by_day(); print("load", round(time.time() - t0, 2))
t0 = time.time(); base = lab.account(); print("account()", round(time.time() - t0, 3)); s = lab.summary(base, show=True)
t0 = time.time()
for _ in range(5):
    lab.account()
print("5x account()", round(time.time() - t0, 3))
for day in sorted(B):
    trs = [(t.get("trigger_t") or t["t_in"], n) for n in lab.LIVE_POOL for t in B[day].get(n, {}).get("trades", [])]
    secs = sorted({int(x[0]) for x in trs})
    print(day, "pool trades", len(trs), "distinct trigger seconds", len(secs), "account trades", base[day]["n"], base[day]["counts"])
t = B["2026-11-16"]["c20_9y"]["trades"][0]
print({k: v for k, v in t.items() if k != "weather_trig"})
w = t["weather_trig"]
print(len(w), "items; None count", sum(1 for v in w.values() if v is None))
# same-trigger photographs across the pool books: identical?
day = "2026-11-09"
by = {}
for n in lab.LIVE_POOL:
    for t in B[day][n]["trades"]:
        by.setdefault(int(t["trigger_t"]), []).append((n, t))
k = 0
for sec, lst in sorted(by.items()):
    if len(lst) >= 2 and k < 3:
        k += 1
        a, b = lst[0][1]["weather_trig"], lst[1][1]["weather_trig"]
        diff = [x for x in a if a.get(x) != b.get(x)]
        print(sec, [x[0] for x in lst], "items that differ between two pool books at the same trigger:", len(diff), diff[:40])
