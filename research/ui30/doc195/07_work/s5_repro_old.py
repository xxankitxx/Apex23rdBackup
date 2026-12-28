"""24 December: feed the OLD class with the archive's one-second prices and compare its breaks with the live engine's file."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, tempfile, json, numpy as np
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"
sys.path.insert(0, "D:/ApexOptions")
from collections import Counter
from apex.engine import strike_levels as old

def load(day):
    z = np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz")
    return [str(x) for x in z["keys"]], z["a"][:, :, :], z["age"], int(z["base"])

def prior_from(day):
    K, A, G, base = load(day); out = {}
    for i, k in enumerate(K):
        if "|OPT|" not in k: continue
        l = np.where(G[i] <= 5, A[i, :, 0], np.nan)[900:900 + 390 * 60]
        l = np.round(l.astype(float), 2)
        out[k] = {"hi": float(np.nanmax(l)), "lo": float(np.nanmin(l)), "close": float(l[np.isfinite(l)][-1])}
    return out

def run(cls, day, prior, restart=()):
    K, A, G, base = load(day)
    ks = [i for i, k in enumerate(K) if "|OPT|" in k]
    L = np.round(A[:, :, 0].astype(float), 2)
    sl, ev, rs = cls(day, prior), [], sorted(restart)
    for s in range(900, 900 + 390 * 60):
        if rs and s >= rs[0]:
            rs.pop(0); sl = cls(day, prior)
        hm = 540 + s // 60
        for i in ks:
            if G[i, s] <= 5 and L[i, s] > 0:
                for e in sl.add(base + s + 0.7, K[i], float(L[i, s]), hm):
                    ev.append(dict(e, s=s))
    return ev, sl

if __name__ == "__main__":
    day = "2026-12-24"
    prior = prior_from("2026-12-23")
    K = load(day)[0]
    print("contracts with yesterday's levels", sum(k in prior for k in K), "of", len(K) - 1)
    ev, sl = run(old.StrikeLevels, day, prior, restart=[13833])
    base = 1798083000
    live = [json.loads(x) for x in open(f"D:/ApexOptions/data/paper/strikes_{day}.jsonl", encoding="utf-8")]
    live = [e for e in live if e["key"] in K]
    print("live file, archive contracts", len(live), "| old class from the archive", len(ev))
    print("labels live   ", Counter(e["label"] for e in live).most_common())
    print("labels archive", Counter(e["label"] for e in ev).most_common())
    # match on contract, label, side, level price (0.6 % tolerance on the level), within 5 seconds
    used, hit = set(), 0
    for e in live:
        for j, x in enumerate(ev):
            if j in used or x["key"] != e["key"] or x["label"] != e["label"] or x["dir"] != e["dir"]: continue
            if abs(x["t"] - e["t"]) <= 5 and abs(x["level"] - e["level"]) <= 0.006 * e["level"]:
                used.add(j); hit += 1; break
    print("live events found again within 5 s:", hit, "of", len(live), "(%.0f %%)" % (100 * hit / len(live)))
    json.dump([{k: v for k, v in e.items()} for e in ev], open("s5_old_events.json", "w"))
