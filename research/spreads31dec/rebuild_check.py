"""hide stored strikes beyond the k-th from the edge, rebuild them, compare"""
from night import *
P = pickle.load(open(OUT + "days.pkl", "rb")); E = {k: [] for k in (1, 2, 3, 4)}; BM = []
ds = sorted(P); prev = None
for a, d in enumerate(ds):
    D = P[d]; K = D["K"].astype(float); C, U = D["P"][G, :, 0], D["P"][G, :, 1]
    if len(K) < 9 or d == D["expiry"]: continue
    s = np.nanmedian(D["spot"])
    for cut in ("hi", "lo"):
        for h in E:
            if len(K) - h < 5: continue
            keep = slice(0, -h) if cut == "hi" else slice(h, None); k = K[-1] if cut == "hi" else K[0]; X, *_ = rebuild(K[keep], C[:, keep], U[:, keep], np.array(sorted(set(K[keep]) | {k})))
            i = -1 if cut == "hi" else 0; c = 0 if cut == "hi" else 1; t = (C if c == 0 else U)[:, i]; oth = (U if c == 0 else C)[:, i]; E[h].append((cut == "hi", np.nanmean(X[:, i, c] - t), np.nanmean(abs(X[:, i, c] - t)), np.nanmean(X[:, i, 1 - c] - oth), np.nanmean(abs(X[:, i, 1 - c] - oth)), np.nanmean(t)))
for h, v in E.items():
    v = np.array(v); print(f"{h*50} points beyond the last known strike, {len(v)} cases:", *(f"{nm}: cheap option usual price {q[:,5].mean():.0f}, error {q[:,1].mean():+.1f} (size {q[:,2].mean():.1f}); dear option error {q[:,3].mean():+.1f} (size {q[:,4].mean():.1f})" for nm, q in (("calls above", v[v[:, 0] == 1]), ("puts below", v[v[:, 0] == 0]))), sep="\n    ")
