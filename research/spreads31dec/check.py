"""1) one day's iron fly by hand from the raw database; 2) every structure before any cost."""
import sqlite3, price; from price import *; from load import DB
def free(q, v=None): return 0.
if __name__ == "__main__":
    A = pickle.load(open(OUT + "older1.pkl", "rb")); P = pickle.load(open(OUT + "days.pkl", "rb")); c = sqlite3.connect(DB, uri=True); worst = 0
    for d in ("2025-03-20", "2025-09-10", "2026-08-05"):
        D = P[d]; at = lambda k, r, t: c.execute("select c from bars where kind='opt' and interval='1minute' and expiry=? and strike=? and right=? and ts<=? and ts>=? order by ts desc limit 1", (D["expiry"], k, r, f"{d} {t}:00", d)).fetchone()[0]
        s = c.execute("select c from bars where kind='spot' and interval='1minute' and ts=?", (d + " 09:59:00",)).fetchone()[0]; k = round(s / 50) * 50; m = 0
        for sg, kk, r in ((-1, k, "call"), (-1, k, "put"), (1, k + 150, "call"), (1, k - 150, "put")):
            a, b = at(kk, r, "10:00"), at(kk, r, "15:20"); g = np.interp([a, b], GX, GY) / 2; e, x = a + sg * g[0], max(b - sg * g[1], .05); m += sg * (x - e) * 130
            for v, buy in ((e * 130, sg > 0), (x * 130, sg < 0)): m -= 1.18 * (20 + v * .0003563) + v * (.00003 if buy else .0015)
        got = A["x"][A["days"].index(d), NAMES.index("iron fly 150"), 2, 0]; print(d, "by hand", round(m, 1), "bench", round(float(got), 1)); worst = max(worst, abs(m - got))
    assert worst < 1
    price.fee = lambda v, buy: 0.; J = older(); X = np.stack([oneday((a, D, e, []), 0.)[1] for a, D, e, _ in J]); H = np.array(A["days"]) >= "2026-03-01"
    print("held to 15:20, entry 10:00, all days, 2 lots: Rs a day before costs (open, hidden) | after costs")
    for n, m in enumerate(NAMES[:16]): print(f"{m:26}", *(f"{np.nanmean(X[S][:, n, 2, 0]):+7.0f}" for S in (~H, H)), " | ", *(f"{np.nanmean(A['x'][S][:, n, 2, 0]):+7.0f}" for S in (~H, H)))
    print("all entries: iron fly 150 before costs", [f"{en} {np.nanmean(X[~H][:, 1, j, 0]):+.0f} / {np.nanmean(X[H][:, 1, j, 0]):+.0f}" for j, en in enumerate(ENT)])
