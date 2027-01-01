"""Doc 250: the half-split of Doc 244 done again with EVERY choice made on the first half only (Doc 249 section 11)."""
import sys, itertools, numpy as np
sys.path.insert(0, "D:/ApexOptions/research/fewest30dec")
import count as C
from multiprocessing import Pool
if __name__ == "__main__":
    X = C.load(); s17 = C.days.index("2026-11-17"); al = list(range(s17, C.days.index("2026-12-30") + 1)); h = len(al) // 2; A, B = al[:h], al[h:]; new = list(range(al[-1] + 1, len(C.days)))
    print("first half", C.days[A[0]], C.days[A[-1]], "| second", C.days[B[0]], C.days[B[-1]], "| after Doc 244", [C.days[i] for i in new])
    bk = [b for b in X if not b.startswith(C.ACC) and b not in C.SKIP and all(i in X[b] for i in A)]
    S = {b: C.stat({d: [t[2] for t in X[b][d]] for d in A}) for b in bk}; ok = [b for b in S if S[b] and S[b]["n"] >= 10]
    key = {b: {(d, t[3], t[4], round(t[0] / 5)) for d in A for t in X[b][d]} for b in ok}; rep = []
    for b in sorted(ok, key=lambda b: -S[b]["fresh"]):
        if all(len(key[b] & key[r]) < .8 * min(len(key[b]), len(key[r])) for r in rep) or b in ("apex_edge", "spot_orb45", "ts_c20_9y"): rep.append(b)
    top = list(dict.fromkeys(sorted(rep, key=lambda b: S[b]["rate"])[:22] + sorted(rep, key=lambda b: -S[b]["fresh"])[:22]))[:26]
    gs = list(itertools.combinations(rep, 2)) + [g for n in (3, 4) for g in itertools.combinations(top, n)]; lead = {"apex_edge": 0, "spot_orb45": 1}
    gs = [tuple(sorted(g, key=lambda b: (lead.get(b, 9), S[b]["rate"]))) for g in gs]; dd = {"A": A, "B": B, "N": new}
    for b in rep: [X[b].setdefault(d, []) for d in B + new]
    with Pool(6, C.init, ({b: X[b] for b in rep},)) as p: W = [w for w in p.imap_unordered(C.job, [(g, dd) for g in gs], chunksize=200) if w[1]["A"] and w[1]["A"]["n"] >= 20]
    print("books", len(ok), "distinct", len(rep), "groups", len(W))
    def show(nm, t):
        u = [w for w in t if w[1]["B"]]; print(f"{nm:34} loss rate {np.mean([w[1]['A']['rate'] for w in t]):.1f} -> {np.mean([w[1]['B']['rate'] for w in u]):.1f}; average trade {np.mean([w[1]['A']['avg'] for w in t]):+.2f} -> {np.mean([w[1]['B']['avg'] for w in u]):+.2f}; in profit afterwards {sum(w[1]['B']['fresh'] > 0 for w in u)} of {len(t)}; on the new days {sum(bool(w[1]['N']) and w[1]['N']['fresh'] > 0 for w in t)} of {len(t)}")
    show("20 picked for fewest losses", sorted(W, key=lambda w: (w[1]["A"]["rate"], w[0]))[:20]); show("20 picked for most money", sorted(W, key=lambda w: (-w[1]["A"]["fresh"], w[0]))[:20]); show("every group", W)
    g = C.walk(X, ("apex_edge", "spot_orb45"), B); print("pair, second half", C.line("", C.stat(g)))
