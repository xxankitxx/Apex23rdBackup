"""The claim once more, on the breaks the ENGINE ITSELF wrote (label "day low" / "day high" in strikes_<day>.jsonl, 28 Oct to
24 Dec), not on my own reading of the prices. Same outcome and same day averaging as s13_claim.py: change in % from the price of
the break to the last price 600 s later (last print in the 5 s before), breaks after 15:20 left out; only the nearest expiry (the
archive with every strike). Written after s13/s14 were read, as a check of them; nothing is chosen from it."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json, sys
import numpy as np
O = "D:/ApexOptions/research/itm5dec/out/"; P = "D:/ApexOptions/data/paper/"
fs = sorted(glob.glob(P + "strikes_20??-??-??.jsonl")); a, b = int(sys.argv[1]), int(sys.argv[2])
with open(f"s25_rows_{a:02d}.jsonl", "w") as g:
    for p in fs[a:b]:
        d = os.path.basename(p)[8:18]; ev = []
        for l in open(p, encoding="utf-8"):
            if '"day low"' in l or '"day high"' in l: ev.append(json.loads(l))
        z = np.load(O + f"opt_{d}.npz"); K = z["K"].astype(float).tolist(); L = z["ltp"]; t0 = float(z["t_open"]); exp = str(z["expiry"]); n = L.shape[0]
        k = m = 0
        for e in ev:
            key = e["key"].split("|"); s = int(round(e["t"] - t0))
            if key[2] != exp or float(key[3]) not in K: m += 1; continue
            if s > 365 * 60 or s + 600 >= n: continue
            x = L[s + 595:s + 601, K.index(float(key[3])), 0 if key[4] == "CE" else 1].astype(float); x = x[np.isfinite(x)]
            if not len(x): continue
            g.write(json.dumps([d, exp == d, "low" if e["label"] == "day low" else "high", e["key"], s, e["px"], round(100 * (float(x[-1]) / e["px"] - 1), 3)]) + "\n"); k += 1
        print(d, "events", len(ev), "used", k, "other expiry or strike", m, flush=True)
