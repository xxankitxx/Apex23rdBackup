"""The lead, tested on data that played no part in finding it: 48 recorded sessions 21 Oct to 30 Dec, true second-by-second bid and ask.
One trade a day = the pair's first signal. (1) every day, (2) by days to expiry, the reading that held in both halves of the older years. Then the older years split the same way."""
import pickle, numpy as np, json
R = "D:/ApexOptions/research/"; T = pickle.load(open(R + "windays30dec/table.pkl", "rb")); NX = T["ex"]; DAYS = T["days"]; ex = [d for d in DAYS if T["W"][d]["exp"]] + ["2027-01-05"]
dte = {d: int(np.busday_count(d, min(e for e in ex if e >= d))) for d in DAYS}; first = {}; luck = {}
for r in T["real"]:
    if r[1] in ("apex_edge", "spot_orb45") and (r[0] not in first or r[3] < first[r[0]][3]): first[r[0]] = r
for r in T["luck"]: luck.setdefault(r[0], []).append(r)
def ln(v): v = np.array(v); return f"won {int((v>0).sum()):3} of {len(v):3} ({100*(v>0).mean():3.0f} %) {v.mean():+6.2f} a day, worst {v.min():+4.0f}, average loss {v[v<=0].mean() if (v<=0).any() else 0:+4.0f}"
grp = [("all days", lambda n: True), ("expiry day", lambda n: n == 0), ("eve", lambda n: n == 1), ("0-2 days to expiry", lambda n: n <= 2), ("3+ days to expiry", lambda n: n >= 3)]
Z = np.load(R + "windays30dec/older.npz", allow_pickle=True); J = {j["day"]: j for j in map(json.loads, open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8"))}; od = [int(np.busday_count(d, J[d]["exp"])) for d in Z["days"]]
for e in ("wait for +10, no stop", "wait for +10, stop -30", "wait for +8, no stop", "wait for +5, no stop", "own"):
    k = NX.index(e); o = Z["M"][list(Z["ex"]).index(e), 1]; h = len(o) // 2; print("\nONE TRADE A DAY,", e)
    for n, f in grp:
        v = [first[d][5][k][0] for d in DAYS if d in first and f(dte[d])]; c = [r[5][k][0] for d in DAYS if f(dte[d]) for r in luck[d]]; q = np.array([x for x, a in zip(o, od) if f(a) and np.isfinite(x)]); m = len(q) // 2
        se = q.std() / len(q) ** .5; print(f"  {n:20} RECENT {ln(v)} | random entries won {100*np.mean(np.array(c)>0):3.0f} % {np.mean(c):+.2f} | OLDER {ln(q)}, halves {q[:m].mean():+.2f} {q[m:].mean():+.2f}, range {q.mean()-1.64*se:+.2f} to {q.mean()+1.64*se:+.2f}")
