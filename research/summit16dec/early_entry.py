"""16 Dec: would an early-entry book fill the account's gap? For each candidate book, its trades entered in a window while
the summit account (volatility rule off) was flat, on the 38 recorded days; a summit trade it would block is charged to it.
Hindsight count only, in % per trade (no compounding). Read-only, idle priority."""
import ctypes, json, os, pickle, time
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
O = json.load(open(os.path.join(HERE, "ivoff.json"))); acc = {}
for r in O["summit_iv_off"]["refill"]["rows"]: acc.setdefault(r["day"], []).append(r)
D = pickle.load(open(os.path.join(HERE, "..", "conductors13dec", "trades_full.pkl"), "rb"))
try: N = pickle.load(open(os.path.join(HERE, "..", "best15dec", "akit_newdays.pkl"), "rb"))
except Exception: N = {}
DAYS = sorted(acc_d for acc_d in set(D) | set(N) if acc_d >= "2026-10-21"); DAYS = [d for d in DAYS if d <= "2026-12-15"]
sod = lambda t: (float(t) + 19800) % 86400
def ret(t): return 100 * (float(t["exit"]) / float(t["entry"]) - 1)
def books(d): return ((D.get(d) or N.get(d) or {}).get("books") or {})
CANDS = ["edge_breakout", "adv_expand", "spot_ft_prem10", "c20_9t", "t28_all"]
WIN = {"09:15-10:00": (9.25, 10.0), "09:15-11:00": (9.25, 11.0), "all day": (9.25, 15.5)}
half = len(DAYS) // 2; out = {}
print("days", len(DAYS), DAYS[0], DAYS[-1], "| first half ends", DAYS[half - 1], "| present:", {b: sum(b in books(d) for d in DAYS) for b in CANDS})
for b in CANDS:
    for wn, (a, z) in WIN.items():
        for side in ("both", "PE", "CE"):
            rows = []
            for i, d in enumerate(DAYS):
                A = sorted(acc.get(d, []), key=lambda r: r["t_in"]); busy_until = 0.0; blocked = set()
                for t in sorted(books(d).get(b) or [], key=lambda t: t["t_in"]):
                    if t.get("exit") is None or t.get("adjustment"): continue
                    if not (a * 3600 <= sod(t["t_in"]) < z * 3600) or (side != "both" and t["rr"] != side): continue
                    ti, to = float(t["t_in"]), float(t["t_out"])
                    if ti < busy_until: continue                                   # holding an added trade already
                    if any(float(r["t_in"]) <= ti < float(r["t_out"]) and j not in blocked for j, r in enumerate(A)): continue   # account is in a trade
                    cost = 0.0
                    for j, r in enumerate(A):
                        if j not in blocked and ti <= float(r["t_in"]) < to: blocked.add(j); cost += r["ret_pct"]
                    rows.append((i < half, ret(t), cost)); busy_until = to
            def s(x): return (len(x), sum(r[1] <= 0 for r in x), round(sum(r[1] for r in x), 1), round(sum(r[2] for r in x), 1), round(sum(r[1] - r[2] for r in x), 1))
            out[f"{b}|{wn}|{side}"] = {"all": s(rows), "first_half": s([r for r in rows if r[0]]), "second_half": s([r for r in rows if not r[0]])}
json.dump(out, open(os.path.join(HERE, "early_entry.json"), "w"), indent=1)
print("book | window | side :: (added trades, lost, their sum %, blocked summit trades' sum %, NET %) all / first half / second half")
for k, v in out.items(): print(f"{k:38s} {v['all']} / {v['first_half']} / {v['second_half']}")
print("secs", round(time.time() - t0))
