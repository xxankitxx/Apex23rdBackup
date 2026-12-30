"""OPEN days only: which overnight rules look good, and how good the best would look by luck."""
from night import *
def load(name):
    rows, days = pickle.load(open(OUT + f"night_{name}.pkl", "rb")); return rows, days
def table(rows, days, hist=()):
    """trades x rules, one position at a time per rule; nan = no trade"""
    al = sorted(set(hist) | set(days)); iv = {}; cl = [(d, f) for d, f, _ in al]; ds = [d for d, _ in cl]; tr = {}
    for a, (d, f, v) in enumerate(al):
        p = [x[2] for x in al[max(0, a - 20):a] if np.isfinite(x[2])]; iv[d] = np.sign(v - np.mean(p)) if len(p) >= 10 and np.isfinite(v) else 0; tr[d] = cl[a - 5][1] if a >= 5 else np.nan
    T, W = {}, {}
    for en in EG:
        R0 = sorted((r for r in rows if r["en"] == en), key=lambda r: r["day"]); V = np.full((len(R0), len(NN), len(EX), 4, 3), np.nan, "f4"); free = np.zeros(V.shape[1:], int); e0 = None
        for i, r in enumerate(R0):
            if r["e"] != e0: free[:] = 0; e0 = r["e"]
            mv = {"day": r["day_mv"], "30 min": r["m30"], "5 days": r["px"] - tr[r["day"]]}; ix = [UN.index(n) for n in FL]
            for g in NSIG:
                b, w = g.rsplit(" ", 1); x = mv[b] * (1 if w == "with" else -1); ix += [UN.index(f"{n} {'up' if x > 0 else 'down'}") if np.isfinite(x) and x else -1 for n in DN]
            ix = np.array(ix); res = np.where(ix[:, None] >= 0, r["res"][ix], np.nan)[:, :, None, None]; end = r["end"][ix][:, :, None, None]
            fl = np.array([[(a == 0 or (r["left"] == a if a < 3 else r["left"] >= 3)) and (b == 0 or iv[r["day"]] == (1 if b == 1 else -1)) for b in range(3)] for a in range(4)])
            go = np.isfinite(res) & fl & (free <= r["t"]); V[i] = np.where(go, res, np.nan); free = np.where(go, end, free)
        T[en] = V; W[en] = [(r["day"], r["e"]) for r in R0]
    return T, W
def col(T, k): return T[k[0]][(slice(None),) + k[1:]]
def nm(k): en, n, x, a, b = k; w, tg, sl = EX[x]; return f"{NN[n]} at {en}, {DTE[a]}{', ' + VOL[b] if b else ''}, out {WHEN[w]}, {'take %d %%' % (tg*100) if tg else 'no target'}, {'stop %d %%' % (sl*100) if sl else 'no stop'}"
def st(v): v = v[np.isfinite(v)]; z = lambda q: float(q.mean()) if len(q) else 0.; return dict(n=len(v), lost=int((v <= 0).sum()), rs=float(v.sum()), worst=float(v.min()) if len(v) else 0., w=z(v[v > 0]), l=z(v[v <= 0]))
def ln(v): s = st(v); return f"trades lost {s['lost']:3}/{s['n']:3} {100*s['lost']/max(1,s['n']):3.0f} % | Rs {s['rs']:+9,.0f} | usual win {s['w']:+6,.0f} loss {s['l']:+7,.0f} worst {s['worst']:+7,.0f}"
if __name__ == "__main__":
    rows, days = load("older1"); T, W = table([r for r in rows if r["day"] < "2026-03-01"], [d for d in days if d[0] < "2026-03-01"])
    ex = sorted({e for w in W.values() for _, e in w}); hf = ex[len(ex) // 2]; Z = []; keys = []; H1 = []; CNT = []
    for en, V in T.items():
        q = np.array([ex.index(e) for _, e in W[en]]); f = V.reshape(len(V), -1); s = np.zeros((len(ex), f.shape[1]), "f4"); np.add.at(s, q, np.nan_to_num(f)); Z.append(s); CNT.append(np.isfinite(f).sum(0)); keys += [(en,) + tuple(int(v) for v in i) for i in np.ndindex(V.shape[1:])]
    Z = np.concatenate(Z, 1); cnt = np.concatenate(CNT); n = len(ex); mean, sd = Z.mean(0), Z.std(0) + 1e-9; S = mean / sd * np.sqrt(n); h = n // 2; both = (Z[:h].sum(0) > 0) & (Z[h:].sum(0) > 0); ok = cnt >= 30; S[~ok] = -9; tot = mean * n
    print("OPEN expiries", n, "nights", len(W["15:15"]), "rules", len(keys), "with 30+ trades", ok.sum(), "| money above zero", f"{(tot[ok]>0).mean():.0%}", "| in both halves", f"{both[ok].mean():.0%}")
    C = ((Z - mean) / sd)[:, ok].astype("f4"); rng = np.random.default_rng(1); M = np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(1000)]).astype("f4"); mx = np.concatenate([(M[i:i + 50] @ C).max(1) for i in range(0, 1000, 50)]) / np.sqrt(n)
    print("best strength", round(float(S.max()), 2), "| luck alone usually", round(float(np.median(mx)), 2), "| share of luck runs at least as good", np.mean(mx >= S.max()))
    I = {k: i for i, k in enumerate(keys)}; K = np.array([(list(EG).index(k[0]),) + k[1:] for k in keys])
    for m, name in enumerate(NN): q = (K[:, 1] == m) & (K[:, 3] == 0) & (K[:, 4] == 0); print(f"{name:28} any day, all exits: middle Rs {np.median(tot[q]):+9,.0f} best {tot[q].max():+9,.0f} above zero {(tot[q]>0).mean():.0%}")
    top = [keys[i] for i in np.argsort(-S) if both[i]][:20]; pickle.dump(top, open(OUT + "ntop.pkl", "wb"))
    for k in top: print(f"{S[I[k]]:.2f}", nm(k)); print("      ", ln(col(T, k)))
