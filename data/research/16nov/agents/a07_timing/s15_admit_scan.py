"""s15: 'more books when the account is idle', by the CLOCK and the CALENDAR.

Every shadow book (not an account, not the live pool, not a c20 twin of the same entry) is put BEHIND the live pool
(lowest priority: it trades only when the account is flat and no c20 book fires that second), in five placements:
    any     any time
    h1      only before 10:15            (mins_open < 60)
    mid     only 10:15-13:30             (60 <= mins_open < 255)
    aft     only from 13:30 on           (mins_open >= 255)
    first   AHEAD of the pool, any time  (to see what priority does; reported, never proposed from this alone)
Day results are separable, so the calendar scenarios (all days / expiry / normal / the session before expiry / far
normal days) are sums of the per-day differences of the same simulation: no extra runs.
Output: admit_scan.pkl  {(book, placement): {"diff": {day: pct}, "taken": {day: n}, "wins": {day: n}}}
Run in chunks:  py -3.13 -B s15_admit_scan.py <chunk> <of>
"""
import sys, time, pickle, os
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a07_timing")
import lab, tlib
OUT = r"D:\ApexOptions\data\research\16nov\agents\a07_timing\admit_scan.pkl"
chunk, of = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
bt = lab.books_table()
cand = [r.book for r in bt.itertuples() if r.family not in ("account", "c20", "c20_twin") and not r.in_live_pool]
cand = [b for i, b in enumerate(sorted(cand)) if i % of == chunk]
base = lab.account()
res = pickle.load(open(OUT, "rb")) if os.path.exists(OUT) else {}


def clock(lo, hi, book):
    def admit(trig, m, t, taken, books):
        if m["book"] != book:
            return None
        mo = tlib.sod(trig) / 60.0
        return None if lo <= mo < hi else "outside its clock window"
    return admit


t0 = time.time()
for b in cand:
    runs = {"any": lab.account(members=lab.LIVE_POOL + [b]),
            "h1": lab.account(members=lab.LIVE_POOL + [b], admit=clock(0, 60, b)),
            "mid": lab.account(members=lab.LIVE_POOL + [b], admit=clock(60, 255, b)),
            "aft": lab.account(members=lab.LIVE_POOL + [b], admit=clock(255, 1e9, b)),
            "first": lab.account(members=[b] + lab.LIVE_POOL)}
    for pl, r in runs.items():
        res[(b, pl)] = {"diff": {d: r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in r},
                        "taken": {d: sum(1 for t in r[d]["trades"] if t["src"] == b) for d in r},
                        "wins": {d: sum(1 for t in r[d]["trades"] if t["src"] == b and t["pnl_rs"] > 0) for d in r},
                        "ret_sum": {d: sum(float(t["ret_pct"]) for t in r[d]["trades"] if t["src"] == b) for d in r}}
pickle.dump(res, open(OUT, "wb"))
print(f"chunk {chunk}/{of}: {len(cand)} books x 5 placements in {time.time() - t0:.0f} s; total stored {len(res)}")
