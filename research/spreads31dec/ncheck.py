"""three overnight iron flies by hand from the raw database; and the family before any cost"""
import sqlite3, night; from nsearch import *; from load import DB
if __name__ == "__main__":
    rows, days = load("older1"); by = {(r["day"], r["en"]): r for r in rows}; c = sqlite3.connect(DB, uri=True); done = 0
    for d in ("2025-03-24", "2025-09-10", "2025-12-04", "2026-05-07", "2026-08-06"):
        r = by.get((d, "15:15"))
        if r is None: continue
        nd = min(x[0] for x in days if x[0] > d); e = r["e"]; at = lambda k, rt, day, t: c.execute("select c from bars where kind='opt' and interval='1minute' and expiry=? and strike=? and right=? and ts<=? and ts>=? order by ts desc limit 1", (e, k, rt, f"{day} {t}:00", day)).fetchone()
        s = c.execute("select c from bars where kind='spot' and interval='1minute' and ts=?", (d + " 15:14:00",)).fetchone()[0]; k = round(s / 50) * 50; m = 0; miss = False
        for sg, kk, rt in ((-1, k, "call"), (-1, k, "put"), (1, k + 150, "call"), (1, k - 150, "put")):
            a, b = at(kk, rt, d, "15:15"), at(kk, rt, nd, "15:15")
            if a is None or b is None: miss = True; break
            a, b = a[0], b[0]; g = np.interp([a, b], GX, GY) / 2; en, x = a + sg * g[0], max(b - sg * g[1], .05); m += sg * (x - en) * 130
            for v, buy in ((en * 130, sg > 0), (x * 130, sg < 0)): m -= 1.18 * (20 + v * .0003563) + v * (.00003 if buy else .0015)
        if miss: print(d, "a strike is not stored the next day, skipped here"); continue
        got = r["res"][UN.index("iron fly 150"), EX.index((3, 0, 0))]; print(d, "to", nd, "by hand", round(m, 1), "bench", round(float(got), 1)); assert abs(m - got) < 1; done += 1
    assert done >= 3; night.fee = lambda v, buy: 0.; E = chain(older()); H = {}
    with Pool(8, initializer=night.nofee) as p: Z = p.map(expiry, [(e, sorted(S, key=lambda s: s["day"]), max(s["day"] for s in S), 0.) for e, S in sorted(E.items())], chunksize=2)
    f0 = {(r["day"], r["en"]): r for z in Z for r in z[1]}
    print("Rs a trade, 15:15 entry, before costs / after (open; hidden)")
    for n in ("iron fly 150", "iron fly 200", "condor 50/150", "condor 100/100"):
        for w, lab in ((0, "next 09:20"), (3, "next 15:15"), (5, "expiry")):
            g = lambda src, hid: np.nanmean([r["res"][UN.index(n), EX.index((w, 0, 0))] for k, r in src.items() if k[1] == "15:15" and (k[0] >= "2026-03-01") == hid]); print(f"{n:16} out {lab:11} {g(f0,0):+6.0f} / {g(by,0):+6.0f} ; {g(f0,1):+6.0f} / {g(by,1):+6.0f}")
