"""Every mechanism that only ever trades the live pair, on the 471 older sessions. Rules that also need other books or market readings
that were not recorded then behave as the plain pair there and are marked 'same as pair'."""
import sys, glob, pickle, threading, numpy as np, os
from multiprocessing import Pool
sys.path.insert(0, "D:/ApexOptions/research/sweet50"); import bench as B
def job(a):
    p, i = a; import _thread
    tm = threading.Timer(100, _thread.interrupt_main); tm.start()
    try:
        m = B.mechs(p)[i]; o = B.run(m["make"], "open"); bk = {x.book for v in o.values() for x in v}
        if not bk <= {"apex_edge", "spot_orb45"}: return p, i, m["name"], None, None
        r = B.run(m["make"], "old"); return p, i, m["name"], B.stat(o), {d: [tuple(x) for x in v] for d, v in r.items()}
    except (KeyboardInterrupt, Exception) as e: return p, i, m["name"], None, repr(e)[:80]
    finally: tm.cancel()
if __name__ == "__main__":
    F = [f.replace("\\", "/") for f in sorted(glob.glob(B.HERE + "agent_*/mech.py")) if "agent_0" not in f and (len(sys.argv) < 2 or sys.argv[1] in f)  and not (len(sys.argv) < 2 and "agent_learn" in f)]; J = [(f, i) for f in F for i in range(len(B.mechs(f)))]
    base = B.run(B.pair, "old"); bo = B.stat(B.run(B.pair)); b = B.stat(base); D = list(base); A, Z = set(D[:235]), set(D[235:]); same = {d: [tuple(x) for x in v] for d, v in base.items()}
    with Pool(6) as P: R = list(P.imap_unordered(job, J, chunksize=1))
    pickle.dump(R, open(B.HERE + ("old_judged.pkl" if len(sys.argv) < 2 else f"old_{sys.argv[1]}.pkl"), "wb")); S = []
    for p, i, n, o, r in R:
        if isinstance(r, dict): s = {d: [B.My(*x) for x in v] for d, v in r.items()}; S.append((p.split("agent_")[1].split("/")[0], n, o, B.stat(s), r == same, B.stat(s, A)["money"], B.stat(s, Z)["money"]))
    print("pair-only", len(S), "same as pair", sum(s[4] for s in S), "timed out or failed", sum(isinstance(r[4], str) for r in R), "| need other books", sum(r[4] is None for r in R))
    T = [s for s in S if not s[4]]; print("tested", len(T), "| fewer losing days, lower loss rate and more money than the pair:", sum(s[3]["dlost"] < b["dlost"] and s[3]["rate"] < b["rate"] and s[3]["money"] > b["money"] for s in T), "| and a profit in both halves:", sum(s[5] > 0 and s[6] > 0 for s in T))
    print(B.line("PAIR", b)); q = lambda s: s[3]["money"] - .02 * s[3]["dlost"]
    for a, n, o, s, _, x, y in sorted(T, key=lambda s: -q(s))[:28]: print(B.line(f"{a}: {n}", s), f"| halves {x:+.2f} {y:+.2f} | open score {o['score']:+.2f}")
    k = np.array([s[2]["score"] for s in T]); w = np.array([q(s) for s in T]); r = lambda v: np.argsort(np.argsort(v)); print("rank link, open sessions to older sessions", np.corrcoef(r(k), r(w))[0, 1].round(2))
