"""Builds the bench data from the priced trades of docs/245 (real bid and ask, charges in). 48 sessions: 30 open to the search, 18 hidden
(the last 12, and 6 drawn by seed from the rest). `pack.py open` writes the open ones; `pack.py hidden` is run only for the final judging."""
import sys, pickle, zlib, numpy as np
R = "D:/ApexOptions/research/"; HIDE_LAST = 12
def split(days):
    a = days[:-HIDE_LAST]; k = sorted(np.random.default_rng(20261230).choice(len(a), 6, replace=False)); h = [a[i] for i in k] + days[-HIDE_LAST:]
    return [d for d in days if d not in h], h
def market(d):
    z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); K, L = z["K"].astype(float), z["ltp"]; sp, st = [], []
    for m in range(375):                                    # the last second of each minute; spot from put-call parity at the nearest strike
        p = L[min(m * 60 + 59, len(L) - 1)]; g = np.abs(p[:, 0] - p[:, 1])
        if not np.isfinite(g).any(): sp.append(np.nan); st.append(np.nan); continue
        k = int(np.nanargmin(g)); sp.append(K[k] + p[k, 0] - p[k, 1]); st.append(p[k, 0] + p[k, 1])
    return np.array(sp), np.array(st)
def build(kind, luck=False):
    T = pickle.load(open(R + "windays30dec/table.pkl", "rb")); o, h = split(T["days"]); days = o if kind == "open" else T["days"]; out = {}
    bad = lambda b: b.startswith(("conductor", "trial_")) or b in ("RAW", "random_entry"); real = {}
    for x in T["real"]: real.setdefault(x[0], []).append(x)
    for d in days:
        rows = [x for x in real[d]]
        if luck:                                            # same book names and counts, random minute and side; readings of the nearest real trade on that side
            by = {s: sorted((x for x in rows if x[2] == s), key=lambda x: x[3]) for s in ("CE", "PE")}; new = []
            for x in T["luck"]:
                if x[0] != d: continue
                q = by[x[2]] or rows; i = int(np.searchsorted([y[3] for y in q], x[3])); n = q[min(i, len(q) - 1)]; new.append(x[:6] + (n[6],))
            rows = new
        rows = sorted((x for x in rows if not bad(x[1])), key=lambda x: (x[3], x[1])); w = T["W"][d]; sp, st = market(d)
        out[d] = dict(facts=dict(expiry=bool(w["exp"]), eve=bool(w["eve"]), weekday=w["wd"], gap=w["gap"]), spot=sp, straddle=st,
                      rows=[(x[3], x[1], x[2], np.array([p[0] for p in x[5]], "f4"), np.array([p[1] for p in x[5]], "i4"), x[6]) for x in rows])
    return dict(days=days, hidden=[d for d in h if d in days], ex=T["ex"], data=out)
if __name__ == "__main__":
    k = sys.argv[1]
    if k == "open": pickle.dump(build("open"), open(R + "sweet50/open.pkl", "wb"))
    else:
        pickle.dump(build("all"), open(R + "sweet50/all.pkl", "wb")); pickle.dump(build("all", True), open(R + "sweet50/luck.pkl", "wb"))
    print("ok", k)
