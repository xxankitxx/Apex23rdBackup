"""471 older sessions (14 Nov 2024 to 16 Oct 2026) of the live pair in the bench's own form: old.pkl. Real one-minute option prices, 0.51 % costs."""
import sys, json, pickle, sqlite3, numpy as np
from datetime import date
sys.path.insert(0, "D:/ApexOptions/research/windays30dec"); import older as O
def mk(j):
    d, exp, q, _ = O.oneday(j); con = sqlite3.connect(O.DB, uri=True)
    sp = np.full(375, np.nan); st = np.full(375, np.nan); mem = {}
    for ts, c in con.execute("select ts,c from bars where kind='spot' and interval='1minute' and expiry='' and strike=0 and right='' and ts between ? and ?", (d + " 09:15", d + " 15:30")):
        m = int(ts[11:13]) * 60 + int(ts[14:16]) - 555
        if 0 <= m < 375: sp[m] = c
    for m in range(375):
        if not np.isfinite(sp[m]): continue
        k = float(round(sp[m] / 50) * 50)
        if k not in mem: mem[k] = [O.bars(con, exp, k, r, d)[0][:, 2] for r in ("call", "put")]
        st[m] = mem[k][0][m] + mem[k][1][m]
    P = [(t["i"], ("apex_edge", "spot_orb45")[n], t["rr"]) for n, b in enumerate(("apex_edge", "spot_orb45")) for t in j.get(b + ":path") or []]
    rows = [(i, b, rr, np.array([x[0] for x in o], "f4"), np.array([x[1] for x in o], "i4"), {}) for (i, b, rr), (i2, n, o) in zip(P, q)]
    assert all(a[0] == b[0] for a, b in zip(P, q)); return d, exp, sorted(rows, key=lambda x: (x[0], x[1])), sp, st
if __name__ == "__main__":
    from multiprocessing import Pool
    J = [j for j in map(json.loads, open(O.R + "live23dec/M/out2/hist.jsonl", encoding="utf-8")) if j["day"] < "2026-10-17" and "skip" not in j]
    with Pool(5) as P: Z = sorted(P.map(mk, J, chunksize=8), key=lambda z: z[0])
    D = {}; last = np.nan; days = [z[0] for z in Z]
    for n, (d, exp, rows, sp, st) in enumerate(Z):
        nxt = days[n + 1] if n + 1 < len(days) else ""; op = sp[np.isfinite(sp)]
        D[d] = dict(facts=dict(expiry=d == exp, eve=nxt == exp, weekday=date.fromisoformat(d).weekday(), gap=float(op[0] - last) if len(op) and np.isfinite(last) else None), spot=sp, straddle=st, rows=rows); last = op[-1] if len(op) else np.nan
    pickle.dump(dict(days=days, hidden=[], ex=None, data=D), open(O.R + "sweet50/old.pkl", "wb"))
    sys.path.insert(0, O.R + "sweet50"); import bench as B
    print(len(days), "expiry", sum(x["facts"]["expiry"] for x in D.values()), "eve", sum(x["facts"]["eve"] for x in D.values()), "straddle known", np.mean([np.isfinite(x["straddle"]).mean() for x in D.values()]).round(3)); print(B.line("pair, older sessions", B.stat(B.run(B.pair, "old"))))
