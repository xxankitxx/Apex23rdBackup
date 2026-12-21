"""16 Dec: what the day's best books traded, against the account's five. Read-only, idle priority."""
import ctypes, json, os, time
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)
ROOT = r"D:\ApexOptions"; hm = lambda t: time.strftime("%H:%M", time.gmtime(float(t) + 19800))
J = json.load(open(os.path.join(ROOT, "data", "paper", "2026-12-16.json"), encoding="utf-8")); print("as of", time.strftime("%H:%M:%S"))
TOP = ["edge_breakout", "spot_ft_prem10", "spot_dc12_t12_first", "adv_expand", "s03_recruit"]; OWN = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"]
def ret(t): return 100 * (float(t["exit"]) / float(t["entry"]) - 1)
# the future through the day, from every book's entries
pts = sorted((float(t["t_in"]), float(t.get("fut_in") or 0)) for b, x in J.items() if isinstance(x, dict) for t in x.get("trades") or [] if t.get("fut_in"))
by = {}
for t, f in pts: by.setdefault(hm(t)[:2] + ":" + ("00" if hm(t)[3:] < "30" else "30"), []).append(f)
print("future by half hour (first, low, high):", {k: (round(v[0]), round(min(v)), round(max(v))) for k, v in sorted(by.items())})
for b in TOP + OWN:
    tr = [t for t in (J[b].get("trades") or []) if t.get("exit") is not None and not t.get("adjustment")]
    for side in ("CE", "PE"):
        s = [t for t in tr if t["rr"] == side]
        if s: print(f"{b:20s} {side} n {len(s):3d} lost {sum(ret(t) <= 0 for t in s):3d} sum% {sum(ret(t) for t in s):+7.1f} best {max(ret(t) for t in s):+6.1f} worst {min(ret(t) for t in s):+6.1f} avg hold min {sum(float(t['t_out'])-float(t['t_in']) for t in s)/len(s)/60:5.1f}")
    if b in TOP[:2] + [TOP[3]] + OWN:
        for t in sorted(tr, key=lambda t: t["t_in"]): print("     ", hm(t["t_in"]), hm(t["t_out"]), t["rr"], int(t["strike"]), f"{float(t['entry']):.2f}->{float(t['exit']):.2f} {ret(t):+6.1f}%", "dte", t.get("dte_in"), "exp", t.get("expiry"), str(t.get("reason"))[:30])
# all books: by entry hour and side, how the day's trades went
agg = {}
for b, x in J.items():
    if not isinstance(x, dict) or b.startswith("conductor"): continue
    for t in x.get("trades") or []:
        if t.get("exit") is None or t.get("adjustment"): continue
        k = (hm(t["t_in"])[:2], t["rr"]); a = agg.setdefault(k, [0, 0, 0.0]); a[0] += 1; a[1] += ret(t) > 0; a[2] += ret(t)
print("all books by entry hour and side (n, won, avg %):", {k: (v[0], v[1], round(v[2] / v[0], 1)) for k, v in sorted(agg.items())})
