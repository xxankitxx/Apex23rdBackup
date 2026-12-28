"""books_v F3: count the 24 variants from ChatGPT's saved tables (read only)."""
import csv, collections
T = r"D:/ApexOptions/data/replay/batch/doc205/tables/"
ch = list(csv.DictReader(open(T + "results_shadow_choices.csv", encoding="utf-8-sig")))
print("choices rows", len(ch), dict(collections.Counter(r["verdict"] for r in ch)))
cmp_ = list(csv.DictReader(open(T + "results_shadow_comparison.csv", encoding="utf-8-sig")))
books = {r["book"] for r in cmp_}; rules = {r["rule"] for r in cmp_}; samples = collections.Counter(r["sample"] for r in cmp_)
print("comparison rows", len(cmp_), "books", len(books), "rules", len(rules), sorted(rules), dict(samples))
print("tries = books x rules =", len(books) * len(rules))
ix = {(r["book"], r["rule"], r["sample"]): r for r in cmp_}
kept = [r for r in ch if r["verdict"] == "repeated improvement"]
both = later = early = allp = 0; lost_later = 0; days = set()
for r in kept:
    e = ix[(r["book"], r["selected"], "early")]; l = ix[(r["book"], r["selected"], "later")]; a = ix[(r["book"], r["selected"], "all")]
    en, ln, an = float(e["net"]), float(l["net"]), float(a["net"])
    early += en > 0; later += ln > 0; allp += an > 0; both += (en > 0 and ln > 0); lost_later += ln < 0
    days.add((e["days"], l["days"], a["days"]))
print("kept", len(kept), "| variant net > 0: early", early, "later", later, "all", allp, "both", both, "| later net < 0:", lost_later)
print("day counts (early, later, all) seen:", sorted(days))
import sys; sys.path.insert(0, r"D:/ApexOptions")
from research.audits.doc210.rules import PROFILES
print("PROFILES == kept (book -> selected):", dict(PROFILES) == {r["book"]: r["selected"] for r in kept})
