"""The 48 recorded sessions on real bid and ask, minute ends."""
import pickle, sys; from price import *
sys.path.insert(0, R + "sweet50"); import pack
def one(d, rows, eve):
    z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); ix = np.arange(375) * 60 + 59; b, a = z["bid"][ix].astype(float), z["ask"][ix].astype(float)
    bad = ~((b > 0) & (a >= b)); b[bad] = np.nan; a[bad] = np.nan
    for n in range(1, 375): h = ~np.isfinite(b[n]); b[n][h] = b[n - 1][h]; a[n][h] = a[n - 1][h]
    return d, dict(expiry=str(z["expiry"]), K=z["K"].astype(float), bid=b, ask=a, spot=pack.market(d)[0]), eve, rows
if __name__ == "__main__":
    T = pickle.load(open(R + "windays30dec/table.pkl", "rb")); q = {}
    for x in T["real"]:
        if x[1] in ("apex_edge", "spot_orb45"): q.setdefault(x[0], []).append((x[3], x[2] == "CE"))
    J = [one(d, sorted(q.get(d, [])), bool(T["W"][d]["eve"])) for d in T["days"]]
    print(len(J), "sessions, expiry days", sum(j[0] == j[1]["expiry"] for j in J), {j[1]["expiry"] for j in J[:2]}); pickle.dump(run(J), open(OUT + "quotes.pkl", "wb"))
