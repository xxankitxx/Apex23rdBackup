"""What is saved today about the engine's step time, its publications, the tape writer's queue and the observer's delay.
   py -3.13 -B latency.py"""
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import csv, gzip, json
HERE = os.path.dirname(os.path.abspath(__file__))
q = lambda a, p: sorted(a)[min(len(a) - 1, int(p * len(a)))] if a else None
for dd in ("23", "24"):
    M = []
    for line in open(f"D:/ApexOptions/data/logs/perf_2026-12-{dd}.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if "09:15" <= str(r.get("mkt", r.get("t", "")))[:5] < "15:45": M.append(r)
    if dd == "23": print("keys", list(M[0])[:40])
    for name, a, b in (("whole day", "09:15", "15:45"), ("to 12:33", "09:15", "12:33"), ("from 12:50", "12:50", "15:45")):
        X = [r for r in M if a <= str(r.get("mkt", ""))[:5] < b]
        g = lambda k: [r[k] for r in X if isinstance(r.get(k), (int, float))]
        print(dd, name, "minutes", len(X), {k: (round(q(g(k), .5), 1), round(q(g(k), .95), 1), round(max(g(k)), 1)) for k in ("p50", "p95", "max", "n") if g(k)})
    D, skipped, gaps, rej = [], 0, 0, 0
    for r in csv.DictReader(gzip.open(os.path.join(HERE, f"ex_{dd}.csv.gz"), "rt")):
        D.append(float(r["received"]) - float(r["at"])); skipped, gaps, rej = int(r["skipped"]), int(r["gaps_seen"]), int(r["age_rejected"])
    print(dd, "published to observer, seconds: median", round(q(D, .5), 3), "95 %", round(q(D, .95), 3), "99.9 %", round(q(D, .999), 3), "worst", round(max(D), 2),
          "| publications the observer missed", gaps, "too old", rej, "| rows", len(D))
