"""OPEN days only (to 27 Feb 2026): which rules pass, and how good the best would look by luck alone."""
import pickle, numpy as np; from price import *
Z = pickle.load(open(OUT + "older1.pkl", "rb")); ds = np.array(Z["days"]); O = ds < "2026-03-01"; X, F, PR = Z["x"][O], Z["f"][O], Z["pair"][O]
def rules(X, F, PR):
    """every rule as one column of day money; nan = no trade that day"""
    V, N = [], []
    for n in range(len(NAMES)):
        for j, en in enumerate(ENT):
            for q in range(6):
                for e in range(len(EXITS)): V.append(np.where(F[:, j, q], X[:, n, j, e], np.nan)); N.append((n, j, q, e))
    for w in (0, 1):
        for n in range(len(DN)):
            for e in range(len(EXITS)): V.append(np.where(PR[:, w, n, e, 1] > 0, PR[:, w, n, e, 0], np.nan)); N.append(("pair", w, n, e))
    return np.array(V, "f4").T, N
def nm(k): return f"on the pair's signals {'with' if k[1]==0 else 'AGAINST'}: {DN[k[2]]}, {exname(EXITS[k[3]])}" if k[0] == "pair" else f"{NAMES[k[0]]} at {list(ENT)[k[1]]}, {FN[k[2]]}, {exname(EXITS[k[3]])}"
def st(v): v = v[np.isfinite(v)]; return dict(n=len(v), lost=int((v < 0).sum()), rs=float(v.sum()), worst=float(v.min()) if len(v) else 0, w=float(v[v > 0].mean()) if (v > 0).any() else 0, l=float(v[v <= 0].mean()) if (v <= 0).any() else 0)
def ln(v): s = st(v); return f"days lost {s['lost']:3}/{s['n']:3} {100*s['lost']/max(1,s['n']):3.0f} % | Rs {s['rs']:+9,.0f} | usual win {s['w']:+6,.0f} loss {s['l']:+7,.0f} worst {s['worst']:+7,.0f}"
if __name__ == "__main__":
    V, N = rules(X, F, PR); miss = np.isnan(X[:, :, :, 0]).mean(0); print("OPEN sessions", O.sum(), "rules", len(N)); print("share of days a structure could not be priced:", {NAMES[n]: round(float(miss[n, 2:].mean()), 2) for n in range(len(FLAT) + 7)})
    Y = np.nan_to_num(V); mean = Y.mean(0); sd = Y.std(0) + 1e-9; T = mean / sd * np.sqrt(len(Y)); h = len(Y) // 2; both = (Y[:h].sum(0) > 0) & (Y[h:].sum(0) > 0); en = np.isfinite(V).sum(0) >= 40; T[~en] = -9
    print("rules with money above zero", f"{(mean[en]>0).mean():.0%}", "| in both halves", f"{both[en].mean():.0%}")
    rng = np.random.default_rng(1); C = (Y - mean)[:, en] / sd[en]; mx = [float((np.bincount(rng.integers(0, len(Y), len(Y)), minlength=len(Y)) @ C).max() / np.sqrt(len(Y))) for _ in range(1000)]
    print("best rule's strength", round(T.max(), 2), "| luck alone gives", round(np.median(mx), 2), "usually; share of luck runs at least as good", np.mean(np.array(mx) >= T.max()))
    for n in range(len(NAMES)):
        ix = [i for i, k in enumerate(N) if k[0] == n and k[2] == 0]; print(f"{NAMES[n]:30} all entries and exits, all days: middle Rs {np.median(mean[ix])*len(Y):+9,.0f}  best {mean[ix].max()*len(Y):+9,.0f}  share above zero {(mean[ix]>0).mean():.0%}")
    for w in (0, 1):
        for n in range(7): ix = [i for i, k in enumerate(N) if k[0] == "pair" and k[1:3] == (w, n)]; print(f"pair {'with' if w==0 else 'AGAINST'} {DN[n]:14} middle {np.median(mean[ix])*len(Y):+9,.0f} best {mean[ix].max()*len(Y):+9,.0f}")
    top = [i for i in np.argsort(-T) if both[i]][:20]; pickle.dump([N[i] for i in top], open(OUT + "top.pkl", "wb"))
    for i in top: print(f"{T[i]:.2f}", nm(N[i])); print("      ", ln(V[:, i]))
