"""Final judging, written before any agent had finished (30 Dec 2026).
A mechanism PASSES only if on the 18 hidden sessions it has no more losing days than the live pair, a loss rate no higher, and more money,
AND it also beat the pair's score on the 30 open sessions. The same mechanisms are run on random entries (same book names, random minute and side)
to show how good a best-of-450 looks when there is nothing to find. Duplicates = the same decisions on every session."""
import sys, glob, os, pickle, numpy as np, time
from multiprocessing import Pool
sys.path.insert(0, "D:/ApexOptions/research/sweet50")
import bench as B
def job(a):
    p, i, n = a; t = time.time()
    try: r = B.run(B.mechs(p)[i]["make"], n)
    except Exception as e: return p, i, n, repr(e), 0
    return p, i, n, {d: [tuple(x) for x in m] for d, m in r.items()}, time.time() - t
if __name__ == "__main__":
    F = sorted(f.replace("\\", "/") for f in glob.glob(B.HERE + "agent_*/mech.py") if "agent_0" not in f); J = []
    for f in F: J += [(f, i, n) for i in range(len(B.mechs(f))) for n in ("all", "luck")]
    out = {}
    with Pool(9) as P:
        for p, i, n, r, s in P.imap_unordered(job, J, chunksize=1): out[(os.path.basename(os.path.dirname(p)), i, n)] = r
    M = {os.path.basename(os.path.dirname(f)): [(m["name"], m["how"]) for m in B.mechs(f)] for f in F}
    pr = {n: {d: [tuple(x) for x in m] for d, m in B.run(B.pair, n).items()} for n in ("all", "luck")}
    pickle.dump(dict(out=out, M=M, pair=pr, days=B.load("all")["days"], hidden=B.load("all")["hidden"]), open(B.HERE + "judged.pkl", "wb")); print("judged", len(out), "errors", [(k, r) for k, r in out.items() if isinstance(r, str)][:10])
