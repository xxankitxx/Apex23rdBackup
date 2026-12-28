# First plain merge of the six judges' lists, in the order the judges walked the page. Kept so that nothing is lost.
import csv, io, os
base = "D:/ApexOptions/research/ui30/agents/"
out = []
for j in ("13", "14", "15", "16", "17", "18"):
    with open(base + j + "_work/panels.csv", encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            out.append(dict(judge=j, k=f"{j}.{i+1}", **r))
print(len(out))
cols = ["k", "judge"] + [c for c in out[0] if c not in ("k", "judge")]
with open("D:/ApexOptions/research/ui30/check/panels_work/merge0.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(out)
for r in out: print(r["k"], "|", r["panel"], "|", r["verdict"], "|", r["useful"], r["clear"], r["true"], r["alive"])
