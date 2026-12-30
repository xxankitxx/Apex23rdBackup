import pickle, sys, numpy as np, collections
sys.path.insert(0, "D:/ApexOptions/research/sweet50"); import bench as B
Z = pickle.load(open(B.HERE + "judged.pkl", "rb")); H = set(Z["hidden"]); O = [d for d in Z["days"] if d not in H]
def st(r, dd): return B.stat({d: [B.My(*x) for x in m] for d, m in r.items()}, dd)
P = {n: (st(Z["pair"][n], O), st(Z["pair"][n], H), st(Z["pair"][n], None)) for n in Z["pair"]}
print("hidden", sorted(H)); [print(B.line(f"LIVE PAIR, {n}, {w}", s)) for n in P for w, s in zip(("open 30", "hidden 18", "all 48"), P[n])]
def beats(o, h, p): return o["score"] > p[0]["score"] and h["dlost"] <= p[1]["dlost"] and h["rate"] <= p[1]["rate"] and h["money"] > p[1]["money"] and h["n"] > 0
for n in ("all", "luck"):
    R = [(a, i, Z["M"][a][i][0], st(r, O), st(r, H), st(r, None)) for (a, i, k), r in Z["out"].items() if k == n and not isinstance(r, str)]
    sig = collections.Counter(tuple((d, x[0], x[3]) for d, m in sorted(Z["out"][(a, i, n)].items()) for x in m) + tuple(x[2] for m in Z["out"][(a, i, n)].values() for x in m) for a, i, *_ in R)
    win = [r for r in R if beats(r[3], r[4], P[n])]; op = np.array([r[3]["score"] for r in R]); hi = np.array([r[4]["score"] for r in R]); rk = lambda v: np.argsort(np.argsort(v))
    print(f"\n===== {'REAL ENTRIES' if n == 'all' else 'RANDOM ENTRIES'}: {len(R)} mechanisms, {len(sig)} different | beat the pair on open days {sum(op > P[n][0]['score'])} | of those also passed on hidden {len(win)} | beat the pair's hidden score, all {100*np.mean(hi > P[n][1]['score']):.0f} %, open top 50 {100*np.mean(hi[np.argsort(-op)[:50]] > P[n][1]['score']):.0f} % | open-hidden rank link {np.corrcoef(rk(op), rk(hi))[0,1]:+.2f}")
    print("hidden, open top 50: middle losing days", np.median([r[4]["dlost"] for r in sorted(R, key=lambda r: -r[3]["score"])[:50]]), "loss rate", round(np.median([r[4]["rate"] for r in sorted(R, key=lambda r: -r[3]["score"])[:50]]), 1), "money", round(np.median([r[4]["money"] for r in sorted(R, key=lambda r: -r[3]["score"])[:50]]), 2))
    print("-- best 12 on open days, then what they did on hidden days")
    for a, i, nm, o, h, al in sorted(R, key=lambda r: -r[3]["score"])[:12]: print(B.line(f"{a[6:]}: {nm}", o)); print(B.line("      hidden", h))
    if n == "all":
        print("\n-- PASSED, best over all 48 first")
        for a, i, nm, o, h, al in sorted(win, key=lambda r: -r[5]["score"])[:25]: print(B.line(f"{a[6:]}: {nm}", o)); print(B.line("      hidden", h)); print(B.line("      all 48", al))
        print("\n-- by territory: middle open score, middle hidden score, passed"); 
        for a in Z["M"]: q = [r for r in R if r[0] == a]; print(f"  {a[6:]:8} {np.median([r[3]['score'] for r in q]):+.2f} {np.median([r[4]['score'] for r in q]):+.2f} {sum(r in win for r in q)}")
