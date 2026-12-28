"""Do the 177 judge rows in merge0.csv and panels_all.csv say what the six judges wrote?"""
import csv, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
A = pathlib.Path("D:/ApexOptions/research/ui30/agents"); C = pathlib.Path("D:/ApexOptions/research/ui30/check")
src = {}
for j in range(13, 19):
    for n, r in enumerate(csv.DictReader(open(A / f"{j}_work/panels.csv", encoding="utf-8-sig")), 1): src[f"{j}.{n}"] = r
m = {r["k"]: r for r in csv.DictReader(open(C / "panels_work/merge0.csv", encoding="utf-8-sig"))}
print("judge rows", len(src), "merge rows", len(m), "missing", sorted(set(src) - set(m)), "extra", sorted(set(m) - set(src)))
bad = 0
for k, r in src.items():
    for f in r:
        if (r[f] or "").strip() != (m[k][f] or "").strip(): bad += 1; print(k, f, "|", r[f], "|", m[k][f])
print("fields that differ:", bad)
al = list(csv.DictReader(open(C / "panels_all.csv", encoding="utf-8-sig"))); bad = 0; used = set()
for r in al:
    if not r["judged_by"].startswith("judge "): continue
    k = r["judged_by"].replace("judge ", "").replace(", row ", "."); used.add(k); q = src[k]
    marks = "".join((q[x] or " ").strip()[:1] for x in ("useful", "clear", "true", "alive")); mine = r["useful"] + r["clear"] + r["true"] + r["alive"]
    for a, b, w in ((r["name"], q["panel"], "name"), (r["question"], q["question"], "question"), (r["when_useful"], q["when"], "when"), (r["judge_verdict"], q["verdict"], "verdict"), (r["words_proposed"], q["new_words"], "words"), (mine, marks, "marks")):
        if a.strip() != b.strip(): bad += 1; print(r["no"], k, w, "|", a, "|", b)
print("panels_all fields that differ from the judges:", bad, "; judge rows used", len(used))
