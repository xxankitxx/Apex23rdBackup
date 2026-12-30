"""Every book alone, every exit and day-stop, no entry rule: what a near-perfect first half was worth in the second half. Then the expiry-and-eve rule on every book."""
import sys, numpy as np, collections; sys.argv = ["x", "real"]
R = "D:/ApexOptions/research/windays30dec/"; s = open(R + "search.py", encoding="utf-8").read(); exec(s[:s.index("def singles(a)")])
for name in ("real", "luck"):
    bk, G = table(name); S = []; h = ND // 2; E = []
    for b in bk:
        per = collections.defaultdict(list); [per[DI[r[0]]].append(r) for r in G[b]]
        for e in range(len(NX)):
            M = np.full((10, ND), np.nan)
            for d, v in per.items(): M[:, d] = rules(walk([(r[3], 0, r[5][e][1], r[5][e][0]) for r in v]))
            S.append(M)
            if NX[e] == "wait for +10, no stop": E.append((b, M[1]))
    S = np.concatenate(S); f, q = S[:, :h], S[:, h:]; n1 = np.isfinite(f).sum(1); w1 = (f > 0).sum(1) / np.maximum(1, n1); n2 = np.isfinite(q).sum(1); w2 = (q > 0).sum(1) / np.maximum(1, n2)
    print("\n" + name, len(S), "settings")
    for lo, hi in ((0, .5), (.5, .7), (.7, .8), (.8, .9), (.9, .95), (.95, 1.01)):
        c = (n1 >= 10) & (n2 >= 10) & (w1 >= lo) & (w1 < hi); print(f"  first half won {100*lo:3.0f}-{min(100,100*hi):3.0f} % of days: {c.sum():5} settings; second half won {100*w2[c].mean():3.0f} %, made money {100*(np.nansum(q[c],1)>0).mean():3.0f} % of the time, middle result Rs lakh {np.median(np.nansum(q[c],1))/100:+.2f}, perfect again {int((w2[c]>=1).sum())}")
    ds = [d for d in DAYS if W[d]["exp"] or W[d]["eve"]]; ix = [DI[d] for d in ds]; r = []
    for b, m in E:
        v = m[ix]; v = v[np.isfinite(v)]
        if len(v) >= 15: r.append((100 * (v > 0).mean(), v.mean(), len(v), b))
    r.sort(reverse=True); a = np.array([x[:2] for x in r]); print(f"  expiry and eve, first signal, wait for +10: {len(r)} books, middle book won {np.median(a[:,0]):.0f} % of days, {np.median(a[:,1]):+.2f} a day; with a profit {int((a[:,1]>0).sum())}; won every day {int((a[:,0]>=100).sum())}:", [x[3] for x in r if x[0] >= 100][:14])
