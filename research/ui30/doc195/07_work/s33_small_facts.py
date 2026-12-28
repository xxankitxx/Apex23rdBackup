"""Small facts for the report: the quoted line of 24 December, the lag between made and known, roles that turned, day-file sizes."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import json, glob
from collections import Counter
R = [json.loads(l) for l in open("D:/ApexOptions/data/paper/strikes_2026-12-24.jsonl", encoding="utf-8")]
q = [e for e in R if e["time"] == "09:15:01" and e["level"] == 76.1]; print("the quoted line:", q)
print("its price is 24 Dec's first print of that contract? records before it on the contract:", sum(e["key"] == q[0]["key"] and e["t"] < q[0]["t"] for e in R))
N = [json.loads(l) for l in open("s17_keep.jsonl", encoding="utf-8")]; b = [e for e in N if e["ev"] == "break"]
sw = sorted(e["known"] - e["made"] for e in b if e["made"] and any(n.startswith("swing") for n in e["names"]) and len(e["names"]) == 1)
print("swing: seconds from printed to known, lowest / middle / highest", sw[0], sw[len(sw) // 2], sw[-1], "of", len(sw))
o = sorted(e["known"] - e["made"] for e in b if e["names"] == ["OR high"] or e["names"] == ["OR low"]); print("opening range alone:", o)
print("first role differs from the role when it broke:", sum(e["was"] not in (None, e["kind"]) for e in b), "of", len(b), Counter((tuple(e["names"]), e["was"], e["kind"]) for e in b if e["was"] not in (None, e["kind"])).most_common(6))
print("names on one price:", Counter(len(e["names"]) for e in b), Counter(" + ".join(e["names"]) for e in b if len(e["names"]) > 1).most_common(8))
ln = lambda f: sum(1 for _ in open(f, encoding="utf-8")); print("bytes a record: shipped %.0f, corrected %.0f, after-row %.0f" % tuple(os.path.getsize(f) / ln(f) for f in ("s17_old.jsonl", "s17_new.jsonl", "s17_new_after.jsonl")))
sz = [os.path.getsize(p) for p in glob.glob("D:/ApexOptions/data/paper/strikes_20??-??-??.jsonl")]; s24 = os.path.getsize("D:/ApexOptions/data/paper/strikes_2026-12-24.jsonl")
print("day files today: 24 Dec %.0f KB, 40 days %.1f MB" % (s24 / 1024, sum(sz) / 2 ** 20)); f1 = os.path.getsize("s17_new.jsonl") / os.path.getsize("s17_old.jsonl"); f2 = os.path.getsize("s17_new_after.jsonl") / os.path.getsize("s17_old.jsonl")
print("whole engine, 24 Dec, by the same proportion: %.0f KB -> %.0f KB + %.0f KB for what became of them" % (s24 / 1024, s24 * f1 / 1024, s24 * f2 / 1024))
print("example break:", json.dumps(next(e for e in b if len(e["names"]) > 1))); print("example after:", open("s17_keep_after.jsonl", encoding="utf-8").readline().strip()); print("example growth:", json.dumps(next(e for e in N if e["ev"] != "break")))
A = Counter(json.loads(l)["after"] for l in open("s17_keep_after.jsonl", encoding="utf-8")); print("what became of them:", A, "still open at the end", len(b) - sum(A.values()))
