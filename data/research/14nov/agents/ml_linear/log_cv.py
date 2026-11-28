"""append the leave-one-month-out CV variants (label-table simulation inside found, not arena runs) to trials.jsonl so
the multiple-testing count is complete."""
import os, sys, re, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
HERE = os.path.dirname(os.path.abspath(__file__))
import pandas as pd
import arena

n = 0
for log in ("cv_normal.log", "diag.log", "run2.log"):
    p = os.path.join(HERE, log)
    if not os.path.exists(p):
        continue
    for line in open(p, encoding="utf-8", errors="ignore"):
        m = re.match(r"^\s*(.+?)\s+(\{\"trades\".*?\})", line)
        if not m:
            continue
        s = json.loads(m.group(2).replace("NaN", "null"))
        R = pd.DataFrame([dict(idea=m.group(1).strip(), split="found-LOMO-CV", days="normal", **s)])
        arena.record("ml_linear", "cv: " + m.group(1).strip(), R, f"LOMO-CV inside found from {log} (label-table simulation)")
        n += 1
print("logged", n)
